#include "p0-mesh.h"

#include "p0-trace.h"

#include "ns3/lr-wpan-mac.h"
#include "ns3/mac16-address.h"
#include "ns3/packet.h"
#include "ns3/simulator.h"

#include <algorithm>

namespace ns3
{
namespace wsnp0
{

namespace
{
const uint16_t PAN = 0x0a0a;
const uint8_t T_MESH = 0x20;
const uint8_t K_ACK = 0x7f;   ///< the kind of an end-to-end ACK
const size_t COPY_AT = 10;    ///< where the copy byte sits in a frame

std::string
KindName(int k)
{
    static const char* names[] = {"", "up1", "up2", "dn1", "dn2"};
    if (k == K_ACK)
    {
        return "ack";
    }
    return k >= 1 && k <= 4 ? names[k] : "kind" + std::to_string(k);
}

struct Head
{
    uint8_t kind;
    int from;
    int seq;
    int target;
    int frag;
    int nfrag;
    int copy;
    std::vector<p0::Hex> path;
    size_t dataAt;
};

Head
Parse(const std::vector<uint8_t>& f)
{
    Head h;
    size_t i = 1;
    h.kind = f[i++];
    h.from = f[i] | (f[i + 1] << 8);
    i += 2;
    h.seq = f[i] | (f[i + 1] << 8);
    i += 2;
    h.target = f[i] | (f[i + 1] << 8);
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

MeshNet::MeshNet(const std::vector<CellsNet::NodeRoutes>& routes,
                 const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
                 int payload,
                 int retries,
                 uint64_t seed,
                 bool e2e,
                 double e2eTimeoutS,
                 int e2eRetries)
    : m_routes(routes),
      m_devs(devs),
      m_payload(payload),
      m_retries(retries),
      m_rng(p0::Mix(seed ^ 0x3e54ULL)),
      m_e2e(e2e),
      m_e2eTimeoutS(e2eTimeoutS),
      m_e2eRetries(e2eRetries),
      m_handle(devs.size(), 200),
      m_inflight(devs.size(), 0),
      m_waiting(devs.size())
{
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
MeshNet::Uniform(double lo, double hi)
{
    m_rng += 0x9e3779b97f4a7c15ULL;
    return lo + (hi - lo) * ((p0::Mix(m_rng) >> 11) * 0x1.0p-53);
}

void
MeshNet::Send(int from, const std::vector<p0::Hex>& path, int target, uint8_t kind, const std::vector<uint8_t>& bytes)
{
    NS_ASSERT_MSG(!bytes.empty(), "a mesh message holds at least one byte");
    ++m_st.msgsSent;
    int seq = m_seq[from]++ & 0xffff;
    m_sentAt[{from, seq}] = Simulator::Now().GetSeconds();
    if (Trace::On())
    {
        std::string cells;
        for (const auto& h : path)
        {
            cells += (cells.empty() ? "" : ">") + std::to_string(h.q) + ";" + std::to_string(h.r);
        }
        Trace::Row("mesh", "send", from, target == 0xffff ? Trace::NA : target, KindName(kind), seq, bytes.size(),
                   "path=" + cells);
    }
    size_t head = 11 + 2 * path.size();
    size_t room = m_payload - head;
    int nfrag = std::max<int>(1, static_cast<int>((bytes.size() + room - 1) / room));
    std::vector<std::vector<uint8_t>> frames;
    for (int f = 0; f < nfrag; ++f)
    {
        std::vector<uint8_t> fr{T_MESH,
                                kind,
                                static_cast<uint8_t>(from & 0xff),
                                static_cast<uint8_t>(from >> 8),
                                static_cast<uint8_t>(seq & 0xff),
                                static_cast<uint8_t>(seq >> 8),
                                static_cast<uint8_t>(target & 0xff),
                                static_cast<uint8_t>(target >> 8),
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
        frames.push_back(fr);
    }
    if (m_e2e)
    {
        Wait& w = m_wait[{from, seq}];
        w.frames = frames;
        w.timeoutS = m_e2eTimeoutS;
        w.timer = Simulator::Schedule(Seconds(w.timeoutS), &MeshNet::E2eTimeout, this, from, seq);
    }
    for (const auto& fr : frames)
    {
        Forward(from, fr);
    }
}

void
MeshNet::SendAck(int v, int from, int seq, std::vector<p0::Hex> path)
{
    std::reverse(path.begin(), path.end());
    std::vector<uint8_t> fr{T_MESH,
                            K_ACK,
                            static_cast<uint8_t>(from & 0xff),
                            static_cast<uint8_t>(from >> 8),
                            static_cast<uint8_t>(seq & 0xff),
                            static_cast<uint8_t>(seq >> 8),
                            static_cast<uint8_t>(from & 0xff),
                            static_cast<uint8_t>(from >> 8),
                            0,
                            1,
                            static_cast<uint8_t>(m_ackCopies[{from, seq}]++ & 0xff),
                            static_cast<uint8_t>(path.size())};
    for (const auto& h : path)
    {
        fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.q)));
        fr.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.r)));
    }
    ++m_st.e2eAcksSent;
    Trace::Row("mesh", "e2e_ack_tx", v, from, "ack", seq, fr.size());
    Forward(v, fr);
}

void
MeshNet::E2eTimeout(int from, int seq)
{
    auto it = m_wait.find({from, seq});
    if (it == m_wait.end())
    {
        return;
    }
    Wait& w = it->second;
    if (w.tries >= m_e2eRetries)
    {
        ++m_st.e2eGaveUp;
        Trace::Row("mesh", "e2e_give_up", from, Trace::NA, "", seq, Trace::NA, "tries=" + std::to_string(w.tries));
        m_wait.erase(it);
        return;
    }
    ++w.tries;
    ++m_st.e2eRetx;
    Trace::Row("mesh", "e2e_retx", from, Trace::NA, "", seq, Trace::NA, "try=" + std::to_string(w.tries));
    w.timeoutS = std::min(60.0, 2 * w.timeoutS);
    std::vector<std::vector<uint8_t>> frames = w.frames;
    w.timer = Simulator::Schedule(Seconds(w.timeoutS), &MeshNet::E2eTimeout, this, from, seq);
    for (auto& fr : frames)
    {
        fr[COPY_AT] = static_cast<uint8_t>(w.tries & 0xff);  // a new copy: relays pass it although they passed the first
        Forward(from, fr);
    }
}

void
MeshNet::Forward(int v, const std::vector<uint8_t>& fr)
{
    Head h = Parse(fr);
    const auto& rt = m_routes[v];
    const p0::Hex dest = h.path.back();
    auto deliverHere = [&]() {
        if (h.kind == K_ACK)
        {
            // the ACK of a message this node sent
            auto it = m_wait.find({h.from, h.seq});
            if (it != m_wait.end())
            {
                it->second.timer.Cancel();
                m_wait.erase(it);
                ++m_st.e2eAcked;
                Trace::Row("mesh", "e2e_acked", v, Trace::NA, "ack", h.seq, Trace::NA);
            }
            return;
        }
        auto& slot = m_reasm[{h.from, h.seq, h.target}];
        if (slot.second.empty())
        {
            slot.second.resize(h.nfrag);
        }
        if (!slot.second[h.frag].empty())
        {
            // a copy of a message already put together: its ACK was lost, say it again
            double now = Simulator::Now().GetSeconds();
            if (m_e2e && slot.first == static_cast<size_t>(h.nfrag) && v != h.from)
            {
                double& last = m_lastAck[{h.from, h.seq}];
                if (now - last > 1.0)
                {
                    last = now;
                    SendAck(v, h.from, h.seq, h.path);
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
            ++m_st.msgsDelivered;
            double delay = 0;
            auto it = m_sentAt.find({h.from, h.seq});
            if (it != m_sentAt.end())
            {
                delay = Simulator::Now().GetSeconds() - it->second;
                m_st.maxDelayS = std::max(m_st.maxDelayS, delay);
            }
            bool atTarget = h.target == 0xffff || v == h.target;
            if (!atTarget)
            {
                ++m_st.atClNotTarget;
            }
            Trace::Row("mesh", "deliver", v, h.from, KindName(h.kind), h.seq, all.size(),
                       "delay=" + p0::Fmt("%.3f", delay) + " at_target=" + std::to_string(atTarget));
            if (m_e2e)
            {
                if (v == h.from)
                {
                    // delivered where it started: nothing to acknowledge
                    auto wt = m_wait.find({h.from, h.seq});
                    if (wt != m_wait.end())
                    {
                        wt->second.timer.Cancel();
                        m_wait.erase(wt);
                    }
                }
                else
                {
                    m_lastAck[{h.from, h.seq}] = Simulator::Now().GetSeconds();
                    SendAck(v, h.from, h.seq, h.path);
                }
            }
            if (m_deliver)
            {
                m_deliver(h.kind, h.path.front(), v, all);
            }
        }
    };
    auto drop = [&]() {
        ++m_st.droppedNoRoute;
        Trace::Row("mesh", "drop", v, h.from, KindName(h.kind), h.seq, fr.size(), "why=no_route");
    };
    // a relay passes each frame once: the MAC sends a frame again when its ACK was lost, and the receiver, which got
    // it, would otherwise pass both on
    auto relay = [&](int next) {
        if (!m_fwd.insert({v, h.kind, h.from, h.seq, h.frag, h.target, h.copy}).second)
        {
            ++m_st.dupDropped;
            Trace::Row("mesh", "dup_drop", v, next, KindName(h.kind), h.seq, fr.size(), "frag=" + std::to_string(h.frag));
            return;
        }
        Unicast(v, next, fr, 0);
    };
    if (v == h.target)
    {
        return deliverHere();
    }
    if (rt.cell == dest)
    {
        auto it = rt.next.find(h.target);
        if (it != rt.next.end() && it->second >= 0 && it->second != v)
        {
            return relay(it->second);
        }
        if (v == rt.cl)
        {
            return deliverHere();  // no route toward the target: the CL takes the message
        }
        auto jt = rt.next.find(rt.cl);
        if (rt.cl < 0 || jt == rt.next.end() || jt->second < 0)
        {
            return drop();
        }
        return relay(jt->second);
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
        return relay(gw->second.second);
    }
    auto it = rt.next.find(gw->second.first);
    if (it == rt.next.end() || it->second < 0)
    {
        return drop();
    }
    relay(it->second);
}

void
MeshNet::Unicast(int v, int dst, const std::vector<uint8_t>& fr, int tries)
{
    // at most 32 frames in a node's MAC at once (the MAC's handles are one byte), the rest wait here
    if (m_inflight[v] >= 32)
    {
        m_waiting[v].push_back(Pending{dst, fr, tries});
        return;
    }
    Hand(v, dst, fr, tries);
}

void
MeshNet::Hand(int v, int dst, const std::vector<uint8_t>& fr, int tries)
{
    if (Trace::On())
    {
        Head h = Parse(fr);
        Trace::Row("mesh", "hop_tx", v, dst, KindName(h.kind), h.seq, fr.size(),
                   "from=" + std::to_string(h.from) + " frag=" + std::to_string(h.frag) + " try=" + std::to_string(tries));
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
    ++(tries ? m_st.framesResent : m_st.framesData);
    m_st.bytesSent += fr.size();
}

void
MeshNet::OnConfirm(int me, lrwpan::McpsDataConfirmParams prm)
{
    auto it = m_pending.find({me, prm.m_msduHandle});
    if (it == m_pending.end())
    {
        ++m_st.unmatchedConfirms;
        Trace::Row("mesh", "unmatched_confirm", me, Trace::NA, "", prm.m_msduHandle, Trace::NA);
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
    if (prm.m_status == lrwpan::MacStatus::SUCCESS)
    {
        if (!m_got.count({pd.dst, h.kind, h.from, h.seq, h.frag}))
        {
            ++m_st.falseAcks;
            Trace::Row("mesh", "false_ack", me, pd.dst, KindName(h.kind), h.seq, pd.bytes.size());
        }
        else
        {
            Trace::Row("mesh", "mac_ok", me, pd.dst, KindName(h.kind), h.seq, pd.bytes.size(), "try=" + std::to_string(pd.tries));
        }
        return;
    }
    Trace::Row("mesh", "mac_fail", me, pd.dst, KindName(h.kind), h.seq, pd.bytes.size(),
               "status=" + std::to_string(static_cast<int>(prm.m_status)) + " try=" + std::to_string(pd.tries));
    if (pd.tries < m_retries)
    {
        double hi = 0.05 * (1 << std::min(pd.tries, 6));
        Simulator::Schedule(Seconds(Uniform(0.01, hi)), &MeshNet::Unicast, this, me, pd.dst, pd.bytes, pd.tries + 1);
    }
    else
    {
        ++m_st.droppedRetries;
        Trace::Row("mesh", "drop", me, pd.dst, KindName(h.kind), h.seq, pd.bytes.size(), "why=retries");
    }
}

void
MeshNet::OnReceive(int me, lrwpan::McpsDataIndicationParams prm, Ptr<Packet> pk)
{
    std::vector<uint8_t> b(pk->GetSize());
    pk->CopyData(b.data(), b.size());
    if (b.size() < 12 || b[0] != T_MESH)
    {
        return;
    }
    Head h = Parse(b);
    m_got.insert({me, h.kind, h.from, h.seq, h.frag});
    Trace::Row("mesh", "rx", me, Mac16Address::ConvertFrom(prm.m_srcAddr).ConvertToInt() - 1, KindName(h.kind), h.seq,
               b.size(), "from=" + std::to_string(h.from) + " frag=" + std::to_string(h.frag));
    Forward(me, b);
}

} // namespace wsnp0
} // namespace ns3
