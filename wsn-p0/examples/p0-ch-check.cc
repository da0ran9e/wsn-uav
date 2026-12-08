// Check of the distributed CH choice (p0-ch-logic.h) against paper/j1/analysis/p0_ch.py: the agents run on the outputs of
// p0_cells.py with every message delivered by the next round, and write the files p0_ch.py writes.
//
//   p0-ch-check CELLS_DIR MAP OUT_DIR [--size S] [--small 0.5]

#include "../model/p0-ch-logic.h"

#include <cstdio>
#include <fstream>
#include <string>

int
main(int argc, char** argv)
{
    if (argc < 4)
    {
        std::fprintf(stderr, "usage: p0-ch-check CELLS_DIR MAP OUT_DIR [--size S] [--small 0.5]\n");
        return 2;
    }
    p0::ChParams p;
    for (int i = 4; i + 1 < argc; i += 2)
    {
        std::string a = argv[i];
        if (a == "--size")
        {
            p.size = std::stoi(argv[i + 1]);
        }
        else if (a == "--small")
        {
            p.small = std::stod(argv[i + 1]);
        }
    }
    p0::ChInput in = p0::LoadChInput(argv[1], argv[2]);
    p0::ChResult r = p0::RunChDirect(in, p);
    std::string out = argv[3];
    std::ofstream(out + "/" + argv[2] + "-clusters.csv") << r.clustersCsv;
    std::ofstream(out + "/" + argv[2] + "-ch.csv") << r.chCsv;
    std::printf("{\"cells\": %zu, \"size_target\": %d, \"clusters\": %zu, \"msgs\": {", in.cells.size(), r.size,
                r.centreOf.size());
    bool first = true;
    for (const auto& [k, v] : r.msgs)
    {
        std::printf("%s\"%s\": %llu", first ? "" : ", ", k.c_str(), static_cast<unsigned long long>(v));
        first = false;
    }
    std::printf("}, \"active_rounds\": {");
    first = true;
    for (const auto& [k, v] : r.activeRounds)
    {
        std::printf("%s\"%s\": %d", first ? "" : ", ", k.c_str(), v);
        first = false;
    }
    std::printf("}}\n");
    return 0;
}
