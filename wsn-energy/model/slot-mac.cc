#include "slot-mac.h"

#include "ns3/abort.h"
#include "ns3/packet.h"
#include "ns3/simulator.h"

#include <algorithm>
#include <cmath>

namespace ns3
{
namespace wsnenergy
{

NS_OBJECT_ENSURE_REGISTERED(SlotTag);
NS_OBJECT_ENSURE_REGISTERED(SlotMac);

namespace
{
Time
Us(double us)
{
    return NanoSeconds((int64_t)std::llround(us * 1000.0));
}

// Which cell wins when a device has two at the same slot (the base station's schedule should give none).
int
Priority(uint8_t type)
{
    switch (type)
    {
    case CELL_RX_EB:
        return 0;
    case CELL_TX_EB:
        return 1;
    case CELL_RX_DATA:
        return 2;
    default:
        return 3;
    }
}
} // namespace

// ---- SlotTag ----------------------------------------------------------------------------------------------------------

TypeId
SlotTag::GetTypeId()
{
    static TypeId tid = TypeId("ns3::wsnenergy::SlotTag")
                            .SetParent<Tag>()
                            .SetGroupName("WsnEnergy")
                            .AddConstructor<SlotTag>();
    return tid;
}

TypeId
SlotTag::GetInstanceTypeId() const
{
    return GetTypeId();
}

uint32_t
SlotTag::GetSerializedSize() const
{
    return 1 + 4 + 4 + 4 + 4 + 4 + 1 + 1 + 2 + 8;
}

void
SlotTag::Serialize(TagBuffer i) const
{
    i.WriteU8(kind);
    i.WriteU32(src);
    i.WriteU32(dst);
    i.WriteU32(seq);
    i.WriteU32(frame.origin);
    i.WriteU32(frame.rec);
    i.WriteU8(frame.frag);
    i.WriteU8(frame.nfrag);
    i.WriteU16(frame.payload);
    i.WriteU64((uint64_t)frame.bornNs);
}

void
SlotTag::Deserialize(TagBuffer i)
{
    kind = i.ReadU8();
    src = i.ReadU32();
    dst = i.ReadU32();
    seq = i.ReadU32();
    frame.origin = i.ReadU32();
    frame.rec = i.ReadU32();
    frame.frag = i.ReadU8();
    frame.nfrag = i.ReadU8();
    frame.payload = i.ReadU16();
    frame.bornNs = (int64_t)i.ReadU64();
}

void
SlotTag::Print(std::ostream& os) const
{
    os << "kind=" << (int)kind << " src=" << src << " dst=" << dst << " seq=" << seq << " origin=" << frame.origin
       << " rec=" << frame.rec << " frag=" << (int)frame.frag << "/" << (int)frame.nfrag;
}

// ---- SlotMac ----------------------------------------------------------------------------------------------------------

TypeId
SlotMac::GetTypeId()
{
    static TypeId tid = TypeId("ns3::wsnenergy::SlotMac")
                            .SetParent<Object>()
                            .SetGroupName("WsnEnergy")
                            .AddConstructor<SlotMac>();
    return tid;
}

void
SlotMac::Setup(uint32_t id,
               int32_t parent,
               Ptr<lrwpan::LrWpanPhy> phy,
               Ptr<RadioEnergyModel> radio,
               Ptr<ComponentEnergyModel> cpu,
               int cpuActiveState,
               const SlotNet* net)
{
    m_id = id;
    m_parent = parent;
    m_phy = phy;
    m_radio = radio;
    m_cpu = cpu;
    m_cpuActive = cpuActiveState;
    m_net = net;
    m_phy->SetPdDataConfirmCallback(MakeCallback(&SlotMac::PdDataConfirm, this));
    m_phy->SetPdDataIndicationCallback(MakeCallback(&SlotMac::PdDataIndication, this));
    m_phy->TraceConnectWithoutContext(
        "TrxStateValue",
        Callback<void, lrwpan::PhyEnumeration, lrwpan::PhyEnumeration>(
            [this](lrwpan::PhyEnumeration, lrwpan::PhyEnumeration to) { OnTrx(to); }));
}

void
SlotMac::AddCell(const Cell& c)
{
    m_cells.push_back(c);
}

void
SlotMac::Start(uint64_t asn)
{
    if (m_cells.empty())
    {
        return;
    }
    const uint32_t L = m_net->P.frameLen;
    std::stable_sort(m_cells.begin(), m_cells.end(), [](const Cell& a, const Cell& b) {
        return a.offset != b.offset ? a.offset < b.offset : Priority(a.type) < Priority(b.type);
    });
    std::vector<Cell> kept;
    for (const Cell& c : m_cells)
    {
        NS_ABORT_MSG_IF(c.offset >= L, "cell offset beyond the slotframe");
        if (!kept.empty() && kept.back().offset == c.offset)
        {
            ++m_conflicts;
            continue;
        }
        kept.push_back(c);
    }
    m_cells.swap(kept);
    uint64_t cycle = asn / L;
    const uint32_t off = asn % L;
    m_ci = std::lower_bound(m_cells.begin(),
                            m_cells.end(),
                            off,
                            [](const Cell& c, uint32_t o) { return c.offset < o; }) -
           m_cells.begin();
    if (m_ci == m_cells.size())
    {
        m_ci = 0;
        ++cycle;
    }
    m_asn = cycle * L + m_cells[m_ci].offset;
    const Time at = Us(m_net->P.slotUs * (double)m_asn);
    Simulator::Schedule(at - Simulator::Now(), &SlotMac::SlotStart, this);
}

bool
SlotMac::Enqueue(const SlotFrame& f)
{
    if (m_queue.size() >= m_net->P.queueCap)
    {
        ++m_stats.dropQueue;
        return false;
    }
    m_queue.push_back(f);
    m_stats.queueMax = std::max<uint32_t>(m_stats.queueMax, m_queue.size());
    return true;
}

uint8_t
SlotMac::ChannelOf(uint64_t asn, uint8_t choff) const
{
    const std::vector<uint8_t>& hop = m_net->P.hop;
    if (hop.empty())
    {
        return 11 + choff % 16;
    }
    return 11 + hop[(asn + choff) % hop.size()];
}

void
SlotMac::Tune(uint8_t channel)
{
    if (m_channel == channel)
    {
        return;
    }
    Ptr<lrwpan::PhyPibAttributes> pib = Create<lrwpan::PhyPibAttributes>();
    pib->phyCurrentChannel = channel;
    m_phy->PlmeSetAttributeRequest(lrwpan::PhyPibAttributeIdentifier::phyCurrentChannel, pib);
    m_phy->SetTxPowerSpectralDensity(m_net->psd.at(channel));
    m_channel = channel;
}

void
SlotMac::TurnOff()
{
    m_phy->PlmeSetTRXStateRequest(lrwpan::IEEE_802_15_4_PHY_TRX_OFF);
}

void
SlotMac::Send(uint8_t kind, uint32_t dst, uint32_t seq, uint16_t bytes, const SlotFrame* f)
{
    Ptr<Packet> p = Create<Packet>(bytes);
    SlotTag t;
    t.kind = kind;
    t.src = m_id;
    t.dst = dst;
    t.seq = seq;
    if (f)
    {
        t.frame = *f;
    }
    p->AddPacketTag(t);
    m_phy->PdDataRequest(bytes, p);
}

void
SlotMac::SlotStart()
{
    const SlotParams& P = m_net->P;
    const uint32_t L = P.frameLen;
    m_cur = m_cells[m_ci];
    m_curAsn = m_asn;
    // the next cell of this device, at least one slot later
    uint64_t cycle = m_curAsn / L;
    if (++m_ci == m_cells.size())
    {
        m_ci = 0;
        ++cycle;
    }
    m_asn = cycle * L + m_cells[m_ci].offset;
    Simulator::Schedule(Us(P.slotUs * (double)(m_asn - m_curAsn)), &SlotMac::SlotStart, this);

    const uint64_t ep = ++m_epoch;
    if (m_phase != IDLE) // the previous cell did not end (it cannot outlast its slot with the template's timing)
    {
        m_phy->PlmeSetTRXStateRequest(lrwpan::IEEE_802_15_4_PHY_FORCE_TRX_OFF);
        m_phase = IDLE;
    }
    const uint8_t ch = ChannelOf(m_curAsn, m_cur.choff);
    switch (m_cur.type)
    {
    case CELL_TX_DATA:
        if (m_queue.empty())
        {
            ++m_stats.txEmpty;
            m_cpu->Pulse(m_cpuActive, Seconds(P.cpuCheckS));
            return;
        }
        [[fallthrough]];
    case CELL_TX_EB: {
        ++m_stats.cellsActive;
        m_cpu->Pulse(m_cpuActive, Seconds(P.cpuTxS));
        // the transmitter goes on macTsRxTx before the frame (lr-wpan: TRX_OFF -> TX_ON at once, charged as TX_ON)
        Simulator::Schedule(Us(P.txOffsetUs - P.rxTxUs), [this, ep, ch]() {
            if (ep != m_epoch)
            {
                return;
            }
            Tune(ch);
            m_phy->PlmeSetTRXStateRequest(lrwpan::IEEE_802_15_4_PHY_TX_ON);
        });
        Simulator::Schedule(Us(P.txOffsetUs), [this, ep]() {
            if (ep != m_epoch)
            {
                return;
            }
            const SlotParams& P = m_net->P;
            if (m_cur.type == CELL_TX_EB)
            {
                m_phase = EB_SENDING;
                Send(SlotTag::EB, 0xffffffff, 0, P.ebBytes, nullptr);
                return;
            }
            if (m_queue.empty())
            {
                TurnOff();
                return;
            }
            SlotFrame& f = m_queue.front();
            if (!f.seqSet)
            {
                f.seq = ++m_seq;
                f.seqSet = true;
            }
            ++f.tries;
            ++m_stats.txAttempt;
            m_phase = TX_SENDING;
            Send(SlotTag::DATA, (uint32_t)m_cur.peer, f.seq, P.macOverheadBytes + f.payload, &f);
        });
        break;
    }
    case CELL_RX_DATA:
    case CELL_RX_EB: {
        ++m_stats.cellsActive;
        m_cpu->Pulse(m_cpuActive, Seconds(P.cpuRxS));
        m_rxBegan = false;
        Simulator::Schedule(Us(P.rxOffsetUs - P.rxTxUs), [this, ep, ch]() {
            if (ep != m_epoch)
            {
                return;
            }
            Tune(ch);
            m_radio->Starting();
            m_phy->PlmeSetTRXStateRequest(lrwpan::IEEE_802_15_4_PHY_RX_ON);
            m_phase = RX_LISTEN;
        });
        Simulator::Schedule(Us(P.rxOffsetUs + P.rxWaitUs), &SlotMac::GuardEnd, this, ep);
        Simulator::Schedule(Us(P.rxOffsetUs + P.rxWaitUs + P.maxTxUs + 100), &SlotMac::RxDeadline, this, ep);
        break;
    }
    default:
        break;
    }
}

void
SlotMac::TxFailed()
{
    if (m_queue.empty())
    {
        return;
    }
    if (m_queue.front().tries > m_net->P.maxRetries)
    {
        m_queue.pop_front();
        ++m_stats.dropRetry;
    }
}

void
SlotMac::PdDataConfirm(lrwpan::PhyEnumeration status)
{
    const SlotParams& P = m_net->P;
    const uint64_t ep = m_epoch;
    const bool ok = status == lrwpan::IEEE_802_15_4_PHY_SUCCESS;
    switch (m_phase)
    {
    case TX_SENDING:
        TurnOff(); // applied by lr-wpan as soon as the frame has left (the confirm comes while still BUSY_TX)
        if (!ok)
        {
            ++m_stats.txNoAck;
            TxFailed();
            m_phase = IDLE;
            return;
        }
        m_phase = TX_ACK_WAIT;
        Simulator::Schedule(Us(P.rxAckDelayUs - P.rxTxUs), [this, ep]() {
            if (ep != m_epoch || m_phase != TX_ACK_WAIT)
            {
                return;
            }
            m_radio->Starting();
            m_phy->PlmeSetTRXStateRequest(lrwpan::IEEE_802_15_4_PHY_RX_ON);
        });
        Simulator::Schedule(Us(P.rxAckDelayUs + P.ackWaitUs), &SlotMac::AckWaitEnd, this, ep);
        Simulator::Schedule(Us(P.rxAckDelayUs + P.maxAckUs), &SlotMac::AckDeadline, this, ep);
        break;
    case EB_SENDING:
        TurnOff();
        m_phase = IDLE;
        if (ok)
        {
            ++m_stats.ebSent;
        }
        break;
    case RX_ACKING:
        TurnOff();
        m_phase = IDLE;
        if (ok)
        {
            ++m_stats.ackSent;
        }
        break;
    default:
        break;
    }
}

void
SlotMac::AckWaitEnd(uint64_t epoch)
{
    if (epoch != m_epoch || m_phase != TX_ACK_WAIT)
    {
        return;
    }
    if (m_trx == lrwpan::IEEE_802_15_4_PHY_BUSY_RX)
    {
        return; // something is being received: wait for it or for the deadline
    }
    TurnOff();
    ++m_stats.txNoAck;
    TxFailed();
    m_phase = IDLE;
}

void
SlotMac::AckDeadline(uint64_t epoch)
{
    if (epoch != m_epoch || m_phase != TX_ACK_WAIT)
    {
        return;
    }
    TurnOff();
    ++m_stats.txNoAck;
    TxFailed();
    m_phase = IDLE;
}

void
SlotMac::GuardEnd(uint64_t epoch)
{
    if (epoch != m_epoch || m_phase != RX_LISTEN)
    {
        return;
    }
    if (m_rxBegan || m_trx == lrwpan::IEEE_802_15_4_PHY_BUSY_RX)
    {
        return; // a frame began: wait for it or for the deadline
    }
    TurnOff();
    m_phase = IDLE;
    if (m_cur.type == CELL_RX_EB)
    {
        ++m_stats.ebMissed;
    }
    else
    {
        ++m_stats.rxIdle;
    }
}

void
SlotMac::RxDeadline(uint64_t epoch)
{
    if (epoch != m_epoch || m_phase != RX_LISTEN)
    {
        return;
    }
    TurnOff();
    m_phase = IDLE;
    if (m_cur.type == CELL_RX_EB)
    {
        ++m_stats.ebMissed;
    }
    else
    {
        ++m_stats.rxLost;
    }
}

void
SlotMac::PdDataIndication(uint32_t, Ptr<Packet> p, uint8_t)
{
    SlotTag t;
    if (!p->PeekPacketTag(t))
    {
        return;
    }
    const SlotParams& P = m_net->P;
    const uint64_t ep = m_epoch;
    if (m_phase == TX_ACK_WAIT)
    {
        if (t.kind == SlotTag::ACK && t.dst == m_id && !m_queue.empty() && m_queue.front().seqSet &&
            t.seq == m_queue.front().seq)
        {
            m_queue.pop_front();
            ++m_stats.txOk;
            TurnOff();
            m_phase = IDLE;
        }
        else
        {
            ++m_stats.overheard;
        }
        return;
    }
    if (m_phase != RX_LISTEN)
    {
        ++m_stats.overheard;
        return;
    }
    if (m_cur.type == CELL_RX_DATA && t.kind == SlotTag::DATA && t.dst == m_id && (int32_t)t.src == m_cur.peer)
    {
        TurnOff();
        m_phase = RX_ACKING;
        const uint32_t src = t.src;
        const uint32_t seq = t.seq;
        Simulator::Schedule(Us(P.txAckDelayUs - P.rxTxUs), [this, ep]() {
            if (ep != m_epoch || m_phase != RX_ACKING)
            {
                return;
            }
            m_phy->PlmeSetTRXStateRequest(lrwpan::IEEE_802_15_4_PHY_TX_ON);
        });
        Simulator::Schedule(Us(P.txAckDelayUs), [this, ep, src, seq]() {
            if (ep != m_epoch || m_phase != RX_ACKING)
            {
                return;
            }
            Send(SlotTag::ACK, src, seq, m_net->P.ackBytes, nullptr);
        });
        auto it = m_lastSeq.find(src);
        if (it != m_lastSeq.end() && it->second == seq)
        {
            ++m_stats.rxDup;
        }
        else
        {
            m_lastSeq[src] = seq;
            ++m_stats.rxData;
            if (m_net->receive)
            {
                m_net->receive(m_id, t.frame);
            }
        }
        return;
    }
    if (m_cur.type == CELL_RX_EB && t.kind == SlotTag::EB && (int32_t)t.src == m_cur.peer)
    {
        TurnOff();
        m_phase = IDLE;
        ++m_stats.ebHeard;
        return;
    }
    // a frame of another link in this cell's slot and channel: the expected one is lost
    ++m_stats.overheard;
    TurnOff();
    m_phase = IDLE;
    if (m_cur.type == CELL_RX_EB)
    {
        ++m_stats.ebMissed;
    }
    else
    {
        ++m_stats.rxLost;
    }
}

void
SlotMac::OnTrx(lrwpan::PhyEnumeration to)
{
    m_trx = to;
    if (m_phase == RX_LISTEN && to == lrwpan::IEEE_802_15_4_PHY_BUSY_RX)
    {
        m_rxBegan = true;
    }
}

uint32_t
SlotMac::GetId() const
{
    return m_id;
}

int32_t
SlotMac::GetParent() const
{
    return m_parent;
}

size_t
SlotMac::GetQueueLength() const
{
    return m_queue.size();
}

size_t
SlotMac::GetNCells() const
{
    return m_cells.size();
}

uint32_t
SlotMac::GetConflicts() const
{
    return m_conflicts;
}

const SlotStats&
SlotMac::GetStats() const
{
    return m_stats;
}

void
SlotMac::ResetStats()
{
    m_stats = SlotStats();
    m_stats.queueMax = m_queue.size();
}

} // namespace wsnenergy
} // namespace ns3
