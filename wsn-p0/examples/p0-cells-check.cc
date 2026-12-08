// Check of the C++ port of cell building, steps 2-6 (p0-cells-logic.h), against paper/j1/analysis/p0_cells.py: on the pairs
// and beacon counts that p0_cells.py --dump-counts wrote, run the steps with every report and advertisement delivered and
// write the four files p0_cells.py writes, to compare byte by byte.
//
//   p0-cells-check WORK COUNTS.csv OUT_DIR [--computed] [--hello 8] [--usable 0.25] [--near 0.1] [--near-strong 0.3]
//                  [--report-best 2] [--seed 1]
//
// WORK: the forest_map.py folder; COUNTS.csv: a,b,n_ab,n_ba,prr,model,w0. The channel numbers (prr, model, w0) are taken from
// the file, so that only the decisions are checked; --computed recomputes them with the C++ channel functions.

#include "../model/p0-cells-logic.h"

#include <cstdio>
#include <cstring>
#include <fstream>
#include <string>

int
main(int argc, char** argv)
{
    if (argc < 4)
    {
        std::fprintf(stderr, "usage: p0-cells-check WORK COUNTS.csv OUT_DIR [--computed] [flags]\n");
        return 2;
    }
    p0::CellsParams p;
    bool computed = false;
    for (int i = 4; i < argc; ++i)
    {
        std::string a = argv[i];
        auto val = [&]() { return std::string(argv[++i]); };
        if (a == "--computed")
        {
            computed = true;
        }
        else if (a == "--hello")
        {
            p.hello = std::stoi(val());
        }
        else if (a == "--usable")
        {
            p.usable = std::stod(val());
        }
        else if (a == "--near")
        {
            p.near = std::stod(val());
        }
        else if (a == "--near-strong")
        {
            p.nearStrong = std::stod(val());
        }
        else if (a == "--report-best")
        {
            p.reportBest = std::stoi(val());
        }
        else if (a == "--seed")
        {
            p.seed = std::stoull(val());
        }
        else
        {
            std::fprintf(stderr, "unknown flag %s\n", a.c_str());
            return 2;
        }
    }
    p0::ForestMap m = p0::LoadForestMap(argv[1]);
    auto pairs = p0::ReadPairs(argv[2], m, p, !computed);
    auto r = p0::RunCellsReference(m, pairs, p);
    std::string out = argv[3];
    for (const auto& [suffix, text] : {std::pair<std::string, const std::string*>{"nodes", &r.nodesCsv},
                                       {"cells", &r.cellsCsv},
                                       {"cgw", &r.cgwCsv},
                                       {"routes", &r.routesCsv}})
    {
        std::ofstream f(out + "/" + m.name + "-" + suffix + ".csv");
        f << *text;
    }
    std::printf("{\"map\": \"%s\", \"nodes\": %zu, \"cells\": %zu, \"pairs\": %zu, \"usable\": %d, \"split_cells\": %d}\n",
                m.name.c_str(), m.x.size(), r.cl.size(), pairs.size(), r.usableLinks, r.splitCells);
    return 0;
}
