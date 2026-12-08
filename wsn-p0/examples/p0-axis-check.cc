// The centralized clustering by the network axis in C++ (p0-axis-logic.h), writing the files of p0_axis.py for the
// byte-by-byte check against it (chatlog 496-497):
//
//   p0-axis-check CELLS_DIR MAP_DIR OUT_DIR --map NAME [--seed 1] [--size 0] ...
//       -> OUT_DIR/<map>-axis.json, <map>-axis-clusters.csv, <map>-axis-ch.csv

#include "../model/p0-axis-logic.h"

#include <cstdlib>
#include <fstream>
#include <iostream>

using namespace p0;

int
main(int argc, char** argv)
{
    if (argc < 4)
    {
        std::cerr << "usage: p0-axis-check CELLS_DIR MAP_DIR OUT_DIR --map NAME [flags]\n";
        return 1;
    }
    std::string C = argv[1], mapDir = argv[2], out = argv[3], map = "pl-kego-200-disc";
    AxisParams p;
    for (int i = 4; i + 1 < argc; i += 2)
    {
        std::string k = argv[i], v = argv[i + 1];
        if (k == "--map")
        {
            map = v;
        }
        else if (k == "--seed")
        {
            p.seed = std::stoi(v);
        }
        else if (k == "--high")
        {
            p.high = std::stod(v);
        }
        else if (k == "--range-ground")
        {
            p.rangeGround = std::stod(v);
        }
        else if (k == "--range-high")
        {
            p.rangeHigh = std::stod(v);
        }
        else if (k == "--max-hops")
        {
            p.maxHops = std::stoi(v);
        }
        else if (k == "--size")
        {
            p.size = std::stoi(v);
        }
        else
        {
            std::cerr << "unknown flag " << k << "\n";
            return 1;
        }
    }
    AxisInput in = LoadAxisInput(C, mapDir, map);
    AxisResult r = RunAxis(in, p);
    std::ofstream(out + "/" + map + "-axis.json") << r.json;
    if (r.feasible)
    {
        std::ofstream(out + "/" + map + "-axis-clusters.csv") << r.clustersCsv;
        std::ofstream(out + "/" + map + "-axis-ch.csv") << r.chCsv;
    }
    std::cout << "{\"map\": \"" << map << "\", \"feasible\": " << (r.feasible ? "true" : "false")
              << ", \"clusters\": " << r.clusters.size() << "}\n";
    return 0;
}
