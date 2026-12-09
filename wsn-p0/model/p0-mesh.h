#ifndef WSN_P0_MESH_H
#define WSN_P0_MESH_H

// Messages over the 802.15.4 mesh along a path of cells (chatlog 496-497), for the reports and the results of phase 0: a
// message starts at a node, goes node by node on the routes cell building made (inside a cell toward the CGW of the next
// cell of the path, across a CGW pair to the next cell) and ends at a target node of the last cell (on the routes toward
// it, else at the CL). Frames are unicast with the MAC's acknowledgement and retries and resent after a growing random wait
// when the MAC gives up; a message longer than a frame goes in fragments, put together at the target. Only the routing
// tables each node holds are used, plus the path the sender puts in the header. A relay passes each frame once (the MAC
// sends a frame again when its ACK is lost, and the receiver already had it; chatlog 502).
// End-to-end acknowledgement (chatlog 502): the node that puts a message together sends a small ACK back along the reversed
// path to the sender, which resends the whole message when no ACK came after e2eTimeoutS (doubling, at most 60 s, at most
// e2eRetries times): an 802.15.4 ACK carries only the frame's sequence number, so an ACK of another link can confirm a lost
// frame. A frame carries its copy number so that relays pass the resends; a copy of a message already put together is
// acknowledged again (at most once a second) but not delivered again.

#include "p0-cells-app.h"

#include "ns3/event-id.h"
#include "ns3/lr-wpan-mac-base.h"
#include "ns3/lr-wpan-net-device.h"

#include <deque>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <vector>

namespace ns3
{
namespace wsnp0
{

struct MeshStats
{
    uint64_t msgsSent{0};
    uint64_t msgsDelivered{0};
    uint64_t fragsSent{0};
    uint64_t framesData{0};
    uint64_t framesResent{0};
    uint64_t bytesSent{0};       ///< frame payloads, resends included
    uint64_t droppedNoRoute{0};
    uint64_t droppedRetries{0};
    uint64_t falseAcks{0};       ///< frames the MAC confirmed that their receiver never got (an ACK of another link)
    uint64_t unmatchedConfirms{0};  ///< MAC confirms of no frame of the mesh (a frame of an earlier stage)
    uint64_t atClNotTarget{0};   ///< messages for a node the destination cell's routes did not reach, taken by its CL
    uint64_t dupDropped{0};      ///< copies of a frame a relay had passed already (MAC resends whose ACK was lost)
    uint64_t e2eAcksSent{0};     ///< end-to-end ACKs sent, first ones and repeats
    uint64_t e2eAcked{0};        ///< messages whose sender got the ACK
    uint64_t e2eRetx{0};         ///< whole-message resends
    uint64_t e2eGaveUp{0};       ///< messages the sender stopped resending without an ACK
    double maxDelayS{0};
};

class MeshNet
{
  public:
    /** kind: what the message is, given back on delivery; at: the node it reached; src: the first cell of its path. */
    using Deliver = std::function<void(uint8_t kind, p0::Hex src, int at, const std::vector<uint8_t>& bytes)>;

    MeshNet(const std::vector<CellsNet::NodeRoutes>& routes,
            const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
            int payload,
            int retries,
            uint64_t seed,
            bool e2e = true,
            double e2eTimeoutS = 10.0,
            int e2eRetries = 20);

    void SetDeliver(Deliver d)
    {
        m_deliver = d;
    }

    /** Send bytes from node `from` along the cell path (path.front() is from's cell) to node `target` of path.back(). */
    void Send(int from, const std::vector<p0::Hex>& path, int target, uint8_t kind, const std::vector<uint8_t>& bytes);

    const MeshStats& Stats() const
    {
        return m_st;
    }

  private:
    struct Pending
    {
        int dst;
        std::vector<uint8_t> bytes;
        int tries;
    };

    struct Wait
    {
        std::vector<std::vector<uint8_t>> frames;
        int tries{0};
        double timeoutS{0};
        EventId timer;
    };

    void Forward(int node, const std::vector<uint8_t>& frame);
    void SendAck(int v, int from, int seq, std::vector<p0::Hex> path);
    void E2eTimeout(int from, int seq);
    void Unicast(int node, int dst, const std::vector<uint8_t>& frame, int tries);
    void Hand(int node, int dst, const std::vector<uint8_t>& frame, int tries);
    void OnReceive(int me, lrwpan::McpsDataIndicationParams params, Ptr<Packet> p);
    void OnConfirm(int me, lrwpan::McpsDataConfirmParams params);
    double Uniform(double lo, double hi);

    const std::vector<CellsNet::NodeRoutes>& m_routes;
    std::vector<Ptr<lrwpan::LrWpanNetDevice>> m_devs;
    int m_payload;
    int m_retries;
    uint64_t m_rng;
    Deliver m_deliver;
    std::vector<uint8_t> m_handle;
    std::map<std::pair<int, uint8_t>, Pending> m_pending;
    bool m_e2e;
    double m_e2eTimeoutS;
    int m_e2eRetries;
    std::set<std::tuple<int, int, int, int, int>> m_got;  ///< (receiver, kind, origin node, seq, frag) of frames received
    std::set<std::tuple<int, int, int, int, int, int, int>> m_fwd;  ///< (node, kind, origin, seq, frag, target, copy) passed on
    std::map<std::pair<int, int>, Wait> m_wait;      ///< (from, seq) of messages waiting for their end-to-end ACK
    std::map<std::pair<int, int>, double> m_lastAck; ///< when the receiver last acknowledged a message
    std::map<std::pair<int, int>, int> m_ackCopies;  ///< ACKs sent per message
    std::map<std::tuple<int, int, int>, std::pair<size_t, std::vector<std::vector<uint8_t>>>> m_reasm;  ///< (from, seq, target)
    std::map<std::pair<int, int>, double> m_sentAt;  ///< (from, seq) -> time
    std::map<int, int> m_seq;
    std::vector<int> m_inflight;                     ///< frames handed to a node's MAC and not confirmed yet
    std::vector<std::deque<Pending>> m_waiting;      ///< frames a node holds back while too many are in flight
    MeshStats m_st;
};

} // namespace wsnp0
} // namespace ns3

#endif
