// The cell tables of p0-table.h on p0_cells.py's files: encode every cell's table, decode it, rebuild the inputs of the
// centralized algorithms as the BS would, and compare them with the inputs read straight from the files (chatlog 496-497).
//
//   p0-table-check CELLS_DIR MAP_DIR MAP

#include "../model/p0-table.h"

#include <cmath>
#include <iostream>

using namespace p0;

int
main(int argc, char** argv)
{
    if (argc < 4)
    {
        std::cerr << "usage: p0-table-check CELLS_DIR MAP_DIR MAP\n";
        return 1;
    }
    std::string C = argv[1], mapDir = argv[2], m = argv[3];
    Deployment dep = LoadDeployment(C, mapDir, m);
    auto tables = TablesFromFiles(C, m);
    std::map<Hex, CellTable> got;
    size_t bytes = 0, most = 0;
    for (const auto& [h, t] : tables)
    {
        auto b = t.Encode();
        bytes += b.size();
        most = std::max(most, b.size());
        got[h] = CellTable::Decode(b);
    }
    AiData ref = LoadAiData(C, m);
    AiData d = AiDataFromTables(got, dep, ref.chCells);
    int bad = 0;
    auto check = [&](bool ok, const std::string& what) {
        if (!ok)
        {
            ++bad;
            std::cout << "differs: " << what << "\n";
        }
    };
    check(d.R == ref.R, "R");
    check(d.cells == ref.cells, "cells");
    check(d.adj == ref.adj, "adj");
    check(d.nodes == ref.nodes, "nodes");
    check(d.cl == ref.cl, "cl");
    check(d.gw == ref.gw, "gw");
    check(d.members == ref.members, "members");
    check(d.where == ref.where, "where");
    check(d.gwNodes == ref.gwNodes, "gwNodes");
    bool routes = d.route.size() == ref.route.size();
    for (const auto& [k, v] : ref.route)
    {
        auto it = d.route.find(k);
        routes = routes && it != d.route.end() && it->second.first == v.first &&
                 (it->second.second == v.second || (std::isinf(v.second) && std::isinf(it->second.second)));
    }
    check(routes, "route");
    AxisInput ax = AxisInputFromTables(got, dep);
    AxisInput axRef = LoadAxisInput(C, mapDir, m);
    check(ax.R == axRef.R && ax.cells == axRef.cells && ax.adj == axRef.adj && ax.devices == axRef.devices &&
              ax.bsX == axRef.bsX && ax.bsY == axRef.bsY,
          "axis input");
    bool nodesSame = ax.nodes.size() == axRef.nodes.size();
    for (size_t k = 0; nodesSame && k < ax.nodes.size(); ++k)
    {
        const auto &a = ax.nodes[k], &b = axRef.nodes[k];
        nodesSame = a.id == b.id && a.x == b.x && a.y == b.y && a.cell == b.cell && a.cap == b.cap;
    }
    check(nodesSame, "axis nodes");
    std::cout << "{\"map\": \"" << m << "\", \"cells\": " << tables.size() << ", \"bytes\": " << bytes
              << ", \"bytes_per_cell\": " << Round(double(bytes) / tables.size(), 1) << ", \"largest\": " << most
              << ", \"routes\": " << d.route.size() << ", \"differences\": " << bad << "}\n";
    return bad ? 2 : 0;
}
