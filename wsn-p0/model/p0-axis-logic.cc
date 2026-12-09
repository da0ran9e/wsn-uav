#include "p0-axis-logic.h"

#include "p0-json.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <deque>
#include <fstream>
#include <functional>
#include <limits>
#include <optional>
#include <queue>
#include <set>
#include <sstream>
#include <stdexcept>
#include <tuple>

namespace p0
{

namespace
{

const double INF = std::numeric_limits<double>::infinity();
const double PI = 3.141592653589793;
const int NBX[6][2] = {{1, 0}, {0, 1}, {-1, 1}, {-1, 0}, {0, -1}, {1, -1}};
const int BS = -1;  ///< the BS in LoRa edges

using Pt = std::array<double, 2>;

std::vector<Hex>
Nb(const Hex& h)
{
    std::vector<Hex> out;
    for (const auto& d : NBX)
    {
        out.push_back(Hex{h.q + d[0], h.r + d[1]});
    }
    return out;
}

bool
IsNb(const Hex& a, const Hex& b)
{
    for (const auto& d : NBX)
    {
        if (a.q + d[0] == b.q && a.r + d[1] == b.r)
        {
            return true;
        }
    }
    return false;
}

Pt
C(const Hex& h, double R)
{
    Pt p;
    Centre(h, R, p[0], p[1]);
    return p;
}

Pt
Sub(const Pt& a, const Pt& b)
{
    return Pt{a[0] - b[0], a[1] - b[1]};
}

/** numpy's 1-D norm and dot of 2-vectors (OpenBLAS ddot: one product, then a fused multiply-add). */
double
Norm(const Pt& v)
{
    return std::sqrt(std::fma(v[1], v[1], v[0] * v[0]));
}

double
Dot(const Pt& u, const Pt& v)
{
    return std::fma(u[1], v[1], u[0] * v[0]);
}

/** Python's float % */
double
PyMod(double vx, double wx)
{
    double mod = std::fmod(vx, wx);
    if (mod != 0.0)
    {
        if ((wx < 0) != (mod < 0))
        {
            mod += wx;
        }
    }
    else
    {
        mod = std::copysign(0.0, wx);
    }
    return mod;
}

/** Python's float // */
double
PyFloorDiv(double vx, double wx)
{
    double mod = std::fmod(vx, wx);
    double div = (vx - mod) / wx;
    if (mod != 0.0 && ((wx < 0) != (mod < 0)))
    {
        div -= 1.0;
    }
    double fd;
    if (div != 0.0)
    {
        fd = std::floor(div);
        if (div - fd > 0.5)
        {
            fd += 1.0;
        }
    }
    else
    {
        fd = std::copysign(0.0, vx / wx);
    }
    return fd;
}

/** round(x) of Python: an int, ties to even. */
int64_t
PyRoundInt(double x)
{
    return static_cast<int64_t>(std::nearbyint(x));
}

double
Radians(double deg)
{
    return deg * (PI / 180.0);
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

struct Table
{
    std::map<std::string, size_t> col;
    std::vector<std::vector<std::string>> rows;

    int I(size_t r, const std::string& c) const
    {
        return std::stoi(rows[r][col.at(c)]);
    }

    double F(size_t r, const std::string& c) const
    {
        return std::strtod(rows[r][col.at(c)].c_str(), nullptr);
    }
};

Table
ReadTable(const std::string& path)
{
    std::ifstream f(path);
    if (!f)
    {
        throw std::runtime_error("cannot read " + path);
    }
    Table t;
    std::string line;
    std::getline(f, line);
    auto head = SplitCsv(line);
    for (size_t i = 0; i < head.size(); ++i)
    {
        t.col[head[i]] = i;
    }
    while (std::getline(f, line))
    {
        if (!line.empty() && line != "\r")
        {
            t.rows.push_back(SplitCsv(line));
        }
    }
    return t;
}

/** Multi-source BFS (p0_axis.bfs): hops, and parents (a source is its own parent). */
std::pair<std::map<Hex, int>, std::map<Hex, Hex>>
Bfs(const std::vector<Hex>& sources, const std::function<std::vector<Hex>(const Hex&)>& step)
{
    std::map<Hex, int> d;
    std::map<Hex, Hex> par;
    std::deque<Hex> todo;
    for (const Hex& h : sources)
    {
        if (!d.count(h))
        {
            d[h] = 0;
            par[h] = h;
            todo.push_back(h);
        }
    }
    while (!todo.empty())
    {
        Hex h = todo.front();
        todo.pop_front();
        for (const Hex& g : step(h))
        {
            if (!d.count(g))
            {
                d[g] = d[h] + 1;
                par[g] = h;
                todo.push_back(g);
            }
        }
    }
    return {d, par};
}

std::vector<Hex>
Trace(const std::map<Hex, Hex>& par, Hex h)
{
    std::vector<Hex> out{h};
    while (par.at(out.back()) != out.back())
    {
        out.push_back(par.at(out.back()));
    }
    return out;
}

/** Pieces of a set under a move function (order of the pieces does not matter where this is used). */
std::vector<std::set<Hex>>
Groups(const std::set<Hex>& cells, const std::function<std::vector<Hex>(const Hex&)>& step)
{
    std::set<Hex> left = cells;
    std::vector<std::set<Hex>> out;
    while (!left.empty())
    {
        Hex s = *left.begin();
        left.erase(left.begin());
        std::set<Hex> g{s};
        std::vector<Hex> todo{s};
        while (!todo.empty())
        {
            Hex h = todo.back();
            todo.pop_back();
            for (const Hex& x : step(h))
            {
                if (left.count(x))
                {
                    left.erase(x);
                    g.insert(x);
                    todo.push_back(x);
                }
            }
        }
        out.push_back(g);
    }
    return out;
}

/** Convex hull, counterclockwise, without collinear points (monotone chain). */
std::vector<Pt>
Hull(std::vector<Pt> p)
{
    std::sort(p.begin(), p.end());
    p.erase(std::unique(p.begin(), p.end()), p.end());
    if (p.size() < 3)
    {
        return p;
    }
    auto cross = [](const Pt& o, const Pt& a, const Pt& b) {
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    };
    std::vector<Pt> h(2 * p.size());
    size_t k = 0;
    for (size_t i = 0; i < p.size(); ++i)
    {
        while (k >= 2 && cross(h[k - 2], h[k - 1], p[i]) <= 1e-9)
        {
            --k;
        }
        h[k++] = p[i];
    }
    for (size_t i = p.size() - 1, t = k + 1; i > 0; --i)
    {
        while (k >= t && cross(h[k - 2], h[k - 1], p[i - 1]) <= 1e-9)
        {
            --k;
        }
        h[k++] = p[i - 1];
    }
    h.resize(k - 1);
    return h;
}

double
HullArea(const std::vector<Pt>& h)
{
    double s = 0;
    for (size_t i = 0; i < h.size(); ++i)
    {
        const Pt& a = h[i];
        const Pt& b = h[(i + 1) % h.size()];
        s += a[0] * b[1] - a[1] * b[0];
    }
    return s / 2;
}

/** An insertion-ordered dict. */
template <typename K, typename V>
struct ODict
{
    std::vector<std::pair<K, V>> items;
    std::map<K, size_t> idx;

    V* Get(const K& k)
    {
        auto it = idx.find(k);
        return it == idx.end() ? nullptr : &items[it->second].second;
    }

    void Set(const K& k, const V& v)
    {
        auto it = idx.find(k);
        if (it == idx.end())
        {
            idx[k] = items.size();
            items.emplace_back(k, v);
        }
        else
        {
            items[it->second].second = v;
        }
    }

    bool Empty() const
    {
        return items.empty();
    }
};

struct Cluster
{
    int j{0};
    int i{0};
    int ch{-1};
    int parent{BS};  ///< CH node it sends to, BS for the BS
    int load{0};
    std::vector<Hex> cells;
    int hops{0};
    int up{-1};
};

struct Ctx
{
    const AxisInput& in;
    const AxisParams& a;
    double R{0};
    double spacing{0};
    std::vector<Hex> cells;   ///< networked
    std::set<Hex> net;
    std::map<int, AxisInput::Node> node;
    // step 1
    std::vector<int> lora;
    std::set<int> high;
    std::map<int, std::set<int>> nb;   ///< LoRa neighbours
    std::vector<int> nbSeqOf;          ///< unused
    std::map<int, std::vector<int>> nbSeq;  ///< insertion order of nb[u]
    std::set<int> hearsBs;
    // step 2
    std::set<Hex> area;
    std::set<Hex> empty;
    std::map<Hex, int> depth;
    // step 3
    std::set<Hex> axis;
    // step 4
    std::vector<Hex> trunk;
    std::set<Hex> full;
    int offmax{0};
    // step 5
    std::vector<Hex> order;
    std::map<Hex, int> pos;
    // step 6
    std::vector<std::pair<Hex, std::tuple<Hex, int, int>>> proj;  ///< pop order: cell -> (root, position, offset)
    std::map<Hex, std::tuple<Hex, int, int>> projOf;
    // step 7
    std::vector<Cluster> clusters;
    int target{0};
    int cap{0};
    std::vector<double> s_;
    std::vector<Hex> ownKeys;  ///< cluster_of in its dict order
    std::map<Hex, int> own;
    // step 8
    std::map<Hex, int> before8;
    std::set<Hex> moved8;

    Json steps = Json::Obj();

    Ctx(const AxisInput& i, const AxisParams& p)
        : in(i),
          a(p)
    {
    }

    int Dep(const Hex& h) const
    {
        auto it = depth.find(h);
        return it == depth.end() ? 0 : it->second;
    }

    const std::vector<Hex>& Adj(const Hex& h) const
    {
        return in.adj.at(h);
    }
};

// ---------------------------------------------------------------- step 1

void
Step1(Ctx& c)
{
    const AxisParams& a = c.a;
    NpRng rng(a.seed);
    std::vector<int> lora;
    for (const auto& [id, nd] : c.node)
    {
        if (nd.cap > 0.5 && c.net.count(nd.cell))
        {
            lora.push_back(id);
        }
    }
    std::set<int> high;
    for (int j : lora)
    {
        if (rng.Random() < a.high)
        {
            high.insert(j);
        }
    }
    size_t L = lora.size(), M = L + 1;
    std::vector<Pt> xy;
    std::vector<double> rm;
    for (int j : lora)
    {
        xy.push_back(Pt{c.node[j].x, c.node[j].y});
        rm.push_back((high.count(j) ? a.rangeHigh : a.rangeGround) * 1000);
    }
    xy.push_back(Pt{c.in.bsX, c.in.bsY});
    rm.push_back(a.rangeHigh * 1000);
    std::vector<std::vector<char>> link(M, std::vector<char>(M, 0));
    for (size_t u = 0; u < M; ++u)
    {
        for (size_t v = 0; v < M; ++v)
        {
            if (u == v)
            {
                continue;
            }
            double dx = xy[u][0] - xy[v][0], dy = xy[u][1] - xy[v][1];
            double d = std::sqrt(dx * dx + dy * dy);
            link[u][v] = d <= std::min(rm[u], rm[v]);
        }
    }
    std::vector<int> hops(M, -1);
    hops[M - 1] = 0;
    std::vector<size_t> front{M - 1};
    while (!front.empty())
    {
        std::vector<size_t> nxt;
        for (size_t u : front)
        {
            std::vector<size_t> vs;
            for (size_t v = 0; v < M; ++v)
            {
                if (link[u][v] && hops[v] < 0)
                {
                    vs.push_back(v);
                }
            }
            for (size_t v : vs)
            {
                hops[v] = hops[u] + 1;
                nxt.push_back(v);
            }
        }
        front = nxt;
    }
    std::vector<int> keep;
    for (size_t k = 0; k < L; ++k)
    {
        if (hops[k] > 0 && hops[k] <= a.maxHops)
        {
            keep.push_back(lora[k]);
        }
    }
    size_t edges = 0;
    for (size_t u = 0; u < M; ++u)
    {
        for (size_t v = u + 1; v < M; ++v)
        {
            if (!link[u][v])
            {
                continue;
            }
            ++edges;
            int U = lora[u], V = v < L ? lora[v] : BS;
            if (V == BS)
            {
                c.hearsBs.insert(U);
            }
            else
            {
                c.nb[U].insert(V);
                c.nb[V].insert(U);
                c.nbSeq[U].push_back(V);
                c.nbSeq[V].push_back(U);
            }
        }
    }
    c.lora = keep;
    c.high = high;
    std::vector<std::pair<int, int>> hc;  // hop -> count, first-occurrence order
    for (size_t k = 0; k < L; ++k)
    {
        if (hops[k] > 0)
        {
            auto it = std::find_if(hc.begin(), hc.end(), [&](const auto& e) { return e.first == hops[k]; });
            if (it == hc.end())
            {
                hc.emplace_back(hops[k], 1);
            }
            else
            {
                ++it->second;
            }
        }
    }
    Json hj = Json::Obj();
    for (const auto& [h, n] : hc)
    {
        hj.Add(std::to_string(h), Json::Int(n));
    }
    Json s = Json::Obj();
    s.Add("lora", Json::Int(L))
        .Add("high", Json::Int(high.size()))
        .Add("reachable", Json::Int(keep.size()))
        .Add("dropped", Json::Int(L - keep.size()))
        .Add("links", Json::Int(edges))
        .Add("hops", hj);
    c.steps.Add("1", s);
}

// ---------------------------------------------------------------- step 2

void
Step2(Ctx& c)
{
    std::set<Hex> land(c.cells.begin(), c.cells.end());
    int q0 = INT32_MAX, q1 = INT32_MIN, r0 = INT32_MAX, r1 = INT32_MIN;
    for (const Hex& h : land)
    {
        q0 = std::min(q0, h.q);
        q1 = std::max(q1, h.q);
        r0 = std::min(r0, h.r);
        r1 = std::max(r1, h.r);
    }
    std::set<Hex> box, empty;
    for (int q = q0 - 2; q < q1 + 3; ++q)
    {
        for (int r = r0 - 2; r < r1 + 3; ++r)
        {
            box.insert(Hex{q, r});
            if (!land.count(Hex{q, r}))
            {
                empty.insert(Hex{q, r});
            }
        }
    }
    std::set<Hex> seen, filled;
    std::vector<size_t> holeSizes;
    for (const Hex& e : empty)
    {
        if (seen.count(e))
        {
            continue;
        }
        std::set<Hex> comp{e};
        std::vector<Hex> todo{e};
        bool outer = false;
        seen.insert(e);
        while (!todo.empty())
        {
            Hex h = todo.back();
            todo.pop_back();
            for (const Hex& g : Nb(h))
            {
                if (!box.count(g))
                {
                    outer = true;
                }
                else if (empty.count(g) && !seen.count(g))
                {
                    seen.insert(g);
                    comp.insert(g);
                    todo.push_back(g);
                }
            }
        }
        if (!outer)
        {
            holeSizes.push_back(comp.size());
            if (static_cast<int>(comp.size()) < c.a.voidCells)
            {
                filled.insert(comp.begin(), comp.end());
            }
        }
    }
    std::set<Hex> area = land;
    area.insert(filled.begin(), filled.end());
    std::map<Hex, int> depth;
    std::deque<Hex> todo;
    for (const Hex& h : area)
    {
        for (const Hex& g : Nb(h))
        {
            if (!area.count(g))
            {
                depth[h] = 1;
                todo.push_back(h);
                break;
            }
        }
    }
    while (!todo.empty())
    {
        Hex h = todo.front();
        todo.pop_front();
        for (const Hex& g : Nb(h))
        {
            if (area.count(g) && !depth.count(g))
            {
                depth[g] = depth[h] + 1;
                todo.push_back(g);
            }
        }
    }
    c.area = area;
    c.depth = depth;
    for (const Hex& h : box)
    {
        if (!area.count(h))
        {
            c.empty.insert(h);
        }
    }
    std::sort(holeSizes.begin(), holeSizes.end());
    std::map<int, int> dc;
    int md = 0;
    for (const auto& kv : depth)
    {
        ++dc[kv.second];
        md = std::max(md, kv.second);
    }
    Json hs = Json::Arr();
    for (size_t v : holeSizes)
    {
        hs.Push(Json::Int(v));
    }
    Json dj = Json::Obj();
    for (const auto& [k, v] : dc)
    {
        dj.Add(std::to_string(k), Json::Int(v));
    }
    Json s = Json::Obj();
    s.Add("networked", Json::Int(land.size()))
        .Add("filled", Json::Int(filled.size()))
        .Add("holes", Json::Int(holeSizes.size()))
        .Add("hole_sizes", hs)
        .Add("max_depth", Json::Int(md))
        .Add("depth", dj);
    c.steps.Add("2", s);
}

// ---------------------------------------------------------------- step 3

void
Step3(Ctx& c)
{
    auto dep = [&](const Hex& h) { return c.Dep(h); };
    std::set<Hex> axis0;
    for (const Hex& h : c.area)
    {
        for (int k = 0; k < 3; ++k)
        {
            int u = dep(Hex{h.q + NBX[k][0], h.r + NBX[k][1]}), v = dep(Hex{h.q - NBX[k][0], h.r - NBX[k][1]});
            if (dep(h) >= u && dep(h) >= v && (dep(h) > u || dep(h) > v))
            {
                axis0.insert(h);
                break;
            }
        }
    }
    std::set<Hex> axis = c.area;
    auto simple = [&](const Hex& h) {
        std::vector<bool> ring;
        for (const Hex& g : Nb(h))
        {
            ring.push_back(axis.count(g) > 0);
        }
        bool all = std::all_of(ring.begin(), ring.end(), [](bool b) { return b; });
        int runs = 0;
        for (int i = 0; i < 6; ++i)
        {
            runs += ring[i] && !ring[(i + 5) % 6];
        }
        return !all && runs == 1;
    };
    using Item = std::pair<int, Hex>;
    auto cmp = [](const Item& x, const Item& y) { return y < x; };
    {
        std::priority_queue<Item, std::vector<Item>, decltype(cmp)> heap(cmp);
        for (const Hex& h : axis)
        {
            heap.push({dep(h), h});
        }
        while (!heap.empty())
        {
            Hex h = heap.top().second;
            heap.pop();
            if (axis.count(h) && !axis0.count(h) && simple(h))
            {
                axis.erase(h);
                for (const Hex& g : Nb(h))
                {
                    if (axis.count(g))
                    {
                        heap.push({dep(g), g});
                    }
                }
            }
        }
    }
    size_t thin = axis.size();
    size_t pruned = 0;
    auto oneWide = [&]() {
        std::priority_queue<Item, std::vector<Item>, decltype(cmp)> heap(cmp);
        for (const Hex& h : axis)
        {
            heap.push({dep(h), h});
        }
        while (!heap.empty())
        {
            Hex h = heap.top().second;
            heap.pop();
            int nd = 0;
            for (const Hex& g : Nb(h))
            {
                nd += axis.count(g);
            }
            if (axis.count(h) && nd >= 2 && simple(h))
            {
                axis.erase(h);
                for (const Hex& g : Nb(h))
                {
                    if (axis.count(g))
                    {
                        heap.push({dep(g), g});
                    }
                }
            }
        }
    };
    oneWide();
    auto degOf = [&]() {
        std::map<Hex, int> deg;
        for (const Hex& h : axis)
        {
            int k = 0;
            for (const Hex& g : Nb(h))
            {
                k += axis.count(g);
            }
            deg[h] = k;
        }
        return deg;
    };
    while (true)
    {
        auto deg = degOf();
        std::vector<std::vector<Hex>> cut;
        for (const Hex& e : axis)
        {
            if (deg[e] != 1)
            {
                continue;
            }
            std::vector<Hex> path{e};
            Hex cur = e;
            bool hasPrev = false;
            Hex prev;
            bool hasEnd = false;
            Hex end;
            while (true)
            {
                std::vector<Hex> nx;
                for (const Hex& g : Nb(cur))
                {
                    if (axis.count(g) && !(hasPrev && g == prev))
                    {
                        nx.push_back(g);
                    }
                }
                if (nx.size() != 1)
                {
                    break;
                }
                if (deg[nx[0]] >= 3)
                {
                    end = nx[0];
                    hasEnd = true;
                    break;
                }
                prev = cur;
                hasPrev = true;
                cur = nx[0];
                path.push_back(cur);
                if (deg[cur] == 1)
                {
                    break;
                }
            }
            if (!hasEnd)
            {
                continue;
            }
            bool bump = static_cast<int>(path.size()) <= dep(end);
            bool shortp = path.size() * c.spacing < c.a.minLen;
            int mx = 0;
            for (const Hex& h : path)
            {
                mx = std::max(mx, dep(h));
            }
            bool narrow = mx * c.spacing < c.a.minWidth / 2;
            if (bump || shortp || narrow)
            {
                cut.push_back(path);
            }
        }
        if (cut.empty())
        {
            break;
        }
        for (const auto& path : cut)
        {
            for (const Hex& h : path)
            {
                pruned += axis.count(h);
            }
            for (const Hex& h : path)
            {
                axis.erase(h);
            }
        }
        oneWide();
    }
    c.axis = axis;
    auto deg = degOf();
    auto pieces = Groups(axis, [&](const Hex& h) { return Nb(h); });
    std::set<Hex> junc;
    int ends = 0;
    for (const auto& [h, k] : deg)
    {
        ends += k == 1;
        if (k >= 3)
        {
            junc.insert(h);
        }
    }
    Json s = Json::Obj();
    s.Add("anchors", Json::Int(axis0.size()))
        .Add("thinned", Json::Int(thin))
        .Add("pruned", Json::Int(pruned))
        .Add("axis", Json::Int(axis.size()))
        .Add("pieces", Json::Int(pieces.size()))
        .Add("ends", Json::Int(ends))
        .Add("junctions", Json::Int(Groups(junc, [&](const Hex& h) { return Nb(h); }).size()));
    c.steps.Add("3", s);
}

// ---------------------------------------------------------------- step 4

std::vector<Hex>
Cheapest(const Hex& src,
         const Hex& dst,
         const std::function<std::vector<Hex>(const Hex&)>& step,
         const std::function<double(const Hex&)>& cost)
{
    std::map<Hex, double> d{{src, 0.0}};
    std::map<Hex, Hex> par{{src, src}};
    using Item = std::pair<double, Hex>;
    auto cmp = [](const Item& x, const Item& y) { return y < x; };
    std::priority_queue<Item, std::vector<Item>, decltype(cmp)> heap(cmp);
    heap.push({0.0, src});
    while (!heap.empty())
    {
        auto [k, h] = heap.top();
        heap.pop();
        if (h == dst)
        {
            break;
        }
        if (k > d[h])
        {
            continue;
        }
        for (const Hex& g : step(h))
        {
            double v = k + cost(g);
            auto it = d.find(g);
            if (v < (it == d.end() ? INF : it->second) - 1e-12)
            {
                d[g] = v;
                par[g] = h;
                heap.push({v, g});
            }
        }
    }
    std::vector<Hex> path = Trace(par, dst);
    std::reverse(path.begin(), path.end());
    return path;
}

void
Step4(Ctx& c)
{
    const AxisParams& a = c.a;
    const std::set<Hex>& ax = c.axis;
    auto onAxis = [&](const Hex& h) {
        std::vector<Hex> out;
        for (const Hex& g : Nb(h))
        {
            if (ax.count(g))
            {
                out.push_back(g);
            }
        }
        return out;
    };
    std::vector<Hex> ends;
    for (const Hex& h : ax)
    {
        if (onAxis(h).size() == 1)
        {
            ends.push_back(h);
        }
    }
    if (ends.empty())
    {
        ends.assign(ax.begin(), ax.end());
    }
    auto far = [&](const Hex& h) { return Norm(Sub(C(h, c.R), Pt{c.in.bsX, c.in.bsY})); };
    Hex s0 = *ax.begin();
    for (const Hex& h : ax)
    {
        if (std::make_pair(far(h), h) < std::make_pair(far(s0), s0))
        {
            s0 = h;
        }
    }
    auto d0 = Bfs({s0}, onAxis).first;
    auto argmax = [](const std::vector<Hex>& v, const std::map<Hex, int>& d) {
        Hex best = v[0];
        for (const Hex& h : v)
        {
            if (std::make_pair(d.at(h), h) > std::make_pair(d.at(best), best))
            {
                best = h;
            }
        }
        return best;
    };
    Hex A = argmax(ends, d0);
    auto dA = Bfs({A}, onAxis).first;
    std::vector<Hex> pool = ends.size() > 1 ? ends : std::vector<Hex>(ax.begin(), ax.end());
    std::vector<Hex> notA;
    for (const Hex& h : pool)
    {
        if (h != A)
        {
            notA.push_back(h);
        }
    }
    Hex B = argmax(notA, dA);
    int top = 0;
    for (const auto& kv : c.depth)
    {
        top = std::max(top, kv.second);
    }
    std::vector<Hex> trunk = Cheapest(A, B, onAxis, [&](const Hex& h) {
        return 1 + a.deep * (1 - static_cast<double>(c.Dep(h)) / top);
    });
    if (far(trunk.back()) < far(trunk.front()))
    {
        std::reverse(trunk.begin(), trunk.end());
    }
    c.offmax = a.relayHops + static_cast<int>(PyFloorDiv(a.cov, c.spacing));
    auto cgw = [&](const Hex& h) { return c.Adj(h); };
    std::set<Hex> full = ax;
    std::vector<size_t> rounds;
    size_t lanes = 0, laneCells = 0;
    std::map<Hex, int> off;
    while (true)
    {
        std::vector<Hex> src;
        for (const Hex& h : full)
        {
            if (c.net.count(h))
            {
                src.push_back(h);
            }
        }
        auto bp = Bfs(src, cgw);
        off = bp.first;
        const auto& par = bp.second;
        std::set<Hex> beyond;
        for (const Hex& h : c.net)
        {
            auto it = off.find(h);
            if (it == off.end() || it->second > c.offmax)
            {
                beyond.insert(h);
            }
        }
        rounds.push_back(beyond.size());
        if (beyond.empty() || lanes >= 20)
        {
            break;
        }
        auto gs = Groups(beyond, [&](const Hex& h) {
            std::vector<Hex> o;
            for (const Hex& g : c.Adj(h))
            {
                if (beyond.count(g))
                {
                    o.push_back(g);
                }
            }
            return o;
        });
        const std::set<Hex>* piece = &gs[0];
        for (const auto& g : gs)
        {
            if (std::make_pair(g.size(), *g.begin()) > std::make_pair(piece->size(), *piece->begin()))
            {
                piece = &g;
            }
        }
        auto inside = [&](const Hex& h) {
            std::vector<Hex> o;
            for (const Hex& g : c.Adj(h))
            {
                if (piece->count(g))
                {
                    o.push_back(g);
                }
            }
            return o;
        };
        auto offOf = [&](const Hex& h) {
            auto it = off.find(h);
            return it == off.end() ? INF : static_cast<double>(it->second);
        };
        Hex e0 = *piece->begin();
        for (const Hex& h : *piece)
        {
            if (std::make_pair(offOf(h), h) < std::make_pair(offOf(e0), e0))
            {
                e0 = h;
            }
        }
        std::vector<Hex> pv(piece->begin(), piece->end());
        auto dd = Bfs({e0}, inside).first;
        Hex A2 = argmax(pv, dd);
        auto dp = Bfs({A2}, inside);
        Hex B2 = argmax(pv, dp.first);
        std::vector<Hex> lane = Trace(dp.second, B2);
        Hex join = lane[0];
        for (const Hex& h : lane)
        {
            if (std::make_pair(offOf(h), h) < std::make_pair(offOf(join), join))
            {
                join = h;
            }
        }
        std::vector<Hex> link = Trace(par, join);
        link.erase(link.begin());
        ++lanes;
        laneCells += lane.size() + link.size();
        full.insert(lane.begin(), lane.end());
        full.insert(link.begin(), link.end());
    }
    std::set<Hex> rest = full;
    for (const Hex& t : trunk)
    {
        rest.erase(t);
    }
    auto branches = Groups(rest, [&](const Hex& h) { return Nb(h); });
    std::vector<size_t> bc;
    int rings = 0;
    for (const auto& g : branches)
    {
        bc.push_back(g.size());
        std::set<int> att;
        for (size_t k = 0; k < trunk.size(); ++k)
        {
            for (const Hex& x : Nb(trunk[k]))
            {
                if (g.count(x))
                {
                    att.insert(k);
                }
            }
        }
        rings += att.size() > 1;
    }
    std::sort(bc.rbegin(), bc.rend());
    int maxOff = -1;
    for (const Hex& h : c.net)
    {
        auto it = off.find(h);
        maxOff = std::max(maxOff, it == off.end() ? -1 : it->second);
    }
    c.trunk = trunk;
    c.full = full;
    Json bcj = Json::Arr();
    for (size_t v : bc)
    {
        bcj.Push(Json::Int(v));
    }
    Json s = Json::Obj();
    s.Add("trunk", Json::Int(trunk.size()))
        .Add("trunk_m", Json::Int(PyRoundInt((trunk.size() - 1) * c.spacing)))
        .Add("branches", Json::Int(branches.size()))
        .Add("branch_cells", bcj)
        .Add("rings", Json::Int(rings))
        .Add("offmax", Json::Int(c.offmax))
        .Add("beyond_before", Json::Int(rounds.front()))
        .Add("lanes", Json::Int(lanes))
        .Add("lane_cells", Json::Int(laneCells))
        .Add("beyond_after", Json::Int(rounds.back()))
        .Add("max_offset", Json::Int(maxOff));
    c.steps.Add("4", s);
}

// ---------------------------------------------------------------- step 5

std::vector<Pt>
DouglasPeucker(const std::vector<Pt>& pts, double tol)
{
    if (pts.size() < 3)
    {
        return pts;
    }
    const Pt& p = pts.front();
    const Pt& q = pts.back();
    Pt d = Sub(q, p);
    double n = Norm(d);
    std::vector<double> dist;
    for (const Pt& x : pts)
    {
        Pt xp = Sub(x, p);
        dist.push_back(n < 1e-9 ? Norm(xp) : std::fabs(d[0] * xp[1] - d[1] * xp[0]) / n);
    }
    size_t k = 0;
    for (size_t i = 1; i < dist.size(); ++i)
    {
        if (dist[i] > dist[k])
        {
            k = i;
        }
    }
    if (dist[k] <= tol)
    {
        return {p, q};
    }
    std::vector<Pt> l = DouglasPeucker(std::vector<Pt>(pts.begin(), pts.begin() + k + 1), tol);
    std::vector<Pt> r = DouglasPeucker(std::vector<Pt>(pts.begin() + k, pts.end()), tol);
    l.pop_back();
    l.insert(l.end(), r.begin(), r.end());
    return l;
}

std::vector<Pt>
Fillet(const std::vector<Pt>& pts, double r, int& tight, int& back)
{
    std::vector<Pt> out{pts[0]};
    tight = back = 0;
    for (size_t i = 1; i + 1 < pts.size(); ++i)
    {
        const Pt &p0 = pts[i - 1], &p1 = pts[i], &p2 = pts[i + 1];
        Pt u = Sub(p0, p1), v = Sub(p2, p1);
        double lu = Norm(u), lv = Norm(v);
        if (lu < 1e-9 || lv < 1e-9)
        {
            continue;
        }
        u = Pt{u[0] / lu, u[1] / lu};
        v = Pt{v[0] / lv, v[1] / lv};
        double dv = Dot(u, v);
        double cl = 1.0 < dv ? 1.0 : dv;  // min(1.0, x)
        double cl2 = cl > -1.0 ? cl : -1.0;
        double inner = std::acos(cl2);
        double turn = PI - inner;
        if (turn < 1e-3)
        {
            out.push_back(p1);
            continue;
        }
        if (turn > Radians(150))
        {
            ++back;
            out.push_back(p1);
            continue;
        }
        double t = r * std::tan(turn / 2);
        double lim = 0.5 * std::min(lu, lv);
        double rr = r;
        if (t > lim)
        {
            ++tight;
            t = lim;
            rr = lim / std::tan(turn / 2);
        }
        Pt a0{p1[0] + u[0] * t, p1[1] + u[1] * t}, b0{p1[0] + v[0] * t, p1[1] + v[1] * t};
        Pt w{u[0] + v[0], u[1] + v[1]};
        double wn = Norm(w);
        w = Pt{w[0] / wn, w[1] / wn};
        double f = rr / std::sin(inner / 2);
        Pt o{p1[0] + w[0] * f, p1[1] + w[1] * f};
        double aAng = std::atan2(a0[1] - o[1], a0[0] - o[0]);
        double bAng = std::atan2(b0[1] - o[1], b0[0] - o[0]);
        double dang = PyMod(bAng - aAng + PI, 2 * PI) - PI;
        for (int k = 0; k < 9; ++k)
        {
            double g = aAng + dang * k / 8;
            out.push_back(Pt{o[0] + rr * std::cos(g), o[1] + rr * std::sin(g)});
        }
    }
    out.push_back(pts.back());
    return out;
}

void
Step5(Ctx& c)
{
    const AxisParams& a = c.a;
    const std::set<Hex>& G = c.full;
    std::set<Hex> TS(c.trunk.begin(), c.trunk.end());
    auto onG = [&](const Hex& h) {
        std::vector<Hex> o;
        for (const Hex& g : Nb(h))
        {
            if (G.count(g))
            {
                o.push_back(g);
            }
        }
        return o;
    };
    auto areaStep = [&](const Hex& h) {
        std::vector<Hex> o;
        for (const Hex& g : Nb(h))
        {
            if (c.area.count(g))
            {
                o.push_back(g);
            }
        }
        return o;
    };
    std::map<Hex, std::pair<std::map<Hex, int>, std::map<Hex, Hex>>> cache;
    auto hop = [&](const Hex& u, const Hex& v) -> double {
        auto it = cache.find(u);
        if (it == cache.end())
        {
            it = cache.emplace(u, Bfs({u}, areaStep)).first;
        }
        auto jt = it->second.first.find(v);
        return jt == it->second.first.end() ? INF : jt->second;
    };
    std::map<Hex, std::vector<Hex>> kids;
    std::set<Hex> seen = TS;
    for (const Hex& t : c.trunk)
    {
        std::vector<std::pair<Hex, std::pair<bool, Hex>>> stack{{t, {false, Hex{}}}};
        while (!stack.empty())
        {
            auto [h, cm] = stack.back();
            stack.pop_back();
            std::vector<Hex> nxt;
            for (const Hex& g : onG(h))
            {
                if (!seen.count(g))
                {
                    nxt.push_back(g);
                }
            }
            bool hasStraight = cm.first;
            Hex straight{2 * h.q - cm.second.q, 2 * h.r - cm.second.r};
            std::sort(nxt.begin(), nxt.end(), [&](const Hex& x, const Hex& y) {
                bool nx = !(hasStraight && x == straight), ny = !(hasStraight && y == straight);
                return std::make_pair(nx, x) < std::make_pair(ny, y);
            });
            for (auto it = nxt.rbegin(); it != nxt.rend(); ++it)
            {
                if (!seen.count(*it))
                {
                    seen.insert(*it);
                    kids[h].push_back(*it);
                    stack.push_back({*it, {true, h}});
                }
            }
        }
    }
    std::function<void(const Hex&, std::vector<Hex>&)> visit = [&](const Hex& h, std::vector<Hex>& out) {
        out.push_back(h);
        auto it = kids.find(h);
        if (it != kids.end())
        {
            for (const Hex& g : it->second)
            {
                visit(g, out);
            }
        }
    };
    auto order = [&]() {
        std::vector<Hex> out;
        for (const Hex& t : c.trunk)
        {
            out.push_back(t);
            auto it = kids.find(t);
            if (it != kids.end())
            {
                for (const Hex& g : it->second)
                {
                    visit(g, out);
                }
            }
        }
        return out;
    };
    auto length = [&](const std::vector<Hex>& o) {
        // Python: sum of ints, inf once a leg is unreachable
        int64_t s = 0;
        bool inf = false;
        for (size_t k = 0; k + 1 < o.size(); ++k)
        {
            double v = hop(o[k], o[k + 1]);
            if (std::isinf(v))
            {
                inf = true;
            }
            else
            {
                s += static_cast<int64_t>(v);
            }
        }
        return inf ? INF : static_cast<double>(s);
    };
    std::vector<Hex> o = order();
    double best = length(o), first = best;
    bool better = true;
    while (better)
    {
        better = false;
        std::vector<Hex> forks;
        for (const Hex& x : o)
        {
            auto it = kids.find(x);
            if (it != kids.end() && it->second.size() >= 2)
            {
                forks.push_back(x);
            }
        }
        for (const Hex& h : forks)
        {
            std::vector<Hex> ks = kids[h];
            std::vector<std::vector<Hex>> perms;
            if (ks.size() <= 5)
            {
                // itertools.permutations: lexicographic order of positions
                std::vector<int> idx(ks.size());
                for (size_t i = 0; i < idx.size(); ++i)
                {
                    idx[i] = i;
                }
                do
                {
                    std::vector<Hex> pm;
                    for (int i : idx)
                    {
                        pm.push_back(ks[i]);
                    }
                    perms.push_back(pm);
                } while (std::next_permutation(idx.begin(), idx.end()));
            }
            else
            {
                perms.push_back(ks);
                perms.push_back(std::vector<Hex>(ks.rbegin(), ks.rend()));
            }
            for (const auto& pm : perms)
            {
                kids[h] = pm;
                double v = length(order());
                if (v < best - 1e-9)
                {
                    best = v;
                    ks = pm;
                    better = true;
                }
            }
            kids[h] = ks;
        }
    }
    o = order();
    struct Leg
    {
        std::vector<Hex> path;
        bool transit;
    };
    std::vector<Leg> legs;
    int transit = 0;
    for (size_t k = 0; k + 1 < o.size(); ++k)
    {
        const Hex &u = o[k], &v = o[k + 1];
        if (IsNb(u, v))
        {
            legs.push_back({{u, v}, false});
        }
        else
        {
            hop(u, v);
            std::vector<Hex> path = Trace(cache.at(u).second, v);
            std::reverse(path.begin(), path.end());
            transit += path.size() - 1;
            legs.push_back({path, true});
        }
    }
    size_t flightCells = 1;
    for (const auto& l : legs)
    {
        flightCells += l.path.size() - 1;
    }
    std::vector<Leg> runs;
    for (const auto& l : legs)
    {
        if (!runs.empty() && !l.transit && !runs.back().transit)
        {
            runs.back().path.insert(runs.back().path.end(), l.path.begin() + 1, l.path.end());
        }
        else
        {
            runs.push_back(l);
        }
    }
    double tol = 0.6 * c.R;
    if (a.turn / 2 > tol)
    {
        tol = a.turn / 2;
    }
    int tight = 0, turnaround = 0, corners = 0;
    double L = 0.0;
    std::vector<Pt> prev;
    for (const auto& run : runs)
    {
        std::vector<Pt> pts;
        for (const Hex& h : run.path)
        {
            pts.push_back(C(h, c.R));
        }
        std::vector<Pt> simple = DouglasPeucker(pts, tol);
        int t1, b1;
        std::vector<Pt> cu = Fillet(simple, a.turn, t1, b1);
        corners += static_cast<int>(simple.size()) - 2;
        tight += t1;
        turnaround += b1;
        if (!prev.empty())
        {
            Pt u = Sub(prev[prev.size() - 1], prev[prev.size() - 2]), v = Sub(simple[1], simple[0]);
            double cosang = Dot(u, v) / (Norm(u) * Norm(v) + 1e-12);
            turnaround += cosang < std::cos(Radians(150));
        }
        prev = simple;
        double s = 0.0;
        for (size_t k = 0; k + 1 < cu.size(); ++k)
        {
            s += Norm(Sub(cu[k + 1], cu[k]));
        }
        L += s;
    }
    L += turnaround * PI * a.turn;
    c.order = o;
    for (size_t k = 0; k < o.size(); ++k)
    {
        c.pos[o[k]] = k;
    }
    int nTransit = 0, transitCells = 0;
    for (const auto& l : legs)
    {
        if (l.transit)
        {
            ++nTransit;
            transitCells += l.path.size() - 1;
        }
    }
    auto num = [](double v) { return std::isinf(v) ? Json::Float(v) : Json::Int(static_cast<int64_t>(v)); };
    Json s = Json::Obj();
    s.Add("productive", Json::Int(o.size()))
        .Add("transit_hops", Json::Int(transit))
        .Add("start_hops", num(first))
        .Add("hops", num(best))
        .Add("flight_hops", Json::Int(flightCells - 1))
        .Add("flight_km", Json::Float(Round(L / 1000, 2)))
        .Add("productive_km", Json::Float(Round((static_cast<double>(o.size()) - 1 - nTransit) * c.spacing / 1000, 2)))
        .Add("transit_km", Json::Float(Round(transitCells * c.spacing / 1000, 2)))
        .Add("corners", Json::Int(corners))
        .Add("tight", Json::Int(tight))
        .Add("turnarounds", Json::Int(turnaround));
    c.steps.Add("5", s);
}

// ---------------------------------------------------------------- step 6

void
Step6(Ctx& c)
{
    using Item = std::tuple<int, int, Hex, Hex>;
    auto cmp = [](const Item& x, const Item& y) { return y < x; };
    std::priority_queue<Item, std::vector<Item>, decltype(cmp)> heap(cmp);
    for (const Hex& h : c.order)
    {
        if (c.net.count(h))
        {
            heap.push({0, c.pos.at(h), h, h});
        }
    }
    while (!heap.empty())
    {
        auto [d, p, h, root] = heap.top();
        heap.pop();
        if (c.projOf.count(h))
        {
            continue;
        }
        c.projOf[h] = {root, p, d};
        c.proj.push_back({h, {root, p, d}});
        for (const Hex& g : c.Adj(h))
        {
            if (!c.projOf.count(g))
            {
                heap.push({d + 1, p, g, root});
            }
        }
    }
    std::map<int, int> offs;
    std::map<Hex, int> per;
    for (const auto& [h, v] : c.proj)
    {
        ++offs[std::get<2>(v)];
        ++per[std::get<0>(v)];
    }
    int most = 0;
    for (const auto& kv : per)
    {
        most = std::max(most, kv.second);
    }
    Json oj = Json::Obj();
    for (const auto& [k, v] : offs)
    {
        oj.Add(std::to_string(k), Json::Int(v));
    }
    Json s = Json::Obj();
    s.Add("cells", Json::Int(c.proj.size()))
        .Add("missing", Json::Int(static_cast<int64_t>(c.net.size()) - static_cast<int64_t>(c.proj.size())))
        .Add("offsets", oj)
        .Add("cells_per_axis_cell", Json::Float(Round(static_cast<double>(c.proj.size()) / std::max<size_t>(1, per.size()), 1)))
        .Add("most_on_one", Json::Int(most));
    c.steps.Add("6", s);
}

// ---------------------------------------------------------------- step 7

struct FKey
{
    int ch{-2};  ///< -2: None
    int r{0};

    bool operator<(const FKey& o) const
    {
        return ch != o.ch ? ch < o.ch : r < o.r;
    }

    bool operator==(const FKey& o) const
    {
        return ch == o.ch && r == o.r;
    }
};

struct FVal
{
    double v{0};
    int L{0};
    int bi{0};
    FKey bkey;
    int mode{0};  ///< 0 end, 1 bs, 2 up
};

/** Iteration order of nb[cp] & chain.keys() (dictviews_and, set_intersection of CPython 3.11). */
std::vector<int>
AndOrder(const std::vector<int>& nbSeq, const std::set<int>& nbSet, const std::vector<int>& chainKeys)
{
    std::set<int> chainSet(chainKeys.begin(), chainKeys.end());
    PySet result;
    if (chainKeys.size() <= nbSet.size())
    {
        for (int k : chainKeys)
        {
            if (nbSet.count(k))
            {
                result.AddInt(k);
            }
        }
    }
    else
    {
        for (int k : PySetOrder(nbSeq))
        {
            if (chainSet.count(k))
            {
                result.AddInt(k);
            }
        }
    }
    return result.Ints();
}

void
Step7(Ctx& c)
{
    const AxisParams& a = c.a;
    int P = c.order.size();
    const auto& order = c.order;
    double area1 = 1.5 * std::sqrt(3.0) * (c.R * c.R);
    int target = a.size ? a.size : std::max<int64_t>(1, PyRoundInt(2.08e6 / area1));
    int cap = a.loraBytes / a.cellBytes;
    int H = a.maxHops;
    std::vector<std::vector<Hex>> at(P);
    for (const auto& [h, v] : c.proj)
    {
        at[std::get<1>(v)].push_back(h);
    }
    std::vector<int> far(P, 0);
    for (int k = 0; k < P; ++k)
    {
        for (const Hex& h : at[k])
        {
            far[k] += std::get<2>(c.projOf.at(h)) > c.offmax;
        }
    }
    std::vector<double> s_(P, 0.0);
    for (int k = 1; k < P; ++k)
    {
        s_[k] = s_[k - 1] + (IsNb(order[k], order[k - 1]) ? c.spacing : 0.0);
    }
    std::vector<std::vector<int>> candAt(P);
    for (int j : c.lora)
    {
        const Hex& h = c.node.at(j).cell;
        auto it = c.projOf.find(h);
        if (it != c.projOf.end())
        {
            candAt[std::get<1>(it->second)].push_back(j);
        }
    }
    std::vector<int> dep;
    std::vector<Pt> pc;
    for (const Hex& h : order)
    {
        dep.push_back(c.Dep(h));
        pc.push_back(C(h, c.R));
    }
    std::vector<std::string> kind(P + 1);
    for (int k = 1; k < P; ++k)
    {
        if (!IsNb(order[k], order[k - 1]))
        {
            kind[k] = "transit";
            continue;
        }
        int lo = std::min(dep[k - 1], dep[k]);
        int m1 = 0, m2 = 0;
        for (int t = std::max(0, k - 4); t < k - 1; ++t)
        {
            m1 = std::max(m1, dep[t]);
        }
        for (int t = k + 1; t < std::min(P, k + 4); ++t)
        {
            m2 = std::max(m2, dep[t]);
        }
        // max(list or [0]) of non-negative depths
        if (lo < m1 && lo < m2)
        {
            kind[k] = "neck";
            continue;
        }
        Pt u = Sub(pc[k - 1], pc[std::max(0, k - 3)]), v = Sub(pc[std::min(P - 1, k + 2)], pc[k]);
        if (Norm(u) > 0 && Norm(v) > 0 && Dot(u, v) <= 0)
        {
            kind[k] = "turn";
        }
    }
    std::vector<Pt> E;
    for (const Hex& h : c.empty)
    {
        E.push_back(C(h, c.R));
    }
    std::vector<ODict<FKey, FVal>> F(P + 1);
    F[P].Set(FKey{-2, 0}, FVal{0.0, 0, 0, FKey{}, 0});
    int segs = 0;
    for (int i = P; i > 0; --i)
    {
        ODict<FKey, FVal>& st = F[i];
        if (st.Empty())
        {
            continue;
        }
        double closeV = INF;
        FKey closeK;
        int closeMode = -1;
        if (i == P)
        {
            closeV = 0.0;
            closeK = FKey{-2, 0};
            closeMode = 0;
        }
        else
        {
            bool any = false;
            for (const auto& [key, v] : st.items)
            {
                if (key.ch >= 0 && c.hearsBs.count(key.ch))
                {
                    double w = v.v + a.wHop * key.r * (key.r + 1) / 2;
                    if (!any || std::make_tuple(w, key.ch, key.r) < std::make_tuple(closeV, closeK.ch, closeK.r))
                    {
                        closeV = w;
                        closeK = key;
                        any = true;
                    }
                }
            }
            if (any)
            {
                closeMode = 1;
            }
        }
        // chain: ch -> (r -> value), in st's order
        std::vector<int> chainKeys;
        std::map<int, std::vector<std::pair<int, FVal>>> chain;
        for (const auto& [key, v] : st.items)
        {
            if (key.ch >= 0 && key.r < H)
            {
                if (!chain.count(key.ch))
                {
                    chainKeys.push_back(key.ch);
                }
                auto& lst = chain[key.ch];
                auto it = std::find_if(lst.begin(), lst.end(), [&](const auto& e) { return e.first == key.r; });
                if (it == lst.end())
                {
                    lst.emplace_back(key.r, v);
                }
                else
                {
                    it->second = v;
                }
            }
        }
        struct Res
        {
            double v;
            int L;
            FKey key;
        };
        std::map<int, ODict<int, Res>> memo;
        auto viaChain = [&](int cp) -> ODict<int, Res>& {
            auto it = memo.find(cp);
            if (it != memo.end())
            {
                return it->second;
            }
            ODict<int, Res> res;
            auto nbIt = c.nb.find(cp);
            if (nbIt != c.nb.end())
            {
                for (int ch : AndOrder(c.nbSeq.at(cp), nbIt->second, chainKeys))
                {
                    for (const auto& [r, v] : chain.at(ch))
                    {
                        Res* old = res.Get(r + 1);
                        if (!old || std::make_pair(v.v, v.L) < std::make_pair(old->v, old->L))
                        {
                            res.Set(r + 1, Res{v.v, v.L, FKey{ch, r}});
                        }
                    }
                }
            }
            return memo.emplace(cp, res).first->second;
        };
        std::map<Hex, Hex> uf;
        std::function<Hex(Hex)> root = [&](Hex h) {
            while (uf.at(h) != h)
            {
                uf[h] = uf.at(uf.at(h));
                h = uf.at(h);
            }
            return h;
        };
        std::vector<Hex> cells;
        int pieces = 0, nfar = 0;
        for (int j = i - 1; j >= 0; --j)
        {
            for (const Hex& h : at[j])
            {
                uf[h] = h;
                cells.push_back(h);
                ++pieces;
                for (const Hex& g : c.Adj(h))
                {
                    if (uf.count(g))
                    {
                        Hex x = root(h), y = root(g);
                        if (x != y)
                        {
                            uf[x] = y;
                            --pieces;
                        }
                    }
                }
            }
            nfar += far[j];
            int n = cells.size();
            if (n > 2.5 * target)
            {
                break;
            }
            int mid = (j + i - 1) / 2;  // non-negative
            std::vector<int> ground, high;
            for (int d = 0; d < i - j; ++d)
            {
                for (int k : PySetOrder(std::vector<int>{mid - d, mid + d}))
                {
                    if (j <= k && k < i)
                    {
                        for (int q : candAt[k])
                        {
                            (c.high.count(q) ? high : ground).push_back(q);
                        }
                    }
                }
                if (ground.size() >= 8 && high.size() >= 8)
                {
                    break;
                }
            }
            std::vector<int> cands(ground.begin(), ground.begin() + std::min<size_t>(8, ground.size()));
            cands.insert(cands.end(), high.begin(), high.begin() + std::min<size_t>(8, high.size()));
            if (cands.empty())
            {
                continue;
            }
            ++segs;
            double length = s_[i - 1] - s_[j] + c.spacing;
            double width = n * area1 / length;
            int voidN = 0;
            if (n >= 3)
            {
                std::vector<Pt> pts;
                for (const Hex& h : cells)
                {
                    pts.push_back(C(h, c.R));
                }
                std::vector<Pt> hull = Hull(pts);
                if (hull.size() >= 3)
                {
                    double lx = INF, ly = INF, hx = -INF, hy = -INF;
                    for (const Pt& p : pts)
                    {
                        lx = std::min(lx, p[0]);
                        ly = std::min(ly, p[1]);
                        hx = std::max(hx, p[0]);
                        hy = std::max(hy, p[1]);
                    }
                    for (const Pt& e : E)
                    {
                        if (!(e[0] > lx && e[0] < hx && e[1] > ly && e[1] < hy))
                        {
                            continue;
                        }
                        bool in = true;
                        for (size_t k = 0; k < hull.size() && in; ++k)
                        {
                            const Pt& p = hull[k];
                            const Pt& q = hull[(k + 1) % hull.size()];
                            double cr = (q[0] - p[0]) * (e[1] - p[1]) - (q[1] - p[1]) * (e[0] - p[0]);
                            double len = std::hypot(q[0] - p[0], q[1] - p[1]);
                            in = cr / len > 1e-6;
                        }
                        voidN += in;
                    }
                }
            }
            double shapeTerm = std::max(0.0, a.minLen - length) / a.minLen + std::max(0.0, a.minWidth - width) / a.minWidth + nfar;
            double bal = (static_cast<double>(n) - target) / target;
            double cost = a.wShape * shapeTerm + a.wVoid * voidN / n + a.wSplit * (pieces - 1) + a.wBal * (bal * bal) -
                          ((j > 0 && !kind[j].empty()) ? a.bonus : 0.0);
            const Pt& m = pc[mid];
            for (int cp : cands)
            {
                const auto& nd = c.node.at(cp);
                double vMid = a.wMid * Norm(Sub(Pt{nd.x, nd.y}, m)) / 1000;
                struct Opt
                {
                    FKey key;
                    double v;
                    int L;
                    FVal back;
                };
                std::vector<Opt> opts;
                if (closeV < INF && n <= cap)
                {
                    opts.push_back({FKey{cp, 1}, closeV + cost + vMid, n, FVal{0, 0, i, closeK, closeMode}});
                }
                for (const auto& [r2, rv] : viaChain(cp).items)
                {
                    if (n + rv.L <= cap)
                    {
                        opts.push_back({FKey{cp, r2}, rv.v + cost + vMid, n + rv.L, FVal{0, 0, i, rv.key, 2}});
                    }
                }
                for (const auto& op : opts)
                {
                    FVal* old = F[j].Get(op.key);
                    if (!old || std::make_pair(op.v, op.L) < std::make_pair(old->v, old->L))
                    {
                        FVal nv = op.back;
                        nv.v = op.v;
                        nv.L = op.L;
                        F[j].Set(op.key, nv);
                    }
                }
            }
        }
    }
    bool anyFinal = false;
    double total = INF;
    FKey key;
    for (const auto& [k, v] : F[0].items)
    {
        if (k.ch >= 0 && c.hearsBs.count(k.ch))
        {
            double w = v.v + a.wHop * k.r * (k.r + 1) / 2;
            if (!anyFinal || std::make_tuple(w, k.ch, k.r) < std::make_tuple(total, key.ch, key.r))
            {
                total = w;
                key = k;
                anyFinal = true;
            }
        }
    }
    c.target = target;
    c.cap = cap;
    c.s_ = s_;
    if (!anyFinal)
    {
        Json s = Json::Obj();
        s.Add("feasible", Json::Bool(false)).Add("segments", Json::Int(segs)).Add("target", Json::Int(target));
        c.steps.Add("7", s);
        return;
    }
    std::vector<Cluster> out;
    int j = 0, parent = BS;
    while (true)
    {
        FVal v = *F[j].Get(key);
        Cluster o;
        o.j = j;
        o.i = v.bi;
        o.ch = key.ch;
        o.parent = parent;
        o.load = v.L;
        for (int k = j; k < v.bi; ++k)
        {
            o.cells.insert(o.cells.end(), at[k].begin(), at[k].end());
        }
        std::sort(o.cells.begin(), o.cells.end());
        out.push_back(o);
        if (v.mode == 0)
        {
            break;
        }
        parent = v.mode == 2 ? key.ch : BS;
        j = v.bi;
        key = v.bkey;
    }
    std::map<int, int> idx;
    for (size_t k = 0; k < out.size(); ++k)
    {
        idx[out[k].ch] = k;
    }
    for (auto& o : out)
    {
        int hops = 1, x = o.parent;
        while (x != BS)
        {
            ++hops;
            x = out[idx.at(x)].parent;
        }
        o.hops = hops;
    }
    c.clusters = out;
    for (size_t k = 0; k < out.size(); ++k)
    {
        for (const Hex& h : out[k].cells)
        {
            if (!c.own.count(h))
            {
                c.ownKeys.push_back(h);
            }
            c.own[h] = k;
        }
    }
    Json sizes = Json::Arr();
    int toBs = 0, mh = 0, ml = 0;
    for (const auto& o : out)
    {
        sizes.Push(Json::Int(o.cells.size()));
        toBs += o.parent == BS;
        mh = std::max(mh, o.hops);
        ml = std::max(ml, o.load);
    }
    std::vector<std::pair<std::string, int>> kinds;
    for (size_t k = 1; k < out.size(); ++k)
    {
        std::string kk = kind[out[k].j].empty() ? "plain" : kind[out[k].j];
        auto it = std::find_if(kinds.begin(), kinds.end(), [&](const auto& e) { return e.first == kk; });
        if (it == kinds.end())
        {
            kinds.emplace_back(kk, 1);
        }
        else
        {
            ++it->second;
        }
    }
    Json kj = Json::Obj();
    for (const auto& [k, v] : kinds)
    {
        kj.Add(k, Json::Int(v));
    }
    Json s = Json::Obj();
    s.Add("feasible", Json::Bool(true))
        .Add("clusters", Json::Int(out.size()))
        .Add("target", Json::Int(target))
        .Add("sizes", sizes)
        .Add("cost", Json::Float(Round(total, 3)))
        .Add("segments", Json::Int(segs))
        .Add("cut_kinds", kj)
        .Add("to_bs", Json::Int(toBs))
        .Add("max_hops", Json::Int(mh))
        .Add("max_load", Json::Int(ml))
        .Add("cap", Json::Int(cap));
    c.steps.Add("7", s);
}

// ---------------------------------------------------------------- steps 8-10

bool
OnePiece(const Ctx& c, const std::set<Hex>& cells)
{
    if (cells.empty())
    {
        return true;
    }
    std::set<Hex> seen{*cells.begin()};
    std::vector<Hex> todo{*cells.begin()};
    while (!todo.empty())
    {
        Hex h = todo.back();
        todo.pop_back();
        for (const Hex& g : c.Adj(h))
        {
            if (cells.count(g) && !seen.count(g))
            {
                seen.insert(g);
                todo.push_back(g);
            }
        }
    }
    return seen.size() == cells.size();
}

void
Loads(Ctx& c)
{
    std::vector<int> L;
    for (const auto& o : c.clusters)
    {
        L.push_back(o.cells.size());
    }
    std::vector<int> ks(c.clusters.size());
    for (size_t k = 0; k < ks.size(); ++k)
    {
        ks[k] = k;
    }
    std::stable_sort(ks.begin(), ks.end(), [&](int x, int y) { return -c.clusters[x].hops < -c.clusters[y].hops; });
    for (int k : ks)
    {
        int p = c.clusters[k].up;
        if (p >= 0)
        {
            L[p] += L[k];
        }
    }
    for (size_t k = 0; k < c.clusters.size(); ++k)
    {
        c.clusters[k].load = L[k];
    }
}

void
Step8(Ctx& c)
{
    const AxisParams& a = c.a;
    int K = c.clusters.size();
    std::map<int, int> idx;
    for (int k = 0; k < K; ++k)
    {
        idx[c.clusters[k].ch] = k;
    }
    for (auto& o : c.clusters)
    {
        o.up = o.parent == BS ? -1 : idx.at(o.parent);
    }
    std::map<Hex, int>& own = c.own;
    c.before8 = own;
    std::map<int, Hex> chcell;
    for (int k = 0; k < K; ++k)
    {
        chcell[k] = c.node.at(c.clusters[k].ch).cell;
    }
    std::map<int, int> size;
    for (const Hex& h : c.ownKeys)
    {
        ++size[own.at(h)];
    }
    int splitMoved = 0;
    bool changed = true;
    while (changed)
    {
        changed = false;
        for (int k = 0; k < K; ++k)
        {
            PySet mem;
            std::set<Hex> memS;
            for (const Hex& h : c.ownKeys)
            {
                if (own.at(h) == k)
                {
                    mem.AddHex(h);
                    memS.insert(h);
                }
            }
            // groups_on(mem, step): pieces in the order set.pop() gives them
            PySet left;
            left.Merge(mem);
            std::vector<std::set<Hex>> ps;
            while (left.Size())
            {
                Hex s = left.PopHex();
                std::set<Hex> g{s};
                std::vector<Hex> todo{s};
                while (!todo.empty())
                {
                    Hex h = todo.back();
                    todo.pop_back();
                    for (const Hex& x : c.Adj(h))
                    {
                        if (memS.count(x) && left.HasHex(x))
                        {
                            left.DiscardHex(x);
                            g.insert(x);
                            todo.push_back(x);
                        }
                    }
                }
                ps.push_back(g);
            }
            for (const auto& p : ps)
            {
                if (p.count(chcell[k]))
                {
                    continue;
                }
                std::map<int, int> cnt;
                for (const Hex& h : p)
                {
                    for (const Hex& g : c.Adj(h))
                    {
                        if (!p.count(g) && own.at(g) != k)
                        {
                            ++cnt[own.at(g)];
                        }
                    }
                }
                if (cnt.empty())
                {
                    continue;
                }
                int y = -1;
                for (const auto& [yy, n] : cnt)
                {
                    if (y < 0 || std::make_tuple(n, -size[yy], -yy) > std::make_tuple(cnt[y], -size[y], -y))
                    {
                        y = yy;
                    }
                }
                for (const Hex& h : p)
                {
                    own[h] = y;
                }
                size[k] -= p.size();
                size[y] += p.size();
                splitMoved += p.size();
                changed = true;
            }
        }
    }
    int limit = PyRoundInt(a.over * c.target);
    auto give = [&](int x, int y) -> std::pair<bool, Hex> {
        std::set<Hex> mem, ys;
        for (const Hex& h : c.ownKeys)
        {
            if (own.at(h) == x)
            {
                mem.insert(h);
            }
            if (own.at(h) == y)
            {
                ys.insert(h);
            }
        }
        const Cluster& cy = c.clusters[y];
        std::vector<Hex> src;
        for (int k = cy.j; k < cy.i; ++k)
        {
            if (ys.count(c.order[k]))
            {
                src.push_back(c.order[k]);
            }
        }
        auto dy = Bfs(src, [&](const Hex& h) {
                      std::vector<Hex> o;
                      for (const Hex& g : c.Adj(h))
                      {
                          if (ys.count(g))
                          {
                              o.push_back(g);
                          }
                      }
                      return o;
                  }).first;
        std::vector<std::pair<int, Hex>> opts;
        for (const Hex& h : mem)
        {
            if (h == chcell[x])
            {
                continue;
            }
            int ny = 0;
            for (const Hex& g : c.Adj(h))
            {
                auto it = own.find(g);
                ny += it != own.end() && it->second == y;
            }
            opts.emplace_back(ny, h);
        }
        std::sort(opts.rbegin(), opts.rend());
        for (const auto& [ny, h] : opts)
        {
            if (ny == 0)
            {
                break;
            }
            int near = 99;
            for (const Hex& g : c.Adj(h))
            {
                auto it = dy.find(g);
                if (it != dy.end())
                {
                    near = std::min(near, it->second);
                }
            }
            near += 1;
            std::set<Hex> rest = mem;
            rest.erase(h);
            if (near <= c.offmax && OnePiece(c, rest))
            {
                return {true, h};
            }
        }
        return {false, Hex{}};
    };
    int moves = 0;
    std::set<std::pair<int, int>> blocked;
    auto maxSize = [&]() {
        int m = 0;
        for (const auto& kv : size)
        {
            m = std::max(m, kv.second);
        }
        return m;
    };
    while (maxSize() > limit && moves < 20 * K)
    {
        int x0 = -1;
        for (const auto& [k, v] : size)
        {
            if (x0 < 0 || std::make_pair(v, -k) > std::make_pair(size[x0], -x0))
            {
                x0 = k;
            }
        }
        std::map<int, std::set<int>> touch;
        for (const Hex& h : c.ownKeys)
        {
            int k = own.at(h);
            for (const Hex& g : c.Adj(h))
            {
                if (own.at(g) != k)
                {
                    touch[k].insert(own.at(g));
                }
            }
        }
        std::map<int, int> prev{{x0, x0}};
        std::deque<int> todo{x0};
        int found = -1;
        while (!todo.empty())
        {
            int x = todo.front();
            todo.pop_front();
            if (x != x0 && size[x] < limit && !blocked.count({x0, x}))
            {
                found = x;
                break;
            }
            for (int y : touch[x])
            {
                if (!prev.count(y))
                {
                    prev[y] = x;
                    todo.push_back(y);
                }
            }
        }
        if (found < 0)
        {
            break;
        }
        std::vector<int> chain{found};
        while (prev.at(chain.back()) != chain.back())
        {
            chain.push_back(prev.at(chain.back()));
        }
        std::reverse(chain.begin(), chain.end());
        std::map<Hex, int> trial = own;
        bool ok = true;
        for (size_t t = 0; t + 1 < chain.size(); ++t)
        {
            auto [has, h] = give(chain[t], chain[t + 1]);
            if (!has)
            {
                ok = false;
                break;
            }
            own[h] = chain[t + 1];
        }
        if (!ok)
        {
            own = trial;
            blocked.insert({x0, found});
            continue;
        }
        size[chain.front()] -= 1;
        size[chain.back()] += 1;
        ++moves;
    }
    for (int k = 0; k < K; ++k)
    {
        c.clusters[k].cells.clear();
        for (const auto& [h, v] : own)
        {
            if (v == k)
            {
                c.clusters[k].cells.push_back(h);
            }
        }
    }
    for (const auto& [h, v] : own)
    {
        if (v != c.before8.at(h))
        {
            c.moved8.insert(h);
        }
    }
    Loads(c);
    Json sizes = Json::Arr();
    int pieces = 0, ml = 0;
    for (const auto& o : c.clusters)
    {
        sizes.Push(Json::Int(o.cells.size()));
        pieces += !OnePiece(c, std::set<Hex>(o.cells.begin(), o.cells.end()));
        ml = std::max(ml, o.load);
    }
    Json s = Json::Obj();
    s.Add("split_moved", Json::Int(splitMoved))
        .Add("balance_moves", Json::Int(moves))
        .Add("limit", Json::Int(limit))
        .Add("sizes", sizes)
        .Add("moved", Json::Int(c.moved8.size()))
        .Add("pieces", Json::Int(pieces))
        .Add("max_load", Json::Int(ml))
        .Add("cap", Json::Int(c.cap));
    c.steps.Add("8", s);
}

void
Step9(Ctx& c)
{
    std::map<Hex, std::vector<int>> byCell;
    for (int j : c.lora)
    {
        byCell[c.node.at(j).cell].push_back(j);
    }
    std::set<int> changed;
    for (const Hex& h : c.moved8)
    {
        changed.insert(c.own.at(h));
        changed.insert(c.before8.at(h));
    }
    int swaps = 0;
    auto inNb = [&](int u, int v) {
        auto it = c.nb.find(u);
        return it != c.nb.end() && it->second.count(v) > 0;
    };
    for (int k : changed)
    {
        Cluster& o = c.clusters[k];
        Pt m = C(c.order[(o.j + o.i - 1) / 2], c.R);
        std::vector<int> kids;
        for (const auto& q : c.clusters)
        {
            if (q.up == k)
            {
                kids.push_back(q.ch);
            }
        }
        int par = o.up < 0 ? BS : c.clusters[o.up].ch;
        std::vector<int> ok;
        for (const Hex& h : o.cells)
        {
            auto it = byCell.find(h);
            if (it == byCell.end())
            {
                continue;
            }
            for (int q : it->second)
            {
                bool up = par == BS ? c.hearsBs.count(q) > 0 : inNb(par, q);
                bool all = std::all_of(kids.begin(), kids.end(), [&](int x) { return inNb(q, x); });
                if (up && all)
                {
                    ok.push_back(q);
                }
            }
        }
        if (ok.empty())
        {
            continue;
        }
        auto keyOf = [&](int q) {
            const auto& nd = c.node.at(q);
            return std::make_tuple(Round(Norm(Sub(Pt{nd.x, nd.y}, m)), 1), !c.high.count(q), -nd.cap, q);
        };
        int pick = ok[0];
        for (int q : ok)
        {
            if (keyOf(q) < keyOf(pick))
            {
                pick = q;
            }
        }
        if (pick != o.ch)
        {
            o.ch = pick;
            ++swaps;
        }
    }
    int highCh = 0;
    for (auto& o : c.clusters)
    {
        o.parent = o.up < 0 ? BS : c.clusters[o.up].ch;
        highCh += c.high.count(o.ch);
    }
    Json s = Json::Obj();
    s.Add("changed_clusters", Json::Int(changed.size())).Add("swaps", Json::Int(swaps)).Add("high_ch", Json::Int(highCh));
    c.steps.Add("9", s);
}

struct Shape
{
    int n{0};
    int64_t length{0};
    int64_t width{0};
    int offset{0};
    double hull{0};
    double viol{0};
    bool shortc{false};
    bool narrow{false};
    bool hollow{false};
    int far{0};
};

Shape
ShapeOf(const Ctx& c, int k, const std::vector<Hex>& cells)
{
    const AxisParams& a = c.a;
    const Cluster& o = c.clusters[k];
    double area1 = 1.5 * std::sqrt(3.0) * (c.R * c.R);
    int n = cells.size();
    double length = c.s_[o.i - 1] - c.s_[o.j] + c.spacing;
    double width = n * area1 / length;
    std::set<Hex> cs(cells.begin(), cells.end());
    std::vector<Hex> src;
    for (int t = o.j; t < o.i; ++t)
    {
        if (cs.count(c.order[t]))
        {
            src.push_back(c.order[t]);
        }
    }
    auto d = Bfs(src, [&](const Hex& h) {
                 std::vector<Hex> out;
                 for (const Hex& g : c.Adj(h))
                 {
                     if (cs.count(g))
                     {
                         out.push_back(g);
                     }
                 }
                 return out;
             }).first;
    int off = INT32_MIN, far = 0;
    for (const Hex& h : cells)
    {
        auto it = d.find(h);
        int v = it == d.end() ? 99 : it->second;
        off = std::max(off, v);
        far += v > c.offmax;
    }
    std::vector<Pt> pts;
    for (const Hex& h : cells)
    {
        Pt ce = C(h, c.R);
        for (int t = 0; t < 6; ++t)
        {
            double ang = Radians(30 + 60 * t);
            pts.push_back(Pt{ce[0] + c.R * std::cos(ang), ce[1] + c.R * std::sin(ang)});
        }
    }
    double vol = HullArea(Hull(pts));
    double hull = n * area1 / vol;
    double v = std::max(0.0, a.minLen - length) / a.minLen + std::max(0.0, a.minWidth - width) / a.minWidth +
               std::max(0.0, a.hull - hull) / a.hull + far;
    Shape s;
    s.n = n;
    s.length = PyRoundInt(length);
    s.width = PyRoundInt(width);
    s.offset = off;
    s.hull = Round(hull, 3);
    s.viol = v;
    s.shortc = length < a.minLen;
    s.narrow = width < a.minWidth;
    s.hollow = hull < a.hull;
    s.far = far;
    return s;
}

std::vector<int>
Subtree(const Ctx& c, int k)
{
    std::vector<int> out{k}, todo{k};
    while (!todo.empty())
    {
        int q = todo.back();
        todo.pop_back();
        for (size_t z = 0; z < c.clusters.size(); ++z)
        {
            if (c.clusters[z].up == q)
            {
                out.push_back(z);
                todo.push_back(z);
            }
        }
    }
    return out;
}

void
Step10(Ctx& c)
{
    const AxisParams& a = c.a;
    std::map<Hex, int>& own = c.own;
    int K = c.clusters.size();
    std::map<int, Hex> chcell;
    for (int k = 0; k < K; ++k)
    {
        chcell[k] = c.node.at(c.clusters[k].ch).cell;
    }
    std::vector<PySet> mem(K);
    std::vector<std::set<Hex>> memS(K);
    for (int k = 0; k < K; ++k)
    {
        for (const Hex& h : c.clusters[k].cells)
        {
            mem[k].AddHex(h);
            memS[k].insert(h);
        }
    }
    std::vector<Shape> met(K);
    for (int k = 0; k < K; ++k)
    {
        met[k] = ShapeOf(c, k, std::vector<Hex>(memS[k].begin(), memS[k].end()));
    }
    std::vector<Shape> shape0 = met;
    double lo = a.under * c.target, hi = a.over * c.target;
    std::set<Hex> repaired;
    struct Best
    {
        double delta;
        Hex x;
        int src;
        int dst;
        Shape m1;
        Shape m2;
    };
    auto tryMove = [&](const Hex& x, int src, int dst, std::optional<Best>& best) {
        if (static_cast<double>(memS[src].size()) - 1 < lo || static_cast<double>(memS[dst].size()) + 1 > hi)
        {
            return;
        }
        std::set<Hex> a_ = memS[src];
        a_.erase(x);
        if (!OnePiece(c, a_))
        {
            return;
        }
        std::set<Hex> b_ = memS[dst];
        b_.insert(x);
        int k = dst;
        while (k >= 0)
        {
            int tot = 1;
            for (int q : Subtree(c, k))
            {
                tot += memS[q].size();
            }
            if (tot > c.cap)
            {
                return;
            }
            k = c.clusters[k].up;
        }
        Shape m1 = ShapeOf(c, src, std::vector<Hex>(a_.begin(), a_.end()));
        Shape m2 = ShapeOf(c, dst, std::vector<Hex>(b_.begin(), b_.end()));
        double delta = m1.viol + m2.viol - met[src].viol - met[dst].viol;
        if (!best || delta < best->delta - 1e-12)
        {
            best = Best{delta, x, src, dst, m1, m2};
        }
    };
    for (int rnd = 0; rnd < a.repair; ++rnd)
    {
        bool moved = false;
        std::vector<int> ks(K);
        for (int k = 0; k < K; ++k)
        {
            ks[k] = k;
        }
        std::stable_sort(ks.begin(), ks.end(), [&](int x, int y) { return -met[x].viol < -met[y].viol; });
        for (int k : ks)
        {
            if (met[k].viol <= 1e-9)
            {
                continue;
            }
            std::optional<Best> best;
            for (const Hex& x : mem[k].Hexes())
            {
                if (x == chcell[k])
                {
                    continue;
                }
                PySet ys;
                for (const Hex& g : c.Adj(x))
                {
                    if (own.at(g) != k)
                    {
                        ys.AddInt(own.at(g));
                    }
                }
                for (int y : ys.Ints())
                {
                    tryMove(x, k, y, best);
                }
            }
            PySet ys;
            for (const Hex& h : mem[k].Hexes())
            {
                for (const Hex& g : c.Adj(h))
                {
                    if (own.at(g) != k)
                    {
                        ys.AddInt(own.at(g));
                    }
                }
            }
            for (int y : ys.Ints())
            {
                for (const Hex& x : mem[y].Hexes())
                {
                    if (x == chcell[y])
                    {
                        continue;
                    }
                    bool touches = false;
                    for (const Hex& g : c.Adj(x))
                    {
                        touches = touches || own.at(g) == k;
                    }
                    if (touches)
                    {
                        tryMove(x, y, k, best);
                    }
                }
            }
            if (best && best->delta < -1e-9)
            {
                mem[best->src].DiscardHex(best->x);
                memS[best->src].erase(best->x);
                mem[best->dst].AddHex(best->x);
                memS[best->dst].insert(best->x);
                own[best->x] = best->dst;
                met[best->src] = best->m1;
                met[best->dst] = best->m2;
                repaired.insert(best->x);
                moved = true;
            }
        }
        if (!moved)
        {
            break;
        }
    }
    for (int k = 0; k < K; ++k)
    {
        c.clusters[k].cells.assign(memS[k].begin(), memS[k].end());
    }
    Loads(c);
    double vb = 0.0, va = 0.0;
    for (int k = 0; k < K; ++k)
    {
        vb += shape0[k].viol;
    }
    for (int k = 0; k < K; ++k)
    {
        va += met[k].viol;
    }
    int nShort = 0, nNarrow = 0, nHollow = 0, nFar = 0;
    double hullMin = INF;
    int64_t widthMin = INT64_MAX, lengthMin = INT64_MAX;
    int offMax = INT32_MIN;
    for (int k = 0; k < K; ++k)
    {
        nShort += met[k].shortc;
        nNarrow += met[k].narrow;
        nHollow += met[k].hollow;
        nFar += met[k].far != 0;
        hullMin = std::min(hullMin, met[k].hull);
        widthMin = std::min(widthMin, met[k].width);
        lengthMin = std::min(lengthMin, met[k].length);
        offMax = std::max(offMax, met[k].offset);
    }
    Json left = Json::Obj();
    left.Add("short", Json::Int(nShort)).Add("narrow", Json::Int(nNarrow)).Add("hollow", Json::Int(nHollow)).Add("far", Json::Int(nFar));
    Json sizes = Json::Arr();
    int ml = 0, mh = 0, pieces = 0;
    for (const auto& o : c.clusters)
    {
        sizes.Push(Json::Int(o.cells.size()));
        ml = std::max(ml, o.load);
        mh = std::max(mh, o.hops);
        pieces += !OnePiece(c, std::set<Hex>(o.cells.begin(), o.cells.end()));
    }
    Json s = Json::Obj();
    s.Add("repair_moves", Json::Int(repaired.size()))
        .Add("violation_before", Json::Float(Round(vb, 3)))
        .Add("violation_after", Json::Float(Round(va, 3)))
        .Add("left", left)
        .Add("sizes", sizes)
        .Add("hull_min", Json::Float(hullMin))
        .Add("width_min", Json::Int(widthMin))
        .Add("length_min", Json::Int(lengthMin))
        .Add("offset_max", Json::Int(offMax))
        .Add("max_load", Json::Int(ml))
        .Add("max_hops", Json::Int(mh))
        .Add("pieces", Json::Int(pieces));
    c.steps.Add("10", s);
}

} // namespace

// ---------------------------------------------------------------- numpy's default_rng

NpRng::NpRng(uint64_t seed)
{
    const uint32_t INIT_A = 0x43b0d7e5, MULT_A = 0x931e8875, INIT_B = 0x8b51f9dd, MULT_B = 0x58f38ded,
                   MIX_MULT_L = 0xca01f9dd, MIX_MULT_R = 0x4973f715;
    std::vector<uint32_t> entropy;
    if (seed == 0)
    {
        entropy.push_back(0);
    }
    for (uint64_t s = seed; s; s >>= 32)
    {
        entropy.push_back(static_cast<uint32_t>(s & 0xffffffff));
    }
    uint32_t hc = INIT_A;
    auto hashmix = [&](uint32_t value) {
        value ^= hc;
        hc *= MULT_A;
        value *= hc;
        value ^= value >> 16;
        return value;
    };
    auto mix = [](uint32_t x, uint32_t y) {
        uint32_t r = MIX_MULT_L * x - MIX_MULT_R * y;
        r ^= r >> 16;
        return r;
    };
    uint32_t pool[4];
    for (size_t i = 0; i < 4; ++i)
    {
        pool[i] = hashmix(i < entropy.size() ? entropy[i] : 0);
    }
    for (size_t s = 0; s < 4; ++s)
    {
        for (size_t d = 0; d < 4; ++d)
        {
            if (s != d)
            {
                pool[d] = mix(pool[d], hashmix(pool[s]));
            }
        }
    }
    for (size_t s = 4; s < entropy.size(); ++s)
    {
        for (size_t d = 0; d < 4; ++d)
        {
            pool[d] = mix(pool[d], hashmix(entropy[s]));
        }
    }
    uint32_t hb = INIT_B;
    uint32_t st[8];
    for (size_t i = 0; i < 8; ++i)
    {
        uint32_t v = pool[i % 4];
        v ^= hb;
        hb *= MULT_B;
        v *= hb;
        v ^= v >> 16;
        st[i] = v;
    }
    uint64_t val[4];
    for (size_t i = 0; i < 4; ++i)
    {
        val[i] = static_cast<uint64_t>(st[2 * i]) | (static_cast<uint64_t>(st[2 * i + 1]) << 32);
    }
    unsigned __int128 initstate = (static_cast<unsigned __int128>(val[0]) << 64) | val[1];
    unsigned __int128 initseq = (static_cast<unsigned __int128>(val[2]) << 64) | val[3];
    const unsigned __int128 mult = (static_cast<unsigned __int128>(2549297995355413924ULL) << 64) | 4865540595714422341ULL;
    m_state = 0;
    m_inc = (initseq << 1) | 1;
    m_state = m_state * mult + m_inc;
    m_state += initstate;
    m_state = m_state * mult + m_inc;
}

uint64_t
NpRng::Next64()
{
    const unsigned __int128 mult = (static_cast<unsigned __int128>(2549297995355413924ULL) << 64) | 4865540595714422341ULL;
    m_state = m_state * mult + m_inc;
    uint64_t x = static_cast<uint64_t>(m_state >> 64) ^ static_cast<uint64_t>(m_state);
    unsigned rot = static_cast<unsigned>(m_state >> 122);
    return (x >> rot) | (x << ((-rot) & 63));
}

double
NpRng::Random()
{
    return (Next64() >> 11) * (1.0 / 9007199254740992.0);
}

// ---------------------------------------------------------------- inputs and the run

AxisInput
LoadAxisInput(const std::string& C, const std::string& mapDir, const std::string& m)
{
    AxisInput in;
    in.map = m;
    std::string js = ReadFile(C + "/" + m + "-cells.json");
    in.R = std::strtod(js.c_str() + js.find("\"R\":") + 4, nullptr);
    Table cells = ReadTable(C + "/" + m + "-cells.csv");
    for (size_t r = 0; r < cells.rows.size(); ++r)
    {
        Hex h{cells.I(r, "q"), cells.I(r, "r")};
        in.cells.push_back(h);
        in.adj[h];
        in.devices[h] = cells.I(r, "nodes");
    }
    std::sort(in.cells.begin(), in.cells.end());
    Table cgw = ReadTable(C + "/" + m + "-cgw.csv");
    for (size_t r = 0; r < cgw.rows.size(); ++r)
    {
        Hex a{cgw.I(r, "qA"), cgw.I(r, "rA")}, b{cgw.I(r, "qB"), cgw.I(r, "rB")};
        in.adj[a].push_back(b);
        in.adj[b].push_back(a);
    }
    for (auto& kv : in.adj)
    {
        std::sort(kv.second.begin(), kv.second.end());
    }
    std::string mj = ReadFile(mapDir + "/" + m + "/map.json");
    size_t b = mj.find('[', mj.find("\"bs\""));
    char* end = nullptr;
    in.bsX = std::strtod(mj.c_str() + b + 1, &end);
    in.bsY = std::strtod(end + 1, nullptr);
    Table nodes = ReadTable(C + "/" + m + "-nodes.csv");
    for (size_t r = 0; r < nodes.rows.size(); ++r)
    {
        in.nodes.push_back(AxisInput::Node{nodes.I(r, "node"),
                                           nodes.F(r, "x"),
                                           nodes.F(r, "y"),
                                           Hex{nodes.I(r, "q"), nodes.I(r, "r")},
                                           nodes.F(r, "cap")});
    }
    return in;
}

std::set<int>
HighLoraNodes(const AxisInput& in, const AxisParams& p)
{
    std::set<Hex> net;
    for (const Hex& h : in.cells)
    {
        if (!in.adj.at(h).empty())
        {
            net.insert(h);
        }
    }
    std::vector<int> lora;
    for (const auto& nd : in.nodes)
    {
        if (nd.cap > 0.5 && net.count(nd.cell))
        {
            lora.push_back(nd.id);
        }
    }
    std::sort(lora.begin(), lora.end());
    NpRng rng(p.seed);
    std::set<int> high;
    for (int j : lora)
    {
        if (rng.Random() < p.high)
        {
            high.insert(j);
        }
    }
    return high;
}

AxisResult
RunAxis(const AxisInput& in, const AxisParams& p)
{
    Ctx c(in, p);
    c.R = in.R;
    c.spacing = std::sqrt(3.0) * in.R;
    for (const Hex& h : in.cells)
    {
        if (!in.adj.at(h).empty())
        {
            c.cells.push_back(h);
            c.net.insert(h);
        }
    }
    for (const auto& nd : in.nodes)
    {
        c.node[nd.id] = nd;
    }
    Step1(c);
    Step2(c);
    Step3(c);
    Step4(c);
    Step5(c);
    Step6(c);
    Step7(c);
    AxisResult r;
    if (!c.clusters.empty())
    {
        Step8(c);
        Step9(c);
        Step10(c);
        r.feasible = true;
        std::ostringstream cl;
        cl << "q,r,cluster\n";
        for (const auto& [h, k] : c.own)
        {
            cl << h.q << "," << h.r << "," << k + 1 << "\n";
        }
        r.clustersCsv = cl.str();
        std::ostringstream ch;
        ch << "cluster,node,q,r,high,parent,hops,load,size\n";
        for (size_t k = 0; k < c.clusters.size(); ++k)
        {
            const auto& o = c.clusters[k];
            const Hex& h = c.node.at(o.ch).cell;
            ch << k + 1 << "," << o.ch << "," << h.q << "," << h.r << "," << c.high.count(o.ch) << ","
               << (o.up < 0 ? 0 : o.up + 1) << "," << o.hops << "," << o.load << "," << o.cells.size() << "\n";
            AxisCluster ac;
            ac.ch = o.ch;
            ac.chCell = h;
            ac.high = c.high.count(o.ch) > 0;
            ac.up = o.up;
            ac.hops = o.hops;
            ac.load = o.load;
            ac.cells = o.cells;
            r.clusters.push_back(ac);
        }
        r.chCsv = ch.str();
    }
    r.json = c.steps.Dump();
    return r;
}

} // namespace p0
