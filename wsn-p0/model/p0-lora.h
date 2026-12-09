#ifndef WSN_P0_LORA_H
#define WSN_P0_LORA_H

// LoRa between the CHs and the BS in phase 0 (chatlog 475-477, 496-497): multi-hop LoRa through the CHs, no extra gateway.
// The PHY, the channel and the interference (with capture) are the lorawan module's (signetlabdei, SimpleEndDeviceLoraPhy,
// LoraChannel, LoraInterferenceHelper); the MAC here is a point-to-point one written for the CHs, the module's code is not
// changed:
//   tree     the BS broadcasts a beacon with hop 0 a few times; a CH that hears a beacon of hop h takes its sender as parent
//            when h + 1 is fewer hops than it has (on equal hops, the lower node id), and broadcasts its own beacon soon after;
//   up       a record (a cell table, a cluster header) is cut into frames that go parent by parent to the BS; each frame is
//            acknowledged by the next hop and sent again after a growing random wait when no ACK comes; after a series of
//            `retries` resends without an ACK the sender waits longer (seriesWaitS) and starts a new series, a frame is never
//            dropped; a CH without a parent yet keeps its records until a beacon gives it one;
//   down     the BS sends a record to its children, each CH to its children (those it relayed frames for), with ACKs;
//   duty     a node sends at most duty x 3600 s on air in any hour (EU868, 1 % sub-band, as ETSI EN 300 220 counts it),
//            ACKs included; data and beacons leave a tenth of that budget for ACKs and wait at least minGapS between frames;
//            a node whose budget does not allow an ACK stays silent and the sender tries again;
//   bands    (chatlog 502) all frames on one band, the 1 % sub-band g1 (868.1 MHz) or the 10 % sub-band g3 (869.525 MHz, the
//            only 125 kHz channel of 869.4-869.65 MHz), or data and beacons on g1 with ACKs on g3: then each band has its
//            own hourly budget, data leave nothing for ACKs, and a sender listens on the ACK band from its frame until the
//            ACK or the timeout (frames of its children sent meanwhile are lost and resent). The transmit power stays
//            txPowerDbm on every band (g3 would allow 27 dBm and a longer range), so the links are the same.
// LoraRangeLoss gives the links of p0_axis.py step 1: a pair hears each other when their distance is within the smaller of
// their ranges (a high node and the BS 5 km, a node near the ground 1.5 km), as a received power just above the receiver's
// sensitivity at that distance, falling with distance beyond it (exponent 3.5).

#include "ns3/lora-channel.h"
#include "ns3/lora-phy.h"
#include "ns3/mobility-model.h"
#include "ns3/propagation-loss-model.h"
#include "ns3/simple-end-device-lora-phy.h"

#include <deque>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace ns3
{
namespace wsnp0
{

using lorawan::EndDeviceLoraPhy;
using lorawan::LoraChannel;
using lorawan::LoraPhy;
using lorawan::LoraTxParameters;
using lorawan::SimpleEndDeviceLoraPhy;

class LoraRangeLoss : public PropagationLossModel
{
  public:
    static TypeId GetTypeId();
    LoraRangeLoss();
    void SetRange(Ptr<MobilityModel> m, double rangeM);

  private:
    double DoCalcRxPower(double txPowerDbm, Ptr<MobilityModel> a, Ptr<MobilityModel> b) const override;
    int64_t DoAssignStreams(int64_t stream) override;

    std::map<const MobilityModel*, double> m_range;
    double m_refTxDbm{14.0};
    double m_sensDbm{-124.0};  ///< SF7 of EndDeviceLoraPhy
    double m_marginDb{0.1};
    double m_exponent{3.5};
};

struct LoraConfig
{
    double rangeGroundM{1500};
    double rangeHighM{5000};
    double txPowerDbm{14};
    uint32_t freqHz{868100000};
    int sf{7};
    double duty{0.01};
    int maxFrame{222};      ///< bytes of a LoRa frame (MAC payload at SF7 in EU868)
    uint32_t ackFreqHz{0};  ///< 0: ACKs on freqHz; else the band of the ACKs
    double ackDuty{0.1};    ///< duty of the ACK band when it is another one
    int retries{12};        ///< resends of a frame in one series; a frame is never dropped (see seriesWaitS)
    double seriesWaitS{60}; ///< after a series of resends without an ACK, a wait of U(1, 2) x this before the next series
    double ackWaitS{0.4};   ///< after the frame's end, how long a sender waits for the ACK
    int bsBeacons{3};
    double beaconGapS{120};
    double ackReserve{0.1};  ///< share of the hourly budget data and beacons leave for ACKs
    double minGapS{1.0};     ///< between two data frames of a node
};

struct LoraStats
{
    std::map<std::string, uint64_t> frames;  ///< sent, by type
    std::map<std::string, uint64_t> bytes;
    uint64_t retries{0};
    uint64_t series{0};        ///< series of resends that all went without an ACK (the frame waits, then a new series)
    uint64_t held{0};          ///< records a CH held back until the beacons gave it a parent
    uint64_t ackSkipped{0};    ///< ACKs not sent because the duty cycle forbade it
    uint64_t rxOk{0};
    uint64_t rxLost{0};        ///< receptions destroyed by interference
    std::map<int, double> airS;  ///< time on air per node (-1 the BS)
    std::map<int, uint64_t> framesOf;  ///< frames sent per node
};

class LoraNet
{
  public:
    struct Node
    {
        int id;
        double x;
        double y;
        bool high;
    };

    static const int BS = -1;

    LoraNet(const std::vector<Node>& chs, double bsX, double bsY, const LoraConfig& c, uint64_t seed);

    /** Beacons from the BS now; the tree is whatever the beacons made after windowS. */
    void BuildTree(double windowS);
    int Parent(int node) const;
    int Hops(int node) const;

    /** A record from CH `from` to the BS; at the BS, deliver(origin, rec, bytes). */
    void SendUp(int from, uint32_t rec, const std::vector<uint8_t>& bytes);
    void SetBsDeliver(std::function<void(int, uint32_t, const std::vector<uint8_t>&)> d)
    {
        m_bsDeliver = d;
    }

    /** A record from the BS to every CH down the tree; at each CH, deliver(ch, rec, bytes). */
    void SendDownAll(uint32_t rec, const std::vector<uint8_t>& bytes);
    void SetChDeliver(std::function<void(int, uint32_t, const std::vector<uint8_t>&)> d)
    {
        m_chDeliver = d;
    }

    const LoraStats& Stats() const
    {
        return m_st;
    }

    /** Frames waiting anywhere (queues and unacknowledged). */
    size_t Backlog() const;

  private:
    struct Out
    {
        std::vector<uint8_t> bytes;
        int dst;       ///< node, BS, or -2 for broadcast
        bool ack;
        int seq;
        int tries{0};
        std::string type;
    };

    struct Band
    {
        std::deque<std::pair<double, double>> log;  ///< (start, time on air) of the frames of the last hour
        double used{0};
    };

    struct Mac
    {
        int id;
        Ptr<SimpleEndDeviceLoraPhy> phy;
        Ptr<MobilityModel> mob;
        std::deque<Out> queue;
        bool waiting{false};
        EventId timeout;
        EventId wake;
        double freeAt{0};                       ///< end of the last frame plus minGapS
        Band data;                              ///< the band of data and beacons (and of ACKs when ackFreqHz is 0)
        Band ack;                               ///< the ACK band when it is another one
        int seq{0};
        int parent{-3};
        int hops{1000};
        std::set<int> children;
        std::vector<std::pair<uint32_t, std::vector<uint8_t>>> held;  ///< records waiting for a parent
        std::set<std::pair<int, int>> seen;  ///< (sender, seq) of data frames taken
        std::map<std::pair<int, uint32_t>, std::vector<std::vector<uint8_t>>> reasm;  ///< (origin, rec) -> fragments
    };

    Mac& M(int id);
    void Enqueue(Mac& m, Out o);
    void TrySend(int id);
    void Transmit(Mac& m, const std::vector<uint8_t>& bytes, const std::string& type);
    void OnRx(int id, Ptr<const Packet> p);
    void OnTimeout(int id);
    void Beacon(int id);
    void Fragments(Mac& m, int dst, uint8_t type, int origin, uint32_t rec, const std::vector<uint8_t>& bytes);
    double Uniform(double lo, double hi);
    Time AirTime(size_t bytes) const;
    double Used(Band& b, double now);
    /** When the hourly budget `duty` of a band first allows a frame of `air` s keeping `reserve` s free (now if it does). */
    double BudgetAt(Band& b, double duty, double air, double reserve, double now);
    bool AckOwnBand() const
    {
        return m_c.ackFreqHz != 0 && m_c.ackFreqHz != m_c.freqHz;
    }

    LoraConfig m_c;
    Ptr<LoraChannel> m_channel;
    Ptr<LoraRangeLoss> m_loss;
    std::map<int, Mac> m_macs;
    uint64_t m_rng;
    LoraStats m_st;
    std::function<void(int, uint32_t, const std::vector<uint8_t>&)> m_bsDeliver;
    std::function<void(int, uint32_t, const std::vector<uint8_t>&)> m_chDeliver;
};

} // namespace wsnp0
} // namespace ns3

#endif
