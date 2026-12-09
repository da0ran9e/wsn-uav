#ifndef WSN_P0_CH_APP_H
#define WSN_P0_CH_APP_H

// The distributed CH choice (p0-ch-logic.h) run over the mesh in ns-3 (chatlog 496-497). Each cell's agent runs at its CL;
// the rounds of the common schedule start every RoundS seconds. A message goes along the cells of its route (adjacent cells,
// a tree of the clusters, or seed to seed over a border pair) node by node on the routes cell building made: inside a cell
// toward the CGW of the next cell (toward the CL in the last cell), across a CGW pair to the next cell. Frames are unicast
// with the MAC's acknowledgement and retries, and resent RetryCount more times after a random wait when the MAC gives up (at
// most 32 frames of a node in its MAC at once, the MAC's handles being one byte; the rest wait in order); a
// message longer than a frame goes in fragments, put together at the CL of the receiving cell. A message is handled at the
// first round that starts after it arrived; one that arrives after the round following its own is counted as late.

#include "p0-cells-app.h"
#include "p0-ch-logic.h"

#include "ns3/lr-wpan-mac-base.h"
#include "ns3/lr-wpan-net-device.h"

#include <deque>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <vector>

namespace ns3
{
namespace wsnp0
{

struct ChNetConfig
{
    double roundS{15.0};
    int retries{30};        ///< resends after the MAC gives up, after U(0, 0.05 x 2^min(k, 6)) s for the k-th
    int payload{100};
};

struct ChNetStats
{
    std::map<std::string, uint64_t> frames;  ///< "data", "resend"
    uint64_t fragsSent{0};
    uint64_t fragsDropped{0};    ///< gave up after every resend, or no route
    uint64_t droppedNoRoute{0};
    uint64_t rerouted{0};        ///< messages whose sender knew no valid path, sent on the shortest cell path
    uint64_t macFailures{0};     ///< frames the MAC gave up on (no ACK or no channel access); each is resent
    uint64_t falseAcks{0};       ///< frames the MAC confirmed that their receiver never got: the ACK of another link carried
                                 ///< the same 8-bit sequence number (802.15.4 ACKs have no address); the frame is lost
    uint64_t msgsSent{0};
    uint64_t msgsDelivered{0};
    uint64_t msgsLate{0};
    double maxDelayS{0};     ///< longest time from the start of a message's round to its arrival at the receiving CL
    std::vector<std::string> undelivered;  ///< messages not put together by the end: type, round, from cell, to cell
    std::string failed;      ///< the round where an agent met a state the schedule does not allow (late or lost messages)
    double endS{0};
};

class ChNet
{
  public:
    ChNet(const p0::ChInput& in,
          const p0::ChParams& p,
          const std::vector<CellsNet::NodeRoutes>& routes,
          const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
          const ChNetConfig& c,
          uint64_t seed);

    /** Schedule every round from now; returns the end time. */
    double Start();
    p0::ChResult Result() const;
    ChNetStats Stats() const;
    const p0::ChAgents& Agents() const
    {
        return m_ag;
    }

  private:
    struct Pending
    {
        int dst;
        std::vector<uint8_t> bytes;
        int tries;
    };

    void DoRound(size_t k);
    void SendMsg(const p0::ChMsg& m);
    void Forward(int node, const std::vector<uint8_t>& frame);
    void Unicast(int node, int dst, const std::vector<uint8_t>& frame, int tries);
    void Hand(int node, int dst, const std::vector<uint8_t>& frame, int tries);
    void OnReceive(int me, lrwpan::McpsDataIndicationParams params, Ptr<Packet> p);
    void OnConfirm(int me, lrwpan::McpsDataConfirmParams params);
    double Uniform(double lo, double hi);

    const p0::ChInput& m_in;
    p0::ChAgents m_ag;
    std::vector<std::pair<std::string, int>> m_sched;
    const std::vector<CellsNet::NodeRoutes>& m_routes;
    std::vector<Ptr<lrwpan::LrWpanNetDevice>> m_devs;
    ChNetConfig m_c;
    size_t m_round{0};
    std::map<p0::Hex, std::vector<p0::ChMsg>> m_next;
    std::map<std::pair<int, uint8_t>, Pending> m_pending;
    std::vector<uint8_t> m_handle;
    std::vector<int> m_inflight;                 ///< frames handed to a node's MAC and not confirmed yet
    std::vector<std::deque<Pending>> m_waiting;  ///< frames a node holds back while too many are in flight
    std::map<std::pair<p0::Hex, int>, std::pair<size_t, std::vector<std::vector<uint8_t>>>> m_reasm;  ///< (src, seq)
    std::map<std::pair<p0::Hex, int>, std::string> m_open;  ///< (src, seq) of messages sent and not put together yet
    std::set<std::tuple<int, int, int, int, int>> m_got;      ///< (receiver, src q, src r, seq, frag) of frames received
    std::map<p0::Hex, int> m_seq;
    double m_t0{0};
    uint64_t m_rng;
    ChNetStats m_st;
};

} // namespace wsnp0
} // namespace ns3

#endif
