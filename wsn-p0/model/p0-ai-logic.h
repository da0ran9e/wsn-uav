#ifndef WSN_P0_AI_LOGIC_H
#define WSN_P0_AI_LOGIC_H

// Layer 2 of phase 0 at the BS, ported from paper/j1/analysis (chatlog 473-487, 496-497):
//   algorithm 1, the AI cells: p0_aicells3.py --version solver (ranges and pieces, minimum covers by the heuristic, the LP bound
//     and MILPs with cuts, true score, swaps around the hot AI cell, the budget loop that adds AI cells);
//   algorithm 2, the assignment of every cell to an AI cell: p0_aiassign.py (two MILPs, then rounds weighted by the cost);
//   algorithm 3, the cooperation cost: p0_aicost.py (record flows along the routing tables, joules a year per node).
// The MILPs and the LP go to HiGHS 1.12.0, the solver of scipy 1.17.1, built as scipy.optimize.milp and linprog build them
// (columns in order, rows of each column ascending, the same bounds and options), so that both give the same solutions. The
// floating-point steps keep Python's order (Counter insertion order, CPython set order where a set is iterated), so the files
// are the same bytes as the Python scripts' on the same inputs. The heuristic version of algorithm 1 (random picks among the
// top 3 with numpy's argpartition) is not ported.

#include "p0-json.h"
#include "p0-util.h"

#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

namespace p0
{

/** What algorithms 1-3 read of p0_cells.py's outputs (p0_ch.load, p0_aicost.tables) and of p0_ch.py's ch.csv. */
struct AiData
{
    std::string map;
    double R{0};
    std::vector<Hex> cells;                ///< cells.csv, sorted
    std::map<Hex, std::vector<Hex>> adj;   ///< by CGW pairs, sorted
    std::map<Hex, int> nodes;              ///< devices of each cell
    std::map<Hex, int> cl;
    std::unordered_map<uint64_t, std::pair<int, double>> route;  ///< (node, destination) -> (next node, ETX to it)
    std::map<std::pair<Hex, Hex>, std::tuple<int, int, double>> gw;  ///< (cell, next cell) -> (CGW out, CGW in, link ETX)
    std::map<Hex, std::vector<int>> members;  ///< nodes.csv order
    std::map<int, Hex> where;
    std::set<int> gwNodes;
    std::set<Hex> chCells;                 ///< cells of the CHs (ch.csv), for the ch column of the AI cells

    std::pair<int, double> Route(int node, int dest) const;
};

AiData LoadAiData(const std::string& cellsDir, const std::string& map);

/** p0_aicells.balls: cell -> (cell within H hops -> hops). */
std::map<Hex, std::map<Hex, int>> Balls(const AiData& d, int H);

/** A Counter of node -> float with Python's insertion order. */
struct Acc
{
    std::unordered_map<int, size_t> pos;
    std::vector<int> keys;
    std::vector<double> vals;

    void Add(int k, double v);
    double Get(int k) const;
};

/** Steps 2-4 of algorithm 3 at one frame per second from every device (p0_aicost.cost). */
struct CostResult
{
    Acc tx;
    Acc rx;
    Acc rxf;
    std::vector<std::pair<std::string, double>> medium;  ///< str(key) -> attempts, insertion order
    std::map<Hex, int> hops;
    std::vector<std::pair<Hex, double>> carried;         ///< trace: insertion order
    std::map<Hex, double> through;
};

CostResult Cost(const AiData& d, const std::vector<Hex>& A, const std::map<Hex, Hex>& x, int traceNode = -1);
/** p0_aicost.joules in its dict order (set(tx) | set(rx)). */
std::vector<std::pair<int, double>> Joules(const CostResult& c);

/** Algorithm 3's files: <map>-aicost.csv and <map>-aicost.json (p0_aicost.main). */
void WriteAiCost(const AiData& d,
                 const std::vector<Hex>& A,
                 const std::map<Hex, Hex>& x,
                 const std::vector<double>& rhos,
                 double fcam,
                 std::string& csv,
                 std::string& json);

/** Algorithm 2 (p0_aiassign.assign, balanced): cell -> AI cell, hops, and the summary fields it adds. */
struct AssignResult
{
    std::map<Hex, Hex> x;
    std::map<Hex, int> hops;
    int64_t bound{0};
    int status{0};
    std::vector<double> hottestByRound;
    int keptRound{-1};
};

AssignResult Assign(const AiData& d,
                    const std::map<Hex, std::map<Hex, int>>& ball,
                    const std::vector<Hex>& A,
                    int rounds,
                    double limit);

/** Algorithm 2's files (p0_aiassign.main); seconds is the run time to report. */
void WriteAiAssign(const AiData& d,
                   const std::vector<Hex>& A,
                   const AssignResult& r,
                   int H,
                   double seconds,
                   std::string& csv,
                   std::string& json);

/** Settings of p0_aicells3.py. */
struct AiCellsParams
{
    int H{5};
    double budget{10.0};
    int extra{4};
    int covers{8};
    int differ{2};
    int rounds{3};
    int addCandidates{8};
    int seed{1};
    double limitFirst{300.0};
    double limitNext{60.0};
    int nodes{5000};
    double rho{5.0};
    double fcam{0.3};
};

/** Algorithm 1, solver version (p0_aicells3.choose); the chosen cells and the summary written as p0_aicells3.main writes
 * it (timings measured here). */
struct AiCellsResult
{
    std::vector<Hex> A;
    Json summary = Json::Obj();
    std::string csv;
    int judgeCalls{0};
};

AiCellsResult ChooseAiCells(const AiData& d, const AiCellsParams& p);

/** Python's random.Random(seed) (MT19937, init_by_array) for randrange. */
class PyRandom
{
  public:
    explicit PyRandom(uint32_t seed);
    uint32_t Next32();
    /** random.randrange(n), n > 0 (_randbelow_with_getrandbits). */
    int RandBelow(int n);

  private:
    uint32_t m_mt[624];
    int m_i{624};
};

} // namespace p0

#endif
