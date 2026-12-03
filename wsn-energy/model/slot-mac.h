#ifndef WSN_ENERGY_SLOT_MAC_H
#define WSN_ENERGY_SLOT_MAC_H

#include "component-energy-model.h"
#include "radio-energy-model.h"

#include "ns3/event-id.h"
#include "ns3/lr-wpan-phy.h"
#include "ns3/object.h"
#include "ns3/spectrum-value.h"
#include "ns3/tag.h"

#include <cstdint>
#include <deque>
#include <functional>
#include <unordered_map>
#include <vector>

namespace ns3
{
namespace wsnenergy
{

/**
 * Timing and sizes of the scheduled MAC. Slot timing: the default TSCH timeslot template of IEEE 802.15.4 for 2.4 GHz
 * (10 ms slots), in microseconds.
 */
struct SlotParams
{
    double slotUs = 10000;
    double txOffsetUs = 2120;   // macTsTxOffset: a frame starts here in its slot
    double rxOffsetUs = 1020;   // macTsRxOffset: a receiver listens from here ...
    double rxWaitUs = 2200;     // macTsRxWait: ... for this long (the guard)
    double rxAckDelayUs = 800;  // macTsRxAckDelay: the sender listens for the ACK from here after its frame ...
    double ackWaitUs = 400;     // macTsAckWait: ... for this long
    double txAckDelayUs = 1000; // macTsTxAckDelay: the receiver sends the ACK here after the frame
    double rxTxUs = 192;        // macTsRxTx: radio turn-on before a frame
    double maxTxUs = 4256;      // macTsMaxTx: longest frame
    double maxAckUs = 2400;     // macTsMaxAck
    uint32_t frameLen = 6000;   // slots per slotframe (60 s)
    uint32_t maxRetries = 7;    // retransmissions after the first attempt (Contiki-NG TSCH default)
    uint32_t queueCap = 64;     // frames waiting for the parent
    uint16_t macOverheadBytes = 11; // data frame header and FCS (short addresses)
    uint16_t ackBytes = 12;     // enhanced ACK PSDU
    uint16_t ebBytes = 50;      // enhanced beacon PSDU (time sync, slotframe, the wake-up flag of a mission)
    double cpuTxS = 1.0e-3;     // MCU active per cell that sends (prepare, then handle the ACK)
    double cpuRxS = 0.6e-3;     // MCU active per cell that listens
    double cpuCheckS = 0.1e-3;  // MCU active per TX cell with nothing to send
    std::vector<uint8_t> hop;   // channel hopping: channel = 11 + hop[(ASN + channel offset) mod hop.size()]
};

/** What a TX/RX cell does. */
enum CellType : uint8_t
{
    CELL_TX_DATA = 0, // send the head of the queue to the parent
    CELL_RX_DATA = 1, // listen for a data frame of child `peer`
    CELL_TX_EB = 2,   // send an enhanced beacon to the children
    CELL_RX_EB = 3,   // listen for the parent's beacon
};

/** One cell of the slotframe as one device sees it. */
struct Cell
{
    uint32_t offset; // slot within the slotframe
    uint8_t choff;   // channel offset
    uint8_t type;    // CellType
    int32_t peer;    // parent (TX data, RX EB), child (RX data), -1 (TX EB)
};

/** A frame of record data as it waits in a queue and crosses the air. */
struct SlotFrame
{
    uint32_t origin = 0; // device that made the record
    uint32_t rec = 0;    // record number at the origin
    uint8_t frag = 0;    // fragment number
    uint8_t nfrag = 1;   // fragments of the record
    uint16_t payload = 0; // bytes of record data in this frame
    int64_t bornNs = 0;  // when the record was made
    uint32_t seq = 0;    // link sequence number (set at the first attempt)
    uint32_t tries = 0;  // attempts so far
    bool seqSet = false;
};

/** Frame header carried as a packet tag (the packet's size is the PSDU size). */
class SlotTag : public Tag
{
  public:
    enum Kind : uint8_t
    {
        DATA = 0,
        ACK = 1,
        EB = 2
    };

    static TypeId GetTypeId();
    TypeId GetInstanceTypeId() const override;
    uint32_t GetSerializedSize() const override;
    void Serialize(TagBuffer i) const override;
    void Deserialize(TagBuffer i) override;
    void Print(std::ostream& os) const override;

    uint8_t kind = DATA;
    uint32_t src = 0;
    uint32_t dst = 0;
    uint32_t seq = 0;
    SlotFrame frame;
};

/** Counters of one MAC since the last Reset(). */
struct SlotStats
{
    uint64_t txAttempt = 0;  // data frames sent (first attempts and retries)
    uint64_t txOk = 0;       // acknowledged
    uint64_t txNoAck = 0;    // attempts without an ACK
    uint64_t dropRetry = 0;  // frames given up after maxRetries
    uint64_t dropQueue = 0;  // frames refused by a full queue
    uint64_t rxData = 0;     // new data frames received for this device
    uint64_t rxDup = 0;      // duplicates (the ACK was lost)
    uint64_t ackSent = 0;
    uint64_t ebSent = 0;
    uint64_t ebHeard = 0;
    uint64_t ebMissed = 0;
    uint64_t rxIdle = 0;     // RX data cells in which nothing began
    uint64_t rxLost = 0;     // RX cells in which a frame began but none was delivered
    uint64_t overheard = 0;  // frames received that were not for this device's cell
    uint64_t txEmpty = 0;    // TX cells with nothing to send
    uint64_t cellsActive = 0;
    uint32_t queueMax = 0;
};

/** What the MAC needs from the scenario. */
struct SlotNet
{
    SlotParams P;
    std::vector<Ptr<SpectrumValue>> psd; // channel number (11..26) -> transmit PSD
    std::function<void(uint32_t self, const SlotFrame& f)> receive; // a new data frame for `self`
};

/**
 * A TSCH-like scheduled MAC (IEEE 802.15.4 TSCH, reduced) that drives one lr-wpan PHY through its SAP: every device keeps a
 * slotframe of cells given by the base station in phase 0 (when to send to its parent, when to listen to each child, when
 * to send or hear a beacon) and the radio is off outside its cells. Kept from TSCH: the default timeslot template, channel
 * hopping by channel offset, ACK and retransmission in the next cell to the same neighbour, enhanced beacons for time
 * keeping. Left out at this level: clock drift and guard adaptation, shared cells and their back-off, the join process, IEs
 * and security, keep-alives (the beacons stand for them). Records go to the parent only (a tree toward the AI node).
 */
class SlotMac : public Object
{
  public:
    static TypeId GetTypeId();

    void Setup(uint32_t id,
               int32_t parent,
               Ptr<lrwpan::LrWpanPhy> phy,
               Ptr<RadioEnergyModel> radio,
               Ptr<ComponentEnergyModel> cpu,
               int cpuActiveState,
               const SlotNet* net);
    void AddCell(const Cell& c);
    /** Start the schedule at the first of this device's cells at or after `asn`. */
    void Start(uint64_t asn);
    /** Queue a frame for the parent; false if the queue is full. */
    bool Enqueue(const SlotFrame& f);

    uint32_t GetId() const;
    int32_t GetParent() const;
    size_t GetQueueLength() const;
    size_t GetNCells() const;
    uint32_t GetConflicts() const;
    const SlotStats& GetStats() const;
    void ResetStats();

  private:
    enum Phase
    {
        IDLE,
        TX_SENDING,   // data frame on the air
        TX_ACK_WAIT,  // waiting for its ACK
        EB_SENDING,   // beacon on the air
        RX_LISTEN,    // listening for a data frame or a beacon
        RX_ACKING     // sending an ACK
    };

    void SlotStart();
    void Tune(uint8_t channel);
    uint8_t ChannelOf(uint64_t asn, uint8_t choff) const;
    void TurnOff();
    void Send(uint8_t kind, uint32_t dst, uint32_t seq, uint16_t bytes, const SlotFrame* f);
    void AckWaitEnd(uint64_t epoch);
    void AckDeadline(uint64_t epoch);
    void GuardEnd(uint64_t epoch);
    void RxDeadline(uint64_t epoch);
    void TxFailed();
    void PdDataConfirm(lrwpan::PhyEnumeration status);
    void PdDataIndication(uint32_t size, Ptr<Packet> p, uint8_t lqi);
    void OnTrx(lrwpan::PhyEnumeration to);

    uint32_t m_id = 0;
    int32_t m_parent = -1;
    Ptr<lrwpan::LrWpanPhy> m_phy;
    Ptr<RadioEnergyModel> m_radio;
    Ptr<ComponentEnergyModel> m_cpu;
    int m_cpuActive = 1;
    const SlotNet* m_net = nullptr;

    std::vector<Cell> m_cells; // sorted by offset after Start()
    uint32_t m_conflicts = 0;
    size_t m_ci = 0;     // next cell
    uint64_t m_asn = 0;  // its ASN
    uint64_t m_epoch = 0;
    uint64_t m_curAsn = 0;
    Cell m_cur{};
    Phase m_phase = IDLE;
    lrwpan::PhyEnumeration m_trx = lrwpan::IEEE_802_15_4_PHY_TRX_OFF;
    int m_channel = -1;
    bool m_rxBegan = false; // a frame began in the current RX cell

    std::deque<SlotFrame> m_queue;
    uint32_t m_seq = 0;
    std::unordered_map<uint32_t, uint32_t> m_lastSeq; // child -> last data seq delivered
    SlotStats m_stats;
};

} // namespace wsnenergy
} // namespace ns3

#endif
