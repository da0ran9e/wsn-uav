#include "p0-ch-app.h"

#include "ns3/lr-wpan-mac.h"
#include "ns3/mac16-address.h"
#include "ns3/packet.h"
#include "ns3/simulator.h"

#include <algorithm>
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
    std::vector<p0::Hex> path = m_ag.Route(m);
    std::vector<uint8_t> bytes = m.Encode();
    int seq = m_seq[m.from]++;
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
    auto drop = [&]() { ++m_st.fragsDropped; };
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
            return drop();
        }
        return Unicast(v, it->second, fr, 0);
    }
    auto pos = std::find(h.path.begin(), h.path.end(), rt.cell);
    if (pos == h.path.end() || pos + 1 == h.path.end())
    {
        return drop();
    }
    auto gw = rt.cgw.find(*(pos + 1));
    if (gw == rt.cgw.end())
    {
        return drop();
    }
    if (gw->second.first == v)
    {
        return Unicast(v, gw->second.second, fr, 0);
    }
    auto it = rt.next.find(gw->second.first);
    if (it == rt.next.end() || it->second < 0)
    {
        return drop();
    }
    Unicast(v, it->second, fr, 0);
}

void
ChNet::Unicast(int v, int dst, const std::vector<uint8_t>& fr, int tries)
{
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
    if (prm.m_status == lrwpan::MacStatus::SUCCESS)
    {
        return;
    }
    if (pd.tries < m_c.retries)
    {
        Simulator::Schedule(Seconds(Uniform(0.05, 0.3)), &ChNet::Unicast, this, me, pd.dst, pd.bytes, pd.tries + 1);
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
    return m_st;
}

} // namespace wsnp0
} // namespace ns3
