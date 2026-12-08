// Layer 2 of phase 0 in C++ (p0-ai-logic.h) on the outputs of p0_cells.py, writing the files of the Python scripts, for the
// byte-by-byte check against them (chatlog 496-497):
//
//   p0-ai-check CELLS_DIR MAP OUT_DIR aicells  [--H 5] [--budget 10] [--extra 4] [--covers 8] [--differ 2] [--rounds 3]
//                                              [--add-candidates 8] [--seed 1] [--limit-first 300] [--limit-next 60]
//                                              [--nodes 5000] [--rho 5] [--fcam 0.3]
//       -> OUT_DIR/<map>-aicells3-solver.csv and .json (p0_aicells3.py --version solver)
//   p0-ai-check CELLS_DIR MAP OUT_DIR aiassign [--H 5] [--rounds 4] [--limit 60]
//       reads OUT_DIR/<map>-aicells.csv -> <map>-aiassign.csv and .json (p0_aiassign.py)
//   p0-ai-check CELLS_DIR MAP OUT_DIR aicost   [--rho 1,5] [--fcam 0.3]
//       reads OUT_DIR/<map>-aicells.csv and <map>-aiassign.csv -> <map>-aicost.csv and .json (p0_aicost.py)

#include "../model/p0-ai-logic.h"

#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>

using namespace p0;

namespace
{

std::vector<std::vector<std::string>>
Rows(const std::string& path)
{
    std::ifstream f(path);
    if (!f)
    {
        std::cerr << "cannot read " << path << "\n";
        std::exit(1);
    }
    std::vector<std::vector<std::string>> out;
    std::string line;
    std::getline(f, line);
    while (std::getline(f, line))
    {
        if (!line.empty())
        {
            out.push_back(SplitCsv(line));
        }
    }
    return out;
}

std::vector<Hex>
ReadAiCells(const std::string& path)
{
    std::vector<Hex> A;
    for (const auto& r : Rows(path))
    {
        A.push_back(Hex{std::stoi(r[0]), std::stoi(r[1])});
    }
    std::sort(A.begin(), A.end());
    return A;
}

void
Write(const std::string& path, const std::string& text)
{
    std::ofstream(path) << text;
}

} // namespace

int
main(int argc, char** argv)
{
    if (argc < 5)
    {
        std::cerr << "usage: p0-ai-check CELLS_DIR MAP OUT_DIR aicells|aiassign|aicost [flags]\n";
        return 1;
    }
    std::string C = argv[1], m = argv[2], out = argv[3], stage = argv[4];
    AiCellsParams ap;
    int H = 5, rounds = 4;
    double limit = 60.0, fcam = 0.3;
    std::string rho = stage == "aicost" ? "1,5" : "5";
    for (int i = 5; i + 1 < argc; i += 2)
    {
        std::string k = argv[i], v = argv[i + 1];
        if (k == "--H")
        {
            H = ap.H = std::stoi(v);
        }
        else if (k == "--budget")
        {
            ap.budget = std::stod(v);
        }
        else if (k == "--extra")
        {
            ap.extra = std::stoi(v);
        }
        else if (k == "--covers")
        {
            ap.covers = std::stoi(v);
        }
        else if (k == "--differ")
        {
            ap.differ = std::stoi(v);
        }
        else if (k == "--rounds")
        {
            ap.rounds = rounds = std::stoi(v);
        }
        else if (k == "--add-candidates")
        {
            ap.addCandidates = std::stoi(v);
        }
        else if (k == "--seed")
        {
            ap.seed = std::stoi(v);
        }
        else if (k == "--limit-first")
        {
            ap.limitFirst = std::stod(v);
        }
        else if (k == "--limit-next")
        {
            ap.limitNext = std::stod(v);
        }
        else if (k == "--nodes")
        {
            ap.nodes = std::stoi(v);
        }
        else if (k == "--limit")
        {
            limit = std::stod(v);
        }
        else if (k == "--rho")
        {
            rho = v;
        }
        else if (k == "--fcam")
        {
            fcam = ap.fcam = std::stod(v);
        }
        else
        {
            std::cerr << "unknown flag " << k << "\n";
            return 1;
        }
    }
    AiData d = LoadAiData(C, m);
    auto t0 = std::chrono::steady_clock::now();
    if (stage == "aicells")
    {
        if (stage == "aicells" && rho.find(',') == std::string::npos)
        {
            ap.rho = std::stod(rho);
        }
        AiCellsResult r = ChooseAiCells(d, ap);
        Write(out + "/" + m + "-aicells3-solver.csv", r.csv);
        Write(out + "/" + m + "-aicells3-solver.json", r.summary.Dump());
        std::cout << "{\"map\": \"" << m << "\", \"ai\": " << r.A.size() << ", \"judge_calls\": " << r.judgeCalls << "}\n";
        return 0;
    }
    std::vector<Hex> A = ReadAiCells(out + "/" + m + "-aicells.csv");
    if (stage == "aiassign")
    {
        auto ball = Balls(d, H);
        AssignResult r = Assign(d, ball, A, rounds, limit);
        double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::string csv, json;
        WriteAiAssign(d, A, r, H, secs, csv, json);
        Write(out + "/" + m + "-aiassign.csv", csv);
        Write(out + "/" + m + "-aiassign.json", json);
        std::cout << json << "\n";
        return 0;
    }
    if (stage == "aicost")
    {
        std::map<Hex, Hex> x;
        for (const auto& r : Rows(out + "/" + m + "-aiassign.csv"))
        {
            x[Hex{std::stoi(r[0]), std::stoi(r[1])}] = Hex{std::stoi(r[2]), std::stoi(r[3])};
        }
        std::vector<double> rhos;
        std::stringstream ss(rho);
        std::string item;
        while (std::getline(ss, item, ','))
        {
            rhos.push_back(std::stod(item));
        }
        std::string csv, json;
        WriteAiCost(d, A, x, rhos, fcam, csv, json);
        Write(out + "/" + m + "-aicost.csv", csv);
        Write(out + "/" + m + "-aicost.json", json);
        std::cout << json << "\n";
        return 0;
    }
    std::cerr << "unknown stage " << stage << "\n";
    return 1;
}
