#ifndef WSN_P0_AXIS_LOGIC_H
#define WSN_P0_AXIS_LOGIC_H

// Centralized clustering and CH choice by the network axis (paper/j1/analysis/p0_axis.py, REVIEW 4.9, chatlog 477-480),
// ported to C++ for the BS of the ns-3 run (chatlog 496-497). The ten steps keep Python's order of work: CPython's set
// order where a set is iterated or popped (p0-util.h PySet), numpy's PCG64 draw of the high LoRa nodes, numpy's sums and
// norms (2-vector norms and dot products as OpenBLAS's ddot computes them, with one fused multiply-add), so the files are
// the same bytes as p0_axis.py's on the same inputs. One part is computed differently: the area of a cluster's convex hull
// (step 10) is the shoelace sum over the hull, where scipy asks Qhull; the two agree to the last bits or so, and the outputs
// are compared to show it does not matter.

#include "p0-util.h"

#include <map>
#include <set>
#include <string>
#include <vector>

namespace p0
{

/** Parameters of p0_axis.py (same names, same defaults). */
struct AxisParams
{
    int seed{1};
    double high{0.2};
    double rangeGround{1.5};
    double rangeHigh{5.0};
    int maxHops{5};
    int voidCells{3};
    double minLen{500.0};
    double minWidth{400.0};
    double deep{0.5};
    double cov{200.0};
    int relayHops{3};
    double turn{250.0};
    int size{0};
    int loraBytes{22200};
    int cellBytes{34};
    double wShape{4.0};
    double wVoid{2.0};
    double wSplit{20.0};
    double wBal{1.0};
    double wMid{0.05};
    double wHop{0.02};
    double bonus{0.05};
    double over{1.25};
    double under{0.5};
    double hull{0.65};
    int repair{3};
};

/** What the BS knows: the cell graph of CGW pairs, the devices of every cell, the deployment data of every node, its own
 * position (p0_axis.Ctx). */
struct AxisInput
{
    std::string map;
    double R{0};
    std::vector<Hex> cells;                ///< cells.csv, sorted
    std::map<Hex, std::vector<Hex>> adj;   ///< CGW pairs, sorted
    std::map<Hex, int> devices;
    double bsX{0};
    double bsY{0};

    struct Node
    {
        int id;
        double x;
        double y;
        Hex cell;
        double cap;
    };

    std::vector<Node> nodes;  ///< nodes.csv order
};

AxisInput LoadAxisInput(const std::string& cellsDir, const std::string& mapDir, const std::string& map);

struct AxisCluster
{
    int ch{-1};
    Hex chCell;
    bool high{false};
    int up{-1};    ///< the cluster whose CH this CH sends to, -1: the BS
    int hops{0};
    int load{0};
    std::vector<Hex> cells;
};

struct AxisResult
{
    bool feasible{false};
    std::vector<AxisCluster> clusters;
    std::string json;         ///< <map>-axis.json
    std::string clustersCsv;  ///< <map>-axis-clusters.csv (empty when not feasible)
    std::string chCsv;        ///< <map>-axis-ch.csv
};

AxisResult RunAxis(const AxisInput& in, const AxisParams& p);

/** Step 1's draw: the LoRa nodes (strong nodes of networked cells) that stand high, as p0_axis.py draws them. */
std::set<int> HighLoraNodes(const AxisInput& in, const AxisParams& p);

/** numpy.random.default_rng(seed): SeedSequence and PCG64, random() as numpy draws it. */
class NpRng
{
  public:
    explicit NpRng(uint64_t seed);
    uint64_t Next64();
    double Random();

  private:
    unsigned __int128 m_state{0};
    unsigned __int128 m_inc{0};
};

} // namespace p0

#endif
