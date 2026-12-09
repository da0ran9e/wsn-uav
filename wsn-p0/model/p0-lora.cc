#include "p0-lora.h"

#include "p0-trace.h"
#include "p0-util.h"

#include "ns3/constant-position-mobility-model.h"
#include "ns3/packet.h"
#include "ns3/propagation-delay-model.h"
#include "ns3/simulator.h"

#include <algorithm>
#include <cmath>

namespace ns3
{
namespace wsnp0
{

namespace
{
const uint8_t T_BEACON = 1, T_DATA = 2, T_ACK = 3, T_DOWN = 4;

const char*
TypeName(int t)
{
    switch (t)
    {
    case T_BEACON:
        return "beacon";
    case T_DATA:
        return "data";
    case T_ACK:
        return "ack";
    case T_DOWN:
        return "down";
    default:
        return "other";
    }
}
const int ID_BS = 0xffff, ID_ALL = 0xfffe;

int
Wire(int id)
{
    return id == LoraNet::BS ? ID_BS : (id == -2 ? ID_ALL : id);
}

int
Unwire(int w)
{
    return w == ID_BS ? LoraNet::BS : (w == ID_ALL ? -2 : w);
}

struct W
{
    std::vector<uint8_t> b;

    void U8(int v)
    {
        b.push_back(static_cast<uint8_t>(v));
    }

    void U16(int v)
    {
        U8(v & 0xff);
        U8((v >> 8) & 0xff);
    }

    void U32(uint32_t v)
    {
        U16(v & 0xffff);
        U16(v >> 16);
    }
};

struct R
{
    const std::vector<uint8_t>& b;
    size_t i{0};

    int U8()
    {
        return b.at(i++);
    }

    int U16()
    {
        int lo = U8();
        return lo | (U8() << 8);
    }

    uint32_t U32()
    {
        uint32_t lo = U16();
        return lo | (static_cast<uint32_t>(U16()) << 16);
    }
};
} // namespace

NS_OBJECT_ENSURE_REGISTERED(LoraRangeLoss);

TypeId
LoraRangeLoss::GetTypeId()
{
    static TypeId tid = TypeId("ns3::wsnp0::LoraRangeLoss")
                            .SetParent<PropagationLossModel>()
                            .SetGroupName("WsnP0")
                            .AddConstructor<LoraRangeLoss>();
    return tid;
}

LoraRangeLoss::LoraRangeLoss() = default;

void
LoraRangeLoss::SetRange(Ptr<MobilityModel> m, double rangeM)
{
    m_range[PeekPointer(m)] = rangeM;
}

double
LoraRangeLoss::DoCalcRxPower(double txPowerDbm, Ptr<MobilityModel> a, Ptr<MobilityModel> b) const
{
    auto ra = m_range.find(PeekPointer(a));
    auto rb = m_range.find(PeekPointer(b));
    double R = std::min(ra == m_range.end() ? 1500.0 : ra->second, rb == m_range.end() ? 1500.0 : rb->second);
    double d = std::max(1.0, a->GetDistanceFrom(b));
    return txPowerDbm - m_refTxDbm + m_sensDbm + m_marginDb + 10 * m_exponent * std::log10(R / d);
}

int64_t
LoraRangeLoss::DoAssignStreams(int64_t)
{
    return 0;
}

LoraNet::LoraNet(const std::vector<Node>& chs, double bsX, double bsY, const LoraConfig& c, uint64_t seed)
    : m_c(c),
      m_rng(p0::Mix(seed ^ 0x10aaULL))
{
    m_loss = CreateObject<LoraRangeLoss>();
    m_channel = CreateObject<LoraChannel>(m_loss, CreateObject<ConstantSpeedPropagationDelayModel>());
    std::vector<Node> all = chs;
    all.push_back(Node{BS, bsX, bsY, true});
    for (const auto& n : all)
    {
        Mac& m = m_macs[n.id];
        m.id = n.id;
        Ptr<ConstantPositionMobilityModel> mob = CreateObject<ConstantPositionMobilityModel>();
        mob->SetPosition(Vector(n.x, n.y, 0));
        m.mob = mob;
        m_loss->SetRange(mob, n.high ? c.rangeHighM : c.rangeGroundM);
        m.phy = CreateObject<SimpleEndDeviceLoraPhy>();
        m.phy->SetMobility(mob);
        m.phy->SetChannel(m_channel);
        m_channel->Add(m.phy);
        m.phy->SetFrequency(c.freqHz);
        m.phy->SetSpreadingFactor(c.sf);
        m.phy->SwitchToStandby();
        int id = n.id;
        m.phy->SetReceiveOkCallback(LoraPhy::RxOkCallback([this, id](Ptr<const Packet> p) { OnRx(id, p); }));
        m.phy->SetReceiveFailedCallback(LoraPhy::RxFailedCallback([this, id](Ptr<const Packet> p) {
            ++m_st.rxLost;
            if (Trace::On())
            {
                std::vector<uint8_t> b(p->GetSize());
                p->CopyData(b.data(), b.size());
                int src = b.size() >= 3 ? Unwire(b[1] | (b[2] << 8)) : Trace::NA;
                Trace::Row("lora", "rx_lost", id, src, b.empty() ? "" : TypeName(b[0]), Trace::NA, b.size(), "why=interference");
            }
        }));
        if (id == BS)
        {
            m.parent = BS;
            m.hops = 0;
        }
    }
}

double
LoraNet::Uniform(double lo, double hi)
{
    m_rng += 0x9e3779b97f4a7c15ULL;
    return lo + (hi - lo) * ((p0::Mix(m_rng) >> 11) * 0x1.0p-53);
}

LoraNet::Mac&
LoraNet::M(int id)
{
    return m_macs.at(id);
}

Time
LoraNet::AirTime(size_t bytes) const
{
    LoraTxParameters tx;
    tx.sf = m_c.sf;
    return LoraPhy::GetOnAirTime(Create<Packet>(bytes), tx);
}

double
LoraNet::Used(Band& m, double now)
{
    while (!m.log.empty() && m.log.front().first <= now - 3600)
    {
        m.used -= m.log.front().second;
        m.log.pop_front();
    }
    if (m.log.empty())
    {
        m.used = 0;
    }
    return m.used;
}

double
LoraNet::BudgetAt(Band& m, double duty, double air, double reserve, double now)
{
    double budget = duty * 3600;
    double s = Used(m, now);
    if (s + air + reserve <= budget)
    {
        return now;
    }
    for (const auto& [t, a] : m.log)
    {
        s -= a;
        if (s + air + reserve <= budget)
        {
            return t + 3600 + 1e-6;
        }
    }
    return now + 3600;
}

int
LoraNet::Parent(int node) const
{
    return m_macs.at(node).parent;
}

int
LoraNet::Hops(int node) const
{
    return m_macs.at(node).hops;
}

size_t
LoraNet::Backlog() const
{
    size_t n = 0;
    for (const auto& [id, m] : m_macs)
    {
        n += m.queue.size();
    }
    return n;
}

void
LoraNet::Transmit(Mac& m, const std::vector<uint8_t>& bytes, const std::string& type)
{
    LoraTxParameters tx;
    tx.sf = m_c.sf;
    Ptr<Packet> p = Create<Packet>(bytes.data(), bytes.size());
    double air = LoraPhy::GetOnAirTime(p, tx).GetSeconds();
    double now = Simulator::Now().GetSeconds();
    bool own = type == "ack" && AckOwnBand();
    uint32_t freq = own ? m_c.ackFreqHz : m_c.freqHz;
    m.phy->Send(p, tx, freq, m_c.txPowerDbm);
    Band& band = own ? m.ack : m.data;
    Used(band, now);
    band.log.emplace_back(now, air);
    band.used += air;
    if (Trace::On())
    {
        R r{bytes};
        int t = r.U8();
        r.U16();
        int dst = t == T_BEACON ? -2 : Unwire(r.U16());
        int64_t id = t == T_BEACON ? r.U8() : r.U16();  // a beacon: its hop count; else the sequence number
        Trace::Row("lora", "tx", m.id, dst == -2 ? Trace::NA : dst, type, id, bytes.size(),
                   "air=" + p0::Fmt("%.4f", air) + " freq=" + std::to_string(freq) +
                       " used_h=" + p0::Fmt("%.2f", band.used));
    }
    m.freeAt = now + air + m_c.minGapS;
    ++m_st.frames[type];
    m_st.bytes[type] += bytes.size();
    m_st.airS[m.id] += air;
    ++m_st.framesOf[m.id];
}

void
LoraNet::Enqueue(Mac& m, Out o)
{
    m.queue.push_back(std::move(o));
    if (!m.wake.IsPending() && !m.waiting)
    {
        m.wake = Simulator::ScheduleNow(&LoraNet::TrySend, this, m.id);
    }
}

void
LoraNet::TrySend(int id)
{
    Mac& m = M(id);
    if (m.waiting || m.queue.empty())
    {
        return;
    }
    double now = Simulator::Now().GetSeconds();
    double air = AirTime(m.queue.front().bytes.size()).GetSeconds();
    double reserve = AckOwnBand() ? 0.0 : m_c.ackReserve * m_c.duty * 3600;
    double budgetAt = BudgetAt(m.data, m_c.duty, air, reserve, now);
    double at = std::max(m.freeAt, budgetAt);
    if (now < at)
    {
        if (!m.wake.IsPending())
        {
            if (budgetAt > m.freeAt)
            {
                Trace::Row("lora", "budget_wait", id, Trace::NA, m.queue.front().type, Trace::NA, Trace::NA,
                           "until=" + p0::Fmt("%.3f", at) + " queue=" + std::to_string(m.queue.size()));
            }
            m.wake = Simulator::Schedule(Seconds(at - now + Uniform(0.001, 0.05)), &LoraNet::TrySend, this, id);
        }
        return;
    }
    if (m.phy->GetState() != EndDeviceLoraPhy::State::STANDBY)
    {
        if (!m.wake.IsPending())
        {
            m.wake = Simulator::Schedule(Seconds(Uniform(0.02, 0.1)), &LoraNet::TrySend, this, id);
        }
        return;
    }
    Out& o = m.queue.front();
    if (o.tries)
    {
        ++m_st.retries;
    }
    Transmit(m, o.bytes, o.tries ? o.type + "_retry" : o.type);
    if (o.ack)
    {
        if (AckOwnBand())
        {
            m.phy->SetFrequency(m_c.ackFreqHz);  // the ACK comes on its own band
        }
        m.waiting = true;
        m.timeout = Simulator::Schedule(AirTime(o.bytes.size()) + Seconds(m_c.ackWaitS), &LoraNet::OnTimeout, this, id);
    }
    else
    {
        m.queue.pop_front();
        if (!m.queue.empty() && !m.wake.IsPending())
        {
            m.wake = Simulator::Schedule(Seconds(m.freeAt - now + Uniform(0.001, 0.05)), &LoraNet::TrySend, this, id);
        }
    }
}

void
LoraNet::OnTimeout(int id)
{
    Mac& m = M(id);
    m.waiting = false;
    if (AckOwnBand())
    {
        m.phy->SetFrequency(m_c.freqHz);
    }
    if (m.queue.empty())
    {
        return;
    }
    Out& o = m.queue.front();
    ++o.tries;
    Trace::Row("lora", "timeout", id, o.dst, o.type, o.seq, o.bytes.size(), "try=" + std::to_string(o.tries));
    // a frame is never dropped: after a series of resends without an ACK a longer wait, then the next series
    int k = o.tries % (m_c.retries + 1);
    double wait;
    if (k == 0)
    {
        ++m_st.series;
        wait = Uniform(m_c.seriesWaitS, 2 * m_c.seriesWaitS);
        Trace::Row("lora", "series_wait", id, o.dst, o.type, o.seq, Trace::NA, "wait=" + p0::Fmt("%.1f", wait));
    }
    else
    {
        wait = Uniform(0.5, std::min(60.0, std::pow(2.0, std::min(k, 6))));
    }
    if (!m.wake.IsPending())
    {
        m.wake = Simulator::Schedule(Seconds(wait), &LoraNet::TrySend, this, id);
    }
}

void
LoraNet::Beacon(int id)
{
    Mac& m = M(id);
    W w;
    w.U8(T_BEACON);
    w.U16(Wire(id));
    w.U8(m.hops);
    Enqueue(m, Out{w.b, -2, false, 0, 0, "beacon"});
}

void
LoraNet::BuildTree(double)
{
    for (int k = 0; k < m_c.bsBeacons; ++k)
    {
        Simulator::Schedule(Seconds(k * m_c.beaconGapS), &LoraNet::Beacon, this, BS);
    }
}

void
LoraNet::Fragments(Mac& m, int dst, uint8_t type, int origin, uint32_t rec, const std::vector<uint8_t>& bytes)
{
    size_t head = type == T_DATA ? 15 : 13;
    size_t room = m_c.maxFrame - head;
    int nfrag = std::max<int>(1, static_cast<int>((bytes.size() + room - 1) / room));
    for (int f = 0; f < nfrag; ++f)
    {
        W w;
        w.U8(type);
        w.U16(Wire(m.id));
        w.U16(Wire(dst));
        int seq = m.seq++ & 0xffff;
        w.U16(seq);
        if (type == T_DATA)
        {
            w.U16(Wire(origin));
        }
        w.U32(rec);
        w.U8(f);
        w.U8(nfrag);
        size_t a = f * room, b = std::min(bytes.size(), a + room);
        w.b.insert(w.b.end(), bytes.begin() + a, bytes.begin() + b);
        Enqueue(m, Out{w.b, dst, true, seq, 0, type == T_DATA ? "data" : "down"});
    }
}

void
LoraNet::SendUp(int from, uint32_t rec, const std::vector<uint8_t>& bytes)
{
    Mac& m = M(from);
    if (m.parent < -1)
    {
        ++m_st.held;  // no way to the BS yet: kept until a beacon gives one
        m.held.emplace_back(rec, bytes);
        Trace::Row("lora", "held", from, Trace::NA, "data", rec, bytes.size());
        return;
    }
    Fragments(m, m.parent, T_DATA, from, rec, bytes);
}

void
LoraNet::SendDownAll(uint32_t rec, const std::vector<uint8_t>& bytes)
{
    Mac& bs = M(BS);
    for (int c : bs.children)
    {
        Fragments(bs, c, T_DOWN, BS, rec, bytes);
    }
}

void
LoraNet::OnRx(int id, Ptr<const Packet> p)
{
    ++m_st.rxOk;
    std::vector<uint8_t> b(p->GetSize());
    p->CopyData(b.data(), b.size());
    if (b.empty())
    {
        return;
    }
    Mac& m = M(id);
    R r{b};
    int type = r.U8();
    int src = Unwire(r.U16());
    if (Trace::On())
    {
        int dst = type == T_BEACON || b.size() < 5 ? -2 : Unwire(b[3] | (b[4] << 8));
        int64_t sq = type == T_BEACON ? b.at(3) : (b.size() >= 7 ? b[5] | (b[6] << 8) : Trace::NA);
        Trace::Row("lora", "rx", id, src, TypeName(type), sq, b.size(), "for_me=" + std::to_string(dst == id || dst == -2));
    }
    if (type == T_BEACON)
    {
        int hop = r.U8();
        if (id == BS)
        {
            return;
        }
        bool better = hop + 1 < m.hops;
        if (better || (hop + 1 == m.hops && src < m.parent))
        {
            m.parent = src;
            m.hops = hop + 1;
            Trace::Row("lora", "parent", id, src, "", m.hops, Trace::NA);
            if (better)
            {
                Simulator::Schedule(Seconds(Uniform(1.0, 20.0)), &LoraNet::Beacon, this, id);
            }
            for (const auto& [rec, bytes] : m.held)
            {
                Fragments(m, m.parent, T_DATA, id, rec, bytes);
            }
            m.held.clear();
        }
        return;
    }
    int dst = Unwire(r.U16());
    int seq = r.U16();
    if (dst != id)
    {
        return;
    }
    if (type == T_ACK)
    {
        if (m.waiting && !m.queue.empty() && m.queue.front().dst == src && m.queue.front().seq == seq)
        {
            m.timeout.Cancel();
            m.waiting = false;
            if (AckOwnBand())
            {
                m.phy->SetFrequency(m_c.freqHz);
            }
            m.queue.pop_front();
            if (!m.wake.IsPending())
            {
                m.wake = Simulator::ScheduleNow(&LoraNet::TrySend, this, id);
            }
        }
        return;
    }
    // a data or down frame for me: acknowledge it if the hourly budget allows
    double now = Simulator::Now().GetSeconds();
    double ackAir = AirTime(7).GetSeconds();
    bool ackOk = AckOwnBand() ? BudgetAt(m.ack, m_c.ackDuty, ackAir, 0.0, now) <= now
                              : BudgetAt(m.data, m_c.duty, ackAir, 0.0, now) <= now;
    if (ackOk && m.phy->GetState() == EndDeviceLoraPhy::State::STANDBY)
    {
        W a;
        a.U8(T_ACK);
        a.U16(Wire(id));
        a.U16(Wire(src));
        a.U16(seq);
        Transmit(m, a.b, "ack");
    }
    else
    {
        ++m_st.ackSkipped;
        Trace::Row("lora", "ack_skip", id, src, TypeName(type), seq, Trace::NA, ackOk ? "why=not_standby" : "why=budget");
    }
    if (!m.seen.insert({src, seq}).second)
    {
        return;  // a resend of a frame already taken
    }
    int origin = type == T_DATA ? Unwire(r.U16()) : BS;
    uint32_t rec = r.U32();
    int frag = r.U8(), nfrag = r.U8();
    std::vector<uint8_t> chunk(b.begin() + r.i, b.end());
    if (type == T_DATA)
    {
        m.children.insert(src);
        if (id == BS)
        {
            auto& slot = m.reasm[{origin, rec}];
            if (slot.empty())
            {
                slot.resize(nfrag);
            }
            if (frag < static_cast<int>(slot.size()) && slot[frag].empty())
            {
                slot[frag] = chunk.empty() ? std::vector<uint8_t>{} : chunk;
                bool all = std::all_of(slot.begin(), slot.end(), [](const auto& v) { return !v.empty(); });
                if (all && m_bsDeliver)
                {
                    std::vector<uint8_t> whole;
                    for (const auto& v : slot)
                    {
                        whole.insert(whole.end(), v.begin(), v.end());
                    }
                    Trace::Row("lora", "deliver", id, origin, "data", rec, whole.size());
                    m_bsDeliver(origin, rec, whole);
                }
            }
            return;
        }
        // relay toward the BS: the same fragment, my own sequence number
        W w;
        w.U8(T_DATA);
        w.U16(Wire(id));
        w.U16(Wire(m.parent));
        int s2 = m.seq++ & 0xffff;
        w.U16(s2);
        w.U16(Wire(origin));
        w.U32(rec);
        w.U8(frag);
        w.U8(nfrag);
        w.b.insert(w.b.end(), chunk.begin(), chunk.end());
        Enqueue(m, Out{w.b, m.parent, true, s2, 0, "data"});
        return;
    }
    // down: keep it, pass it to my children
    auto& slot = m.reasm[{BS, rec}];
    if (slot.empty())
    {
        slot.resize(nfrag);
    }
    if (frag < static_cast<int>(slot.size()) && slot[frag].empty())
    {
        slot[frag] = chunk;
        bool all = std::all_of(slot.begin(), slot.end(), [](const auto& v) { return !v.empty(); });
        if (all && m_chDeliver)
        {
            std::vector<uint8_t> whole;
            for (const auto& v : slot)
            {
                whole.insert(whole.end(), v.begin(), v.end());
            }
            Trace::Row("lora", "deliver", id, BS, "down", rec, whole.size());
            m_chDeliver(id, rec, whole);
        }
    }
    for (int c : m.children)
    {
        W w;
        w.U8(T_DOWN);
        w.U16(Wire(id));
        w.U16(Wire(c));
        int s2 = m.seq++ & 0xffff;
        w.U16(s2);
        w.U32(rec);
        w.U8(frag);
        w.U8(nfrag);
        w.b.insert(w.b.end(), chunk.begin(), chunk.end());
        Enqueue(m, Out{w.b, c, true, s2, 0, "down"});
    }
}

} // namespace wsnp0
} // namespace ns3
