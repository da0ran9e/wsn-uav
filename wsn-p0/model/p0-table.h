#ifndef WSN_P0_TABLE_H
#define WSN_P0_TABLE_H

// The cell table of phase 0 (chatlog 475, 496-497): what a cell's CL reports, through its CH and LoRa, to the BS once the
// cells and the clusters are built, so that the BS can run the centralized algorithms (p0-axis-logic.h, p0-ai-logic.h) on
// the same inputs as the Python scripts read from p0_cells.py's files. A table holds the cell's row of cells.csv that the
// algorithms use (CL, offered CH), its CGW pairs where it is the lower cell (cgw.csv: the two nodes and the link quality to
// three decimals), and the routing rows of its nodes toward its CL and its CGW nodes (routes.csv: next hop and ETX to four
// decimals), computed by the CL on its own view of the cell. Everything else the BS knows from the deployment: the nodes'
// positions, capability and cells, R, its own position. Quality and ETX travel as the integers of their written decimals, so
// the BS rebuilds the very doubles the Python scripts parse.

#include "p0-ai-logic.h"
#include "p0-axis-logic.h"
#include "p0-util.h"

#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace p0
{

struct CellTable
{
    Hex cell;
    int cl{-1};
    int chPick{-1};
    std::vector<int> nodes;  ///< the nodes of the cell the CL knows, ascending

    struct Pair
    {
        Hex g;
        int gwA;
        int gwB;
        int q1000;  ///< quality x 1000 (cgw.csv)
    };

    std::vector<Pair> pairs;  ///< where cell < g, ascending g

    struct Dest
    {
        int node;
        bool cgw;     ///< false: the CL row
        Hex toward;
    };

    std::vector<Dest> dests;  ///< in routes.csv order
    /** rows[d][k]: next hop of nodes[k] toward dests[d] as an index into nodes (-1: none), ETX x 10000 (-1: inf). */
    std::vector<std::vector<std::pair<int, int64_t>>> rows;

    std::vector<uint8_t> Encode() const;
    static CellTable Decode(const std::vector<uint8_t>& b);
};

/** The deployment data the BS holds: every node's position, capability and cell; R; its own position. */
struct Deployment
{
    std::string map;
    double R{0};
    double bsX{0};
    double bsY{0};
    std::vector<AxisInput::Node> nodes;  ///< node id order
};

Deployment LoadDeployment(const std::string& cellsDir, const std::string& mapDir, const std::string& map);

/** The tables of p0_cells.py's files (the reference the ns-3 tables are checked against). */
std::map<Hex, CellTable> TablesFromFiles(const std::string& cellsDir, const std::string& map);

/** What the BS rebuilds from the tables it received (and the CH cells it learned). */
AiData AiDataFromTables(const std::map<Hex, CellTable>& t, const Deployment& dep, const std::set<Hex>& chCells);
AxisInput AxisInputFromTables(const std::map<Hex, CellTable>& t, const Deployment& dep);

/** ETX as routes.csv writes it ("%.4f"), as an integer of ten-thousandths (-1: inf). */
int64_t EtxCode(double etx);
/** Quality as cgw.csv writes it (round to 3), in thousandths. */
int QualityCode(double q);

} // namespace p0

#endif
