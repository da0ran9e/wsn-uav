#include "p0-cells-app.h"

#include "p0-table.h"
#include "p0-trace.h"

#include "ns3/lr-wpan-mac.h"
#include "ns3/mac16-address.h"
#include "ns3/packet.h"
#include "ns3/simulator.h"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <limits>
#include <sstream>

namespace ns3
{
namespace wsnp0
{

namespace
{

const uint16_t PAN = 0x0a0a;
const uint8_t T_BEACON = 1, T_REPORT = 2, T_ADVERT = 3, T_REQUEST = 4, T_REPREQ = 5;

const char*
TypeName(uint8_t t)
{
    switch (t)
    {
    case T_BEACON:
        return "beacon";
    case T_REPORT:
        return "report";
    case T_ADVERT:
        return "advert";
    case T_REQUEST:
        return "request";
    case T_REPREQ:
        return "report_request";
    default:
        return "other";
    }
}

std::string
CellText(const p0::Hex& h)
{
    return std::to_string(h.q) + ";" + std::to_string(h.r);
}
const double INF = std::numeric_limits<double>::infinity();

struct Writer
{
    std::vector<uint8_t> b;

    void U8(uint32_t v)
    {
        b.push_back(static_cast<uint8_t>(v));
    }

    void U16(uint32_t v)
    {
        U8(v & 0xff);
        U8(v >> 8);
    }

    void I32(int32_t v)
    {
        uint32_t u;
        std::memcpy(&u, &v, 4);
        for (int k = 0; k < 4; ++k)
        {
            U8((u >> (8 * k)) & 0xff);
        }
    }

    void F64(double v)
    {
        uint64_t u;
        std::memcpy(&u, &v, 8);
        for (int k = 0; k < 8; ++k)
        {
            U8((u >> (8 * k)) & 0xff);
        }
    }
};

struct Reader
{
    const std::vector<uint8_t>& b;
    size_t i{0};

    uint32_t U8()
    {
        return b.at(i++);
    }

    uint32_t U16()
    {
        uint32_t lo = U8();
        return lo | (U8() << 8);
    }

    int32_t I32()
    {
        uint32_t u = 0;
        for (int k = 0; k < 4; ++k)
        {
            u |= U8() << (8 * k);
        }
        int32_t v;
        std::memcpy(&v, &u, 4);
        return v;
    }

    double F64()
    {
        uint64_t u = 0;
        for (int k = 0; k < 8; ++k)
        {
            u |= static_cast<uint64_t>(U8()) << (8 * k);
        }
        double v;
        std::memcpy(&v, &u, 8);
        return v;
    }

    bool End() const
    {
        return i >= b.size();
    }
};

int32_t
Mm(double v)
{
    return static_cast<int32_t>(std::llround(v * 1000));
}

double
FromMm(int32_t v)
{
    return v / 1000.0;
}

/** Pack entries (byte blobs) after a per-fragment header into frames of at most `payload` bytes. */
std::vector<std::vector<uint8_t>>
Pack(const std::function<std::vector<uint8_t>(int frag, int nfrag)>& head,
     const std::vector<uint8_t>& first,
     const std::vector<std::vector<uint8_t>>& entries,
     int payload)
{
    // the number of fragments does not change the header size: try n = 1, 2, ... until the entries fit
    for (int n = 1;; ++n)
    {
        std::vector<std::vector<uint8_t>> frags;
        size_t e = 0;
        bool ok = true;
        for (int f = 0; f < n; ++f)
        {
            std::vector<uint8_t> fr = head(f, n);
            if (f == 0)
            {
                fr.insert(fr.end(), first.begin(), first.end());
            }
            while (e < entries.size() && fr.size() + entries[e].size() <= static_cast<size_t>(payload))
            {
                fr.insert(fr.end(), entries[e].begin(), entries[e].end());
                ++e;
            }
            frags.push_back(fr);
        }
        ok = e == entries.size();
        if (ok)
        {
            return frags;
        }
    }
}

} // namespace

CellsNet::CellsNet(const p0::ForestMap& m,
                   const CellsConfig& c,
                   const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
                   const std::map<std::pair<int, int>, std::pair<int, int>>* replay,
                   uint64_t rngSeed)
    : m_map(m),
      m_c(c),
      m_replay(replay),
      m_rngState(p0::Mix(rngSeed ^ 0x5ce11ULL))
{
    // a report carries each count in four bits, next to the listed node's cell direction
    NS_ABORT_MSG_IF(c.p.hello > 15, "hello beacons must fit in four bits of a report entry");
    m_rl = p0::LinkRange(m.ch.pl0, m.ch.n);
    m_nodes.resize(m.x.size());
    for (size_t i = 0; i < m.x.size(); ++i)
    {
        Node& n = m_nodes[i];
        n.id = static_cast<int>(i);
        n.cell = m.cell[i];
        n.x = m.x[i];
        n.y = m.y[i];
        n.cap = m.cap[i];
        n.dev = devs[i];
        n.dev->SetAddress(Mac16Address(static_cast<uint16_t>(i + 1)));
        Ptr<lrwpan::LrWpanMac> mac = n.dev->GetMac();
        mac->SetPanId(PAN);
        mac->SetRxOnWhenIdle(true);
        int me = static_cast<int>(i);
        mac->SetMcpsDataIndicationCallback(
            lrwpan::McpsDataIndicationCallback([this, me](lrwpan::McpsDataIndicationParams p, Ptr<Packet> pk) {
                OnReceive(me, p, pk);
            }));
        mac->SetMcpsDataConfirmCallback(
            lrwpan::McpsDataConfirmCallback([this, me](lrwpan::McpsDataConfirmParams p) { OnConfirm(me, p); }));
    }
    if (m_replay)
    {
        // the hello phase as the dump saw it: counts, and what each beacon carried (position, capability)
        for (const auto& [ab, counts] : *m_replay)
        {
            auto [a, b] = ab;
            m_nodes[b].cnt[a] = counts.first;
            m_nodes[a].cnt[b] = counts.second;
            m_nodes[b].heard[a] = Node::Heard{m.x[a], m.y[a], m.cap[a], m.cell[a]};
            m_nodes[a].heard[b] = Node::Heard{m.x[b], m.y[b], m.cap[b], m.cell[b]};
        }
    }
}

double
CellsNet::Uniform(double lo, double hi)
{
    m_rngState += 0x9e3779b97f4a7c15ULL;
    uint64_t z = p0::Mix(m_rngState);
    return lo + (hi - lo) * ((z >> 11) * 0x1.0p-53);
}

double
CellsNet::Start()
{
    double t0 = Simulator::Now().GetSeconds();
    double t = t0;
    if (!m_replay)
    {
        for (auto& n : m_nodes)
        {
            for (int k = 0; k < m_c.p.hello; ++k)
            {
                double at = t0 + k * m_c.beaconPeriodS + Uniform(0, m_c.beaconPeriodS);
                Simulator::Schedule(Seconds(at - t0), &CellsNet::SendBeacon, this, n.id);
            }
        }
        t = t0 + m_c.p.hello * m_c.beaconPeriodS + 1.0;
    }
    m_tReport = t;
    m_tReportRepair = m_tReport + m_c.reportWindowS + 1.0;
    m_tFlood = m_tReportRepair + m_c.reportRepair * m_c.reportRepairWindowS + 1.0;
    m_tRepair = m_tFlood + m_c.floodWindowS;
    m_tDecide = m_tRepair + m_c.repair * m_c.repairWindowS + 1.0;
    if (Trace::On())
    {
        for (const auto& [name, at] : std::vector<std::pair<const char*, double>>{{"hello", t0},
                                                                                {"report", m_tReport},
                                                                                {"report_repair", m_tReportRepair},
                                                                                {"flood", m_tFlood},
                                                                                {"repair", m_tRepair},
                                                                                {"decide", m_tDecide}})
        {
            if (name == std::string("hello") && m_replay)
            {
                continue;
            }
            std::string what = name;
            Simulator::Schedule(Seconds(at - t0), [what]() {
                Trace::Row("cells", "phase", Trace::NA, Trace::NA, what, Trace::NA, Trace::NA);
            });
        }
    }
    Simulator::Schedule(Seconds(m_tReportRepair - t0), [this]() {
        for (const auto& n : m_nodes)
        {
            m_repMissingBefore += ReportsMissing(n, nullptr);
        }
    });
    for (auto& n : m_nodes)
    {
        Simulator::Schedule(Seconds(m_tReport - t0), &CellsNet::BuildReport, this, n.id);
        for (int k = 0; k < m_c.reports; ++k)
        {
            Simulator::Schedule(Seconds(m_tReport - t0 + 0.001 + Uniform(0, m_c.reportWindowS - 0.002)),
                                &CellsNet::SendReport,
                                this,
                                n.id);
        }
        for (int r = 0; r < m_c.reportRepair; ++r)
        {
            Simulator::Schedule(
                Seconds(m_tReportRepair - t0 + r * m_c.reportRepairWindowS + Uniform(0, m_c.reportRepairWindowS / 4)),
                &CellsNet::ReportRepairRound,
                this,
                n.id);
        }
        Simulator::Schedule(Seconds(m_tFlood - t0), &CellsNet::BuildAdvert, this, n.id);
        Simulator::Schedule(Seconds(m_tFlood - t0 + 0.001 + Uniform(0, m_c.floodStartS)),
                            &CellsNet::SendOwnAdvert,
                            this,
                            n.id);
        for (int r = 0; r < m_c.repair; ++r)
        {
            Simulator::Schedule(Seconds(m_tRepair - t0 + r * m_c.repairWindowS + Uniform(0, m_c.repairWindowS / 4)),
                                &CellsNet::RepairRound,
                                this,
                                n.id);
        }
        Simulator::Schedule(Seconds(m_tDecide - t0), &CellsNet::Decide, this, n.id);
    }
    return m_tDecide;
}

void
CellsNet::Send(Node& n, const std::vector<uint8_t>& payload, const std::string& type)
{
    lrwpan::McpsDataRequestParams p;
    p.m_srcAddrMode = lrwpan::SHORT_ADDR;
    p.m_dstAddrMode = lrwpan::SHORT_ADDR;
    p.m_dstPanId = PAN;
    p.m_dstAddr = Mac16Address::GetBroadcast();
    p.m_txOptions = lrwpan::TX_OPTION_NONE;
    n.dev->GetMac()->McpsDataRequest(p, Create<Packet>(payload.data(), payload.size()));
    Trace::Row("cells", "tx", n.id, Trace::NA, type, Trace::NA, payload.size());
    ++m_frames[type];
    if (m_nodeFrames.size() <= static_cast<size_t>(n.id))
    {
        m_nodeFrames.resize(m_nodes.size());
    }
    ++m_nodeFrames[n.id][type];
    m_bytes[type] += payload.size();
}

void
CellsNet::OnConfirm(int me, lrwpan::McpsDataConfirmParams params)
{
    if (params.m_status == lrwpan::MacStatus::CHANNEL_ACCESS_FAILURE)
    {
        ++m_accessFailures;
        Trace::Row("cells", "access_fail", me, Trace::NA, "", Trace::NA, Trace::NA);
    }
}

void
CellsNet::SendBeacon(int me)
{
    Node& n = m_nodes[me];
    Writer w;
    w.U8(T_BEACON);
    w.U16(me);
    w.I32(Mm(n.x));
    w.I32(Mm(n.y));
    w.F64(n.cap);
    Send(n, w.b, "beacon");
}

void
CellsNet::OnReceive(int me, lrwpan::McpsDataIndicationParams params, Ptr<Packet> pk)
{
    ++m_received;
    std::vector<uint8_t> b(pk->GetSize());
    pk->CopyData(b.data(), b.size());
    if (b.empty())
    {
        return;
    }
    Node& n = m_nodes[me];
    double now = Simulator::Now().GetSeconds();
    uint8_t type = b[0];
    if (Trace::Rx())
    {
        Trace::Row("cells", "rx", me, Mac16Address::ConvertFrom(params.m_srcAddr).ConvertToInt() - 1, TypeName(type),
                   Trace::NA, b.size());
    }
    if (type == T_BEACON)
    {
        if (m_replay)
        {
            return;
        }
        Reader r{b};
        r.U8();
        int s = r.U16();
        double x = FromMm(r.I32());
        double y = FromMm(r.I32());
        double cap = r.F64();
        ++n.cnt[s];
        n.heard[s] = Node::Heard{x, y, cap, p0::CellOf(x, y, m_map.R)};
        return;
    }
    if (type == T_REPORT)
    {
        Reader r{b};
        r.U8();
        int o = r.U16();
        p0::Hex oc{static_cast<int8_t>(r.U8()), static_cast<int8_t>(r.U8())};
        int f = r.U8();
        int nf = r.U8();
        // only the reports I use: of my cell (who hears whom, for the flood) and of the nodes I listed (do they list me?)
        bool listed = std::any_of(n.list.begin(), n.list.end(), [o](const auto& e) { return e.first == o; });
        if (n.rep.count(o) || (oc != n.cell && !listed) || f >= nf)
        {
            return;
        }
        auto& frs = n.repFrags[o];
        if (frs.size() < static_cast<size_t>(nf))
        {
            frs.resize(nf);
        }
        if (!frs[f].empty())
        {
            return;
        }
        std::vector<std::pair<int, int>> e;
        while (!r.End())
        {
            int id = r.U16();
            int cd = r.U8();
            int dir = cd >> 4;  // 0: the sender's cell, 1-6: its neighbour NB[dir - 1]
            if (dir > 6)
            {
                continue;
            }
            p0::Hex ic = dir == 0 ? oc : p0::Hex{oc.q + p0::NB[dir - 1][0], oc.r + p0::NB[dir - 1][1]};
            if (id == me || ic == n.cell)
            {
                e.emplace_back(id, cd & 0x0f);
            }
        }
        frs[f] = e.empty() ? std::vector<std::pair<int, int>>{{-1, 0}} : e;
        bool all = std::all_of(frs.begin(), frs.end(), [](const auto& v) { return !v.empty(); });
        if (all)
        {
            auto& out = n.rep[o];
            for (const auto& v : frs)
            {
                for (auto [id, c] : v)
                {
                    if (id >= 0)
                    {
                        out[id] = c;
                    }
                }
            }
            n.repFrags.erase(o);
        }
        return;
    }
    if (type == T_ADVERT)
    {
        Reader r{b};
        r.U8();
        int o = r.U16();
        int q = static_cast<int8_t>(r.U8());
        int rr = static_cast<int8_t>(r.U8());
        int f = r.U8();
        if (p0::Hex{q, rr} != n.cell || o == me)
        {
            return;
        }
        auto key = std::make_pair(o, f);
        bool had = n.adv.count(o) && static_cast<int>(n.adv[o].frags.size()) > f && n.adv[o].frags[f].have;
        if (!had)
        {
            StoreAdvertFrag(n, b);
        }
        if (now < m_tRepair)
        {
            auto& fs = n.flood[key];
            int s = Mac16Address::ConvertFrom(params.m_srcAddr).ConvertToInt() - 1;
            fs.from.insert(s);
            if (!had)
            {
                Simulator::Schedule(Seconds(Uniform(0, m_c.fwdDelayMaxS)), &CellsNet::ForwardDecision, this, me, o, f);
            }
        }
        else
        {
            n.repairPending.erase(key);  // someone resent it: no need for me to
        }
        return;
    }
    if (type == T_REPREQ)
    {
        // a node lacks my report: resend it once in this round, however many ask
        Reader r{b};
        r.U8();
        r.U16();
        int k = r.U8();
        for (int i = 0; i < k; ++i)
        {
            if (static_cast<int>(r.U16()) == me && !n.reportResendPending)
            {
                n.reportResendPending = true;
                Simulator::Schedule(Seconds(Uniform(0.01, m_c.reportRepairWindowS / 2)), &CellsNet::SendReport, this, me);
            }
        }
        return;
    }
    if (type == T_REQUEST)
    {
        if (now < m_tRepair)
        {
            return;
        }
        Reader r{b};
        r.U8();
        int v = r.U16();
        p0::Hex vc{static_cast<int8_t>(r.U8()), static_cast<int8_t>(r.U8())};
        double vx = FromMm(r.I32());
        double vy = FromMm(r.I32());
        int k = r.U8();
        if (vc != n.cell)
        {
            return;
        }
        // my ETX estimate to the requester, from the beacons I counted
        double model, w0;
        double dx = n.x - vx, dy = n.y - vy;
        p0::Prior(m_map.ch, std::sqrt(dx * dx + dy * dy), m_c.p.hello, model, w0);
        double heard = n.cnt.count(v) ? n.cnt.at(v) : 0;
        double qv = (heard + w0 * model) / (m_c.p.hello + w0);
        double etx = qv > 0 ? 1 / qv : 50.0;
        for (int i = 0; i < k; ++i)
        {
            int o = r.U16();
            int f = r.U8();
            auto it = n.adv.find(o);
            if (it == n.adv.end())
            {
                continue;
            }
            std::vector<int> fl;
            if (f == 0xff)
            {
                for (int j = 0; j < static_cast<int>(it->second.frags.size()); ++j)
                {
                    fl.push_back(j);
                }
            }
            else
            {
                fl.push_back(f);
            }
            for (int ff : fl)
            {
                if (ff < static_cast<int>(it->second.frags.size()) && it->second.frags[ff].have &&
                    !n.repairPending.count({o, ff}))
                {
                    n.repairPending[{o, ff}] = true;
                    Simulator::Schedule(Seconds(etx * m_c.repairEtxDelayS + Uniform(0, 0.05)),
                                        &CellsNet::RepairResend,
                                        this,
                                        me,
                                        o,
                                        ff);
                }
            }
        }
    }
}

void
CellsNet::BuildReport(int me)
{
    Node& n = m_nodes[me];
    double thr = m_c.p.usable * m_c.p.hello;
    std::map<p0::Hex, std::vector<std::tuple<int, double, int>>> cross;  // (-count, d, id)
    n.list.clear();
    for (const auto& [s, c] : n.cnt)
    {
        if (c < thr)
        {
            continue;
        }
        const auto& h = n.heard.at(s);
        double dx = n.x - h.x, dy = n.y - h.y;
        double d = std::sqrt(dx * dx + dy * dy);
        if (h.cell == n.cell)
        {
            n.list.emplace_back(s, c);
        }
        else if (p0::Adjacent(n.cell, h.cell) && d <= 2 * m_rl)
        {
            cross[h.cell].emplace_back(-c, d, s);
        }
    }
    for (auto& [h, v] : cross)
    {
        std::sort(v.begin(), v.end());
        size_t keep = m_c.p.reportBest ? std::min<size_t>(v.size(), m_c.p.reportBest) : v.size();
        for (size_t i = 0; i < keep; ++i)
        {
            n.list.emplace_back(std::get<2>(v[i]), -std::get<0>(v[i]));
        }
    }
    std::sort(n.list.begin(), n.list.end());
}

void
CellsNet::SendReport(int me)
{
    Node& n = m_nodes[me];
    std::string type = n.reportResendPending ? "report_repair" : "report";
    n.reportResendPending = false;
    std::vector<std::vector<uint8_t>> entries;
    for (auto [s, c] : n.list)
    {
        // the listed node's cell, as its beacons told me, as a direction from my cell
        const p0::Hex& h = n.heard.at(s).cell;
        int dir = 0;
        for (int d = 0; d < 6 && h != n.cell; ++d)
        {
            if (h.q - n.cell.q == p0::NB[d][0] && h.r - n.cell.r == p0::NB[d][1])
            {
                dir = d + 1;
            }
        }
        Writer w;
        w.U16(s);
        w.U8(std::min(c, 15) | (dir << 4));
        entries.push_back(w.b);
    }
    auto head = [&](int f, int nf) {
        Writer w;
        w.U8(T_REPORT);
        w.U16(me);
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(n.cell.q)));
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(n.cell.r)));
        w.U8(f);
        w.U8(nf);
        return w.b;
    };
    for (const auto& fr : Pack(head, {}, entries, m_c.payload))
    {
        Send(n, fr, type);
    }
}

int
CellsNet::ReportsMissing(const Node& n, std::vector<int>* who) const
{
    int k = 0;
    for (auto [s, c] : n.list)
    {
        if (!n.rep.count(s))
        {
            ++k;
            if (who)
            {
                who->push_back(s);
            }
        }
    }
    return k;
}

void
CellsNet::ReportRepairRound(int me)
{
    Node& n = m_nodes[me];
    std::vector<int> want;
    ReportsMissing(n, &want);
    if (!want.empty())
    {
        Trace::Row("cells", "reports_missing", me, Trace::NA, "", Trace::NA, Trace::NA, "missing=" + std::to_string(want.size()));
    }
    size_t per = (m_c.payload - 4) / 2;
    for (size_t i = 0; i < want.size(); i += per)
    {
        Writer w;
        w.U8(T_REPREQ);
        w.U16(me);
        size_t k = std::min(per, want.size() - i);
        w.U8(k);
        for (size_t j = i; j < i + k; ++j)
        {
            w.U16(want[j]);
        }
        Send(n, w.b, "report_request");
    }
}

double
CellsNet::Quality(int a, int b, int nab, int nba, double ax, double ay, double bx, double by) const
{
    double dx = ax - bx, dy = ay - by;
    double d = std::sqrt(dx * dx + dy * dy);
    double model, w0;
    if (m_c.p.priorAuto)
    {
        p0::Prior(m_map.ch, d, m_c.p.hello, model, w0);
    }
    else
    {
        model = p0::Prr(m_map.ch, d, 0.0);
        w0 = m_c.p.priorW;
    }
    int heard = std::min(nab, nba);
    return (heard + w0 * model) / (m_c.p.hello + w0);
}

bool
CellsNet::Usable(const Node& n, int s, int* countThere) const
{
    bool listed = std::any_of(n.list.begin(), n.list.end(), [s](const auto& e) { return e.first == s; });
    if (!listed)
    {
        return false;
    }
    auto it = n.rep.find(s);
    if (it == n.rep.end())
    {
        return false;
    }
    auto jt = it->second.find(n.id);
    if (jt == it->second.end())
    {
        return false;
    }
    if (countThere)
    {
        *countThere = jt->second;
    }
    return true;
}

std::set<int>
CellsNet::UsableNbrsKnown(const Node& n, int s) const
{
    // the usable links of s inside my cell as I can tell from the reports I got: s lists w and w lists s
    std::set<int> out;
    auto it = n.rep.find(s);
    if (it == n.rep.end())
    {
        return out;
    }
    for (const auto& [w, c] : it->second)
    {
        // the report kept only entries of my cell and of me (their cells came in the report)
        auto jt = n.rep.find(w);
        if (w == n.id)
        {
            out.insert(w);
        }
        else if (jt != n.rep.end() && jt->second.count(s))
        {
            out.insert(w);
        }
    }
    return out;
}

void
CellsNet::BuildAdvert(int me)
{
    Node& n = m_nodes[me];
    m_repMissingAfter += ReportsMissing(n, nullptr);
    std::vector<std::vector<uint8_t>> entries;
    Advert& a = n.adv[me];
    a = Advert{};
    a.x = n.x;
    a.y = n.y;
    a.cap = n.cap;
    std::map<p0::Hex, std::pair<p0::CgwCand, Advert::Cross>> best;
    for (auto [s, c] : n.list)
    {
        int there = 0;
        if (!Usable(n, s, &there))
        {
            continue;
        }
        const auto& h = n.heard.at(s);
        if (h.cell == n.cell)
        {
            a.inner.push_back({s, c, there});
            Writer w;
            w.U8(0);
            w.U16(s);
            w.U8(std::min(c, 255));
            w.U8(std::min(there, 255));
            entries.push_back(w.b);
        }
        else
        {
            double q = Quality(me, s, c, there, n.x, n.y, h.x, h.y);
            double dx = n.x - h.x, dy = n.y - h.y;
            bool lower = n.cell < h.cell;
            p0::CgwCand cc{q, std::sqrt(dx * dx + dy * dy), lower ? n.cap + h.cap : h.cap + n.cap, lower ? me : s,
                           lower ? s : me};
            auto it = best.find(h.cell);
            if (it == best.end() || cc < it->second.first)
            {
                best[h.cell] = {cc, Advert::Cross{s, c, there, h.x, h.y, h.cap}};
            }
        }
    }
    for (const auto& [h, bc] : best)
    {
        const auto& x = bc.second;
        a.cross.push_back(x);
        Writer w;
        w.U8(1);
        w.U16(x.peer);
        w.U8(std::min(x.c1, 255));
        w.U8(std::min(x.c2, 255));
        w.I32(Mm(x.px));
        w.I32(Mm(x.py));
        w.F64(x.pcap);
        entries.push_back(w.b);
    }
    Writer first;
    first.I32(Mm(n.x));
    first.I32(Mm(n.y));
    first.F64(n.cap);
    auto head = [&](int f, int nf) {
        Writer w;
        w.U8(T_ADVERT);
        w.U16(me);
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(n.cell.q)));
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(n.cell.r)));
        w.U8(f);
        w.U8(nf);
        return w.b;
    };
    auto frs = Pack(head, first.b, entries, m_c.payload);
    a.nfrag = frs.size();
    a.frags.resize(frs.size());
    for (size_t f = 0; f < frs.size(); ++f)
    {
        a.frags[f].have = true;
        a.frags[f].bytes = frs[f];
    }
    a.complete = true;
}

void
CellsNet::SendOwnAdvert(int me)
{
    Node& n = m_nodes[me];
    for (const auto& f : n.adv[me].frags)
    {
        Send(n, f.bytes, "advert");
    }
}

void
CellsNet::StoreAdvertFrag(Node& n, const std::vector<uint8_t>& b)
{
    Reader r{b};
    r.U8();
    int o = r.U16();
    r.U8();
    r.U8();
    int f = r.U8();
    int nf = r.U8();
    Advert& a = n.adv[o];
    if (a.frags.empty())
    {
        a.nfrag = nf;
        a.frags.resize(nf);
    }
    if (f >= static_cast<int>(a.frags.size()) || a.frags[f].have)
    {
        return;
    }
    a.frags[f].have = true;
    a.frags[f].bytes = b;
    if (std::all_of(a.frags.begin(), a.frags.end(), [](const Frag& x) { return x.have; }))
    {
        ParseAdvert(a);
    }
}

void
CellsNet::ParseAdvert(Advert& a)
{
    a.inner.clear();
    a.cross.clear();
    for (size_t f = 0; f < a.frags.size(); ++f)
    {
        Reader r{a.frags[f].bytes};
        for (int k = 0; k < 6; ++k)
        {
            r.U8();  // type, origin (2), cell (2), frag
        }
        r.U8();      // nfrag
        if (f == 0)
        {
            a.x = FromMm(r.I32());
            a.y = FromMm(r.I32());
            a.cap = r.F64();
        }
        while (!r.End())
        {
            int kind = r.U8();
            int peer = r.U16();
            int c1 = r.U8();
            int c2 = r.U8();
            if (kind == 0)
            {
                a.inner.push_back({peer, c1, c2});
            }
            else
            {
                double px = FromMm(r.I32());
                double py = FromMm(r.I32());
                double pc = r.F64();
                a.cross.push_back(Advert::Cross{peer, c1, c2, px, py, pc});
            }
        }
    }
    a.complete = true;
}

void
CellsNet::ForwardDecision(int me, int origin, int frag)
{
    Node& n = m_nodes[me];
    auto& fs = n.flood[{origin, frag}];
    if (fs.decided)
    {
        return;
    }
    fs.decided = true;
    std::set<int> covered(fs.from.begin(), fs.from.end());
    for (int s : fs.from)
    {
        auto nb = UsableNbrsKnown(n, s);
        covered.insert(nb.begin(), nb.end());
    }
    bool need = false;
    for (auto [s, c] : n.list)
    {
        if (n.heard.at(s).cell == n.cell && Usable(n, s, nullptr) && !covered.count(s))
        {
            need = true;
            break;
        }
    }
    Trace::Row("cells", need ? "flood_forward" : "flood_covered", me, origin, "advert", frag, Trace::NA,
               "heard_from=" + std::to_string(fs.from.size()));
    if (need)
    {
        Send(n, n.adv[origin].frags[frag].bytes, "advert");
    }
}

std::vector<int>
CellsNet::Lacking(const Node& n, std::vector<std::pair<int, int>>* frags) const
{
    std::set<int> known{n.id};
    for (auto [s, c] : n.list)
    {
        if (n.heard.at(s).cell == n.cell && Usable(n, s, nullptr))
        {
            known.insert(s);
        }
    }
    for (const auto& [o, a] : n.adv)
    {
        known.insert(o);
        if (a.complete)
        {
            for (const auto& e : a.inner)
            {
                known.insert(e[0]);
            }
        }
    }
    std::vector<int> out;
    for (int u : known)
    {
        auto it = n.adv.find(u);
        if (it == n.adv.end() || it->second.frags.empty())
        {
            out.push_back(u);
            if (frags)
            {
                frags->emplace_back(u, 0xff);
            }
        }
        else if (!it->second.complete)
        {
            out.push_back(u);
            for (size_t f = 0; f < it->second.frags.size(); ++f)
            {
                if (!it->second.frags[f].have && frags)
                {
                    frags->emplace_back(u, static_cast<int>(f));
                }
            }
        }
    }
    return out;
}

void
CellsNet::RepairRound(int me)
{
    Node& n = m_nodes[me];
    std::vector<std::pair<int, int>> want;
    Lacking(n, &want);
    if (want.empty())
    {
        return;
    }
    Trace::Row("cells", "adverts_missing", me, Trace::NA, "", Trace::NA, Trace::NA, "fragments=" + std::to_string(want.size()));
    std::vector<std::vector<uint8_t>> entries;
    for (auto [o, f] : want)
    {
        Writer w;
        w.U16(o);
        w.U8(f);
        entries.push_back(w.b);
    }
    // one request frame per payload's worth of entries
    size_t per = (m_c.payload - 14) / 3;
    for (size_t i = 0; i < entries.size(); i += per)
    {
        Writer w;
        w.U8(T_REQUEST);
        w.U16(me);
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(n.cell.q)));
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(n.cell.r)));
        w.I32(Mm(n.x));
        w.I32(Mm(n.y));
        size_t k = std::min(per, entries.size() - i);
        w.U8(k);
        for (size_t j = i; j < i + k; ++j)
        {
            w.b.insert(w.b.end(), entries[j].begin(), entries[j].end());
        }
        Send(n, w.b, "request");
    }
}

void
CellsNet::RepairResend(int me, int origin, int frag)
{
    Node& n = m_nodes[me];
    auto it = n.repairPending.find({origin, frag});
    if (it == n.repairPending.end())
    {
        return;  // someone else resent it first
    }
    n.repairPending.erase(it);
    Send(n, n.adv[origin].frags[frag].bytes, "repair");
}

void
CellsNet::Decide(int me)
{
    Node& n = m_nodes[me];
    std::vector<int> J;
    for (const auto& [o, a] : n.adv)
    {
        if (a.complete)
        {
            J.push_back(o);
        }
    }
    std::sort(J.begin(), J.end());
    std::set<int> inJ(J.begin(), J.end());
    std::map<std::pair<int, int>, p0::CellLink> links;
    for (int u : J)
    {
        const Advert& a = n.adv.at(u);
        for (const auto& e : a.inner)
        {
            int p = e[0];
            if (!inJ.count(p))
            {
                continue;
            }
            auto key = std::make_pair(std::min(u, p), std::max(u, p));
            if (links.count(key))
            {
                continue;
            }
            const Advert& b = n.adv.at(p);
            double q = Quality(u, p, e[1], e[2], a.x, a.y, b.x, b.y);
            links[key] = p0::CellLink{key.first, key.second, 1 / q, 0.0};
        }
    }
    std::vector<p0::CellLink> lv;
    for (const auto& kv : links)
    {
        lv.push_back(kv.second);
    }
    // capabilities as the advertisements carried them (only those of J are read)
    std::vector<double> cap(m_nodes.size(), 0.0);
    for (int u : J)
    {
        cap[u] = n.adv.at(u).cap;
    }
    n.view = p0::Elect(J, lv, cap, m_c.p.near, m_c.p.nearStrong);
    n.links = lv;
    n.chPick = p0::ChPick(n.view, cap, m_c.p.near, m_c.p.nearStrong);
    std::map<p0::Hex, p0::CgwCand> best;
    for (int u : J)
    {
        const Advert& a = n.adv.at(u);
        for (const auto& x : a.cross)
        {
            p0::Hex g = p0::CellOf(x.px, x.py, m_map.R);
            double q = Quality(u, x.peer, x.c1, x.c2, a.x, a.y, x.px, x.py);
            double dx = a.x - x.px, dy = a.y - x.py;
            bool lower = n.cell < g;
            p0::CgwCand cc{q, std::sqrt(dx * dx + dy * dy), lower ? a.cap + x.pcap : x.pcap + a.cap, lower ? u : x.peer,
                           lower ? x.peer : u};
            auto it = best.find(g);
            if (it == best.end() || cc < it->second)
            {
                best[g] = cc;
            }
        }
    }
    n.cgwOf.clear();
    for (const auto& [g, cc] : best)
    {
        bool lower = n.cell < g;
        n.cgwOf[g] = lower ? std::make_pair(cc.x, cc.y) : std::make_pair(cc.y, cc.x);
    }
    if (Trace::On())
    {
        int cl = n.view.J.empty() ? -1 : n.view.J[n.view.cl];
        Trace::Row("cells", "decide", me, cl, "", Trace::NA, Trace::NA,
                   "cell=" + CellText(n.cell) + " cl=" + std::to_string(cl) + " ch_pick=" + std::to_string(n.chPick) +
                       " nodes_known=" + std::to_string(J.size()) + " links=" + std::to_string(lv.size()) +
                       " cgw_cells=" + std::to_string(n.cgwOf.size()));
    }
}

std::vector<CellsNet::NodeRoutes>
CellsNet::Routes() const
{
    std::vector<NodeRoutes> out(m_nodes.size());
    for (const auto& n : m_nodes)
    {
        NodeRoutes& r = out[n.id];
        r.cell = n.cell;
        r.chPick = n.chPick;
        r.cgw = n.cgwOf;
        const p0::Election& v = n.view;
        auto ii = std::find(v.J.begin(), v.J.end(), n.id);
        if (v.J.empty() || ii == v.J.end())
        {
            continue;
        }
        int i = ii - v.J.begin();
        r.cl = v.J[v.cl];
        std::set<int> dests{r.cl};
        for (const auto& [g, pr] : n.cgwOf)
        {
            dests.insert(pr.first);
        }
        if (n.chPick >= 0)
        {
            dests.insert(n.chPick);  // the CH node, for the reports of phase 0
        }
        for (int dst : dests)
        {
            auto ki = std::find(v.J.begin(), v.J.end(), dst);
            if (ki == v.J.end())
            {
                continue;
            }
            int k = ki - v.J.begin();
            int hop = p0::Walk(v, k, i, nullptr).first;
            r.next[dst] = hop > 0 ? v.J[v.pred[k][i]] : (hop == 0 ? n.id : -1);
        }
    }
    return out;
}

std::string
CellsNet::CountsCsv() const
{
    std::map<std::pair<int, int>, std::pair<int, int>> pairs;  // (a, b), a < b -> (beacons of a at b, of b at a)
    for (const auto& n : m_nodes)
    {
        for (const auto& [s, c] : n.cnt)
        {
            if (s < n.id)
            {
                pairs[{s, n.id}].first = c;
            }
            else
            {
                pairs[{n.id, s}].second = c;
            }
        }
    }
    std::ostringstream o;
    o << "a,b,n_ab,n_ba,prr,model,w0\n";
    for (const auto& [ab, c] : pairs)
    {
        auto [a, b] = ab;
        double dx = m_map.x[a] - m_map.x[b], dy = m_map.y[a] - m_map.y[b];
        double d = std::sqrt(dx * dx + dy * dy);
        double model, w0;
        p0::Prior(m_map.ch, d, m_c.p.hello, model, w0);
        double prr = p0::Prr(m_map.ch, d, p0::ShadowDb(m_c.p.seed, a, b, m_map.ch.sigma));
        o << a << "," << b << "," << c.first << "," << c.second << "," << p0::PyRepr(prr) << "," << p0::PyRepr(model) << ","
          << p0::PyRepr(w0) << "\n";
    }
    return o.str();
}

std::string
CellsNet::FramesCsv() const
{
    std::set<std::string> types;
    for (const auto& kv : m_frames)
    {
        types.insert(kv.first);
    }
    std::ostringstream o;
    o << "node,x,y,q,r";
    for (const auto& t : types)
    {
        o << "," << t;
    }
    o << "\n";
    for (const auto& n : m_nodes)
    {
        o << n.id << "," << p0::Fmt("%.2f", n.x) << "," << p0::Fmt("%.2f", n.y) << "," << n.cell.q << "," << n.cell.r;
        for (const auto& t : types)
        {
            uint32_t v = 0;
            if (static_cast<size_t>(n.id) < m_nodeFrames.size())
            {
                auto it = m_nodeFrames[n.id].find(t);
                v = it == m_nodeFrames[n.id].end() ? 0 : it->second;
            }
            o << "," << v;
        }
        o << "\n";
    }
    return o.str();
}

p0::CellTable
CellsNet::Table(int me) const
{
    const Node& n = m_nodes[me];
    const p0::Election& v = n.view;
    p0::CellTable t;
    t.cell = n.cell;
    t.nodes = v.J;
    if (v.J.empty())
    {
        return t;
    }
    t.cl = v.J[v.cl];
    t.chPick = n.chPick;
    std::set<std::pair<int, p0::Hex>> cgwNodes;
    for (const auto& [g, pr] : n.cgwOf)
    {
        cgwNodes.insert({pr.first, g});
        if (!(n.cell < g))
        {
            continue;
        }
        int x = pr.first, y = pr.second;
        double q = 0;
        auto at = n.adv.find(x);
        if (at != n.adv.end())
        {
            for (const auto& c : at->second.cross)
            {
                if (c.peer == y)
                {
                    q = Quality(x, y, c.c1, c.c2, at->second.x, at->second.y, c.px, c.py);
                }
            }
        }
        t.pairs.push_back(p0::CellTable::Pair{g, x, y, p0::QualityCode(q)});
    }
    t.dests.push_back(p0::CellTable::Dest{t.cl, false, n.cell});
    for (const auto& [node, g] : cgwNodes)
    {
        t.dests.push_back(p0::CellTable::Dest{node, true, g});
    }
    for (const auto& d : t.dests)
    {
        std::vector<std::pair<int, int64_t>> row;
        auto ki = std::find(v.J.begin(), v.J.end(), d.node);
        for (size_t i = 0; i < v.J.size(); ++i)
        {
            if (ki == v.J.end())
            {
                row.emplace_back(-1, -1);
                continue;
            }
            int k = ki - v.J.begin();
            int hop = p0::Walk(v, k, i, nullptr).first;
            row.emplace_back(hop > 0 ? v.pred[k][i] : -1, hop >= 0 ? p0::EtxCode(v.E[i][k]) : -1);
        }
        t.rows.push_back(row);
    }
    return t;
}

p0::CellsResult
CellsNet::Collect(CellsStats& st, const std::function<double(int, int)>& trueEtx) const
{
    p0::CellsResult res;
    std::map<p0::Hex, std::vector<int>> by;
    for (const auto& n : m_nodes)
    {
        by[n.cell].push_back(n.id);
    }
    // nodes.csv
    std::ostringstream nodes;
    nodes << "node,x,y,q,r,cap\n";
    for (const auto& n : m_nodes)
    {
        nodes << n.id << "," << p0::Fmt("%.3f", n.x) << "," << p0::Fmt("%.3f", n.y) << "," << n.cell.q << ","
              << n.cell.r << "," << p0::Fmt("%.6g", n.cap) << "\n";
    }
    res.nodesCsv = nodes.str();
    // cgw.csv: each pair as its lower cell's lowest-id node sees it
    std::ostringstream cgw;
    cgw << "qA,rA,qB,rB,gwA,gwB,quality,metres\r\n";
    std::map<p0::Hex, std::set<std::pair<int, p0::Hex>>> cgwNodes;
    for (const auto& [h, J] : by)
    {
        const Node& rep = m_nodes[J.front()];
        for (const auto& [g, pr] : rep.cgwOf)
        {
            if (!(h < g) || !by.count(g))
            {
                continue;
            }
            const Node& other = m_nodes[by[g].front()];
            auto ot = other.cgwOf.find(h);
            if (ot == other.cgwOf.end() || ot->second != std::make_pair(pr.second, pr.first))
            {
                ++st.cellsCgwDiffers;
                auto both = [this](int a, int b) {
                    return std::string(m_nodes[a].rep.count(b) ? "y" : "n") + (m_nodes[b].rep.count(a) ? "y" : "n");
                };
                std::ostringstream o;
                o << h.q << "," << h.r << "->" << g.q << "," << g.r << ": low picks " << pr.first << "-" << pr.second
                  << " (reports held " << both(pr.first, pr.second) << ")";
                if (ot == other.cgwOf.end())
                {
                    o << ", high picks none";
                }
                else
                {
                    o << ", high picks " << ot->second.second << "-" << ot->second.first << " (reports held "
                      << both(ot->second.second, ot->second.first) << ")";
                }
                st.cgwDiffers.push_back(o.str());
            }
            int x = pr.first, y = pr.second;
            const Node& nx = m_nodes[x];
            // quality and length as the CGW rule saw them: from x's advertisement held by the representative
            double q = 0, d = 0;
            auto at = rep.adv.find(x);
            if (at != rep.adv.end())
            {
                for (const auto& c : at->second.cross)
                {
                    if (c.peer == y)
                    {
                        q = Quality(x, y, c.c1, c.c2, at->second.x, at->second.y, c.px, c.py);
                        double dx = at->second.x - c.px, dy = at->second.y - c.py;
                        d = std::sqrt(dx * dx + dy * dy);
                    }
                }
            }
            (void)nx;
            cgw << h.q << "," << h.r << "," << g.q << "," << g.r << "," << x << "," << y << "," << p0::PyRound(q, 3) << ","
                << p0::PyRound(d, 1) << "\r\n";
            res.cgw[{h, g}] = {x, y};
            cgwNodes[h].insert({x, g});
            cgwNodes[g].insert({y, h});
        }
    }
    res.cgwCsv = cgw.str();
    // cells.csv and routes.csv
    std::ostringstream routes;
    std::ostringstream cells;
    routes << "node,q,r,role,dest,toward_q,toward_r,next,hops,etx\n";
    cells << "q,r,nodes,strong,cl,cl_strong,ch_pick,cl_mean_etx,best_mean_etx,true_cost,true_best,true_ratio,"
             "central_true_ratio,cl_to_centroid_m,connected\r\n";
    for (const auto& [h, Jall] : by)
    {
        const Node& rep = m_nodes[Jall.front()];
        const p0::Election& e = rep.view;
        const auto& J = e.J;
        int c = e.cl;
        res.cl[h] = J[c];
        res.chPick[h] = rep.chPick;
        res.splitCells += !e.allFull;
        for (int j : Jall)
        {
            const Node& nj = m_nodes[j];
            if (nj.view.J.size() != Jall.size())
            {
                ++st.nodesMissingAdverts;
            }
        }
        bool differs = false;
        for (int j : Jall)
        {
            const Node& nj = m_nodes[j];
            if (nj.view.J.empty() || nj.view.J[nj.view.cl] != J[c])
            {
                differs = true;
            }
        }
        st.cellsClDiffers += differs;
        // true ETX over the links of the representative's view
        std::map<int, int> idx;
        for (size_t i = 0; i < J.size(); ++i)
        {
            idx[J[i]] = i;
        }
        std::vector<std::vector<double>> T(J.size(), std::vector<double>(J.size(), 0.0));
        for (const auto& l : rep.links)
        {
            T[idx[l.a]][idx[l.b]] = T[idx[l.b]][idx[l.a]] = trueEtx(l.a, l.b);
        }
        std::vector<std::vector<double>> Et;
        p0::ShortestPaths(T, Et, nullptr);
        double omean = INF;
        for (int i : e.pool)
        {
            std::vector<double> row;
            for (int k : e.pool)
            {
                row.push_back(Et[i][k]);
            }
            omean = std::min(omean, p0::NpSum(row) / std::max<int>(e.pool.size() - 1, 1));
        }
        std::vector<double> tcost;
        for (int i : e.pool)
        {
            if (i != c)
            {
                tcost.push_back(p0::Walk(e, c, i, &T).second);
            }
        }
        double tmean = tcost.empty() ? 0.0 : p0::NpSum(tcost) / tcost.size();
        int bsel = e.pool[0];
        for (int i : e.pool)
        {
            if (e.mean[i] < e.mean[bsel])
            {
                bsel = i;
            }
        }
        double bmean = 0.0;
        if (e.pool.size() > 1)
        {
            std::vector<double> bc;
            for (int i : e.pool)
            {
                if (i != bsel)
                {
                    bc.push_back(p0::Walk(e, bsel, i, &T).second);
                }
            }
            bmean = p0::NpSum(bc) / bc.size();
        }
        double gx = 0, gy = 0;
        for (int j : Jall)
        {
            gx += m_map.x[j];
            gy += m_map.y[j];
        }
        gx /= Jall.size();
        gy /= Jall.size();
        int strong = 0;
        for (int j : Jall)
        {
            strong += m_map.cap[j] > 0.5;
        }
        double vx = m_map.x[J[c]] - gx, vy = m_map.y[J[c]] - gy;
        cells << h.q << "," << h.r << "," << Jall.size() << "," << strong << "," << J[c] << "," << (m_map.cap[J[c]] > 0.5)
              << "," << rep.chPick << "," << p0::PyRound(e.mean[c], 4) << "," << p0::PyRound(e.lo, 4) << ","
              << p0::PyRound(tmean, 4) << "," << p0::PyRound(omean, 4) << ","
              << (omean > 0 ? p0::PyRound(tmean / omean, 4) : std::string("1.0")) << ","
              << (omean > 0 ? p0::PyRound(bmean / omean, 4) : std::string("1.0")) << ","
              << p0::PyRound(std::sqrt(std::fma(vy, vy, vx * vx)), 1) << "," << (e.allFull && J.size() == Jall.size())
              << "\r\n";
        // routing rows: every node from its own view, toward the destinations of the representative
        std::vector<std::tuple<int, std::string, p0::Hex>> dests{{J[c], "CL", h}};
        for (const auto& gt : cgwNodes[h])
        {
            dests.emplace_back(gt.first, "CGW", gt.second);
        }
        for (const auto& [dst, role, tw] : dests)
        {
            for (int j : Jall)
            {
                const Node& nj = m_nodes[j];
                const p0::Election& v = nj.view;
                auto ki = std::find(v.J.begin(), v.J.end(), dst);
                auto ii = std::find(v.J.begin(), v.J.end(), j);
                int hop = -1, nxt = -1;
                double etx = INF;
                if (ki != v.J.end() && ii != v.J.end())
                {
                    int k = ki - v.J.begin(), i = ii - v.J.begin();
                    hop = p0::Walk(v, k, i, nullptr).first;
                    nxt = hop > 0 ? v.J[v.pred[k][i]] : -1;
                    etx = hop >= 0 ? v.E[i][k] : INF;
                }
                routes << j << "," << h.q << "," << h.r << "," << role << "," << dst << "," << tw.q << "," << tw.r << ","
                       << nxt << "," << hop << "," << p0::Fmt("%.4f", etx) << "\n";
            }
        }
    }
    res.routesCsv = routes.str();
    res.cellsCsv = cells.str();
    st.reportsMissingBefore = m_repMissingBefore;
    st.reportsMissingAfter = m_repMissingAfter;
    st.framesSent = m_frames;
    st.bytesSent = m_bytes;
    st.accessFailures = m_accessFailures;
    st.framesReceived = m_received;
    st.endS = m_tDecide;
    return res;
}

} // namespace wsnp0
} // namespace ns3
