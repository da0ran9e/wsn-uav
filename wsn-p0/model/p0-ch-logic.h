#ifndef WSN_P0_CH_LOGIC_H
#define WSN_P0_CH_LOGIC_H

// Distributed CH choice of phase 0 (paper/j1/analysis/p0_ch.py, chatlog 467) as agents that only know what messages told
// them. p0_ch.py computes the clusters on the whole graph and counts the messages its steps would need; here every cell
// (through its CL) holds its own state and the steps run in rounds of a common schedule, each round handling the messages of
// the previous one:
//   seeds    rounds of floods of the best candidate (nearest its zone centre) inside each zone over CGW pairs;
//   wave     one breadth-first wave from the seeds; a cell joins the best offer (fewer hops, lower seed, lower sender) and
//            then offers to every neighbour, so every cell learns the cluster, hop count and parent of each neighbour;
//   gather   every cell sends its entry (its neighbours and their clusters, candidate flag) up the wave's tree, merged;
//   sizes    every seed tells its size to the seeds of the clusters it touches;
//   dissolve iterations: a small cluster, the smallest among the small clusters it touches, hands its cells to the touching
//            clusters (nearest first, the smaller cluster on a tie); moved cells tell their neighbours, who tell their
//            seeds; every seed tells its size around;
//   balance  iterations: proposals to the smallest touching cluster smaller by two or more (border cells picked on the
//            proposer's graph as p0_ch.batch), answers (a proposer refuses, the others accept the largest proposer), moves,
//            updates and sizes as above;
//   centre   every seed finds the candidate cell with the least total hops to its cells; that cell's offered node is CH.
// A transport carries the messages: Direct (every message arrives by the next round; the check against p0_ch.py) or the
// ns-3 mesh (p0-ch-app.h). With every message delivered the outcome equals p0_ch.py's (--iters 0).

#include "p0-util.h"

#include <cstdint>
#include <functional>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <vector>

namespace p0
{

/** The cell graph of p0_ch.load: cells of cells.csv, adjacency by CGW pairs (sorted), candidate cells, offered CH, CL. */
struct ChInput
{
    double R{0};
    std::vector<Hex> cells;
    std::map<Hex, std::vector<Hex>> adj;
    std::set<Hex> cand;
    std::map<Hex, int> chPick;
    std::map<Hex, int> cl;
    std::map<Hex, std::string> chPickText;  ///< as written in cells.csv, for is_cl
    std::map<Hex, std::string> clText;
};

ChInput LoadChInput(const std::string& cellsDir, const std::string& map);

/** A cell's entry as its seed holds it: candidate flag and the cluster (seed) of each neighbour. */
struct CellEntry
{
    Hex cell;
    bool cand{false};
    std::vector<std::pair<Hex, Hex>> nbrSeed;  ///< (neighbour, its seed), neighbours in adjacency order
};

struct ChMsg
{
    enum Type : uint8_t
    {
        SEED = 1,
        OFFER,
        ENTRY,
        SIZE,
        HANDOVER,
        NEWCLUSTER,
        NBRUPDATE,
        UPDATEUP,
        PROPOSE,
        ACCEPT,
        CENTRE,
        PARENT
    };

    Type type{SEED};
    Hex from;
    Hex to;
    double key{0};
    Hex a;       ///< SEED: key cell; OFFER: seed; SIZE/HANDOVER/PROPOSE/ACCEPT: sender seed; NEWCLUSTER: new seed;
                 ///< NBRUPDATE/UPDATEUP: the moved cell; CENTRE: seed; PARENT: parent
    Hex b;       ///< OFFER: parent; NBRUPDATE/UPDATEUP: its new seed
    bool flag{false};  ///< OFFER: has a parent
    int n{0};    ///< OFFER: hops; SIZE/PROPOSE: size
    std::vector<CellEntry> entries;
    std::vector<Hex> cells;
    std::vector<Hex> path;  ///< cells the sender routes it along, set when emitted, with what the sender knew then (not sent)

    std::vector<uint8_t> Encode() const;
    static ChMsg Decode(const std::vector<uint8_t>& b);
};

/** Settings of p0_ch.py and the schedule. */
struct ChParams
{
    int size{0};          ///< 0: 2.08 km2 of cells as p0_ch.py
    double small{0.5};
    int seedRounds{20};
    int waveRounds{30};
    int gatherRounds{30};
    int dissolveIters{6};
    int balanceIters{12};
};

/** The outcome as p0_ch.py writes it. */
struct ChResult
{
    std::string clustersCsv;
    std::string chCsv;
    std::map<Hex, Hex> seedOf;   ///< cell -> its seed (absent: no cluster)
    std::map<Hex, Hex> centreOf; ///< seed -> centre cell
    int size{0};
    std::map<std::string, uint64_t> msgs;   ///< messages sent by type
    std::map<std::string, int> activeRounds; ///< rounds that sent anything, by phase
};

/**
 * Run the agents. send(msg): hand a message to the transport (Direct: delivered at the next round); deliverAll(): called
 * at the end of each round, must return the messages that reach each cell by the next round.
 */
class ChAgents
{
  public:
    ChAgents(const ChInput& in, const ChParams& p);
    ~ChAgents();
    ChAgents(const ChAgents&) = delete;
    ChAgents& operator=(const ChAgents&) = delete;

    /** The rounds of the whole schedule, in order: (phase name, round index within the phase). */
    std::vector<std::pair<std::string, int>> Schedule() const;
    /** Run one round of the schedule: every agent handles its inbox, then acts. Messages go to out. */
    void Round(const std::string& phase, int r, const std::map<Hex, std::vector<ChMsg>>& inbox, std::vector<ChMsg>& out);
    /** Results after the last round. */
    ChResult Result() const;

    /** Route of a message, as cells from the sender to the receiver (for the ns-3 transport): adjacent cells, a seed down
     * its tree, a cell up its tree, seed to seed over a border pair. */
    std::vector<Hex> Route(const ChMsg& m) const;

    int SizeTarget() const
    {
        return m_size;
    }

  private:
    struct Agent;
    void Seeds(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);
    void Wave(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);
    void Gather(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);
    void Sizes(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);
    void Dissolve(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);
    void Balance(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);
    void Centre(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);

    /** Route the message on what its sender knows now, then hand it out. */
    void Emit(std::vector<ChMsg>& out, ChMsg m) const;
    void Refresh(Agent& s);
    void TellSizes(Agent& s, std::vector<ChMsg>& out);
    void Integrate(Agent& a, const std::vector<ChMsg>& in, std::vector<ChMsg>& out);

    const ChInput& m_in;
    ChParams m_p;
    int m_size{0};
    std::map<Hex, Agent*> m_agent;
    std::vector<Agent> m_agents;
    std::map<std::string, uint64_t> m_msgs;
    std::map<std::string, int> m_active;
};

/** Run the agents with every message delivered by the next round (the check against p0_ch.py). */
ChResult RunChDirect(const ChInput& in, const ChParams& p);

} // namespace p0

#endif
