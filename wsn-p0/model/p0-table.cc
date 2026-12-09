#include "p0-table.h"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <limits>
#include <sstream>
#include <stdexcept>

namespace p0
{

namespace
{

const double INF = std::numeric_limits<double>::infinity();

struct W
{
    std::vector<uint8_t> b;

    void U8(int v)
    {
        b.push_back(static_cast<uint8_t>(v));
    }

    void U16(int v)
    {
        U8(v & 0xff);
        U8((v >> 8) & 0xff);
    }

    void U24(int64_t v)
    {
        U8(v & 0xff);
        U8((v >> 8) & 0xff);
        U8((v >> 16) & 0xff);
    }
};

struct R
{
    const std::vector<uint8_t>& b;
    size_t i{0};

    int U8()
    {
        return b.at(i++);
    }

    int I8()
    {
        return static_cast<int8_t>(U8());
    }

    int U16()
    {
        int lo = U8();
        return lo | (U8() << 8);
    }

    int I16()
    {
        return static_cast<int16_t>(U16());
    }

    int64_t U24()
    {
        int64_t a = U8();
        int64_t c = U8();
        return a | (c << 8) | (static_cast<int64_t>(U8()) << 16);
    }
};

struct Csv
{
    std::map<std::string, size_t> col;
    std::vector<std::vector<std::string>> rows;

    const std::string& S(size_t r, const std::string& c) const
    {
        return rows[r][col.at(c)];
    }

    int I(size_t r, const std::string& c) const
    {
        return std::stoi(S(r, c));
    }
};

Csv
Read(const std::string& path)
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

std::string
Slurp(const std::string& path)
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

/** "%.4f" text (or "inf") to ten-thousandths. */
int64_t
EtxFromText(const std::string& s)
{
    if (s == "inf")
    {
        return -1;
    }
    std::string d;
    for (char c : s)
    {
        if (c != '.')
        {
            d += c;
        }
    }
    return std::stoll(d);
}

} // namespace

int64_t
EtxCode(double etx)
{
    if (std::isinf(etx))
    {
        return -1;
    }
    return EtxFromText(Fmt("%.4f", etx));
}

int
QualityCode(double q)
{
    return static_cast<int>(std::llround(Round(q, 3) * 1000));
}

std::vector<uint8_t>
CellTable::Encode() const
{
    // one byte for the counts and for a row's next node (255: none): a cell holds at most 254 nodes
    if (nodes.size() > 254 || pairs.size() > 255 || dests.size() > 255)
    {
        throw std::length_error("a cell table holds at most 254 nodes, 255 CGW pairs and 255 destinations");
    }
    W w;
    w.U8(static_cast<uint8_t>(static_cast<int8_t>(cell.q)));
    w.U8(static_cast<uint8_t>(static_cast<int8_t>(cell.r)));
    w.U16(cl);
    w.U16(chPick & 0xffff);
    w.U8(nodes.size());
    for (int j : nodes)
    {
        w.U16(j);
    }
    w.U8(pairs.size());
    for (const auto& p : pairs)
    {
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(p.g.q)));
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(p.g.r)));
        w.U16(p.gwA);
        w.U16(p.gwB);
        w.U16(p.q1000);
    }
    w.U8(dests.size());
    for (const auto& d : dests)
    {
        w.U16(d.node);
        w.U8(d.cgw ? 1 : 0);
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(d.toward.q)));
        w.U8(static_cast<uint8_t>(static_cast<int8_t>(d.toward.r)));
    }
    for (const auto& row : rows)
    {
        for (const auto& [nx, etx] : row)
        {
            w.U8(nx < 0 ? 255 : nx);
            w.U24(etx < 0 ? 0xffffff : std::min<int64_t>(etx, 0xfffffe));
        }
    }
    return w.b;
}

CellTable
CellTable::Decode(const std::vector<uint8_t>& b)
{
    R r{b};
    CellTable t;
    t.cell.q = r.I8();
    t.cell.r = r.I8();
    t.cl = r.U16();
    t.chPick = r.I16();
    int n = r.U8();
    for (int k = 0; k < n; ++k)
    {
        t.nodes.push_back(r.U16());
    }
    int np = r.U8();
    for (int k = 0; k < np; ++k)
    {
        Pair p;
        p.g.q = r.I8();
        p.g.r = r.I8();
        p.gwA = r.U16();
        p.gwB = r.U16();
        p.q1000 = r.U16();
        t.pairs.push_back(p);
    }
    int nd = r.U8();
    for (int k = 0; k < nd; ++k)
    {
        Dest d;
        d.node = r.U16();
        d.cgw = r.U8() != 0;
        d.toward.q = r.I8();
        d.toward.r = r.I8();
        t.dests.push_back(d);
    }
    t.rows.assign(nd, {});
    for (int k = 0; k < nd; ++k)
    {
        for (int j = 0; j < n; ++j)
        {
            int nx = r.U8();
            int64_t e = r.U24();
            t.rows[k].emplace_back(nx == 255 ? -1 : nx, e == 0xffffff ? -1 : e);
        }
    }
    return t;
}

Deployment
LoadDeployment(const std::string& C, const std::string& mapDir, const std::string& m)
{
    AxisInput in = LoadAxisInput(C, mapDir, m);
    Deployment d;
    d.map = m;
    d.R = in.R;
    d.bsX = in.bsX;
    d.bsY = in.bsY;
    d.nodes = in.nodes;
    return d;
}

std::map<Hex, CellTable>
TablesFromFiles(const std::string& C, const std::string& m)
{
    std::map<Hex, CellTable> t;
    Csv nodes = Read(C + "/" + m + "-nodes.csv");
    for (size_t r = 0; r < nodes.rows.size(); ++r)
    {
        Hex h{nodes.I(r, "q"), nodes.I(r, "r")};
        t[h].cell = h;
        t[h].nodes.push_back(nodes.I(r, "node"));
    }
    Csv cells = Read(C + "/" + m + "-cells.csv");
    for (size_t r = 0; r < cells.rows.size(); ++r)
    {
        Hex h{cells.I(r, "q"), cells.I(r, "r")};
        t[h].cell = h;
        t[h].cl = cells.I(r, "cl");
        t[h].chPick = cells.I(r, "ch_pick");
    }
    Csv cgw = Read(C + "/" + m + "-cgw.csv");
    for (size_t r = 0; r < cgw.rows.size(); ++r)
    {
        Hex a{cgw.I(r, "qA"), cgw.I(r, "rA")}, b{cgw.I(r, "qB"), cgw.I(r, "rB")};
        CellTable::Pair p{b, cgw.I(r, "gwA"), cgw.I(r, "gwB"), QualityCode(std::strtod(cgw.S(r, "quality").c_str(), nullptr))};
        t[a].pairs.push_back(p);
    }
    for (auto& kv : t)
    {
        std::sort(kv.second.pairs.begin(), kv.second.pairs.end(), [](const auto& x, const auto& y) { return x.g < y.g; });
    }
    Csv routes = Read(C + "/" + m + "-routes.csv");
    std::map<Hex, std::map<int, size_t>> idx;
    for (auto& [h, tab] : t)
    {
        for (size_t k = 0; k < tab.nodes.size(); ++k)
        {
            idx[h][tab.nodes[k]] = k;
        }
    }
    for (size_t r = 0; r < routes.rows.size(); ++r)
    {
        Hex h{routes.I(r, "q"), routes.I(r, "r")};
        CellTable& tab = t[h];
        int dest = routes.I(r, "dest");
        bool cgwRole = routes.S(r, "role") == "CGW";
        Hex tw{routes.I(r, "toward_q"), routes.I(r, "toward_r")};
        if (tab.dests.empty() || tab.dests.back().node != dest || tab.dests.back().cgw != cgwRole ||
            tab.dests.back().toward != tw)
        {
            tab.dests.push_back(CellTable::Dest{dest, cgwRole, tw});
            tab.rows.emplace_back(tab.nodes.size(), std::make_pair(-1, int64_t(-1)));
        }
        int node = routes.I(r, "node"), nx = routes.I(r, "next");
        tab.rows.back()[idx[h].at(node)] = {nx < 0 ? -1 : static_cast<int>(idx[h].at(nx)), EtxFromText(routes.S(r, "etx"))};
    }
    return t;
}

AiData
AiDataFromTables(const std::map<Hex, CellTable>& t, const Deployment& dep, const std::set<Hex>& chCells)
{
    AiData d;
    d.map = dep.map;
    d.R = dep.R;
    for (const auto& nd : dep.nodes)
    {
        d.members[nd.cell].push_back(nd.id);
        d.where[nd.id] = nd.cell;
    }
    for (const auto& [h, tab] : t)
    {
        d.cells.push_back(h);
        d.adj[h];
        d.nodes[h] = d.members.count(h) ? d.members.at(h).size() : 0;
        d.cl[h] = tab.cl;
        for (const auto& p : tab.pairs)
        {
            d.adj[h].push_back(p.g);
            d.adj[p.g].push_back(h);
            double e = 1 / (p.q1000 / 1000.0);
            d.gw[{h, p.g}] = {p.gwA, p.gwB, e};
            d.gw[{p.g, h}] = {p.gwB, p.gwA, e};
            d.gwNodes.insert(p.gwA);
            d.gwNodes.insert(p.gwB);
        }
    }
    for (auto& kv : d.adj)
    {
        std::sort(kv.second.begin(), kv.second.end());
    }
    for (const auto& [h, tab] : t)
    {
        std::map<int, size_t> at;
        for (size_t k = 0; k < tab.nodes.size(); ++k)
        {
            at[tab.nodes[k]] = k;
        }
        const std::vector<int> none;
        const std::vector<int>& mem = d.members.count(h) ? d.members.at(h) : none;
        for (size_t di = 0; di < tab.dests.size(); ++di)
        {
            int dest = tab.dests[di].node;
            for (int j : mem)
            {
                auto it = at.find(j);
                int nx = -1;
                double etx = INF;
                if (it != at.end())
                {
                    const auto& [ix, code] = tab.rows[di][it->second];
                    nx = ix < 0 ? -1 : tab.nodes[ix];
                    etx = code < 0 ? INF : code / 10000.0;
                }
                uint64_t key = (static_cast<uint64_t>(static_cast<uint32_t>(j)) << 32) | static_cast<uint32_t>(dest);
                d.route[key] = {nx, etx};
            }
        }
    }
    d.chCells = chCells;
    return d;
}

AxisInput
AxisInputFromTables(const std::map<Hex, CellTable>& t, const Deployment& dep)
{
    AxisInput in;
    in.map = dep.map;
    in.R = dep.R;
    in.bsX = dep.bsX;
    in.bsY = dep.bsY;
    in.nodes = dep.nodes;
    std::map<Hex, int> count;
    for (const auto& nd : dep.nodes)
    {
        ++count[nd.cell];
    }
    for (const auto& [h, tab] : t)
    {
        in.cells.push_back(h);
        in.adj[h];
        in.devices[h] = count.count(h) ? count.at(h) : 0;
        for (const auto& p : tab.pairs)
        {
            in.adj[h].push_back(p.g);
            in.adj[p.g].push_back(h);
        }
    }
    for (auto& kv : in.adj)
    {
        std::sort(kv.second.begin(), kv.second.end());
    }
    return in;
}

} // namespace p0
