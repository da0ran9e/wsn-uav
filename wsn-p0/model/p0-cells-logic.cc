#include "p0-cells-logic.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <limits>
#include <numeric>
#include <sstream>
#include <stdexcept>

namespace p0
{

namespace
{

const double INF = std::numeric_limits<double>::infinity();
const int NONE = -9999;  // scipy's NULL_IDX

double
JsonNumber(const std::string& s, const std::string& key, size_t from = 0)
{
    size_t k = s.find("\"" + key + "\"", from);
    if (k == std::string::npos)
    {
        throw std::runtime_error("map.json has no " + key);
    }
    size_t c = s.find(':', k);
    return std::strtod(s.c_str() + c + 1, nullptr);
}

std::string
ReadFile(const std::string& path)
{
    std::ifstream f(path);
    if (!f)
    {
        throw std::runtime_error("cannot read " + path);
    }
    std::stringstream ss;
    ss << f.rdbuf();
    return ss.str();
}

/** Norm of a 2-vector as numpy (BLAS ddot with a fused multiply-add on the second term). */
double
Norm2(double v0, double v1)
{
    return std::sqrt(std::fma(v1, v1, v0 * v0));
}

} // namespace

ForestMap
LoadForestMap(const std::string& work)
{
    ForestMap m;
    std::string w = work;
    while (!w.empty() && w.back() == '/')
    {
        w.pop_back();
    }
    m.name = w.substr(w.find_last_of('/') + 1);
    std::string js = ReadFile(w + "/map.json");
    m.R = JsonNumber(js, "R");
    size_t ch = js.find("\"channel\"");
    m.ch.pl0 = JsonNumber(js, "pl0", ch);
    m.ch.n = JsonNumber(js, "n", ch);
    m.ch.sigma = JsonNumber(js, "sigma", ch);
    size_t bs = js.find("\"bs\"");
    size_t lb = js.find('[', bs);
    char* end = nullptr;
    m.bsX = std::strtod(js.c_str() + lb + 1, &end);
    m.bsY = std::strtod(end + 1, nullptr);

    std::set<int> clusters;
    {
        std::ifstream f(w + "/clusters.csv");
        std::string line;
        std::getline(f, line);
        while (std::getline(f, line))
        {
            if (!line.empty())
            {
                clusters.insert(std::stoi(SplitCsv(line)[2]));
            }
        }
    }
    struct Row
    {
        int q, r;
        double x, y, cap;
    };
    std::vector<Row> rows;
    for (int k : clusters)
    {
        std::ifstream f(w + "/c" + std::to_string(k) + "-nodesin.csv");
        std::string line;
        std::getline(f, line);
        auto head = SplitCsv(line);
        auto col = [&](const std::string& name) {
            return static_cast<size_t>(std::find(head.begin(), head.end(), name) - head.begin());
        };
        size_t cx = col("x"), cy = col("y"), cq = col("q"), cr = col("r"), cc = col("cap");
        while (std::getline(f, line))
        {
            if (line.empty())
            {
                continue;
            }
            auto v = SplitCsv(line);
            rows.push_back(Row{std::stoi(v[cq]), std::stoi(v[cr]), std::strtod(v[cx].c_str(), nullptr),
                               std::strtod(v[cy].c_str(), nullptr), std::strtod(v[cc].c_str(), nullptr)});
        }
    }
    std::stable_sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) {
        if (a.q != b.q)
        {
            return a.q < b.q;
        }
        if (a.r != b.r)
        {
            return a.r < b.r;
        }
        if (a.x != b.x)
        {
            return a.x < b.x;
        }
        return a.y < b.y;
    });
    for (const auto& r : rows)
    {
        m.x.push_back(r.x);
        m.y.push_back(r.y);
        m.cap.push_back(r.cap);
        Hex h = CellOf(r.x, r.y, m.R);
        if (h != Hex{r.q, r.r})
        {
            throw std::runtime_error("a node computes a cell other than the map's");
        }
        m.cell.push_back(h);
    }
    return m;
}

std::vector<PairInfo>
ReadPairs(const std::string& path, const ForestMap& m, const CellsParams& p, bool keepChannel)
{
    std::vector<PairInfo> out;
    std::ifstream f(path);
    if (!f)
    {
        throw std::runtime_error("cannot read " + path);
    }
    std::string line;
    std::getline(f, line);
    while (std::getline(f, line))
    {
        if (line.empty())
        {
            continue;
        }
        auto v = SplitCsv(line);
        PairInfo q;
        q.a = std::stoi(v[0]);
        q.b = std::stoi(v[1]);
        q.nab = std::stoi(v[2]);
        q.nba = std::stoi(v[3]);
        double dx = m.x[q.a] - m.x[q.b];
        double dy = m.y[q.a] - m.y[q.b];
        q.d = std::sqrt(dx * dx + dy * dy);
        q.same = m.cell[q.a] == m.cell[q.b];
        if (keepChannel)
        {
            q.prr = std::strtod(v[4].c_str(), nullptr);
            q.model = std::strtod(v[5].c_str(), nullptr);
            q.w0 = std::strtod(v[6].c_str(), nullptr);
        }
        else
        {
            q.prr = Prr(m.ch, q.d, ShadowDb(p.seed, q.a, q.b, m.ch.sigma));
            if (p.priorAuto)
            {
                Prior(m.ch, q.d, p.hello, q.model, q.w0);
            }
            else
            {
                q.model = Prr(m.ch, q.d, 0.0);
                q.w0 = p.priorW;
            }
        }
        out.push_back(q);
    }
    return out;
}

void
ShortestPaths(const std::vector<std::vector<double>>& W,
              std::vector<std::vector<double>>& E,
              std::vector<std::vector<int>>* pred)
{
    size_t n = W.size();
    size_t nk = 0;
    for (const auto& row : W)
    {
        for (double v : row)
        {
            nk += v != 0;
        }
    }
    E.assign(n, std::vector<double>(n, INF));
    if (pred)
    {
        pred->assign(n, std::vector<int>(n, NONE));
    }
    if (static_cast<double>(nk) >= n * n / 4.0)
    {
        // scipy _floyd_warshall: zeros are no link, symmetric by the smaller weight, then the k, i, j loops
        for (size_t i = 0; i < n; ++i)
        {
            for (size_t j = 0; j < n; ++j)
            {
                E[i][j] = W[i][j] == 0 ? INF : W[i][j];
            }
            E[i][i] = 0;
        }
        for (size_t i = 0; i < n; ++i)
        {
            for (size_t j = i + 1; j < n; ++j)
            {
                if (E[j][i] <= E[i][j])
                {
                    E[i][j] = E[j][i];
                }
                else
                {
                    E[j][i] = E[i][j];
                }
            }
        }
        if (pred)
        {
            for (size_t i = 0; i < n; ++i)
            {
                for (size_t j = 0; j < n; ++j)
                {
                    (*pred)[i][j] = (E[i][j] == INF || i == j) ? NONE : static_cast<int>(i);
                }
            }
        }
        for (size_t k = 0; k < n; ++k)
        {
            for (size_t i = 0; i < n; ++i)
            {
                if (E[i][k] == INF)
                {
                    continue;
                }
                for (size_t j = 0; j < n; ++j)
                {
                    double d = E[i][k] + E[k][j];
                    if (d < E[i][j])
                    {
                        E[i][j] = d;
                        if (pred)
                        {
                            (*pred)[i][j] = (*pred)[k][j];
                        }
                    }
                }
            }
        }
        return;
    }
    // Dijkstra from every source; equal distances keep the first relaxation (scipy differs only on exact ties)
    for (size_t s = 0; s < n; ++s)
    {
        std::vector<double>& d = E[s];
        std::vector<bool> done(n, false);
        d[s] = 0;
        for (size_t it = 0; it < n; ++it)
        {
            size_t u = n;
            for (size_t v = 0; v < n; ++v)
            {
                if (!done[v] && d[v] < INF && (u == n || d[v] < d[u]))
                {
                    u = v;
                }
            }
            if (u == n)
            {
                break;
            }
            done[u] = true;
            for (size_t v = 0; v < n; ++v)
            {
                double w = W[u][v] != 0 ? W[u][v] : W[v][u];
                if (w == 0 || done[v])
                {
                    continue;
                }
                if (d[u] + w < d[v])
                {
                    d[v] = d[u] + w;
                    if (pred)
                    {
                        (*pred)[s][v] = static_cast<int>(u);
                    }
                }
            }
        }
    }
}

int
Central(const std::vector<int>& J,
        const std::vector<double>& cap,
        const std::vector<double>& mean,
        const std::vector<int>& among,
        double near,
        double nearStrong,
        double* lo)
{
    double m = INF;
    for (int i : among)
    {
        m = std::min(m, mean[i]);
    }
    int best = -1;
    for (int i : among)
    {
        if (mean[i] <= (1 + (cap[J[i]] > 0.5 ? nearStrong : near)) * m)
        {
            if (best < 0 || cap[J[i]] > cap[J[best]] || (cap[J[i]] == cap[J[best]] && -J[i] > -J[best]))
            {
                best = i;
            }
        }
    }
    if (lo)
    {
        *lo = m;
    }
    return best;
}

Election
Elect(const std::vector<int>& J,
      const std::vector<CellLink>& links,
      const std::vector<double>& cap,
      double near,
      double nearStrong)
{
    Election e;
    e.J = J;
    size_t n = J.size();
    std::map<int, int> idx;
    for (size_t i = 0; i < n; ++i)
    {
        idx[J[i]] = static_cast<int>(i);
    }
    std::vector<std::vector<double>> M(n, std::vector<double>(n, 0.0));
    for (const auto& l : links)
    {
        M[idx[l.a]][idx[l.b]] = l.w;
        M[idx[l.b]][idx[l.a]] = l.w;
    }
    ShortestPaths(M, e.E, &e.pred);
    e.mean.assign(n, INF);
    std::vector<int> reach(n, 0);
    std::vector<double> row(n);
    for (size_t i = 0; i < n; ++i)
    {
        for (size_t j = 0; j < n; ++j)
        {
            bool fin = std::isfinite(e.E[i][j]);
            reach[i] += fin;
            row[j] = fin ? e.E[i][j] : 0.0;
        }
        if (reach[i] > 1)
        {
            e.mean[i] = NpSum(row) / std::max(reach[i] - 1, 1);
        }
    }
    for (size_t i = 0; i < n; ++i)
    {
        if (reach[i] == static_cast<int>(n))
        {
            e.pool.push_back(static_cast<int>(i));
        }
    }
    e.allFull = e.pool.size() == n;
    if (e.pool.empty())
    {
        e.pool.resize(n);
        std::iota(e.pool.begin(), e.pool.end(), 0);
    }
    e.cl = Central(J, cap, e.mean, e.pool, near, nearStrong, &e.lo);
    return e;
}

std::pair<int, double>
Walk(const Election& e, int c, int i, const std::vector<std::vector<double>>* W)
{
    int hop = 0;
    int k = i;
    double cost = 0.0;
    while (k != c && e.pred[c][k] >= 0)
    {
        int nxt = e.pred[c][k];
        cost += W ? (*W)[k][nxt] : 0.0;
        k = nxt;
        ++hop;
    }
    if (k == c)
    {
        return {hop, cost};
    }
    return {-1, INF};
}

bool
CgwCand::operator<(const CgwCand& o) const
{
    // (-q, d, -(cap x + cap y), min id, max id)
    if (-q != -o.q)
    {
        return -q < -o.q;
    }
    if (d != o.d)
    {
        return d < o.d;
    }
    if (-capSum != -o.capSum)
    {
        return -capSum < -o.capSum;
    }
    int lo = std::min(x, y), olo = std::min(o.x, o.y);
    if (lo != olo)
    {
        return lo < olo;
    }
    return std::max(x, y) < std::max(o.x, o.y);
}

int
ChPick(const Election& e, const std::vector<double>& cap, double near, double nearStrong)
{
    const auto& J = e.J;
    if (cap[J[e.cl]] > 0.5)
    {
        return J[e.cl];
    }
    std::vector<int> strong;
    for (int i : e.pool)
    {
        if (cap[J[i]] > 0.5)
        {
            strong.push_back(i);
        }
    }
    if (strong.empty())
    {
        return -1;
    }
    return J[Central(J, cap, e.mean, strong, near, nearStrong, nullptr)];
}

CellsResult
RunCellsReference(const ForestMap& m, const std::vector<PairInfo>& pairs, const CellsParams& p)
{
    CellsResult res;
    size_t N = m.x.size();
    std::map<Hex, std::vector<int>> by;
    for (size_t j = 0; j < N; ++j)
    {
        by[m.cell[j]].push_back(static_cast<int>(j));
    }
    std::map<Hex, int> cid;
    for (const auto& kv : by)
    {
        int k = static_cast<int>(cid.size());
        cid[kv.first] = k;
    }

    // step 2: counts, usable links, quality; reports keep the best few toward each adjacent cell
    size_t P = pairs.size();
    double thr = p.usable * p.hello;
    std::vector<bool> use(P), lab(P), lba(P);
    std::vector<double> qual(P);
    for (size_t k = 0; k < P; ++k)
    {
        const auto& q = pairs[k];
        int heard = std::min(q.nab, q.nba);
        use[k] = heard >= thr;
        qual[k] = (heard + q.w0 * q.model) / (p.hello + q.w0);
        lab[k] = q.nba >= thr;
        lba[k] = q.nab >= thr;
    }
    if (p.reportBest)
    {
        for (int side = 0; side < 2; ++side)
        {
            std::vector<bool>& lst = side == 0 ? lab : lba;
            std::vector<size_t> ix;
            for (size_t k = 0; k < P; ++k)
            {
                if (!pairs[k].same && lst[k])
                {
                    ix.push_back(k);
                }
            }
            auto recv = [&](size_t k) { return side == 0 ? pairs[k].a : pairs[k].b; };
            auto oth = [&](size_t k) { return side == 0 ? pairs[k].b : pairs[k].a; };
            auto cnt = [&](size_t k) { return side == 0 ? pairs[k].nba : pairs[k].nab; };
            std::vector<size_t> order(ix.size());
            std::iota(order.begin(), order.end(), 0);
            std::stable_sort(order.begin(), order.end(), [&](size_t u, size_t v) {
                size_t a = ix[u], b = ix[v];
                if (recv(a) != recv(b))
                {
                    return recv(a) < recv(b);
                }
                int ta = cid[m.cell[oth(a)]], tb = cid[m.cell[oth(b)]];
                if (ta != tb)
                {
                    return ta < tb;
                }
                if (cnt(a) != cnt(b))
                {
                    return -cnt(a) < -cnt(b);
                }
                if (pairs[a].d != pairs[b].d)
                {
                    return pairs[a].d < pairs[b].d;
                }
                return oth(a) < oth(b);
            });
            int run = 0;
            for (size_t t = 0; t < order.size(); ++t)
            {
                size_t a = ix[order[t]];
                bool start = t == 0 || recv(a) != recv(ix[order[t - 1]]) ||
                             cid[m.cell[oth(a)]] != cid[m.cell[oth(ix[order[t - 1]])]];
                run = start ? 0 : run + 1;
                lst[a] = run < p.reportBest;
            }
        }
        for (size_t k = 0; k < P; ++k)
        {
            use[k] = use[k] && lab[k] && lba[k];
        }
    }

    // step 3: the usable links inside each cell (the advertisements, all delivered)
    std::map<Hex, std::vector<CellLink>> link;
    for (size_t k = 0; k < P; ++k)
    {
        const auto& q = pairs[k];
        if (use[k])
        {
            ++res.usableLinks;
            if (q.same)
            {
                link[m.cell[q.a]].push_back(CellLink{q.a, q.b, 1 / qual[k], 1 / q.prr});
            }
        }
    }

    // step 4: CL of every cell
    std::map<Hex, Election> views;
    std::map<Hex, std::vector<std::vector<double>>> trueW;
    for (const auto& kv : by)
    {
        const Hex& h = kv.first;
        const auto& J = kv.second;
        Election e = Elect(J, link[h], m.cap, p.near, p.nearStrong);
        std::map<int, int> idx;
        for (size_t i = 0; i < J.size(); ++i)
        {
            idx[J[i]] = static_cast<int>(i);
        }
        std::vector<std::vector<double>> T(J.size(), std::vector<double>(J.size(), 0.0));
        for (const auto& l : link[h])
        {
            T[idx[l.a]][idx[l.b]] = l.t;
            T[idx[l.b]][idx[l.a]] = l.t;
        }
        res.cl[h] = J[e.cl];
        res.splitCells += !e.allFull;
        views[h] = e;
        trueW[h] = T;
    }

    // step 5: CGW toward each adjacent cell
    std::map<std::pair<Hex, Hex>, std::vector<std::pair<CgwCand, double>>> cand;
    for (size_t k = 0; k < P; ++k)
    {
        const auto& q = pairs[k];
        if (q.same || !use[k])
        {
            continue;
        }
        Hex h1 = std::min(m.cell[q.a], m.cell[q.b]);
        Hex h2 = std::max(m.cell[q.a], m.cell[q.b]);
        int x = m.cell[q.a] == h1 ? q.a : q.b;
        int y = x == q.a ? q.b : q.a;
        cand[{h1, h2}].push_back({CgwCand{qual[k], q.d, m.cap[x] + m.cap[y], x, y}, q.d});
    }
    std::set<std::pair<Hex, Hex>> adjPairs;
    for (const auto& kv : by)
    {
        for (const Hex& g : Nbrs(kv.first))
        {
            if (by.count(g))
            {
                adjPairs.insert({std::min(kv.first, g), std::max(kv.first, g)});
            }
        }
    }
    std::ostringstream cgw;
    cgw << "qA,rA,qB,rB,gwA,gwB,quality,metres\r\n";  // csv.DictWriter ends lines with \r\n
    std::map<Hex, std::set<std::pair<int, Hex>>> cgwNodes;
    for (const auto& hp : adjPairs)
    {
        auto it = cand.find(hp);
        if (it == cand.end())
        {
            continue;
        }
        auto best = *std::min_element(it->second.begin(), it->second.end(),
                                      [](const auto& u, const auto& v) { return u.first < v.first; });
        const CgwCand& c = best.first;
        cgw << hp.first.q << "," << hp.first.r << "," << hp.second.q << "," << hp.second.r << "," << c.x << "," << c.y
            << "," << PyRound(c.q, 3) << "," << PyRound(best.second, 1) << "\r\n";
        res.cgw[hp] = {c.x, c.y};
        cgwNodes[hp.first].insert({c.x, hp.second});
        cgwNodes[hp.second].insert({c.y, hp.first});
    }
    res.cgwCsv = cgw.str();

    // step 6: routing tables, the node offered as CH, and the true gathering cost of the CL
    std::ostringstream routes;
    std::ostringstream cells;
    routes << "node,q,r,role,dest,toward_q,toward_r,next,hops,etx\n";
    cells << "q,r,nodes,strong,cl,cl_strong,ch_pick,cl_mean_etx,best_mean_etx,true_cost,true_best,true_ratio,"
             "central_true_ratio,cl_to_centroid_m,connected\r\n";
    for (const auto& kv : views)
    {
        const Hex& h = kv.first;
        const Election& e = kv.second;
        const auto& J = e.J;
        const auto& T = trueW[h];
        std::map<int, int> idx;
        for (size_t i = 0; i < J.size(); ++i)
        {
            idx[J[i]] = static_cast<int>(i);
        }
        int c = e.cl;
        std::vector<std::vector<double>> Et;
        ShortestPaths(T, Et, nullptr);
        double omean = INF;
        for (int i : e.pool)
        {
            std::vector<double> row;
            for (int j : e.pool)
            {
                row.push_back(Et[i][j]);
            }
            omean = std::min(omean, NpSum(row) / std::max<int>(static_cast<int>(e.pool.size()) - 1, 1));
        }
        std::vector<double> tcost;
        for (int i : e.pool)
        {
            if (i != c)
            {
                tcost.push_back(Walk(e, c, i, &T).second);
            }
        }
        double tmean = tcost.empty() ? 0.0 : NpSum(tcost) / tcost.size();
        int b = e.pool[0];
        for (int i : e.pool)
        {
            if (e.mean[i] < e.mean[b])
            {
                b = i;
            }
        }
        double bmean = 0.0;
        if (e.pool.size() > 1)
        {
            std::vector<double> bc;
            for (int i : e.pool)
            {
                if (i != b)
                {
                    bc.push_back(Walk(e, b, i, &T).second);
                }
            }
            bmean = NpSum(bc) / bc.size();
        }
        std::vector<std::tuple<int, std::string, Hex>> dests{{J[c], "CL", h}};
        for (const auto& gt : cgwNodes[h])
        {
            dests.emplace_back(gt.first, "CGW", gt.second);
        }
        for (const auto& [dst, role, tw] : dests)
        {
            int k = idx[dst];
            for (size_t i = 0; i < J.size(); ++i)
            {
                int hop = Walk(e, k, static_cast<int>(i), nullptr).first;
                int nxt = hop > 0 ? J[e.pred[k][i]] : -1;
                double etx = hop >= 0 ? e.E[i][k] : INF;
                routes << J[i] << "," << h.q << "," << h.r << "," << role << "," << dst << "," << tw.q << "," << tw.r << ","
                       << nxt << "," << hop << "," << Fmt("%.4f", etx) << "\n";
            }
        }
        double gx = 0, gy = 0;
        for (int j : J)
        {
            gx += m.x[j];
            gy += m.y[j];
        }
        gx /= J.size();
        gy /= J.size();
        int pick = ChPick(e, m.cap, p.near, p.nearStrong);
        res.chPick[h] = pick;
        int strong = 0;
        for (int j : J)
        {
            strong += m.cap[j] > 0.5;
        }
        cells << h.q << "," << h.r << "," << J.size() << "," << strong << "," << J[c] << "," << (m.cap[J[c]] > 0.5) << ","
              << pick << "," << PyRound(e.mean[c], 4) << "," << PyRound(e.lo, 4) << "," << PyRound(tmean, 4) << ","
              << PyRound(omean, 4) << "," << (omean > 0 ? PyRound(tmean / omean, 4) : std::string("1.0")) << ","
              << (omean > 0 ? PyRound(bmean / omean, 4) : std::string("1.0")) << ","
              << PyRound(Norm2(m.x[J[c]] - gx, m.y[J[c]] - gy), 1) << "," << e.allFull << "\r\n";
    }
    res.routesCsv = routes.str();
    res.cellsCsv = cells.str();
    std::ostringstream nodes;
    nodes << "node,x,y,q,r,cap\n";
    for (size_t j = 0; j < N; ++j)
    {
        nodes << j << "," << Fmt("%.3f", m.x[j]) << "," << Fmt("%.3f", m.y[j]) << "," << m.cell[j].q << ","
              << m.cell[j].r << "," << Fmt("%.6g", m.cap[j]) << "\n";
    }
    res.nodesCsv = nodes.str();
    return res;
}

} // namespace p0
