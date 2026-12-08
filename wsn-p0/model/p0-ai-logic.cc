#include "p0-ai-logic.h"

#include "Highs.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <deque>
#include <fstream>
#include <limits>
#include <sstream>
#include <stdexcept>

namespace p0
{

namespace
{

const double E_TX = 0.000318156, E_RX = 0.0001942092, E_RX_FAIL = 0.0001150092, YEAR = 31536000.0, TAU = 0.0065;
const int PKT = 99, SIZE = 528;
const double INF = std::numeric_limits<double>::infinity();

struct Csv
{
    std::map<std::string, size_t> col;
    std::vector<std::vector<std::string>> rows;

    const std::string& At(size_t r, const std::string& name) const
    {
        return rows[r][col.at(name)];
    }

    int I(size_t r, const std::string& name) const
    {
        return std::stoi(At(r, name));
    }

    double F(size_t r, const std::string& name) const
    {
        return std::strtod(At(r, name).c_str(), nullptr);
    }
};

Csv
ReadCsv(const std::string& path)
{
    std::ifstream f(path);
    if (!f)
    {
        throw std::runtime_error("cannot read " + path);
    }
    Csv c;
    std::string line;
    std::getline(f, line);
    auto head = SplitCsv(line);
    for (size_t i = 0; i < head.size(); ++i)
    {
        c.col[head[i]] = i;
    }
    while (std::getline(f, line))
    {
        if (!line.empty() && line != "\r")
        {
            c.rows.push_back(SplitCsv(line));
        }
    }
    return c;
}

uint64_t
Key(int node, int dest)
{
    return (static_cast<uint64_t>(static_cast<uint32_t>(node)) << 32) | static_cast<uint32_t>(dest);
}

std::string
Str(const Hex& h)
{
    return "(" + std::to_string(h.q) + ", " + std::to_string(h.r) + ")";
}

Json
Cell(const Hex& h)
{
    return Json::Ints({h.q, h.r});
}

Json
Cells(const std::vector<Hex>& v)
{
    Json a = Json::Arr();
    for (const Hex& h : v)
    {
        a.Push(Cell(h));
    }
    return a;
}

double
Dist(const Hex& a, const Hex& b, double R)
{
    double ax, ay, bx, by;
    Centre(a, R, ax, ay);
    Centre(b, R, bx, by);
    return PyDist(ax, ay, bx, by);
}

/** p0_ch.hops_from: BFS from src over adj restricted to `inside` (null: everywhere). */
std::map<Hex, int>
HopsFrom(const Hex& src, const std::set<Hex>* inside, const std::map<Hex, std::vector<Hex>>& adj)
{
    std::map<Hex, int> d{{src, 0}};
    std::deque<Hex> todo{src};
    while (!todo.empty())
    {
        Hex h = todo.front();
        todo.pop_front();
        for (const Hex& g : adj.at(h))
        {
            if ((!inside || inside->count(g)) && !d.count(g))
            {
                d[g] = d[h] + 1;
                todo.push_back(g);
            }
        }
    }
    return d;
}

/** numpy.percentile(v, q), method linear. */
double
NpPercentile(std::vector<double> v, double q)
{
    std::sort(v.begin(), v.end());
    size_t n = v.size();
    double virt = static_cast<double>(n - 1) * (q / 100.0);
    if (virt >= static_cast<double>(n - 1))
    {
        return v[n - 1];
    }
    double prev = std::floor(virt);
    size_t i = static_cast<size_t>(prev);
    double a = v[i], b = v[i + 1];
    double t = virt - prev;
    double diff = b - a;
    return t >= 0.5 ? b - diff * (1 - t) : a + diff * t;
}

// ---------------------------------------------------------------- HiGHS, as scipy builds the model

struct Model
{
    int ncol{0};
    int nrow{0};
    std::vector<double> cost;
    std::vector<double> colLo;
    std::vector<double> colHi;
    std::vector<int> integer;  ///< empty: an LP
    std::vector<double> rowLo;
    std::vector<double> rowHi;
    std::vector<std::tuple<int, int, double>> nz;  ///< (row, column, value)
};

struct Solution
{
    bool hasX{false};
    std::vector<double> x;
    int status{4};
    double fun{0};
};

int
ScipyStatus(HighsModelStatus s)
{
    switch (s)
    {
    case HighsModelStatus::kOptimal:
        return 0;
    case HighsModelStatus::kTimeLimit:
    case HighsModelStatus::kIterationLimit:
        return 1;
    case HighsModelStatus::kInfeasible:
    case HighsModelStatus::kModelError:
        return 2;
    case HighsModelStatus::kUnbounded:
        return 3;
    default:
        return 4;
    }
}

/**
 * scipy.optimize.milp (lp = false) or linprog(method="highs") (lp = true): the constraint matrix in CSC with the rows of each
 * column ascending (csc_array of the stacked constraints), the options scipy sets, a fresh Highs per solve.
 */
Solution
Run(const Model& m, bool lp, double timeLimit, double gap, int nodeLimit)
{
    std::vector<std::tuple<int, int, double>> nz = m.nz;
    std::sort(nz.begin(), nz.end(), [](const auto& a, const auto& b) {
        return std::get<1>(a) != std::get<1>(b) ? std::get<1>(a) < std::get<1>(b) : std::get<0>(a) < std::get<0>(b);
    });
    HighsLp model;
    model.num_col_ = m.ncol;
    model.num_row_ = m.nrow;
    model.a_matrix_.num_col_ = m.ncol;
    model.a_matrix_.num_row_ = m.nrow;
    model.a_matrix_.format_ = MatrixFormat::kColwise;
    model.col_cost_ = m.cost;
    model.col_lower_ = m.colLo;
    model.col_upper_ = m.colHi;
    model.row_lower_ = m.rowLo;
    model.row_upper_ = m.rowHi;
    model.a_matrix_.start_.assign(m.ncol + 1, 0);
    for (const auto& e : nz)
    {
        model.a_matrix_.index_.push_back(std::get<0>(e));
        model.a_matrix_.value_.push_back(std::get<2>(e));
        ++model.a_matrix_.start_[std::get<1>(e) + 1];
    }
    for (int j = 0; j < m.ncol; ++j)
    {
        model.a_matrix_.start_[j + 1] += model.a_matrix_.start_[j];
    }
    if (!m.integer.empty())
    {
        for (int v : m.integer)
        {
            model.integrality_.push_back(v ? HighsVarType::kInteger : HighsVarType::kContinuous);
        }
    }
    Highs h;
    HighsOptions o;
    o.log_to_console = false;
    if (lp)
    {
        o.presolve = "on";
        o.highs_debug_level = 0;
        o.output_flag = false;
        o.simplex_strategy = 1;  // kSimplexStrategyDual
    }
    else
    {
        if (nodeLimit > 0)
        {
            o.mip_max_nodes = nodeLimit;
        }
        o.time_limit = timeLimit;
        if (gap >= 0)
        {
            o.mip_rel_gap = gap;
        }
    }
    Solution s;
    if (h.passOptions(o) == HighsStatus::kError)
    {
        s.status = ScipyStatus(h.getModelStatus());
        return s;
    }
    if (h.passModel(model) == HighsStatus::kError)
    {
        s.status = ScipyStatus(HighsModelStatus::kModelError);
        return s;
    }
    HighsStatus rs = h.run();
    HighsModelStatus ms = h.getModelStatus();
    s.status = ScipyStatus(ms);
    if (rs == HighsStatus::kError)
    {
        return s;
    }
    const HighsInfo& info = h.getInfo();
    bool isMip = !m.integer.empty() && std::any_of(m.integer.begin(), m.integer.end(), [](int v) { return v != 0; });
    bool limit = ms == HighsModelStatus::kTimeLimit || ms == HighsModelStatus::kIterationLimit ||
                 ms == HighsModelStatus::kSolutionLimit;
    bool mipFail = !(ms == HighsModelStatus::kOptimal || limit) || (limit && info.objective_function_value == kHighsInf);
    bool lpFail = ms != HighsModelStatus::kOptimal;
    if ((isMip && mipFail) || (!isMip && lpFail))
    {
        return s;
    }
    s.hasX = true;
    s.x = h.getSolution().col_value;
    s.fun = info.objective_function_value;
    return s;
}

// ---------------------------------------------------------------- algorithm 2

struct Solved
{
    std::map<Hex, Hex> x;
    double L{0};
    int status{0};
};

/** p0_aiassign.solve: steps 2-3 on the options `pairs`; w: weight of a device of each AI cell (empty: none). */
Solved
SolveAssign(const std::vector<Hex>& cells,
            const std::map<Hex, int>& n,
            const std::vector<std::pair<Hex, Hex>>& pairs,
            const std::map<std::pair<Hex, Hex>, int>& hop,
            const std::map<Hex, std::vector<Hex>>& adj,
            double limit,
            const std::map<Hex, double>& w)
{
    std::set<Hex> aiSet;
    for (const auto& pr : pairs)
    {
        aiSet.insert(pr.second);
    }
    std::vector<Hex> ai(aiSet.begin(), aiSet.end());
    std::map<Hex, int> ic, ia;
    for (size_t k = 0; k < cells.size(); ++k)
    {
        ic[cells[k]] = k;
    }
    for (size_t k = 0; k < ai.size(); ++k)
    {
        ia[ai[k]] = k;
    }
    std::map<std::pair<Hex, Hex>, int> ip;
    for (size_t k = 0; k < pairs.size(); ++k)
    {
        ip[pairs[k]] = k;
    }
    int P = pairs.size(), nc = cells.size(), na = ai.size();
    Model m;
    for (int p = 0; p < P; ++p)
    {
        const auto& [c, a] = pairs[p];
        m.nz.emplace_back(ic[c], p, 1.0);
        m.nz.emplace_back(nc + ia[a], p, static_cast<double>(n.at(c)) * (w.empty() ? 1.0 : w.at(a)));
    }
    for (int k = 0; k < na; ++k)
    {
        m.nz.emplace_back(nc + k, P, -1.0);
    }
    int r0 = nc + na;
    for (int p = 0; p < P; ++p)
    {
        const auto& [c, a] = pairs[p];
        if (c != a)
        {
            m.nz.emplace_back(r0, p, 1.0);
            for (const Hex& g : adj.at(c))
            {
                auto it = hop.find({g, a});
                if (it != hop.end() && it->second == hop.at({c, a}) - 1)
                {
                    m.nz.emplace_back(r0, ip.at({g, a}), -1.0);
                }
            }
            ++r0;
        }
    }
    m.ncol = P + 1;
    m.nrow = r0;
    for (int i = 0; i < r0; ++i)
    {
        m.rowLo.push_back(i < nc ? 1.0 : -INF);
        m.rowHi.push_back(i < nc ? 1.0 : 0.0);
    }
    for (int p = 0; p < P; ++p)
    {
        m.integer.push_back(1);
        m.colLo.push_back(pairs[p].first == pairs[p].second ? 1.0 : 0.0);
        m.colHi.push_back(1.0);
        m.cost.push_back(0.0);
    }
    m.integer.push_back(0);
    m.colLo.push_back(0.0);
    m.colHi.push_back(INF);
    m.cost.push_back(1.0);
    Solution r1 = Run(m, false, limit, 1e-2, 0);
    if (!r1.hasX)
    {
        throw std::runtime_error("assignment MILP of step 2 gave no solution");
    }
    Solved out;
    out.L = w.empty() ? std::ceil(r1.x[P] - 1e-6) : r1.x[P] * (1 + 1e-9);
    Model m2 = m;
    for (int p = 0; p < P; ++p)
    {
        m2.cost[p] = static_cast<double>(n.at(pairs[p].first) * hop.at(pairs[p]));
    }
    m2.cost[P] = 0.0;
    m2.colHi[P] = out.L;
    Solution r2 = Run(m2, false, limit, 1e-2, 0);
    const std::vector<double>& x = r2.hasX ? r2.x : r1.x;
    for (int p = 0; p < P; ++p)
    {
        if (x[p] > 0.5)
        {
            out.x[pairs[p].first] = pairs[p].second;
        }
    }
    out.status = std::max(r1.status, r2.status);
    return out;
}

// ---------------------------------------------------------------- algorithm 1 (p0_aicells3, solver version)

struct Piece
{
    std::vector<Hex> cells;
    std::map<Hex, int> ix;
    std::vector<std::vector<char>> M;
    std::vector<std::vector<int>> idx;
    std::vector<int64_t> n;

    Piece(const std::vector<Hex>& cs, const std::map<Hex, std::map<Hex, int>>& ball, const std::map<Hex, int>& nn)
        : cells(cs)
    {
        std::sort(cells.begin(), cells.end());
        for (size_t k = 0; k < cells.size(); ++k)
        {
            ix[cells[k]] = k;
        }
        size_t N = cells.size();
        M.assign(N, std::vector<char>(N, 0));
        for (const Hex& c : cells)
        {
            for (const auto& [g, h] : ball.at(c))
            {
                M[ix[c]][ix.at(g)] = 1;
            }
        }
        idx.resize(N);
        for (size_t k = 0; k < N; ++k)
        {
            for (size_t j = 0; j < N; ++j)
            {
                if (M[k][j])
                {
                    idx[k].push_back(j);
                }
            }
            n.push_back(nn.at(cells[k]));
        }
    }

    std::vector<int64_t> Counts(const std::vector<int>& S) const
    {
        std::vector<int64_t> c(cells.size(), 0);
        for (int s : S)
        {
            for (int j : idx[s])
            {
                ++c[j];
            }
        }
        return c;
    }
};

std::vector<int>
Greedy(const Piece& P)
{
    size_t N = P.cells.size();
    std::vector<char> unc(N, 1);
    std::vector<int64_t> gain(N, 0), dev(N, 0);
    for (size_t k = 0; k < N; ++k)
    {
        gain[k] = P.idx[k].size();
        for (int j : P.idx[k])
        {
            dev[k] += P.n[j];
        }
    }
    std::vector<int> order;
    while (std::any_of(unc.begin(), unc.end(), [](char v) { return v; }))
    {
        int g = 0;
        int64_t best = gain[0] * 10000000 + dev[0];
        for (size_t k = 1; k < N; ++k)
        {
            int64_t key = gain[k] * 10000000 + dev[k];
            if (key > best)
            {
                best = key;
                g = k;
            }
        }
        order.push_back(g);
        std::vector<int> fresh;
        for (int u : P.idx[g])
        {
            if (unc[u])
            {
                fresh.push_back(u);
            }
        }
        for (int u : fresh)
        {
            unc[u] = 0;
        }
        for (int u : fresh)
        {
            for (int v : P.idx[u])
            {
                gain[v] -= 1;
                dev[v] -= P.n[u];
            }
        }
    }
    return order;
}

std::vector<int>
Prune(const Piece& P, const std::vector<int>& order)
{
    std::vector<int> S = order;
    std::vector<int64_t> cnt = P.Counts(S);
    std::vector<int> seq(S.rbegin(), S.rend());
    for (int a : seq)
    {
        bool all2 = std::all_of(P.idx[a].begin(), P.idx[a].end(), [&](int j) { return cnt[j] >= 2; });
        if (all2)
        {
            S.erase(std::find(S.begin(), S.end(), a));
            for (int j : P.idx[a])
            {
                cnt[j] -= 1;
            }
        }
    }
    return S;
}

/** The cells g such that every cell of `only` has g in range (all cells when only is empty), less the cells of S. */
std::vector<char>
CoverAll(const Piece& P, const std::vector<int>& only, const std::vector<int>& S)
{
    size_t N = P.cells.size();
    std::vector<char> ok(N, 1);
    for (int u : only)
    {
        for (size_t j = 0; j < N; ++j)
        {
            ok[j] = ok[j] && P.M[u][j];
        }
    }
    for (int s : S)
    {
        ok[s] = 0;
    }
    return ok;
}

std::vector<int>
Merge(const Piece& P, std::vector<int> S)
{
    size_t N = P.cells.size();
    bool done = false;
    while (!done)
    {
        done = true;
        std::vector<int64_t> cnt = P.Counts(S);
        for (size_t i = 0; i < S.size() && done; ++i)
        {
            for (size_t j = i + 1; j < S.size(); ++j)
            {
                int a = S[i], b = S[j];
                bool touch = false;
                for (size_t k = 0; k < N && !touch; ++k)
                {
                    touch = P.M[a][k] && P.M[b][k];
                }
                if (!touch)
                {
                    continue;
                }
                std::vector<int> only;
                for (size_t k = 0; k < N; ++k)
                {
                    if ((P.M[a][k] || P.M[b][k]) && cnt[k] - P.M[a][k] - P.M[b][k] == 0)
                    {
                        only.push_back(k);
                    }
                }
                std::vector<char> ok = CoverAll(P, only, S);
                auto it = std::find(ok.begin(), ok.end(), 1);
                if (it != ok.end())
                {
                    int g = it - ok.begin();
                    std::vector<int> T;
                    for (int s : S)
                    {
                        if (s != a && s != b)
                        {
                            T.push_back(s);
                        }
                    }
                    T.push_back(g);
                    S = T;
                    done = false;
                    break;
                }
            }
        }
    }
    return S;
}

size_t
Differ(const std::vector<int>& S, const std::vector<int>& K)
{
    std::set<int> s(S.begin(), S.end());
    for (int k : K)
    {
        s.erase(k);
    }
    return s.size();
}

bool
SwapChain(const Piece& P, const std::vector<int>& S0, PyRandom& rng, int differ, std::vector<int>& out)
{
    std::vector<int> S = S0;
    for (int step = 0; step < 50; ++step)
    {
        std::vector<int64_t> cnt = P.Counts(S);
        int a = S[rng.RandBelow(S.size())];
        std::vector<int> only;
        for (size_t k = 0; k < P.cells.size(); ++k)
        {
            if (P.M[a][k] && cnt[k] == 1)
            {
                only.push_back(k);
            }
        }
        std::vector<char> ok = CoverAll(P, only, S);
        std::vector<int> cand;
        for (size_t k = 0; k < ok.size(); ++k)
        {
            if (ok[k])
            {
                cand.push_back(k);
            }
        }
        if (cand.empty())
        {
            continue;
        }
        std::vector<int> T;
        for (int s : S)
        {
            if (s != a)
            {
                T.push_back(s);
            }
        }
        T.push_back(cand[rng.RandBelow(cand.size())]);
        S = T;
        if (static_cast<int>(Differ(S, S0)) >= differ)
        {
            out = S;
            return true;
        }
    }
    return false;
}

std::pair<std::vector<std::vector<int>>, int>
Diverse(const Piece& P, const std::vector<std::vector<int>>& sets, int want, int differ, PyRandom& rng)
{
    std::vector<std::vector<int>> kept;
    auto far = [&](const std::vector<int>& S) {
        return std::all_of(kept.begin(), kept.end(), [&](const auto& K) { return static_cast<int>(Differ(S, K)) >= differ; });
    };
    for (const auto& S : sets)
    {
        if (far(S))
        {
            std::vector<int> s = S;
            std::sort(s.begin(), s.end());
            kept.push_back(s);
        }
        if (static_cast<int>(kept.size()) >= want)
        {
            return {kept, 0};
        }
    }
    int made = 0;
    for (int t = 0; t < 200; ++t)
    {
        if (static_cast<int>(kept.size()) >= want || kept.empty())
        {
            break;
        }
        std::vector<int> S;
        const auto& base = kept[rng.RandBelow(kept.size())];
        std::vector<int> b = base;
        if (SwapChain(P, b, rng, differ, S) && far(S))
        {
            std::sort(S.begin(), S.end());
            kept.push_back(S);
            ++made;
        }
    }
    return {kept, made};
}

std::vector<Hex>
DisjointBound(const Piece& P, const std::map<Hex, std::vector<Hex>>& adj, int H)
{
    std::set<Hex> inside(P.cells.begin(), P.cells.end());
    auto farFrom = [&](const Hex& s) { return HopsFrom(s, &inside, adj); };
    auto argmax = [&](const std::map<Hex, int>& d) {
        Hex best = P.cells[0];
        for (const Hex& c : P.cells)
        {
            int dc = d.at(c), db = d.at(best);
            if (dc > db || (dc == db && best < c))
            {
                best = c;
            }
        }
        return best;
    };
    std::map<Hex, int> d0 = farFrom(P.cells[0]);
    Hex first = argmax(d0);
    std::vector<Hex> taken{first};
    std::map<Hex, int> dmin = farFrom(first);
    while (true)
    {
        Hex c = argmax(dmin);
        if (dmin.at(c) <= 2 * H)
        {
            break;
        }
        taken.push_back(c);
        std::map<Hex, int> dn = farFrom(c);
        for (const Hex& g : P.cells)
        {
            dmin[g] = std::min(dmin.at(g), dn.at(g));
        }
    }
    return taken;
}

/** p0_aicells3.solve: the cover MILP with every variable costing 1 and extra rows (row, lo, hi). */
std::pair<bool, std::vector<int>>
SolveCover(const Piece& P,
           const std::vector<std::tuple<std::vector<double>, double, double>>& extra,
           double limit,
           int nodes,
           int& status)
{
    int N = P.cells.size();
    Model m;
    m.ncol = N;
    for (int i = 0; i < N; ++i)
    {
        for (int j : P.idx[i])
        {
            m.nz.emplace_back(i, j, 1.0);
        }
        m.rowLo.push_back(1.0);
        m.rowHi.push_back(INF);
    }
    int r = N;
    for (const auto& [row, lo, hi] : extra)
    {
        for (int j = 0; j < N; ++j)
        {
            if (row[j] != 0.0)
            {
                m.nz.emplace_back(r, j, row[j]);
            }
        }
        m.rowLo.push_back(lo);
        m.rowHi.push_back(hi);
        ++r;
    }
    m.nrow = r;
    m.cost.assign(N, 1.0);
    m.colLo.assign(N, 0.0);
    m.colHi.assign(N, 1.0);
    m.integer.assign(N, 1);
    Solution s = Run(m, false, limit * (nodes ? 10 : 1), -1, nodes);
    status = s.status;
    std::vector<int> S;
    if (!s.hasX)
    {
        return {false, S};
    }
    for (int j = 0; j < N; ++j)
    {
        if (s.x[j] > 0.5)
        {
            S.push_back(j);
        }
    }
    return {true, S};
}

double
Seconds(std::chrono::steady_clock::time_point t0)
{
    return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
}

std::pair<std::vector<std::vector<int>>, Json>
SolverCovers(const Piece& P, const AiCellsParams& a, PyRandom& rng)
{
    auto t0 = std::chrono::steady_clock::now();
    std::vector<int> heur = Merge(P, Prune(P, Greedy(P)));
    std::sort(heur.begin(), heur.end());
    int N = P.cells.size();
    Model lp;
    lp.ncol = N;
    lp.nrow = N;
    for (int i = 0; i < N; ++i)
    {
        for (int j : P.idx[i])
        {
            lp.nz.emplace_back(i, j, -1.0);
        }
        lp.rowLo.push_back(-INF);
        lp.rowHi.push_back(-1.0);
    }
    lp.cost.assign(N, 1.0);
    lp.colLo.assign(N, 0.0);
    lp.colHi.assign(N, 1.0);
    Solution ls = Run(lp, true, INF, -1, 0);
    int lb = static_cast<int>(std::ceil(ls.fun - 1e-6));
    Json info = Json::Obj();
    info.Add("heuristic", Json::Int(heur.size())).Add("lp", Json::Float(Round(ls.fun, 3))).Add("lower_bound", Json::Int(lb));
    std::vector<int> best;
    if (lb == static_cast<int>(heur.size()))
    {
        best = heur;
        info.Add("source", Json::Str("heuristic, optimal by the LP bound"));
    }
    else
    {
        int st = 0;
        std::vector<double> ones(N, 1.0);
        auto [has, S] = SolveCover(P, {{ones, 0.0, static_cast<double>(heur.size()) - 1}}, a.limitFirst, a.nodes, st);
        info.Add("milp_status", Json::Int(st));
        if (st == 0 && has)
        {
            best = S;
            info.Add("source", Json::Str("MILP optimal"));
        }
        else if (st == 2 || (st == 0 && !has))
        {
            best = heur;
            info.Add("source", Json::Str("heuristic, optimal (MILP infeasible)"));
        }
        else if (has)
        {
            best = S.size() < heur.size() ? S : heur;
            info.Add("source", Json::Str("MILP at its limit"));
        }
        else
        {
            best = heur;
            info.Add("source", Json::Str("heuristic (MILP gave nothing)"));
        }
    }
    int k = best.size();
    std::vector<std::vector<int>> covers{best};
    std::vector<std::tuple<std::vector<double>, double, double>> cuts;
    std::string stop = "enough";
    while (static_cast<int>(covers.size()) < a.covers)
    {
        std::vector<double> row(N, 0.0);
        for (int i : covers.back())
        {
            row[i] = 1;
        }
        cuts.emplace_back(row, 0.0, static_cast<double>(k - a.differ));
        std::vector<std::tuple<std::vector<double>, double, double>> extra{
            {std::vector<double>(N, 1.0), static_cast<double>(k), static_cast<double>(k)}};
        extra.insert(extra.end(), cuts.begin(), cuts.end());
        int st = 0;
        auto [has, S] = SolveCover(P, extra, a.limitNext, a.nodes, st);
        if (st == 2)
        {
            stop = "no other cover of this size";
            break;
        }
        if (!has)
        {
            stop = "limit (status " + std::to_string(st) + ")";
            break;
        }
        covers.push_back(S);
    }
    int made = 0;
    if (static_cast<int>(covers.size()) < a.covers && stop.rfind("limit", 0) == 0)
    {
        auto dv = Diverse(P, covers, a.covers, a.differ, rng);
        covers = dv.first;
        made = dv.second;
    }
    info.Add("k", Json::Int(k))
        .Add("covers", Json::Int(covers.size()))
        .Add("stop", Json::Str(stop))
        .Add("from_chains", Json::Int(made))
        .Add("seconds", Json::Float(Round(Seconds(t0), 2)));
    return {covers, info};
}

struct Score
{
    double peak{0};
    int hot{-1};
    Hex hotCell;
    Hex hotAi;
    std::map<Hex, Hex> x;
    double total{0};
    int lostMax{0};
    double lostMean{0};
};

using Rank = std::tuple<double, int, double>;

class Judge
{
  public:
    Judge(const AiData& d, const std::map<Hex, std::map<Hex, int>>& ball, const AiCellsParams& p)
        : m_d(d),
          m_ball(ball)
    {
        m_unit = p.fcam * p.rho / 3600 * SIZE / PKT / 1000;
    }

    const Score& operator()(std::vector<Hex> A)
    {
        std::sort(A.begin(), A.end());
        A.erase(std::unique(A.begin(), A.end()), A.end());
        auto it = m_cache.find(A);
        if (it != m_cache.end())
        {
            return it->second;
        }
        ++m_calls;
        Score s;
        s.x = Assign(m_d, m_ball, A, 4, 60.0).x;
        CostResult c = Cost(m_d, A, s.x);
        auto J = Joules(c);
        int hot = -1;
        double hv = 0, total = 0;
        for (const auto& [j, v] : J)
        {
            if (hot < 0 || v > hv || (v == hv && j < hot))
            {
                hot = j;
                hv = v;
            }
            total += v;
        }
        s.hot = hot;
        s.peak = hv * m_unit;
        s.hotCell = m_d.where.at(hot);
        s.hotAi = s.x.at(s.hotCell);
        s.total = total * m_unit;
        std::set<Hex> As(A.begin(), A.end());
        std::map<Hex, int> only;
        for (const Hex& c0 : m_d.cells)
        {
            std::vector<Hex> mine;
            for (const auto& [g, h] : m_ball.at(c0))
            {
                if (As.count(g))
                {
                    mine.push_back(g);
                }
            }
            if (mine.size() == 1)
            {
                ++only[mine[0]];
            }
        }
        int mx = 0, sum = 0;
        for (const Hex& a : A)
        {
            int v = only.count(a) ? only[a] : 0;
            mx = std::max(mx, v);
            sum += v;
        }
        s.lostMax = mx;
        s.lostMean = Round(static_cast<double>(sum) / A.size(), 2);
        return m_cache.emplace(A, s).first->second;
    }

    Rank R(const std::vector<Hex>& A)
    {
        const Score& s = (*this)(A);
        return Rank{Round(s.peak, 2), s.lostMax, Round(s.total, 1)};
    }

    std::vector<std::pair<Hex, double>> Branch(const std::vector<Hex>& A)
    {
        const Score& s = (*this)(A);
        std::vector<Hex> As = A;
        std::sort(As.begin(), As.end());
        return Cost(m_d, As, s.x, s.hot).carried;
    }

    int Calls() const
    {
        return m_calls;
    }

  private:
    const AiData& m_d;
    const std::map<Hex, std::map<Hex, int>>& m_ball;
    double m_unit{0};
    std::map<std::vector<Hex>, Score> m_cache;
    int m_calls{0};
};

std::vector<Hex>
Minus(const std::vector<Hex>& A, const Hex& h)
{
    std::vector<Hex> B;
    for (const Hex& a : A)
    {
        if (a != h)
        {
            B.push_back(a);
        }
    }
    return B;
}

std::vector<Hex>
Plus(std::vector<Hex> A, const Hex& g)
{
    if (std::find(A.begin(), A.end(), g) == A.end())
    {
        A.push_back(g);
    }
    std::sort(A.begin(), A.end());
    return A;
}

Json
RowOf(Judge& judge, const std::vector<Hex>& A, const std::string& what)
{
    const Score& s = judge(A);
    std::vector<Hex> sa = A;
    std::sort(sa.begin(), sa.end());
    Json r = Json::Obj();
    r.Add("ai", Json::Int(A.size()))
        .Add("what", Json::Str(what))
        .Add("peak", Json::Float(Round(s.peak, 3)))
        .Add("hot_ai", Cell(s.hotAi))
        .Add("hot_node", Json::Int(s.hot))
        .Add("lost_max", Json::Int(s.lostMax))
        .Add("lost_mean", Json::Float(s.lostMean))
        .Add("cells", Cells(sa));
    return r;
}

} // namespace

// ---------------------------------------------------------------- inputs

std::pair<int, double>
AiData::Route(int node, int dest) const
{
    auto it = route.find(Key(node, dest));
    if (it == route.end())
    {
        throw std::runtime_error("no route " + std::to_string(node) + " -> " + std::to_string(dest));
    }
    return it->second;
}

AiData
LoadAiData(const std::string& C, const std::string& m)
{
    AiData d;
    d.map = m;
    {
        std::ifstream f(C + "/" + m + "-cells.json");
        std::stringstream ss;
        ss << f.rdbuf();
        std::string s = ss.str();
        size_t i = s.find("\"R\":");
        if (i == std::string::npos)
        {
            throw std::runtime_error("no R in cells.json");
        }
        d.R = std::strtod(s.c_str() + i + 4, nullptr);
    }
    Csv cells = ReadCsv(C + "/" + m + "-cells.csv");
    for (size_t r = 0; r < cells.rows.size(); ++r)
    {
        Hex h{cells.I(r, "q"), cells.I(r, "r")};
        d.cells.push_back(h);
        d.adj[h];
        d.nodes[h] = cells.I(r, "nodes");
        d.cl[h] = cells.I(r, "cl");
    }
    std::sort(d.cells.begin(), d.cells.end());
    Csv cgw = ReadCsv(C + "/" + m + "-cgw.csv");
    for (size_t r = 0; r < cgw.rows.size(); ++r)
    {
        Hex a{cgw.I(r, "qA"), cgw.I(r, "rA")}, b{cgw.I(r, "qB"), cgw.I(r, "rB")};
        d.adj[a].push_back(b);
        d.adj[b].push_back(a);
        double e = 1 / cgw.F(r, "quality");
        int ga = cgw.I(r, "gwA"), gb = cgw.I(r, "gwB");
        d.gw[{a, b}] = {ga, gb, e};
        d.gw[{b, a}] = {gb, ga, e};
        d.gwNodes.insert(ga);
        d.gwNodes.insert(gb);
    }
    for (auto& kv : d.adj)
    {
        std::sort(kv.second.begin(), kv.second.end());
    }
    Csv routes = ReadCsv(C + "/" + m + "-routes.csv");
    for (size_t r = 0; r < routes.rows.size(); ++r)
    {
        d.route[Key(routes.I(r, "node"), routes.I(r, "dest"))] = {routes.I(r, "next"), routes.F(r, "etx")};
    }
    Csv nodes = ReadCsv(C + "/" + m + "-nodes.csv");
    for (size_t r = 0; r < nodes.rows.size(); ++r)
    {
        Hex h{nodes.I(r, "q"), nodes.I(r, "r")};
        int j = nodes.I(r, "node");
        d.members[h].push_back(j);
        d.where[j] = h;
    }
    std::ifstream chf(C + "/" + m + "-ch.csv");
    if (chf)
    {
        Csv ch = ReadCsv(C + "/" + m + "-ch.csv");
        for (size_t r = 0; r < ch.rows.size(); ++r)
        {
            d.chCells.insert(Hex{ch.I(r, "q"), ch.I(r, "r")});
        }
    }
    return d;
}

std::map<Hex, std::map<Hex, int>>
Balls(const AiData& d, int H)
{
    std::map<Hex, std::map<Hex, int>> out;
    for (const Hex& c : d.cells)
    {
        std::map<Hex, int> dist{{c, 0}};
        std::deque<Hex> todo{c};
        while (!todo.empty())
        {
            Hex h = todo.front();
            todo.pop_front();
            if (dist[h] < H)
            {
                for (const Hex& g : d.adj.at(h))
                {
                    if (!dist.count(g))
                    {
                        dist[g] = dist[h] + 1;
                        todo.push_back(g);
                    }
                }
            }
        }
        out[c] = dist;
    }
    return out;
}

// ---------------------------------------------------------------- algorithm 3

void
Acc::Add(int k, double v)
{
    auto it = pos.find(k);
    if (it == pos.end())
    {
        pos[k] = keys.size();
        keys.push_back(k);
        vals.push_back(0.0 + v);
    }
    else
    {
        vals[it->second] += v;
    }
}

double
Acc::Get(int k) const
{
    auto it = pos.find(k);
    return it == pos.end() ? 0.0 : vals[it->second];
}

CostResult
Cost(const AiData& d, const std::vector<Hex>& A, const std::map<Hex, Hex>& x, int trace)
{
    (void)A;
    CostResult res;
    std::map<std::string, size_t> mpos;
    auto medium = [&](const std::string& k, double v) {
        auto it = mpos.find(k);
        if (it == mpos.end())
        {
            mpos[k] = res.medium.size();
            res.medium.emplace_back(k, 0.0 + v);
        }
        else
        {
            res.medium[it->second].second += v;
        }
    };
    std::map<Hex, size_t> cpos;
    auto carried = [&](const Hex& c, double v) {
        auto it = cpos.find(c);
        if (it == cpos.end())
        {
            cpos[c] = res.carried.size();
            res.carried.emplace_back(c, 0.0 + v);
        }
        else
        {
            res.carried[it->second].second += v;
        }
    };
    auto walk = [&](const std::string& cell, int s, int t, double f) {
        while (s != t)
        {
            auto [nxt, e] = d.Route(s, t);
            double e1 = e - (nxt != t ? d.Route(nxt, t).second : 0.0);
            if (1.0 > e1)
            {
                e1 = 1.0;
            }
            res.tx.Add(s, f * e1);
            res.rx.Add(nxt, f);
            res.rxf.Add(nxt, f * (e1 - 1));
            medium(cell, f * e1);
            s = nxt;
        }
    };
    std::map<Hex, std::vector<Hex>> by;
    for (const auto& [c, a] : x)
    {
        by[a].push_back(c);
    }
    for (const auto& [a, mine] : by)
    {
        std::map<Hex, int> dd = HopsFrom(a, nullptr, d.adj);
        double cax, cay;
        Centre(a, d.R, cax, cay);
        // flow: a Counter in insertion order
        std::vector<Hex> fkeys;
        std::map<Hex, int64_t> flow;
        auto addFlow = [&](const Hex& c, int64_t v) {
            if (!flow.count(c))
            {
                fkeys.push_back(c);
                flow[c] = 0;
            }
            flow[c] += v;
        };
        for (const Hex& c : mine)
        {
            addFlow(c, d.members.count(c) ? d.members.at(c).size() : 0);
        }
        std::map<Hex, Hex> nxt;
        int maxd = 0;
        for (const Hex& c : mine)
        {
            maxd = std::max(maxd, dd.at(c));
        }
        for (int L = maxd; L > 0; --L)
        {
            std::vector<Hex> lev;
            for (const Hex& c : fkeys)
            {
                if (dd.at(c) == L)
                {
                    lev.push_back(c);
                }
            }
            std::stable_sort(lev.begin(), lev.end(), [&](const Hex& u, const Hex& v) {
                return flow[u] != flow[v] ? flow[u] > flow[v] : u < v;
            });
            for (const Hex& c : lev)
            {
                std::vector<Hex> opts, inside;
                for (const Hex& g : d.adj.at(c))
                {
                    auto it = dd.find(g);
                    if (it != dd.end() && it->second == L - 1)
                    {
                        opts.push_back(g);
                    }
                }
                for (const Hex& g : opts)
                {
                    auto it = x.find(g);
                    if (it != x.end() && it->second == a)
                    {
                        inside.push_back(g);
                    }
                }
                if (!inside.empty())
                {
                    opts = inside;
                }
                Hex best = opts[0];
                int64_t bf = flow.count(best) ? flow[best] : 0;
                double bd = Dist(best, a, d.R);
                for (size_t k = 1; k < opts.size(); ++k)
                {
                    const Hex& g = opts[k];
                    int64_t gf = flow.count(g) ? flow[g] : 0;
                    double gd = Dist(g, a, d.R);
                    if (std::make_tuple(gf, gd, g.q, g.r) < std::make_tuple(bf, bd, best.q, best.r))
                    {
                        best = g;
                        bf = gf;
                        bd = gd;
                    }
                }
                nxt[c] = best;
                addFlow(best, flow[c]);
            }
        }
        // inflow: cell -> Counter(node -> frames per second), insertion order
        std::map<Hex, std::vector<std::pair<int, double>>> inflow;
        auto addIn = [&](const Hex& c, int j, double v) {
            auto& vec = inflow[c];
            for (auto& e : vec)
            {
                if (e.first == j)
                {
                    e.second += v;
                    return;
                }
            }
            vec.emplace_back(j, 0.0 + v);
        };
        std::vector<Hex> cellsSet = PySetOrder(fkeys);
        for (const Hex& c : mine)
        {
            res.hops[c] = dd.at(c);
        }
        for (const Hex& c : mine)
        {
            for (int j : d.members.at(c))
            {
                addIn(c, j, 1.0);
            }
        }
        std::vector<Hex> order = cellsSet;
        std::stable_sort(order.begin(), order.end(), [&](const Hex& u, const Hex& v) { return -dd.at(u) < -dd.at(v); });
        for (const Hex& c : order)
        {
            std::string ck = Str(c);
            if (c == a)
            {
                int t = d.cl.at(a);
                auto in = inflow[c];
                for (const auto& [s, f] : in)
                {
                    walk(ck, s, t, f);
                }
                continue;
            }
            Hex p = nxt.at(c);
            auto [gOut, gIn, e] = d.gw.at({c, p});
            auto in = inflow[c];
            double tot = 0.0;
            for (const auto& [s, f] : in)
            {
                tot += f;
            }
            for (const auto& [s, f] : in)
            {
                walk(ck, s, gOut, f);
            }
            res.tx.Add(gOut, tot * e);
            res.rx.Add(gIn, tot);
            res.rxf.Add(gIn, tot * (e - 1));
            Hex lo = c < p ? c : p, hi = c < p ? p : c;
            medium("(" + Str(lo) + ", " + Str(hi) + ")", tot * e);
            addIn(p, gIn, tot);
        }
        if (trace >= 0)
        {
            for (const Hex& c0 : mine)
            {
                double f0 = static_cast<double>(d.members.at(c0).size());
                Hex c = c0;
                std::vector<std::pair<int, double>> ins;
                for (int j : d.members.at(c0))
                {
                    ins.emplace_back(j, 1.0);
                }
                std::vector<Hex> path;
                double got = 0.0;
                while (true)
                {
                    path.push_back(c);
                    int t = c == a ? d.cl.at(a) : std::get<0>(d.gw.at({c, nxt.at(c)}));
                    for (const auto& [s0, f] : ins)
                    {
                        int u = s0;
                        bool hit = u == trace;
                        while (u != t && !hit)
                        {
                            u = d.Route(u, t).first;
                            hit = u == trace;
                        }
                        if (hit)
                        {
                            got += f;
                        }
                    }
                    if (got > 0 || c == a)
                    {
                        break;
                    }
                    Hex n1 = nxt.at(c);
                    ins = {{std::get<1>(d.gw.at({c, n1})), f0}};
                    c = n1;
                }
                if (got > 0)
                {
                    res.through[c0] += got;
                    for (const Hex& c1 : path)
                    {
                        carried(c1, got);
                    }
                }
            }
        }
    }
    return res;
}

std::vector<std::pair<int, double>>
Joules(const CostResult& c)
{
    std::vector<std::pair<int, double>> out;
    for (int j : PySetUnionOrder(c.tx.keys, c.rx.keys))
    {
        out.emplace_back(j, (c.tx.Get(j) * E_TX + c.rx.Get(j) * E_RX + c.rxf.Get(j) * E_RX_FAIL) * YEAR);
    }
    return out;
}

void
WriteAiCost(const AiData& d,
            const std::vector<Hex>& A,
            const std::map<Hex, Hex>& x,
            const std::vector<double>& rhos,
            double fcam,
            std::string& csv,
            std::string& json)
{
    CostResult c = Cost(d, A, x);
    std::vector<double> unit;
    for (double r : rhos)
    {
        unit.push_back(fcam * r / 3600 * SIZE / PKT);
    }
    std::set<int> aiNodes;
    std::set<Hex> As(A.begin(), A.end());
    for (const Hex& a : A)
    {
        aiNodes.insert(d.cl.at(a));
    }
    std::map<int, std::string> role;
    for (const Hex& h : d.cells)
    {
        role[d.cl.at(h)] = As.count(h) ? "AI" : "CL";
    }
    std::set<int> nodeSet(c.tx.keys.begin(), c.tx.keys.end());
    nodeSet.insert(c.rx.keys.begin(), c.rx.keys.end());
    std::map<int, double> J1;
    for (const auto& [j, v] : Joules(c))
    {
        J1[j] = v;
    }
    std::ostringstream f;
    f << "node,q,r,role,sent,received,heard_failed";
    for (double r : rhos)
    {
        f << ",J_rho" << Fmt("%g", r);
    }
    f << "\n";
    for (int j : nodeSet)
    {
        auto it = role.find(j);
        std::string rl = it != role.end() ? it->second : (d.gwNodes.count(j) ? "CGW" : "other");
        const Hex& h = d.where.at(j);
        f << j << "," << h.q << "," << h.r << "," << rl << "," << Fmt("%.4f", c.tx.Get(j)) << "," << Fmt("%.4f", c.rx.Get(j))
          << "," << Fmt("%.4f", c.rxf.Get(j));
        for (size_t k = 0; k < rhos.size(); ++k)
        {
            f << "," << Fmt("%.1f", J1[j] * unit[k]);
        }
        f << "\n";
    }
    csv = f.str();
    std::map<Hex, int64_t> load;
    for (const auto& [cc, a] : x)
    {
        load[a] += d.nodes.at(cc);
    }
    int64_t maxLoad = 0;
    for (const auto& kv : load)
    {
        maxLoad = std::max(maxLoad, kv.second);
    }
    std::vector<int> relay;
    for (int j : nodeSet)
    {
        if (!aiNodes.count(j))
        {
            relay.push_back(j);
        }
    }
    size_t top = 0;
    for (size_t k = 1; k < c.medium.size(); ++k)
    {
        if (c.medium[k].second > c.medium[top].second)
        {
            top = k;
        }
    }
    int64_t N = 0, hopSum = 0;
    for (const Hex& h : d.cells)
    {
        N += d.nodes.at(h);
    }
    for (const auto& [h, k] : c.hops)
    {
        hopSum += d.nodes.at(h) * k;
    }
    double txSum = 0.0;
    for (double v : c.tx.vals)
    {
        txSum += v;
    }
    Json s = Json::Obj();
    s.Add("map", Json::Str(d.map))
        .Add("ai", Json::Int(A.size()))
        .Add("devices", Json::Int(N))
        .Add("max_load", Json::Int(maxLoad))
        .Add("hops_mean", Json::Float(Round(static_cast<double>(hopSum) / N, 3)))
        .Add("attempts_per_frame", Json::Float(Round(txSum / N, 3)));
    for (size_t k = 0; k < rhos.size(); ++k)
    {
        std::vector<double> rv;
        double rmax = -INF, amax = -INF;
        for (int j : relay)
        {
            double v = J1[j] * unit[k];
            rv.push_back(v);
            rmax = std::max(rmax, v);
        }
        for (int j : aiNodes)
        {
            if (J1.count(j))
            {
                amax = std::max(amax, J1[j] * unit[k]);
            }
        }
        Json r = Json::Obj();
        r.Add("busy_max", Json::Float(Round(c.medium[top].second * unit[k] * TAU, 5)))
            .Add("busy_where", Json::Str(c.medium[top].first))
            .Add("relay_max_J", Json::Float(Round(rmax, 1)))
            .Add("relay_p99_J", Json::Float(Round(NpPercentile(rv, 99), 1)))
            .Add("ai_max_J", Json::Float(Round(amax, 1)));
        s.Add("rho" + Fmt("%g", rhos[k]), r);
    }
    json = s.Dump();
}

// ---------------------------------------------------------------- algorithm 2

AssignResult
Assign(const AiData& d, const std::map<Hex, std::map<Hex, int>>& ball, const std::vector<Hex>& A, int rounds, double limit)
{
    std::map<std::pair<Hex, Hex>, int> hop;
    for (const Hex& c : d.cells)
    {
        for (const Hex& a : A)
        {
            auto it = ball.at(c).find(a);
            if (it != ball.at(c).end())
            {
                hop[{c, a}] = it->second;
            }
        }
    }
    std::vector<Hex> opt;
    for (const Hex& c : d.cells)
    {
        if (std::any_of(A.begin(), A.end(), [&](const Hex& a) { return hop.count({c, a}) > 0; }))
        {
            opt.push_back(c);
        }
    }
    std::vector<std::pair<Hex, Hex>> pairs;
    for (const auto& kv : hop)
    {
        pairs.push_back(kv.first);
    }
    AssignResult out;
    Solved s0 = SolveAssign(opt, d.nodes, pairs, hop, d.adj, limit, {});
    out.bound = static_cast<int64_t>(s0.L);
    out.status = s0.status;
    std::map<Hex, Hex> x = s0.x;
    if (rounds)
    {
        std::vector<double> peaks;
        double bestPeak = 0;
        std::map<Hex, Hex> bestX;
        int bestK = -1;
        std::map<Hex, double> w;
        for (int k = 0; k <= rounds; ++k)
        {
            auto J = Joules(Cost(d, A, x));
            std::unordered_map<int, double> Jm;
            for (const auto& [j, v] : J)
            {
                Jm[j] = v;
            }
            std::map<Hex, double> hot;
            for (const auto& [c, a] : x)
            {
                double v = hot.count(a) ? hot[a] : 0.0;
                for (int j : d.members.at(c))
                {
                    auto it = Jm.find(j);
                    if (it != Jm.end() && it->second > v)
                    {
                        v = it->second;
                    }
                }
                hot[a] = v;
            }
            double pk = 0;
            bool first = true;
            for (const auto& kv : hot)
            {
                if (first || kv.second > pk)
                {
                    pk = kv.second;
                    first = false;
                }
            }
            peaks.push_back(pk);
            if (bestK < 0 || pk < bestPeak)
            {
                bestPeak = pk;
                bestX = x;
                bestK = k;
            }
            if (k == rounds)
            {
                break;
            }
            std::map<Hex, int64_t> ld;
            for (const auto& [c, a] : x)
            {
                ld[a] += d.nodes.at(c);
            }
            std::map<Hex, double> nw;
            for (const Hex& a : A)
            {
                nw[a] = w.empty() ? hot.at(a) / ld.at(a) : std::sqrt(w.at(a) * hot.at(a) / ld.at(a));
            }
            w = nw;
            Solved s1 = SolveAssign(opt, d.nodes, pairs, hop, d.adj, limit, w);
            x = s1.x;
            out.status = std::max(out.status, s1.status);
        }
        x = bestX;
        for (double p : peaks)
        {
            out.hottestByRound.push_back(Round(p / peaks[0], 4));
        }
        out.keptRound = bestK;
    }
    out.x = x;
    for (const auto& [c, a] : x)
    {
        out.hops[c] = hop.at({c, a});
    }
    return out;
}

void
WriteAiAssign(const AiData& d,
              const std::vector<Hex>& A,
              const AssignResult& r,
              int H,
              double seconds,
              std::string& csv,
              std::string& json)
{
    std::ostringstream f;
    f << "q,r,ai_q,ai_r,hops,devices\n";
    for (const auto& [c, a] : r.x)
    {
        f << c.q << "," << c.r << "," << a.q << "," << a.r << "," << r.hops.at(c) << "," << d.nodes.at(c) << "\n";
    }
    csv = f.str();
    std::map<Hex, int64_t> load;
    for (const auto& [c, a] : r.x)
    {
        load[a] += d.nodes.at(c);
    }
    int64_t mx = 0, N = 0, hs = 0;
    int hmax = 0, atH = 0;
    for (const auto& kv : load)
    {
        mx = std::max(mx, kv.second);
    }
    for (const Hex& h : d.cells)
    {
        N += d.nodes.at(h);
    }
    for (const auto& [c, h] : r.hops)
    {
        hs += d.nodes.at(c) * h;
        hmax = std::max(hmax, h);
        atH += h == H;
    }
    std::map<Hex, std::set<Hex>> by;
    for (const auto& [c, a] : r.x)
    {
        by[a].insert(c);
    }
    int split = 0;
    for (const auto& [a, cs] : by)
    {
        split += HopsFrom(a, &cs, d.adj).size() < cs.size();
    }
    double mean = static_cast<double>(N) / A.size();
    Json s = Json::Obj();
    s.Add("map", Json::Str(d.map))
        .Add("H", Json::Int(H))
        .Add("mode", Json::Str("balanced"))
        .Add("ai", Json::Int(A.size()))
        .Add("cells", Json::Int(d.cells.size()))
        .Add("assigned", Json::Int(r.x.size()))
        .Add("max_load", Json::Int(mx))
        .Add("mean_load", Json::Float(Round(mean, 1)))
        .Add("ratio", Json::Float(Round(static_cast<double>(mx) / mean, 3)))
        .Add("hops_mean", Json::Float(Round(static_cast<double>(hs) / N, 3)))
        .Add("hops_max", Json::Int(hmax))
        .Add("at_H", Json::Int(atH))
        .Add("split_regions", Json::Int(split))
        .Add("bound", Json::Int(r.bound))
        .Add("status", Json::Int(r.status));
    if (r.keptRound >= 0)
    {
        Json h = Json::Arr();
        for (double v : r.hottestByRound)
        {
            h.Push(Json::Float(v));
        }
        s.Add("hottest_by_round", h).Add("kept_round", Json::Int(r.keptRound));
    }
    s.Add("seconds", Json::Float(Round(seconds, 2)));
    json = s.Dump();
}

// ---------------------------------------------------------------- algorithm 1

AiCellsResult
ChooseAiCells(const AiData& d, const AiCellsParams& a)
{
    auto tAll = std::chrono::steady_clock::now();
    Json T = Json::Obj();
    std::map<std::string, double> times;
    auto t0 = std::chrono::steady_clock::now();
    auto ball = Balls(d, a.H);
    std::vector<std::vector<Hex>> parts;
    {
        std::set<Hex> left(d.cells.begin(), d.cells.end());
        while (!left.empty())
        {
            auto hp = HopsFrom(*left.begin(), &left, d.adj);
            std::vector<Hex> p;
            for (const auto& kv : hp)
            {
                p.push_back(kv.first);
                left.erase(kv.first);
            }
            parts.push_back(p);
        }
    }
    times["1"] = Round(Seconds(t0), 2);
    PyRandom rng(a.seed);
    std::vector<std::pair<size_t, Json>> pieceInfo;
    std::vector<std::vector<std::vector<Hex>>> byPiece;
    t0 = std::chrono::steady_clock::now();
    for (const auto& p : parts)
    {
        Piece P(p, ball, d.nodes);
        auto [covs, inf] = SolverCovers(P, a, rng);
        std::vector<Hex> lb = DisjointBound(P, d.adj, a.H);
        inf.Add("disjoint_bound", Json::Int(lb.size())).Add("bound_cells", Cells(lb));
        std::vector<std::vector<Hex>> cv;
        for (const auto& S : covs)
        {
            std::vector<Hex> v;
            for (int i : S)
            {
                v.push_back(P.cells[i]);
            }
            cv.push_back(v);
        }
        byPiece.push_back(cv);
        pieceInfo.emplace_back(p.size(), inf);
    }
    size_t K = 0;
    for (const auto& cv : byPiece)
    {
        K = std::max(K, cv.size());
    }
    std::vector<std::vector<Hex>> covers;
    for (size_t k = 0; k < K; ++k)
    {
        std::vector<Hex> S;
        for (const auto& cv : byPiece)
        {
            const auto& part = k < cv.size() ? cv[k] : cv[0];
            S.insert(S.end(), part.begin(), part.end());
        }
        std::sort(S.begin(), S.end());
        covers.push_back(S);
    }
    times["2"] = Round(Seconds(t0), 2);
    Judge judge(d, ball, a);
    t0 = std::chrono::steady_clock::now();
    size_t kbest = 0;
    Rank rbest;
    for (size_t k = 0; k < covers.size(); ++k)
    {
        Rank r = judge.R(covers[k]);
        if (k == 0 || r < rbest)
        {
            rbest = r;
            kbest = k;
        }
    }
    std::vector<Hex> A = covers[kbest];
    times["3"] = Round(Seconds(t0), 2);
    Json trail = Json::Arr();
    {
        Json peaks = Json::Arr(), lost = Json::Arr();
        for (const auto& S : covers)
        {
            peaks.Push(Json::Float(Round(judge(S).peak, 3)));
            lost.Push(Json::Int(judge(S).lostMax));
        }
        Json r = Json::Obj();
        r.Add("step", Json::Int(3))
            .Add("ai", Json::Int(A.size()))
            .Add("peak", Json::Float(Round(judge(A).peak, 3)))
            .Add("cover", Json::Int(kbest))
            .Add("peaks", peaks)
            .Add("lost", lost);
        trail.Push(r);
    }
    double t4 = 0, t6 = 0;
    bool had4 = false, had6 = false;
    auto swaps = [&](std::vector<Hex> As) {
        auto t = std::chrono::steady_clock::now();
        for (int rnd = 0; rnd < a.rounds; ++rnd)
        {
            Score s = judge(As);
            Hex h = s.hotAi;
            std::map<Hex, int> near{{h, 0}};
            std::deque<Hex> todo{h};
            while (!todo.empty())
            {
                Hex u = todo.front();
                todo.pop_front();
                if (near[u] < 2)
                {
                    for (const Hex& g : d.adj.at(u))
                    {
                        if (!near.count(g))
                        {
                            near[g] = near[u] + 1;
                            todo.push_back(g);
                        }
                    }
                }
            }
            std::vector<Hex> cand;
            for (const auto& [g, k] : near)
            {
                if (std::find(As.begin(), As.end(), g) != As.end())
                {
                    continue;
                }
                std::vector<Hex> B = Plus(Minus(As, h), g);
                bool keeps = std::all_of(d.cells.begin(), d.cells.end(), [&](const Hex& c) {
                    return std::any_of(B.begin(), B.end(), [&](const Hex& b) { return ball.at(c).count(b) > 0; });
                });
                if (keeps)
                {
                    cand.push_back(g);
                }
            }
            if (cand.empty())
            {
                break;
            }
            Hex best = cand[0];
            Rank rb = judge.R(Plus(Minus(As, h), best));
            for (size_t k = 1; k < cand.size(); ++k)
            {
                Rank r = judge.R(Plus(Minus(As, h), cand[k]));
                if (r < rb)
                {
                    rb = r;
                    best = cand[k];
                }
            }
            std::vector<Hex> B = Plus(Minus(As, h), best);
            double pb = judge(B).peak;
            Json cj = Cells(cand);
            Json r = Json::Obj();
            r.Add("step", Json::Int(4))
                .Add("round", Json::Int(rnd + 1))
                .Add("hot_ai", Cell(h))
                .Add("candidates", cj)
                .Add("best", Cell(best))
                .Add("peak_before", Json::Float(Round(s.peak, 3)))
                .Add("peak_best", Json::Float(Round(pb, 3)))
                .Add("kept", Json::Bool(pb < s.peak - 1e-9))
                .Add("before", Cells(As));
            trail.Push(r);
            if (pb < s.peak - 1e-9)
            {
                As = B;
            }
            else
            {
                break;
            }
        }
        t4 += Seconds(t);
        had4 = true;
        return As;
    };
    A = swaps(A);
    Json table = Json::Arr();
    table.Push(RowOf(judge, A, "minimum"));
    std::vector<Hex> bestSeen = A;
    std::string reason = "budget met";
    int added = 0;
    while (judge(A).peak > a.budget)
    {
        if (added >= a.extra)
        {
            reason = "added the most AI cells allowed, budget not met";
            break;
        }
        auto t = std::chrono::steady_clock::now();
        auto br = judge.Branch(A);
        std::vector<std::pair<Hex, double>> sorted = br;
        std::stable_sort(sorted.begin(), sorted.end(), [](const auto& u, const auto& v) {
            return u.second != v.second ? u.second > v.second : u.first < v.first;
        });
        std::vector<Hex> cand;
        for (const auto& [c, f] : sorted)
        {
            if (std::find(A.begin(), A.end(), c) == A.end() && static_cast<int>(cand.size()) < a.addCandidates)
            {
                cand.push_back(c);
            }
        }
        if (cand.empty())
        {
            reason = "no candidate in the hot branch";
            break;
        }
        Hex g = cand[0];
        Rank rg = judge.R(Plus(A, g));
        for (size_t k = 1; k < cand.size(); ++k)
        {
            Rank r = judge.R(Plus(A, cand[k]));
            if (r < rg)
            {
                rg = r;
                g = cand[k];
            }
        }
        double before = judge(A).peak;
        A = Plus(A, g);
        ++added;
        Json flow = Json::Obj();
        for (const auto& [c, f] : br)
        {
            flow.Add(std::to_string(c.q) + "," + std::to_string(c.r), Json::Float(Round(f, 1)));
        }
        std::vector<Hex> prev = Minus(A, g);
        double after = judge(A).peak;
        Json r = Json::Obj();
        r.Add("step", Json::Int(6))
            .Add("added", Cell(g))
            .Add("candidates", Cells(cand))
            .Add("branch", Json::Int(br.size()))
            .Add("flow", flow)
            .Add("peak_before", Json::Float(Round(before, 3)))
            .Add("peak_after", Json::Float(Round(after, 3)))
            .Add("lowered", Json::Bool(after < before - 1e-9))
            .Add("before", Cells(prev))
            .Add("hot_before", Json::Int(judge(prev).hot));
        trail.Push(r);
        t6 += Seconds(t);
        had6 = true;
        A = swaps(A);
        table.Push(RowOf(judge, A, "added"));
        if (judge.R(A) < judge.R(bestSeen))
        {
            bestSeen = A;
        }
    }
    if (reason != "budget met")
    {
        A = bestSeen;
    }
    // times in the order Python fills them: 1, 2, 3, then 4 and 6 as they first happen
    T.Add("1", Json::Float(times["1"])).Add("2", Json::Float(times["2"])).Add("3", Json::Float(times["3"]));
    if (had4)
    {
        T.Add("4", Json::Float(Round(t4, 2)));
    }
    if (had6)
    {
        T.Add("6", Json::Float(Round(t6, 2)));
    }
    const Score& s = judge(A);
    AiCellsResult out;
    out.A = A;
    out.judgeCalls = judge.Calls();
    int onCh = 0;
    std::ostringstream csv;
    csv << "q,r,ch\n";
    for (const Hex& c : A)
    {
        csv << c.q << "," << c.r << "," << (d.chCells.count(c) ? 1 : 0) << "\n";
        onCh += d.chCells.count(c) ? 1 : 0;
    }
    out.csv = csv.str();
    Json pp = Json::Arr();
    for (const auto& [cells, inf] : pieceInfo)
    {
        Json row = Json::Obj();
        row.Add("cells", Json::Int(cells));
        row.Extend(inf);
        pp.Push(row);
    }
    Json cov = Json::Arr();
    for (const auto& S : covers)
    {
        cov.Push(Cells(S));
    }
    Json o = Json::Obj();
    o.Add("map", Json::Str(d.map))
        .Add("version", Json::Str("solver"))
        .Add("H", Json::Int(a.H))
        .Add("budget", Json::Float(a.budget))
        .Add("extra", Json::Int(a.extra))
        .Add("seed", Json::Int(a.seed))
        .Add("highs", Json::Str("1.12.0"))
        .Add("ai", Json::Int(A.size()))
        .Add("ai_on_ch", Json::Int(onCh))
        .Add("per_piece", pp)
        .Add("table", table)
        .Add("trail", trail)
        .Add("reason", Json::Str(reason))
        .Add("times", T)
        .Add("judge_calls", Json::Int(judge.Calls()))
        .Add("peak", Json::Float(Round(s.peak, 3)))
        .Add("hot_ai", Cell(s.hotAi))
        .Add("lost_max", Json::Int(s.lostMax))
        .Add("lost_mean", Json::Float(s.lostMean))
        .Add("covers", cov)
        .Add("seconds", Json::Float(Round(Seconds(tAll), 1)));
    out.summary = o;
    return out;
}

// ---------------------------------------------------------------- Python's random

PyRandom::PyRandom(uint32_t seed)
{
    auto initGenrand = [this](uint32_t s) {
        m_mt[0] = s;
        for (int i = 1; i < 624; ++i)
        {
            m_mt[i] = 1812433253U * (m_mt[i - 1] ^ (m_mt[i - 1] >> 30)) + static_cast<uint32_t>(i);
        }
        m_i = 624;
    };
    uint32_t key[1] = {seed};
    size_t keyLength = 1;
    initGenrand(19650218U);
    size_t i = 1, j = 0;
    for (size_t k = 624; k; --k)
    {
        m_mt[i] = (m_mt[i] ^ ((m_mt[i - 1] ^ (m_mt[i - 1] >> 30)) * 1664525U)) + key[j] + static_cast<uint32_t>(j);
        ++i;
        ++j;
        if (i >= 624)
        {
            m_mt[0] = m_mt[623];
            i = 1;
        }
        if (j >= keyLength)
        {
            j = 0;
        }
    }
    for (size_t k = 623; k; --k)
    {
        m_mt[i] = (m_mt[i] ^ ((m_mt[i - 1] ^ (m_mt[i - 1] >> 30)) * 1566083941U)) - static_cast<uint32_t>(i);
        ++i;
        if (i >= 624)
        {
            m_mt[0] = m_mt[623];
            i = 1;
        }
    }
    m_mt[0] = 0x80000000U;
}

uint32_t
PyRandom::Next32()
{
    static const uint32_t mag01[2] = {0x0U, 0x9908b0dfU};
    uint32_t y;
    if (m_i >= 624)
    {
        int kk;
        for (kk = 0; kk < 624 - 397; ++kk)
        {
            y = (m_mt[kk] & 0x80000000U) | (m_mt[kk + 1] & 0x7fffffffU);
            m_mt[kk] = m_mt[kk + 397] ^ (y >> 1) ^ mag01[y & 0x1U];
        }
        for (; kk < 623; ++kk)
        {
            y = (m_mt[kk] & 0x80000000U) | (m_mt[kk + 1] & 0x7fffffffU);
            m_mt[kk] = m_mt[kk + (397 - 624)] ^ (y >> 1) ^ mag01[y & 0x1U];
        }
        y = (m_mt[623] & 0x80000000U) | (m_mt[0] & 0x7fffffffU);
        m_mt[623] = m_mt[396] ^ (y >> 1) ^ mag01[y & 0x1U];
        m_i = 0;
    }
    y = m_mt[m_i++];
    y ^= (y >> 11);
    y ^= (y << 7) & 0x9d2c5680U;
    y ^= (y << 15) & 0xefc60000U;
    y ^= (y >> 18);
    return y;
}

int
PyRandom::RandBelow(int n)
{
    int k = 0;
    for (int v = n; v; v >>= 1)
    {
        ++k;
    }
    while (true)
    {
        uint32_t r = Next32() >> (32 - k);
        if (static_cast<int64_t>(r) < n)
        {
            return static_cast<int>(r);
        }
    }
}

} // namespace p0
