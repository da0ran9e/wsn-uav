#include "p0-ch-app.h"

#include "p0-trace.h"

#include "ns3/lr-wpan-mac.h"
#include "ns3/mac16-address.h"
#include "ns3/packet.h"
#include "ns3/simulator.h"

#include <algorithm>
#include <deque>
#include <iostream>
#include <set>

namespace ns3
{
namespace wsnp0
{

namespace
{
const uint8_t T_CH = 0x10, T_CHACK = 0x11;

const char*
MsgName(int t)
{
    static const char* names[] = {"", "seed", "offer", "entry", "size", "handover", "newcluster", "nbrupdate", "updateup",
                                  "propose", "accept", "centre", "parent"};
    return t >= 1 && t <= 12 ? names[t] : "other";
}

std::string
HexText(const p0::Hex& h)
{
    return std::to_string(h.q) + ";" + std::to_string(h.r);
}
const uint16_t PAN = 0x0a0a;

struct Head
{
    p0::Hex src;
    int seq;
    int sentRound;
    int frag;
    int nfrag;
    int copy;  ///< 0 for the first sending of a message or an ACK, k for its k-th end-to-end resend
    std::vector<p0::Hex> path;
    size_t dataAt;
};

const size_t COPY_AT = 9;  ///< where the copy byte sits in a frame

Head
Parse(const std::vector<uint8_t>& f)
{
    Head h;
    size_t i = 1;
    h.src = p0::Hex{static_cast<int8_t>(f[i]), static_cast<int8_t>(f[i + 1])};
    i += 2;
    h.seq = f[i] | (f[i + 1] << 8);
    i += 2;
    h.sentRound = f[i] | (f[i + 1] << 8);
    i += 2;
    h.frag = f[i++];
    h.nfrag = f[i++];
    h.copy = f[i++];
    int pl = f[i++];
    for (int k = 0; k < pl; ++k)
    {
        h.path.push_back(p0::Hex{static_cast<int8_t>(f[i]), static_cast<int8_t>(f[i + 1])});
        i += 2;
    }
    h.dataAt = i;
    return h;
}
} // namespace

ChNet::ChNet(const p0::ChInput& in,
             const p0::ChParams& p,
             const std::vector<CellsNet::NodeRoutes>& routes,
             const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
             const ChNetConfig& c,
             uint64_t seed)
    : m_in(in),
      m_ag(in, p),
      m_routes(routes),
      m_devs(devs),
      m_c(c),
      m_handle(devs.size(), 0),
      m_inflight(devs.size(), 0),
      m_waiting(devs.size()),
      m_rng(p0::Mix(seed ^ 0xc4c4ULL))
{
    m_sched = m_ag.Schedule();
    for (size_t i = 0; i < devs.size(); ++i)
    {
        int me = static_cast<int>(i);
        Ptr<lrwpan::LrWpanMac> mac = devs[i]->GetMac();
        mac->SetMcpsDataIndicationCallback(
            lrwpan::McpsDataIndicationCallback([this, me](lrwpan::McpsDataIndicationParams prm, Ptr<Packet> pk) {
                OnReceive(me, prm, pk);
            }));
        mac->SetMcpsDataConfirmCallback(
            lrwpan::McpsDataConfirmCallback([this, me](lrwpan::McpsDataConfirmParams prm) { OnConfirm(me, prm); }));
    }
}

double
ChNet::Uniform(double lo, double hi)
{
    m_rng += 0x9e3779b97f4a7c15ULL;
    return lo + (hi - lo) * ((p0::Mix(m_rng) >> 11) * 0x1.0p-53);
}

double
ChNet::Start()
{
    m_t0 = Simulator::Now().GetSeconds();
    for (size_t k = 0; k < m_sched.size(); ++k)
    {
        Simulator::Schedule(Seconds(k * m_c.roundS), &ChNet::DoRound, this, k);
    }
    m_st.endS = Simulator::Now().GetSeconds() + m_sched.size() * m_c.roundS;
    return m_st.endS;
}

void
ChNet::Finish()
{
    for (auto& [key, w] : m_wait)
    {
        w.timer.Cancel();
    }
    m_wait.clear();
}

size_t
ChNet::PendingFrames() const
{
    size_t n = m_pending.size();
    for (const auto& q : m_waiting)
    {
        n += q.size();
    }
    return n;
}

void
ChNet::DoRound(size_t k)
{
    std::map<p0::Hex, std::vector<p0::ChMsg>> inbox;
    inbox.swap(m_next);
    std::vector<p0::ChMsg> out;
    if (!m_st.failed.empty())
    {
        return;
    }
    try
    {
        m_ag.Round(m_sched[k].first, m_sched[k].second, inbox, out);
    }
    catch (const std::exception& e)
    {
        m_st.failed = m_sched[k].first + " round " + std::to_string(m_sched[k].second) + " (schedule round " +
                      std::to_string(k) + "): " + e.what();
        m_st.endS = Simulator::Now().GetSeconds();
        Simulator::Stop();
        return;
    }
    m_round = k + 1;
    size_t in = 0;
    for (const auto& kv : inbox)
    {
        in += kv.second.size();
    }
    Trace::Row("ch", "round", Trace::NA, Trace::NA, m_sched[k].first, k, Trace::NA,
               "phase_round=" + std::to_string(m_sched[k].second) + " in=" + std::to_string(in) +
                   " out=" + std::to_string(out.size()));
    for (const auto& m : out)
    {
        ++m_st.msgsSent;
        if (m.from == m.to)
        {
            m_next[m.to].push_back(m);
            ++m_st.msgsDelivered;
        }
        else
        {
            SendMsg(m);
        }
    }
}

void
ChNet::SendMsg(const p0::ChMsg& m)
{
    std::vector<p0::Hex> path = m.path.empty() ? m_ag.Route(m) : m.path;
    // a path the sender's knowledge cannot give (a cell it believes is the border of the target cluster has moved and does
    // not know its new tree yet): the shortest path of cells instead, as a cell-level routing table would give it
    bool valid = !path.empty() && path.front() == m.from && path.back() == m.to;
    for (size_t k = 0; valid && k + 1 < path.size(); ++k)
    {
        const auto& nb = m_in.adj.at(path[k]);
        valid = std::find(nb.begin(), nb.end(), path[k + 1]) != nb.end();
    }
    if (!valid)
    {
        ++m_st.rerouted;
        std::map<p0::Hex, p0::Hex> par{{m.from, m.from}};
        std::deque<p0::Hex> todo{m.from};
        while (!todo.empty() && !par.count(m.to))
        {
            p0::Hex h = todo.front();
            todo.pop_front();
            for (const auto& g : m_in.adj.at(h))
            {
                if (!par.count(g))
                {
                    par[g] = h;
                    todo.push_back(g);
                }
            }
        }
        path.clear();
        if (par.count(m.to))
        {
            for (p0::Hex h = m.to; h != m.from; h = par.at(h))
            {
                path.push_back(h);
            }
            path.push_back(m.from);
            std::reverse(path.begin(), path.end());
        }
        else
        {
            path = {m.from, m.to};
        }
    }
    std::vector<uint8_t> bytes = m.Encode();
    int seq = m_seq[m.from]++;
    int cl = m_in.cl.at(m.from);
    Trace::Row("ch", "emit", cl, m_in.cl.at(m.to), MsgName(m.type), seq, bytes.size(),
               "from=" + HexText(m.from) + " to=" + HexText(m.to) + " cells=" + std::to_string(path.size()) +
                   " round=" + std::to_string(m_round - 1));
    m_open[{m.from, seq}] = std::to_string(static_cast<int>(m.type)) + " round " + std::to_string(m_round - 1) + " " +
                            std::to_string(m.from.q) + "," + std::to_string(m.from.r) + " to " + std::to_string(m.to.q) +
                            "," + std::to_string(m.to.r);
    size_t head = 11 + 2 * path.size();
    size_t room = m_c.payload - head;
    int nfrag = static_cast<int>((bytes.size() + room - 1) / room);
    Wait w{cl, {}, static_cast<int>(m_round - 1)};
    for (int f = 0; f < nfrag; ++f)
    {
        std::vector<uint8_t> fr{T_CH,
                                static_cast<uint8_t>(static_cast<int8_t>(m.from.q)),
                                static_cast<uint8_t>(static_cast<int8_t>(m.from.r)),
                                static_cast<uint8_t>(seq & 0xff),
                                static_cast<uint8_t>(seq >> 8),
                                static_cast<uint8_t>((m_round - 1) & 0xff),
                                static_cast<uint8_t>((m_round - 1) >> 8),
                                static_cast<uint8_t>(f),
                                static_cast<uint8_t>(nfrag),
                                0,
                                static_cast<uint8_t>(path.size())};
        for (const auto& h : path)
        {
            fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.q)));
            fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.r)));
        }
        size_t a = f * room, b = std::min(bytes.size(), a + room);
        fr.insert(fr.end(), bytes.begin() + a, bytes.begin() + b);
        ++m_st.fragsSent;
        if (m_c.e2e)
        {
            w.frames.push_back(fr);
        }
        Forward(cl, fr);
    }
    if (m_c.e2e)
    {
        auto key = std::make_pair(m.from, seq);
        m_wait[key] = std::move(w);
        m_wait[key].timer = Simulator::Schedule(Seconds(m_c.e2eTimeoutS), &ChNet::E2eTimeout, this, m.from, seq);
    }
}

void
ChNet::SendAck(int v, const p0::Hex& src, int seq, int sentRound, std::vector<p0::Hex> path)
{
    std::reverse(path.begin(), path.end());
    std::vector<uint8_t> fr{T_CHACK,
                            static_cast<uint8_t>(static_cast<int8_t>(src.q)),
                            static_cast<uint8_t>(static_cast<int8_t>(src.r)),
                            static_cast<uint8_t>(seq & 0xff),
                            static_cast<uint8_t>(seq >> 8),
                            static_cast<uint8_t>(sentRound & 0xff),
                            static_cast<uint8_t>(sentRound >> 8),
                            0,
                            1,
                            static_cast<uint8_t>(m_ackCopies[{src, seq}]++ & 0xff),
                            static_cast<uint8_t>(path.size())};
    for (const auto& h : path)
    {
        fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.q)));
        fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.r)));
    }
    ++m_st.e2eAcksSent;
    Trace::Row("ch", "e2e_ack_tx", v, Trace::NA, "ack", seq, fr.size(), "src=" + HexText(src));
    Forward(v, fr);
}

void
ChNet::E2eTimeout(p0::Hex src, int seq)
{
    auto it = m_wait.find({src, seq});
    if (it == m_wait.end())
    {
        return;
    }
    Wait& w = it->second;
    double now = Simulator::Now().GetSeconds();
    double deadline = m_t0 + (w.sentRound + 1) * m_c.roundS - m_c.e2eMarginS;
    if (w.tries >= m_c.e2eRetries || now >= deadline)
    {
        ++m_st.e2eGaveUp;
        Trace::Row("ch", "e2e_give_up", w.cl, Trace::NA, "", seq, Trace::NA,
                   "src=" + HexText(src) + " tries=" + std::to_string(w.tries));
        m_wait.erase(it);
        return;
    }
    ++w.tries;
    ++m_st.e2eRetx;
    Trace::Row("ch", "e2e_retx", w.cl, Trace::NA, "", seq, Trace::NA,
               "src=" + HexText(src) + " try=" + std::to_string(w.tries));
    int cl = w.cl;
    std::vector<std::vector<uint8_t>> frames = w.frames;
    w.timer = Simulator::Schedule(Seconds(m_c.e2eTimeoutS), &ChNet::E2eTimeout, this, src, seq);
    for (auto& fr : frames)
    {
        fr[COPY_AT] = static_cast<uint8_t>(w.tries);  // a new copy: relays pass it although they passed the first
        Forward(cl, fr);
    }
}

void
ChNet::Forward(int v, const std::vector<uint8_t>& fr)
{
    Head h = Parse(fr);
    const auto& rt = m_routes[v];
    const p0::Hex dest = h.path.back();
    auto dropWhy = [&](int why) {
        ++m_st.fragsDropped;
        ++m_st.droppedNoRoute;
        Trace::Row("ch", "drop", v, Trace::NA, fr[0] == T_CHACK ? "ack" : "data", h.seq, fr.size(),
                   "why=" + std::to_string(why) + " src=" + HexText(h.src));
        if (m_st.droppedNoRoute <= 12)
        {
            std::cerr << "CH frame dropped (" << why << ") at node " << v << " cell " << rt.cell.q << "," << rt.cell.r
                      << " cl " << rt.cl << " path";
            for (const auto& c : h.path)
            {
                std::cerr << " " << c.q << "," << c.r;
            }
            std::cerr << "\n";
        }
    };
    // a relay passes each copy of a frame once: the MAC sends a frame again when its ACK was lost, and the receiver,
    // which got it, would otherwise pass both on
    auto relay = [&](int next) {
        if (!m_fwd.insert({v, fr[0], h.src.q, h.src.r, h.seq, h.frag, h.copy}).second)
        {
            ++m_st.dupDropped;
            Trace::Row("ch", "dup_drop", v, next, fr[0] == T_CHACK ? "ack" : "data", h.seq, fr.size(),
                       "src=" + HexText(h.src) + " frag=" + std::to_string(h.frag) + " copy=" + std::to_string(h.copy));
            return;
        }
        Unicast(v, next, fr, 0);
    };
    if (rt.cell == dest)
    {
        if (rt.cl == v)
        {
            if (fr[0] == T_CHACK)
            {
                // the ACK of a message my cell sent
                auto it = m_wait.find({h.src, h.seq});
                if (it != m_wait.end())
                {
                    it->second.timer.Cancel();
                    m_wait.erase(it);
                    ++m_st.e2eAcked;
                    Trace::Row("ch", "e2e_acked", v, Trace::NA, "ack", h.seq, Trace::NA, "src=" + HexText(h.src));
                }
                return;
            }
            auto& slot = m_reasm[{h.src, h.seq}];
            if (slot.second.empty())
            {
                slot.second.resize(h.nfrag);
            }
            if (!slot.second[h.frag].empty())
            {
                ++m_st.dupFrags;
                double now = Simulator::Now().GetSeconds();
                if (m_c.e2e && slot.first == static_cast<size_t>(h.nfrag))
                {
                    // a resend of a message already put together: its ACK was lost, say it again
                    double& last = m_lastAck[{h.src, h.seq}];
                    if (now - last > 1.0)
                    {
                        last = now;
                        SendAck(v, h.src, h.seq, h.sentRound, h.path);
                    }
                }
                return;
            }
            slot.second[h.frag] = std::vector<uint8_t>(fr.begin() + h.dataAt, fr.end());
            if (++slot.first == static_cast<size_t>(h.nfrag))
            {
                std::vector<uint8_t> all;
                for (const auto& part : slot.second)
                {
                    all.insert(all.end(), part.begin(), part.end());
                }
                p0::ChMsg m = p0::ChMsg::Decode(all);
                ++m_st.msgsDelivered;
                m_open.erase({h.src, h.seq});
                double delay = Simulator::Now().GetSeconds() - (m_t0 + (h.sentRound) * m_c.roundS);
                m_st.maxDelayS = std::max(m_st.maxDelayS, delay);
                bool late = m_round != static_cast<size_t>(h.sentRound) + 1;
                if (late)
                {
                    ++m_st.msgsLate;
                }
                Trace::Row("ch", "deliver", v, Trace::NA, MsgName(m.type), h.seq, all.size(),
                           "src=" + HexText(h.src) + " delay=" + p0::Fmt("%.3f", delay) + " late=" + std::to_string(late));
                m_next[m.to].push_back(m);
                if (m_c.e2e)
                {
                    m_lastAck[{h.src, h.seq}] = Simulator::Now().GetSeconds();
                    SendAck(v, h.src, h.seq, h.sentRound, h.path);
                }
            }
            return;
        }
        auto it = rt.next.find(rt.cl);
        if (rt.cl < 0 || it == rt.next.end() || it->second < 0)
        {
            return dropWhy(1);
        }
        return relay(it->second);
    }
    auto pos = std::find(h.path.begin(), h.path.end(), rt.cell);
    if (pos == h.path.end() || pos + 1 == h.path.end())
    {
        return dropWhy(2);
    }
    auto gw = rt.cgw.find(*(pos + 1));
    if (gw == rt.cgw.end())
    {
        return dropWhy(3);
    }
    if (gw->second.first == v)
    {
        return relay(gw->second.second);
    }
    auto it = rt.next.find(gw->second.first);
    if (it == rt.next.end() || it->second < 0)
    {
        return dropWhy(4);
    }
    relay(it->second);
}

void
ChNet::Unicast(int v, int dst, const std::vector<uint8_t>& fr, int tries)
{
    if (m_inflight[v] >= 32)
    {
        m_waiting[v].push_back(Pending{dst, fr, tries});
        return;
    }
    Hand(v, dst, fr, tries);
}

void
ChNet::Hand(int v, int dst, const std::vector<uint8_t>& fr, int tries)
{
    if (Trace::On())
    {
        Head h = Parse(fr);
        Trace::Row("ch", "hop_tx", v, dst, fr[0] == T_CHACK ? "ack" : "data", h.seq, fr.size(),
                   "src=" + HexText(h.src) + " frag=" + std::to_string(h.frag) + " try=" + std::to_string(tries));
    }
    ++m_inflight[v];
    uint8_t hd = m_handle[v]++;
    m_pending[{v, hd}] = Pending{dst, fr, tries};
    lrwpan::McpsDataRequestParams p;
    p.m_srcAddrMode = lrwpan::SHORT_ADDR;
    p.m_dstAddrMode = lrwpan::SHORT_ADDR;
    p.m_dstPanId = PAN;
    p.m_dstAddr = Mac16Address(static_cast<uint16_t>(dst + 1));
    p.m_txOptions = lrwpan::TX_OPTION_ACK;
    p.m_msduHandle = hd;
    m_devs[v]->GetMac()->McpsDataRequest(p, Create<Packet>(fr.data(), fr.size()));
    ++m_st.frames[tries ? "resend" : "data"];
}

void
ChNet::OnConfirm(int me, lrwpan::McpsDataConfirmParams prm)
{
    auto it = m_pending.find({me, prm.m_msduHandle});
    if (it == m_pending.end())
    {
        ++m_st.unmatchedConfirms;
        Trace::Row("ch", "unmatched_confirm", me, Trace::NA, "", prm.m_msduHandle, Trace::NA);
        return;
    }
    Pending pd = it->second;
    m_pending.erase(it);
    --m_inflight[me];
    if (!m_waiting[me].empty())
    {
        Pending nx = m_waiting[me].front();
        m_waiting[me].pop_front();
        Hand(me, nx.dst, nx.bytes, nx.tries);
    }
    Head h = Parse(pd.bytes);
    const char* kind = pd.bytes[0] == T_CHACK ? "ack" : "data";
    if (prm.m_status == lrwpan::MacStatus::SUCCESS)
    {
        if (!m_got.count({pd.dst, pd.bytes[0], h.src.q, h.src.r, h.seq, h.frag}))
        {
            ++m_st.falseAcks;
            Trace::Row("ch", "false_ack", me, pd.dst, kind, h.seq, pd.bytes.size(), "src=" + HexText(h.src));
        }
        else
        {
            Trace::Row("ch", "mac_ok", me, pd.dst, kind, h.seq, pd.bytes.size(), "try=" + std::to_string(pd.tries));
        }
        return;
    }
    ++m_st.macFailures;
    Trace::Row("ch", "mac_fail", me, pd.dst, kind, h.seq, pd.bytes.size(),
               "status=" + std::to_string(static_cast<int>(prm.m_status)) + " try=" + std::to_string(pd.tries));
    if (pd.tries < m_c.retries)
    {
        double hi = 0.05 * (1 << std::min(pd.tries, 6));
        Simulator::Schedule(Seconds(Uniform(0.01, hi)), &ChNet::Unicast, this, me, pd.dst, pd.bytes, pd.tries + 1);
    }
    else
    {
        ++m_st.fragsDropped;
        Trace::Row("ch", "drop", me, pd.dst, kind, h.seq, pd.bytes.size(), "why=retries src=" + HexText(h.src));
    }
}

void
ChNet::OnReceive(int me, lrwpan::McpsDataIndicationParams prm, Ptr<Packet> pk)
{
    std::vector<uint8_t> b(pk->GetSize());
    pk->CopyData(b.data(), b.size());
    if (b.empty() || (b[0] != T_CH && b[0] != T_CHACK))
    {
        return;
    }
    Head h = Parse(b);
    m_got.insert({me, b[0], h.src.q, h.src.r, h.seq, h.frag});
    Trace::Row("ch", "rx", me, Mac16Address::ConvertFrom(prm.m_srcAddr).ConvertToInt() - 1, b[0] == T_CHACK ? "ack" : "data",
               h.seq, b.size(), "src=" + HexText(h.src) + " frag=" + std::to_string(h.frag));
    Forward(me, b);
}

p0::ChResult
ChNet::Result() const
{
    return m_ag.Result();
}

ChNetStats
ChNet::Stats() const
{
    ChNetStats st = m_st;
    for (const auto& [key, what] : m_open)
    {
        st.undelivered.push_back(what);
    }
    return st;
}

} // namespace wsnp0
} // namespace ns3
