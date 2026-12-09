#include "p0-ch-app.h"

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
const uint8_t T_CH = 0x10;
const uint16_t PAN = 0x0a0a;

struct Head
{
    p0::Hex src;
    int seq;
    int sentRound;
    int frag;
    int nfrag;
    std::vector<p0::Hex> path;
    size_t dataAt;
};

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
    m_open[{m.from, seq}] = std::to_string(static_cast<int>(m.type)) + " round " + std::to_string(m_round - 1) + " " +
                            std::to_string(m.from.q) + "," + std::to_string(m.from.r) + " to " + std::to_string(m.to.q) +
                            "," + std::to_string(m.to.r);
    size_t head = 10 + 2 * path.size();
    size_t room = m_c.payload - head;
    int nfrag = static_cast<int>((bytes.size() + room - 1) / room);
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
                                static_cast<uint8_t>(path.size())};
        for (const auto& h : path)
        {
            fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.q)));
            fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.r)));
        }
        size_t a = f * room, b = std::min(bytes.size(), a + room);
        fr.insert(fr.end(), bytes.begin() + a, bytes.begin() + b);
        ++m_st.fragsSent;
        Forward(m_in.cl.at(m.from), fr);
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
    if (rt.cell == dest)
    {
        if (rt.cl == v)
        {
            auto& slot = m_reasm[{h.src, h.seq}];
            if (slot.second.empty())
            {
                slot.second.resize(h.nfrag);
            }
            if (!slot.second[h.frag].empty())
            {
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
                m_st.maxDelayS = std::max(m_st.maxDelayS,
                                          Simulator::Now().GetSeconds() - (m_t0 + (h.sentRound) * m_c.roundS));
                if (m_round != static_cast<size_t>(h.sentRound) + 1)
                {
                    ++m_st.msgsLate;
                }
                m_next[m.to].push_back(m);
            }
            return;
        }
        auto it = rt.next.find(rt.cl);
        if (rt.cl < 0 || it == rt.next.end() || it->second < 0)
        {
            return dropWhy(1);
        }
        return Unicast(v, it->second, fr, 0);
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
        return Unicast(v, gw->second.second, fr, 0);
    }
    auto it = rt.next.find(gw->second.first);
    if (it == rt.next.end() || it->second < 0)
    {
        return dropWhy(4);
    }
    Unicast(v, it->second, fr, 0);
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
    if (prm.m_status == lrwpan::MacStatus::SUCCESS)
    {
        Head h = Parse(pd.bytes);
        if (!m_got.count({pd.dst, h.src.q, h.src.r, h.seq, h.frag}))
        {
            ++m_st.falseAcks;
        }
        return;
    }
    ++m_st.macFailures;
    if (pd.tries < m_c.retries)
    {
        double hi = 0.05 * (1 << std::min(pd.tries, 6));
        Simulator::Schedule(Seconds(Uniform(0.01, hi)), &ChNet::Unicast, this, me, pd.dst, pd.bytes, pd.tries + 1);
    }
    else
    {
        ++m_st.fragsDropped;
    }
}

void
ChNet::OnReceive(int me, lrwpan::McpsDataIndicationParams prm, Ptr<Packet> pk)
{
    std::vector<uint8_t> b(pk->GetSize());
    pk->CopyData(b.data(), b.size());
    if (b.empty() || b[0] != T_CH)
    {
        return;
    }
    Head h = Parse(b);
    m_got.insert({me, h.src.q, h.src.r, h.seq, h.frag});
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
