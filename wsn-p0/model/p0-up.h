#ifndef WSN_P0_UP_H
#define WSN_P0_UP_H

// Phase 0 after the clusters (chatlog 475-477, 496-497): the cell tables go up to the BS, the BS runs the centralized
// algorithms, the results come back down to every cell.
//   mesh up    every cell's CL sends its table (p0-table.h) up its cluster's tree to the seed (each cell knows the next cell
//              toward its seed), the seed's CL sends it on to the CH node of the centre cell (on the seed's tree);
//   LoRa up    the CHs build a LoRa tree to the BS and send every table they get, frame by frame, CH to CH (p0-lora.h);
//   BS         once it holds the table of every cell of the deployment, it rebuilds p0_cells.py's outputs and runs the
//              centralized algorithms in C++: clustering by the axis (p0_axis.py), AI cells (p0_aicells3.py, solver),
//              assignment (p0_aiassign.py), cooperation cost (p0_aicost.py), writing their files;
//   LoRa down  the BS sends the result (AI cells and every cell's AI cell and AI node) down the LoRa tree to every CH;
//   mesh down  each CH sends it to its seed, the seed gives every cell of its cluster its own line.
// Times, frames, bytes and time on air are counted at every step.

#include "p0-ai-logic.h"
#include "p0-axis-logic.h"
#include "p0-cells-app.h"
#include "p0-ch-logic.h"
#include "p0-lora.h"
#include "p0-mesh.h"
#include "p0-table.h"

#include <functional>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>

namespace ns3
{
namespace wsnp0
{

struct UpConfig
{
    double treeWindowS{600};
    int meshPayload{100};
    int meshRetries{30};
    bool meshE2e{true};  ///< end-to-end ACK and resend of whole messages on the mesh (p0-mesh.h)
    LoraConfig lora;
    p0::AxisParams axis;
    p0::AiCellsParams ai;
    std::string outDir{"."};
    double deadlineS{48 * 3600.0};
};

struct UpStats
{
    double t0{0};
    double meshUpDoneS{-1};   ///< every table at its CH
    double loraUpDoneS{-1};   ///< every table at the BS
    double computeWallS{0};
    std::map<std::string, double> computeParts;
    double loraDownDoneS{-1};
    double meshDownDoneS{-1};  ///< every cell holds its line
    int tablesExpected{0};
    int tablesAtCh{0};
    int tablesAtBs{0};
    int cellsReached{0};
    uint64_t tableBytes{0};
    int chs{0};
    std::map<int, int> chHops;
    std::vector<double> atChS;    ///< time (from the start of the stage) each table reached its CH
    std::vector<double> atBsS;    ///< ... the BS
    std::vector<double> reachedS; ///< ... each cell got its line
};

class UpNet
{
  public:
    /**
     * tableOf(cell): the table the cell's CL computes (from its view in ns-3, or from p0_cells.py's files); agents and chr:
     * the CH stage's state and result; chIn: its input (cells, adjacency, CL and offered CH of every cell).
     */
    UpNet(const p0::Deployment& dep,
          const std::vector<CellsNet::NodeRoutes>& routes,
          const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
          std::function<p0::CellTable(const p0::Hex&)> tableOf,
          const p0::ChAgents& agents,
          const p0::ChResult& chr,
          const p0::ChInput& chIn,
          const std::set<int>& high,
          const UpConfig& c,
          uint64_t seed);

    void Start();
    const UpStats& Stats() const
    {
        return m_st;
    }

    /** The mesh counts when the BS starts computing (the upload), and at the end (upload and download). */
    const MeshStats& MeshUp() const
    {
        return m_meshUp;
    }

    const MeshStats& MeshAll() const;

    const LoraStats& Lora() const
    {
        return m_lora->Stats();
    }

    bool Done() const
    {
        return m_st.meshDownDoneS >= 0;
    }

    /** The LoRa nodes as CSV: node,x,y,high,parent,hops,air_s,frames (the BS as node -1). */
    std::string LoraCsv() const;

  private:
    enum Kind : uint8_t
    {
        UP1 = 1,  ///< a table, cell -> seed
        UP2,      ///< a table, seed -> CH
        DN1,      ///< the result, CH -> seed
        DN2       ///< a cell's line, seed -> cell
    };

    std::vector<p0::Hex> Path(const p0::Hex& from, const p0::Hex& to) const;
    void OnMesh(uint8_t kind, p0::Hex src, int at, const std::vector<uint8_t>& bytes);
    void OnBs(int origin, uint32_t rec, const std::vector<uint8_t>& bytes);
    void OnCh(int ch, uint32_t rec, const std::vector<uint8_t>& bytes);
    void TreeReady();
    void Compute();

    const p0::Deployment& m_dep;
    const std::vector<CellsNet::NodeRoutes>& m_routes;
    std::function<p0::CellTable(const p0::Hex&)> m_tableOf;
    const p0::ChAgents& m_ag;
    const p0::ChResult& m_chr;
    const p0::ChInput& m_in;
    UpConfig m_c;
    std::unique_ptr<MeshNet> m_mesh;
    std::unique_ptr<LoraNet> m_lora;
    MeshStats m_meshUp;
    bool m_down{false};
    std::map<p0::Hex, int> m_chOfSeed;     ///< seed -> CH node
    std::map<int, p0::Hex> m_seedOfCh;     ///< CH node -> seed
    std::map<int, p0::Hex> m_cellOfCh;     ///< CH node -> its (centre) cell
    std::set<p0::Hex> m_expected;
    std::set<p0::Hex> m_atCh;
    bool m_treeReady{false};
    std::vector<std::pair<int, std::vector<uint8_t>>> m_pendingUp;  ///< (CH, record) before the tree is ready
    std::map<p0::Hex, p0::CellTable> m_bsTables;
    std::set<p0::Hex> m_chCells;
    std::vector<uint8_t> m_result;
    std::map<p0::Hex, std::pair<p0::Hex, int>> m_assign;  ///< cell -> (AI cell, AI node)
    std::set<p0::Hex> m_reached;
    std::set<int> m_chsDown;
    std::set<int> m_high;
    std::function<double(double, double)> m_jitter;
    UpStats m_st;
};

} // namespace wsnp0
} // namespace ns3

#endif
