#ifndef WSN_P0_CELLS_LOGIC_H
#define WSN_P0_CELLS_LOGIC_H

// Cell building of phase 0 (paper/j1/analysis/p0_cells.py, chatlog 459-467), steps 2-6 as C++ functions: what a node
// computes from the beacons it counted, the neighbour reports and the link-state advertisements it got. The ns-3
// application (p0-cells-app.h) calls these on what it received; RunCellsReference runs them on the whole map with every
// report and advertisement delivered, the setting of p0_cells.py without --loss, and writes the same files.

#include "p0-util.h"

#include <map>
#include <set>
#include <string>
#include <vector>

namespace p0
{

/** Flags of p0_cells.py that steps 2-6 read. */
struct CellsParams
{
    int hello{8};
    double usable{0.25};
    double near{0.1};
    double nearStrong{0.3};
    int reportBest{2};
    bool priorAuto{true};
    double priorW{0};
    bool floodCover{true};
    uint64_t seed{1};
};

/** The nodes of a forest map in p0_cells.py's numbering (by cell, then position) and the map's channel and radius. */
struct ForestMap
{
    std::string name;
    double R{0};
    Channel ch;
    double bsX{0};
    double bsY{0};
    std::vector<double> x;
    std::vector<double> y;
    std::vector<double> cap;
    std::vector<Hex> cell;
};

/** Read a forest_map.py work folder (map.json, clusters.csv, c<k>-nodesin.csv) as p0_cells.py does. */
ForestMap LoadForestMap(const std::string& work);

/** A tried pair (a < b) and what the beacons and the channel give it. */
struct PairInfo
{
    int a{0};
    int b{0};
    int nab{0};       ///< beacons of a counted at b
    int nba{0};       ///< beacons of b counted at a
    double prr{0};    ///< true delivery of a frame (channel, static shadowing): metrics only
    double model{0};  ///< prior mean delivery from the length
    double w0{0};     ///< prior weight, beacons
    bool same{false};
    double d{0};
};

/** Pairs of p0_cells.py's --dump-counts file; prr, model and w0 come from the file when keepChannel, else from the C++
 * channel functions. */
std::vector<PairInfo> ReadPairs(const std::string& path, const ForestMap& m, const CellsParams& p, bool keepChannel);

/** A usable link inside a cell as a node holds it: global ids, estimated ETX (1 / quality) and the true ETX (metrics). */
struct CellLink
{
    int a{0};
    int b{0};
    double w{0};
    double t{0};
};

/** Least-ETX paths of a cell view and the CL rule (p0_cells.elect). Indices refer to J. */
struct Election
{
    std::vector<int> J;
    std::vector<std::vector<double>> E;  ///< all-pairs ETX, inf when unreachable
    std::vector<std::vector<int>> pred;  ///< scipy predecessors, -9999 for none
    std::vector<double> mean;            ///< mean ETX to the others reached, inf when none
    std::vector<int> pool;               ///< nodes reaching every other (all if none does)
    bool allFull{false};
    int cl{-1};                          ///< index in J
    double lo{0};                        ///< least mean over pool
};

/** All-pairs least-ETX paths over the dense weight matrix W (0: no link) as scipy.sparse.csgraph.shortest_path with
 * directed=False and method 'auto' (Floyd-Warshall when the matrix holds at least N^2/4 links, else Dijkstra). */
void ShortestPaths(const std::vector<std::vector<double>>& W,
                   std::vector<std::vector<double>>& E,
                   std::vector<std::vector<int>>* pred);

/** The CL rule (p0_cells.central) over the indices in `among`; returns the index in J. */
int Central(const std::vector<int>& J,
            const std::vector<double>& cap,
            const std::vector<double>& mean,
            const std::vector<int>& among,
            double near,
            double nearStrong,
            double* lo);

/** Step 4 on a view: J sorted ascending, links between nodes of J. */
Election Elect(const std::vector<int>& J,
               const std::vector<CellLink>& links,
               const std::vector<double>& cap,
               double near,
               double nearStrong);

/** Hops from i to c along the planned paths (p0_cells.walk) and the sum of W on the way (-1, inf if c is not reached). */
std::pair<int, double> Walk(const Election& e, int c, int i, const std::vector<std::vector<double>>* W);

/** A usable link between two adjacent cells, as the CGW rule orders it (p0_cells step 5): the best quality, then the
 * shorter, then the higher sum of capabilities, then the lower ids; (x, y): the ends in the lower and the higher cell. */
struct CgwCand
{
    double q{0};
    double d{0};
    double capSum{0};
    int x{0};
    int y{0};

    bool operator<(const CgwCand& o) const;
};

/** The node a cell offers as CH (p0_cells step 6, chatlog 467): the CL if strong, else the CL rule among the strong nodes of
 * the pool; -1 without one. */
int ChPick(const Election& e, const std::vector<double>& cap, double near, double nearStrong);

/** Outputs of steps 2-6 on a whole map, in p0_cells.py's files. */
struct CellsResult
{
    std::string nodesCsv;
    std::string cellsCsv;
    std::string cgwCsv;
    std::string routesCsv;
    std::map<Hex, int> cl;
    std::map<Hex, int> chPick;
    std::map<std::pair<Hex, Hex>, std::pair<int, int>> cgw;  ///< (lower cell, higher cell) -> (node of each)
    int usableLinks{0};
    int splitCells{0};
};

/** Steps 2-6 with every report and advertisement delivered (p0_cells.py without --loss). */
CellsResult RunCellsReference(const ForestMap& m, const std::vector<PairInfo>& pairs, const CellsParams& p);

} // namespace p0

#endif
