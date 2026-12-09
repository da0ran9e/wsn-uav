#ifndef WSN_P0_CELLS_APP_H
#define WSN_P0_CELLS_APP_H

// Cell building of phase 0 run packet by packet in ns-3 (paper/j1/analysis/p0_cells.py, chatlog 459-467, 496-497). Every
// node runs the same protocol over its lr-wpan device (CSMA/CA, no schedule yet) on a common timeline:
//   hello    `hello` beacons per node, one per BeaconPeriod at a random time inside it; a beacon carries the sender's id,
//            position (mm) and capability, so a receiver knows who it counts and how far it is;
//   reports  every node lists the nodes it counted at least usable x hello times, of its own cell and of adjacent cells up
//            to twice the reliable range, toward each adjacent cell the reportBest counted most (p0_cells step 2), and
//            broadcasts that list `reports` times at random times of the report window, in frames of `payload` bytes
//            (a report names its sender's cell, and each listed node's cell as a direction from it, so a receiver
//            tells which entries concern its own cell from the report alone; the count takes four bits);
//            then `reportRepair` rounds: a node lacking the report of a node it listed asks for it, and the origin
//            resends its report once per round however many asked (a usable link needs both reports, and a cross link
//            is seen by one cell on each side, so a lost report would make the two cells pick different CGW pairs);
//   flood    inside each cell every node's advertisement (position, capability, its usable links with both beacon counts,
//            its best link toward each adjacent cell by the CGW order) spreads by neighbour coverage: a node that gets a
//            fragment for the first time resends it after a random delay unless every usable neighbour of its own is one
//            it heard the fragment from or a usable neighbour of one (known from the reports);
//   repair   `repair` rounds: a node lacking fragments of nodes it knows of in its cell (its usable neighbours, the nodes
//            listed in the advertisements it holds) broadcasts a request (with its cell and position); a node of that
//            cell that heard it and holds a fragment resends
//            it after a delay growing with its ETX to the requester, unless it hears another node resend it first;
//   decide   on the advertisements it holds every node runs steps 4-6 of p0_cells.py (p0-cells-logic.h): CL, CGW toward
//            each adjacent cell, its routing rows, the node its cell offers as CH; positions and capabilities are those
//            the beacons and advertisements carried (chatlog 502: no node reads the map of another node).
// Counts can be replayed from p0_cells.py --dump-counts instead of the beacons (the check of the protocol's logic).

#include "p0-cells-logic.h"
#include "p0-table.h"

#include "ns3/lr-wpan-mac-base.h"
#include "ns3/lr-wpan-net-device.h"
#include "ns3/ptr.h"

#include <array>
#include <cstdint>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace ns3
{
namespace wsnp0
{

/** Timeline and sizes of the protocol. */
struct CellsConfig
{
    p0::CellsParams p;
    double beaconPeriodS{10.0};
    double reportWindowS{60.0};
    int reports{2};
    double floodStartS{30.0};    ///< every node sends its own advertisement at a random time of this window
    double floodWindowS{300.0};  ///< the whole flood
    double fwdDelayMaxS{2.0};    ///< a forwarder waits U(0, this) before deciding
    int reportRepair{2};         ///< rounds in which a node asks the nodes it listed for the reports it lacks
    double reportRepairWindowS{20.0};
    int repair{3};
    double repairWindowS{60.0};
    double repairEtxDelayS{0.5}; ///< a responder waits ETX x this (plus a little jitter)
    int payload{100};            ///< bytes of an 802.15.4 frame left for the message
};

/** Counts and outcomes of a run, besides the files. */
struct CellsStats
{
    std::map<std::string, uint64_t> framesSent;  ///< by message type
    std::map<std::string, uint64_t> bytesSent;
    uint64_t accessFailures{0};
    uint64_t framesReceived{0};
    int reportsMissingBefore{0}; ///< (node, listed node) pairs whose report the node lacked after the report window
    int reportsMissingAfter{0};  ///< the same after the report repair
    int nodesMissingAdverts{0};  ///< nodes lacking the advertisement of some node of their cell at the end
    int cellsClDiffers{0};       ///< cells whose nodes do not all compute the same CL
    int cellsCgwDiffers{0};      ///< adjacent cell pairs whose two cells do not compute the same CGW pair
    std::vector<std::string> cgwDiffers;  ///< each such pair: both picks and whether each pick's two nodes hold each
                                          ///< other's report
    double endS{0};
};

class CellsNet
{
  public:
    /**
     * m: the map; devs[i]: the lr-wpan device of node i (its MAC's callbacks are set here); replay: (a, b) -> (n_ab, n_ba)
     * to use instead of the beacons (nullptr: count the beacons).
     */
    CellsNet(const p0::ForestMap& m,
             const CellsConfig& c,
             const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
             const std::map<std::pair<int, int>, std::pair<int, int>>* replay,
             uint64_t rngSeed);

    /** What a node decided for forwarding: its cell, its CL, its next hop toward the CL and toward each CGW of its cell, the
     * CGW pair toward each adjacent cell (node of mine, node of theirs), and the node its cell offers as CH. */
    struct NodeRoutes
    {
        p0::Hex cell;
        int cl{-1};
        int chPick{-1};
        std::map<int, int> next;
        std::map<p0::Hex, std::pair<int, int>> cgw;
    };

    /** Every node's routes after the decisions. */
    std::vector<NodeRoutes> Routes() const;
    /** The cell table (p0-table.h) as node `me` (the CL) computes it on its own view of its cell. */
    p0::CellTable Table(int me) const;
    /** Frames each node sent, by type: node,x,y,q,r,<type>... */
    std::string FramesCsv() const;
    /** The beacons every node counted, in the format of p0_cells.py --dump-counts (a,b,n_ab,n_ba,prr,model,w0), so that the
     * logic can be run again on exactly what the nodes counted (p0-cells-check --computed). */
    std::string CountsCsv() const;

    /** Schedule the whole timeline from now; returns the time the decisions are taken. */
    double Start();
    /** The decisions of every node, in p0_cells.py's files (each cell as its lowest-id node sees it, routing rows as
     * each node computed them), and the run's counts. trueEtx(a, b): 1 / the channel's delivery of a frame on the pair, for
     * the metrics of cells.csv. */
    p0::CellsResult Collect(CellsStats& st, const std::function<double(int, int)>& trueEtx) const;

  private:
    struct Frag
    {
        bool have{false};
        std::vector<uint8_t> bytes;
    };

    struct Advert
    {
        int nfrag{0};
        std::vector<Frag> frags;
        bool complete{false};
        double x{0};
        double y{0};
        double cap{0};
        std::vector<std::array<int, 3>> inner;  ///< (peer, count at origin of peer's beacons, count at peer of origin's)
        struct Cross
        {
            int peer;
            int c1;
            int c2;
            double px;
            double py;
            double pcap;
        };
        std::vector<Cross> cross;
    };

    struct FloodState
    {
        std::set<int> from;
        bool decided{false};
    };

    struct Node
    {
        int id{0};
        p0::Hex cell;
        double x{0};
        double y{0};
        double cap{0};
        Ptr<lrwpan::LrWpanNetDevice> dev;
        std::map<int, int> cnt;  ///< beacons counted per sender
        struct Heard
        {
            double x, y, cap;
            p0::Hex cell;
        };
        std::map<int, Heard> heard;
        std::vector<std::pair<int, int>> list;               ///< what my report lists: (node, count)
        std::map<int, std::vector<std::vector<std::pair<int, int>>>> repFrags;
        std::map<int, std::map<int, int>> rep;               ///< complete reports: origin -> listed -> count
        std::map<int, Advert> adv;                           ///< advertisements of my cell, mine included
        std::map<std::pair<int, int>, FloodState> flood;
        std::map<std::pair<int, int>, bool> repairPending;   ///< (origin, frag) I will resend for a request
        bool reportResendPending{false};                     ///< my report will be resent in this repair round
        bool inRepair{false};
        p0::Election view;
        std::vector<p0::CellLink> links;                     ///< the usable links of my view
        std::map<p0::Hex, std::pair<int, int>> cgwOf;        ///< adjacent cell -> (node of mine, node of theirs)
        int chPick{-1};
    };

    void Send(Node& n, const std::vector<uint8_t>& payload, const std::string& type);
    void OnReceive(int me, lrwpan::McpsDataIndicationParams params, Ptr<Packet> p);
    void OnConfirm(int me, lrwpan::McpsDataConfirmParams params);

    void SendBeacon(int me);
    void BuildReport(int me);
    void SendReport(int me);
    void ReportRepairRound(int me);
    int ReportsMissing(const Node& n, std::vector<int>* who) const;
    void BuildAdvert(int me);
    void SendOwnAdvert(int me);
    void ForwardDecision(int me, int origin, int frag);
    void RepairRound(int me);
    void RepairResend(int me, int origin, int frag);
    void Decide(int me);

    double Quality(int a, int b, int nab, int nba, double ax, double ay, double bx, double by) const;
    bool Usable(const Node& n, int s, int* countThere) const;
    std::set<int> UsableNbrsKnown(const Node& n, int s) const;
    void StoreAdvertFrag(Node& n, const std::vector<uint8_t>& b);
    void ParseAdvert(Advert& a);
    std::vector<int> Lacking(const Node& n, std::vector<std::pair<int, int>>* frags) const;

    const p0::ForestMap& m_map;
    CellsConfig m_c;
    std::vector<Node> m_nodes;
    const std::map<std::pair<int, int>, std::pair<int, int>>* m_replay;
    double m_rl{0};
    double m_tReport{0};
    double m_tReportRepair{0};
    double m_tFlood{0};
    double m_tRepair{0};
    double m_tDecide{0};
    uint64_t m_rngState;
    std::map<std::string, uint64_t> m_frames;
    std::vector<std::map<std::string, uint32_t>> m_nodeFrames;
    std::map<std::string, uint64_t> m_bytes;
    uint64_t m_accessFailures{0};
    int m_repMissingBefore{0};
    int m_repMissingAfter{0};
    uint64_t m_received{0};

    double Uniform(double lo, double hi);
};

} // namespace wsnp0
} // namespace ns3

#endif
