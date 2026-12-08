#include "p0-ch-logic.h"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <deque>
#include <fstream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <tuple>

namespace p0
{

namespace
{

const Hex NONE{127, 127};  // "no cluster" in a neighbour's slot

std::map<Hex, int>
HopsFrom(const Hex& src, const std::set<Hex>& cells, const std::map<Hex, std::vector<Hex>>& adj)
{
    std::map<Hex, int> d{{src, 0}};
    std::deque<Hex> todo{src};
    while (!todo.empty())
    {
        Hex h = todo.front();
        todo.pop_front();
        auto it = adj.find(h);
        if (it == adj.end())
        {
            continue;
        }
        for (const Hex& g : it->second)
        {
            if (cells.count(g) && !d.count(g))
            {
                d[g] = d[h] + 1;
                todo.push_back(g);
            }
        }
    }
    return d;
}

bool
Connected(const std::set<Hex>& cells, const std::map<Hex, std::vector<Hex>>& adj)
{
    return cells.empty() || HopsFrom(*cells.begin(), cells, adj).size() == cells.size();
}

double
NpMeanInts(const std::vector<int>& v)
{
    std::vector<double> d(v.begin(), v.end());
    return NpSum(d) / d.size();
}

void
PutHex(std::vector<uint8_t>& b, const Hex& h)
{
    b.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.q)));
    b.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.r)));
}

Hex
GetHex(const std::vector<uint8_t>& b, size_t& i)
{
    int q = static_cast<int8_t>(b.at(i++));
    int r = static_cast<int8_t>(b.at(i++));
    return Hex{q, r};
}

} // namespace

ChInput
LoadChInput(const std::string& dir, const std::string& m)
{
    ChInput in;
    std::ifstream js(dir + "/" + m + "-cells.json");
    std::stringstream ss;
    ss << js.rdbuf();
    std::string s = ss.str();
    size_t k = s.find("\"R\"");
    in.R = std::strtod(s.c_str() + s.find(':', k) + 1, nullptr);
    std::ifstream f(dir + "/" + m + "-cells.csv");
    std::string line;
    std::getline(f, line);
    auto head = SplitCsv(line);
    auto col = [&](const std::string& n) { return std::find(head.begin(), head.end(), n) - head.begin(); };
    while (std::getline(f, line))
    {
        if (line.empty() || line == "\r")
        {
            continue;
        }
        auto v = SplitCsv(line);
        Hex h{std::stoi(v[col("q")]), std::stoi(v[col("r")])};
        in.cells.push_back(h);
        in.adj[h];
        in.chPickText[h] = v[col("ch_pick")];
        in.clText[h] = v[col("cl")];
        in.chPick[h] = std::stoi(in.chPickText[h]);
        in.cl[h] = std::stoi(in.clText[h]);
        if (in.chPick[h] >= 0)
        {
            in.cand.insert(h);
        }
    }
    std::sort(in.cells.begin(), in.cells.end());
    std::ifstream g(dir + "/" + m + "-cgw.csv");
    std::getline(g, line);
    while (std::getline(g, line))
    {
        if (line.empty() || line == "\r")
        {
            continue;
        }
        auto v = SplitCsv(line);
        Hex a{std::stoi(v[0]), std::stoi(v[1])};
        Hex b{std::stoi(v[2]), std::stoi(v[3])};
        in.adj[a].push_back(b);
        in.adj[b].push_back(a);
    }
    for (auto& kv : in.adj)
    {
        std::sort(kv.second.begin(), kv.second.end());
    }
    return in;
}

std::vector<uint8_t>
ChMsg::Encode() const
{
    std::vector<uint8_t> o;
    o.push_back(type);
    PutHex(o, from);
    PutHex(o, to);
    switch (type)
    {
    case SEED: {
        uint64_t u;
        std::memcpy(&u, &key, 8);
        for (int k = 0; k < 8; ++k)
        {
            o.push_back((u >> (8 * k)) & 0xff);
        }
        PutHex(o, a);
        break;
    }
    case OFFER:
        PutHex(o, a);
        PutHex(o, b);
        o.push_back(flag);
        o.push_back(static_cast<uint8_t>(n));
        break;
    case SIZE:
    case PROPOSE:
        PutHex(o, a);
        o.push_back(n & 0xff);
        o.push_back(n >> 8);
        if (type == PROPOSE)
        {
            o.push_back(cells.size());
            for (const Hex& h : cells)
            {
                PutHex(o, h);
            }
        }
        break;
    case ENTRY:
    case HANDOVER:
        PutHex(o, a);
        o.push_back(entries.size() & 0xff);
        o.push_back(entries.size() >> 8);
        for (const auto& e : entries)
        {
            PutHex(o, e.cell);
            o.push_back(e.cand);
            o.push_back(e.nbrSeed.size());
            for (const auto& [g, s] : e.nbrSeed)
            {
                PutHex(o, g);
                PutHex(o, s);
            }
        }
        break;
    case NBRUPDATE:
    case UPDATEUP:
        PutHex(o, a);
        PutHex(o, b);
        break;
    case NEWCLUSTER:
    case ACCEPT:
    case CENTRE:
    case PARENT:
        PutHex(o, a);
        break;
    }
    return o;
}

ChMsg
ChMsg::Decode(const std::vector<uint8_t>& b)
{
    ChMsg m;
    size_t i = 0;
    m.type = static_cast<Type>(b.at(i++));
    m.from = GetHex(b, i);
    m.to = GetHex(b, i);
    switch (m.type)
    {
    case SEED: {
        uint64_t u = 0;
        for (int k = 0; k < 8; ++k)
        {
            u |= static_cast<uint64_t>(b.at(i++)) << (8 * k);
        }
        std::memcpy(&m.key, &u, 8);
        m.a = GetHex(b, i);
        break;
    }
    case OFFER:
        m.a = GetHex(b, i);
        m.b = GetHex(b, i);
        m.flag = b.at(i++);
        m.n = b.at(i++);
        break;
    case SIZE:
    case PROPOSE: {
        m.a = GetHex(b, i);
        m.n = b.at(i) | (b.at(i + 1) << 8);
        i += 2;
        if (m.type == PROPOSE)
        {
            int k = b.at(i++);
            for (int j = 0; j < k; ++j)
            {
                m.cells.push_back(GetHex(b, i));
            }
        }
        break;
    }
    case ENTRY:
    case HANDOVER: {
        m.a = GetHex(b, i);
        int k = b.at(i) | (b.at(i + 1) << 8);
        i += 2;
        for (int j = 0; j < k; ++j)
        {
            CellEntry e;
            e.cell = GetHex(b, i);
            e.cand = b.at(i++);
            int nn = b.at(i++);
            for (int t = 0; t < nn; ++t)
            {
                Hex g = GetHex(b, i);
                Hex s = GetHex(b, i);
                e.nbrSeed.emplace_back(g, s);
            }
            m.entries.push_back(e);
        }
        break;
    }
    case NBRUPDATE:
    case UPDATEUP:
        m.a = GetHex(b, i);
        m.b = GetHex(b, i);
        break;
    case NEWCLUSTER:
    case ACCEPT:
    case CENTRE:
    case PARENT:
        m.a = GetHex(b, i);
        break;
    }
    return m;
}

struct ChAgents::Agent
{
    Hex me;
    Hex zone;
    bool cand{false};
    double keyD{0};
    int start{0};
    std::vector<Hex> nbrs;
    // seeds
    bool hasBest{false};
    std::pair<double, Hex> best;
    bool changed{false};
    bool seedCand{false};
    // wave
    bool joined{false};
    Hex seed;
    int hops{0};
    bool hasParent{false};
    Hex parent;
    std::map<Hex, std::tuple<Hex, int, bool, Hex>> nbrInfo;  // neighbour -> (seed, hops, has parent, parent)
    // gather
    std::set<Hex> children;
    std::set<Hex> heardChild;
    std::vector<CellEntry> got;
    bool sentUp{false};
    // membership
    bool assigned{false};
    Hex mySeed;
    Hex upParent;   // next cell toward my seed (none for the seed)
    std::map<Hex, Hex> nbrSeed;
    bool moved{false};
    // seed role
    bool isSeed{false};
    std::map<Hex, CellEntry> members;
    std::map<Hex, int> touchSize;
    std::map<Hex, int> depth;
    std::map<Hex, Hex> bfsParent;
    std::map<Hex, Hex> toldParent;
    int size{0};
    // balance
    bool proposed{false};
    Hex propTo;
    std::vector<Hex> propCells;
    std::vector<std::pair<int, Hex>> proposals;
    // centre
    bool hasCentre{false};
    Hex centre;
};

ChAgents::~ChAgents() = default;

ChAgents::ChAgents(const ChInput& in, const ChParams& p)
    : m_in(in),
      m_p(p)
{
    m_size = p.size ? p.size : static_cast<int>(2.08e6 / (1.5 * std::sqrt(3.0) * in.R * in.R));
    double Rz = in.R * std::sqrt(static_cast<double>(m_size));
    m_agents.resize(in.cells.size());
    for (size_t i = 0; i < in.cells.size(); ++i)
    {
        Agent& a = m_agents[i];
        a.me = in.cells[i];
        double cx, cy;
        p0::Centre(a.me, in.R, cx, cy);
        a.zone = CellOf(cx, cy, Rz);
        a.cand = in.cand.count(a.me);
        double zx, zy;
        p0::Centre(a.zone, Rz, zx, zy);
        // math.dist, as p0_ch.seeds_of
        a.keyD = PyDist(cx, cy, zx, zy) / (std::sqrt(3.0) * in.R);
        a.start = static_cast<int>(std::ceil(a.keyD));
        a.nbrs = in.adj.at(a.me);
    }
    for (auto& a : m_agents)
    {
        m_agent[a.me] = &a;
    }
}

std::vector<std::pair<std::string, int>>
ChAgents::Schedule() const
{
    std::vector<std::pair<std::string, int>> s;
    for (int r = 0; r < m_p.seedRounds; ++r)
    {
        s.emplace_back("seed", r);
    }
    for (int r = 0; r < m_p.waveRounds; ++r)
    {
        s.emplace_back("wave", r);
    }
    for (int r = 0; r < m_p.gatherRounds; ++r)
    {
        s.emplace_back("gather", r);
    }
    for (int r = 0; r < 2; ++r)
    {
        s.emplace_back("sizes", r);
    }
    for (int r = 0; r < 5 * m_p.dissolveIters; ++r)
    {
        s.emplace_back("dissolve", r);
    }
    for (int r = 0; r < 7 * m_p.balanceIters; ++r)
    {
        s.emplace_back("balance", r);
    }
    for (int r = 0; r < 2; ++r)
    {
        s.emplace_back("centre", r);
    }
    return s;
}

void
ChAgents::Round(const std::string& phase, int r, const std::map<Hex, std::vector<ChMsg>>& inbox, std::vector<ChMsg>& out)
{
    size_t before = out.size();
    static const std::vector<ChMsg> none;
    for (auto& a : m_agents)
    {
        auto it = inbox.find(a.me);
        const auto& in = it == inbox.end() ? none : it->second;
        if (phase == "seed")
        {
            Seeds(a, r, in, out);
        }
        else if (phase == "wave")
        {
            Wave(a, r, in, out);
        }
        else if (phase == "gather")
        {
            Gather(a, r, in, out);
        }
        else if (phase == "sizes")
        {
            Sizes(a, r, in, out);
        }
        else if (phase == "dissolve")
        {
            Dissolve(a, r, in, out);
        }
        else if (phase == "balance")
        {
            Balance(a, r, in, out);
        }
        else
        {
            Centre(a, r, in, out);
        }
    }
    static const char* names[] = {"", "seed", "offer", "entry", "size", "handover", "newcluster", "nbrupdate",
                                  "updateup", "propose", "accept", "centre", "parent"};
    for (size_t i = before; i < out.size(); ++i)
    {
        ++m_msgs[names[out[i].type]];
    }
    if (out.size() > before)
    {
        ++m_active[phase];
    }
}

void
ChAgents::Seeds(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    if (!in.empty())
    {
        std::pair<double, Hex> m{std::numeric_limits<double>::infinity(), Hex{}};
        for (const auto& x : in)
        {
            m = std::min(m, std::make_pair(x.key, x.a));
        }
        if (!a.hasBest || m < a.best)
        {
            a.best = m;
            a.hasBest = true;
            a.changed = true;
        }
    }
    if (a.cand && a.start == r)
    {
        std::pair<double, Hex> k{a.keyD, a.me};
        if (!a.hasBest || k < a.best)
        {
            a.best = k;
            a.hasBest = true;
            a.changed = true;
        }
    }
    if (a.changed)
    {
        for (const Hex& g : a.nbrs)
        {
            if (m_agent.at(g)->zone == a.zone)
            {
                ChMsg m;
                m.type = ChMsg::SEED;
                m.from = a.me;
                m.to = g;
                m.key = a.best.first;
                m.a = a.best.second;
                Emit(out, m);
            }
        }
        a.changed = false;
    }
    if (r == m_p.seedRounds - 1)
    {
        a.seedCand = a.cand && a.hasBest && a.best == std::make_pair(a.keyD, a.me);
    }
}

void
ChAgents::Wave(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    auto offer = [&]() {
        for (const Hex& g : a.nbrs)
        {
            ChMsg m;
            m.type = ChMsg::OFFER;
            m.from = a.me;
            m.to = g;
            m.a = a.seed;
            m.b = a.hasParent ? a.parent : Hex{};
            m.flag = a.hasParent;
            m.n = a.hops;
            Emit(out, m);
        }
    };
    if (r == 0 && a.seedCand)
    {
        a.joined = true;
        a.seed = a.me;
        a.hops = 0;
        a.hasParent = false;
        offer();
        return;
    }
    bool have = false;
    std::tuple<int, Hex, Hex> bestOffer;
    for (const auto& m : in)
    {
        if (m.type != ChMsg::OFFER)
        {
            continue;
        }
        a.nbrInfo[m.from] = {m.a, m.n, m.flag, m.b};
        auto t = std::make_tuple(m.n + 1, m.a, m.from);
        if (!have || t < bestOffer)
        {
            bestOffer = t;
            have = true;
        }
    }
    if (!a.joined && have)
    {
        a.joined = true;
        a.hops = std::get<0>(bestOffer);
        a.seed = std::get<1>(bestOffer);
        a.parent = std::get<2>(bestOffer);
        a.hasParent = true;
        offer();
    }
    if (r == m_p.waveRounds - 1)
    {
        a.assigned = a.joined;
        a.mySeed = a.seed;
        a.upParent = a.hasParent ? a.parent : a.me;
        for (const Hex& g : a.nbrs)
        {
            auto it = a.nbrInfo.find(g);
            a.nbrSeed[g] = it == a.nbrInfo.end() ? NONE : std::get<0>(it->second);
            if (it != a.nbrInfo.end() && std::get<2>(it->second) && std::get<3>(it->second) == a.me)
            {
                a.children.insert(g);
            }
        }
        a.isSeed = a.joined && !a.hasParent;
    }
}

namespace
{
CellEntry
EntryOf(const Hex& me, bool cand, const std::vector<Hex>& nbrs, const std::map<Hex, Hex>& nbrSeed)
{
    CellEntry e;
    e.cell = me;
    e.cand = cand;
    for (const Hex& g : nbrs)
    {
        e.nbrSeed.emplace_back(g, nbrSeed.at(g));
    }
    return e;
}
} // namespace

void
ChAgents::Gather(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    for (const auto& m : in)
    {
        if (m.type == ChMsg::ENTRY)
        {
            a.heardChild.insert(m.from);
            a.got.insert(a.got.end(), m.entries.begin(), m.entries.end());
        }
    }
    if (!a.assigned || a.sentUp)
    {
        return;
    }
    if (!std::includes(a.heardChild.begin(), a.heardChild.end(), a.children.begin(), a.children.end()))
    {
        return;
    }
    a.got.push_back(EntryOf(a.me, a.cand, a.nbrs, a.nbrSeed));
    a.sentUp = true;
    if (a.isSeed)
    {
        for (const auto& e : a.got)
        {
            a.members[e.cell] = e;
        }
        a.got.clear();
        return;
    }
    ChMsg m;
    m.type = ChMsg::ENTRY;
    m.from = a.me;
    m.to = a.parent;
    m.a = a.mySeed;
    m.entries = a.got;
    a.got.clear();
    Emit(out, m);
}

void
ChAgents::Refresh(Agent& s)
{
    s.size = s.members.size();
    std::set<Hex> cells;
    std::map<Hex, std::vector<Hex>> adj;
    for (const auto& [h, e] : s.members)
    {
        cells.insert(h);
        for (const auto& [g, sd] : e.nbrSeed)
        {
            adj[h].push_back(g);
        }
    }
    s.depth.clear();
    s.bfsParent.clear();
    std::deque<Hex> todo{s.me};
    s.depth[s.me] = 0;
    while (!todo.empty())
    {
        Hex h = todo.front();
        todo.pop_front();
        for (const Hex& g : adj[h])
        {
            if (cells.count(g) && !s.depth.count(g))
            {
                s.depth[g] = s.depth[h] + 1;
                s.bfsParent[g] = h;
                todo.push_back(g);
            }
        }
    }
}

void
ChAgents::TellSizes(Agent& s, std::vector<ChMsg>& out)
{
    std::set<Hex> touch;
    for (const auto& [h, e] : s.members)
    {
        for (const auto& [g, sd] : e.nbrSeed)
        {
            if (sd != NONE && sd != s.me && !s.members.count(g))
            {
                touch.insert(sd);
            }
        }
    }
    for (const Hex& t : touch)
    {
        ChMsg m;
        m.type = ChMsg::SIZE;
        m.from = s.me;
        m.to = t;
        m.a = s.me;
        m.n = s.size;
        Emit(out, m);
    }
    for (const auto& [h, p] : s.bfsParent)
    {
        auto it = s.toldParent.find(h);
        if (it == s.toldParent.end() || it->second != p)
        {
            ChMsg m;
            m.type = ChMsg::PARENT;
            m.from = s.me;
            m.to = h;
            m.a = p;
            Emit(out, m);
            s.toldParent[h] = p;
        }
    }
}

void
ChAgents::Sizes(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    if (r == 0)
    {
        if (a.isSeed)
        {
            Refresh(a);
            for (const auto& [h, p] : a.bfsParent)
            {
                a.toldParent[h] = p;  // the wave's tree is the BFS tree at first: nothing to tell
            }
            TellSizes(a, out);
        }
        return;
    }
    a.touchSize.clear();
    for (const auto& m : in)
    {
        if (m.type == ChMsg::SIZE)
        {
            a.touchSize[m.a] = m.n;
        }
    }
}

void
ChAgents::Integrate(Agent& a, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    // a seed applies what its cells report about moved neighbours, then refreshes and tells its size around
    for (const auto& m : in)
    {
        if (m.type == ChMsg::UPDATEUP && a.isSeed)
        {
            auto it = a.members.find(m.from);
            if (it != a.members.end())
            {
                for (auto& gs : it->second.nbrSeed)
                {
                    if (gs.first == m.a)
                    {
                        gs.second = m.b;
                    }
                }
            }
        }
    }
    if (a.isSeed)
    {
        Refresh(a);
        TellSizes(a, out);
    }
}

void
ChAgents::Dissolve(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    int k = r % 5;
    if (k == 0)
    {
        a.moved = false;
        if (!a.isSeed)
        {
            return;
        }
        double lim = m_p.small * m_size;
        bool low = a.size < lim && !a.touchSize.empty();
        if (!low)
        {
            return;
        }
        for (const auto& [t, sz] : a.touchSize)
        {
            if (sz < lim && !(std::make_pair(a.size, a.me) < std::make_pair(sz, t)))
            {
                return;
            }
        }
        // hand the cells over: border cells to the smallest touching cluster, then inward
        std::map<Hex, Hex> to;
        std::vector<Hex> front;
        for (const auto& [h, e] : a.members)
        {
            bool border = false;
            std::pair<int, Hex> best{std::numeric_limits<int>::max(), Hex{}};
            for (const auto& [g, sd] : e.nbrSeed)
            {
                if (sd != NONE && sd != a.me)
                {
                    border = true;
                    best = std::min(best, std::make_pair(a.touchSize.at(sd), sd));
                }
            }
            if (border)
            {
                front.push_back(h);
                to[h] = best.second;
            }
        }
        while (to.size() < a.members.size())
        {
            std::map<Hex, std::pair<double, Hex>> nxt;
            for (const Hex& h : front)
            {
                for (const auto& [g, sd] : a.members.at(h).nbrSeed)
                {
                    if (a.members.count(g) && !to.count(g))
                    {
                        std::pair<double, Hex> c{static_cast<double>(a.touchSize.at(to[h])), to[h]};
                        auto it = nxt.find(g);
                        if (it == nxt.end() || c < it->second)
                        {
                            nxt[g] = c;
                        }
                    }
                }
            }
            if (nxt.empty())
            {
                break;  // cells cut off from every border: they keep no cluster
            }
            front.clear();
            for (const auto& [g, c] : nxt)
            {
                front.push_back(g);
                to[g] = c.second;
            }
        }
        std::map<Hex, std::vector<CellEntry>> give;
        for (const auto& [h, e] : a.members)
        {
            if (!to.count(h))
            {
                continue;
            }
            CellEntry ne = e;
            for (auto& gs : ne.nbrSeed)
            {
                if (to.count(gs.first))
                {
                    gs.second = to.at(gs.first);
                }
            }
            give[to.at(h)].push_back(ne);
            ChMsg m;
            m.type = ChMsg::NEWCLUSTER;
            m.from = a.me;
            m.to = h;
            m.a = to.at(h);
            Emit(out, m);
        }
        for (auto& [A, es] : give)
        {
            ChMsg m;
            m.type = ChMsg::HANDOVER;
            m.from = a.me;
            m.to = A;
            m.a = a.me;
            m.entries = es;
            Emit(out, m);
        }
        a.isSeed = false;
        a.members.clear();
        a.touchSize.clear();
        return;
    }
    if (k == 1)
    {
        for (const auto& m : in)
        {
            if (m.type == ChMsg::NEWCLUSTER)
            {
                a.mySeed = m.a;
                a.moved = true;
                for (const Hex& g : a.nbrs)
                {
                    ChMsg u;
                    u.type = ChMsg::NBRUPDATE;
                    u.from = a.me;
                    u.to = g;
                    u.a = a.me;
                    u.b = m.a;
                    Emit(out, u);
                }
            }
            else if (m.type == ChMsg::HANDOVER && a.isSeed)
            {
                for (const auto& e : m.entries)
                {
                    a.members[e.cell] = e;
                }
            }
        }
        return;
    }
    if (k == 2)
    {
        for (const auto& m : in)
        {
            if (m.type == ChMsg::NBRUPDATE)
            {
                a.nbrSeed[m.a] = m.b;
                if (!a.moved && a.assigned)
                {
                    ChMsg u;
                    u.type = ChMsg::UPDATEUP;
                    u.from = a.me;
                    u.to = a.mySeed;
                    u.a = m.a;
                    u.b = m.b;
                    Emit(out, u);
                }
            }
        }
        return;
    }
    if (k == 3)
    {
        Integrate(a, in, out);
        return;
    }
    // k == 4
    if (a.isSeed)
    {
        a.touchSize.clear();
    }
    for (const auto& m : in)
    {
        if (m.type == ChMsg::SIZE && a.isSeed)
        {
            a.touchSize[m.a] = m.n;
        }
        else if (m.type == ChMsg::PARENT)
        {
            a.upParent = m.a;
        }
    }
}

void
ChAgents::Balance(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    int k = r % 7;
    if (k == 0)
    {
        a.moved = false;
        a.proposed = false;
        a.proposals.clear();
        a.propCells.clear();
        if (!a.isSeed)
        {
            return;
        }
        std::vector<std::pair<int, Hex>> ys;
        for (const auto& [t, sz] : a.touchSize)
        {
            ys.emplace_back(sz, t);
        }
        std::sort(ys.begin(), ys.end());
        std::set<Hex> cells;
        std::map<Hex, std::vector<Hex>> adj;
        for (const auto& [h, e] : a.members)
        {
            cells.insert(h);
            for (const auto& [g, sd] : e.nbrSeed)
            {
                adj[h].push_back(g);
            }
        }
        for (const auto& [ysz, Y] : ys)
        {
            if (ysz > a.size - 2)
            {
                break;
            }
            int b = (a.size - ysz) / 2;
            // p0_ch.batch on my graph: Y's cells next to mine are those my entries list as Y's
            std::set<Hex> rest = cells;
            std::set<Hex> into;
            for (const auto& [h, e] : a.members)
            {
                for (const auto& [g, sd] : e.nbrSeed)
                {
                    if (sd == Y)
                    {
                        into.insert(g);
                    }
                }
            }
            std::vector<Hex> picked;
            while (static_cast<int>(picked.size()) < b)
            {
                std::vector<std::tuple<int, int, Hex>> opts;
                for (const Hex& h : rest)
                {
                    if (h == a.me)
                    {
                        continue;
                    }
                    int cnt = 0;
                    for (const Hex& g : adj[h])
                    {
                        cnt += into.count(g);
                    }
                    if (cnt > 0)
                    {
                        opts.emplace_back(-cnt, -a.depth.at(h), h);
                    }
                }
                std::sort(opts.begin(), opts.end());
                bool found = false;
                Hex pick;
                for (const auto& o : opts)
                {
                    std::set<Hex> left = rest;
                    left.erase(std::get<2>(o));
                    if (Connected(left, adj))
                    {
                        pick = std::get<2>(o);
                        found = true;
                        break;
                    }
                }
                if (!found)
                {
                    break;
                }
                picked.push_back(pick);
                rest.erase(pick);
                into.insert(pick);
            }
            if (!picked.empty())
            {
                a.proposed = true;
                a.propTo = Y;
                a.propCells = picked;
                ChMsg m;
                m.type = ChMsg::PROPOSE;
                m.from = a.me;
                m.to = Y;
                m.a = a.me;
                m.n = a.size;
                m.cells = picked;
                Emit(out, m);
                break;
            }
        }
        return;
    }
    if (k == 1)
    {
        for (const auto& m : in)
        {
            if (m.type == ChMsg::PROPOSE && a.isSeed)
            {
                a.proposals.emplace_back(m.n, m.a);
            }
        }
        if (a.isSeed && !a.proposed && !a.proposals.empty())
        {
            std::pair<int, Hex> best{0, Hex{}};
            bool have = false;
            for (const auto& [sz, X] : a.proposals)
            {
                if (!have || std::make_pair(-sz, X) < std::make_pair(-best.first, best.second))
                {
                    best = {sz, X};
                    have = true;
                }
            }
            ChMsg m;
            m.type = ChMsg::ACCEPT;
            m.from = a.me;
            m.to = best.second;
            m.a = a.me;
            Emit(out, m);
        }
        return;
    }
    if (k == 2)
    {
        bool accepted = false;
        for (const auto& m : in)
        {
            if (m.type == ChMsg::ACCEPT && a.isSeed && a.proposed && m.a == a.propTo)
            {
                accepted = true;
            }
        }
        if (!accepted)
        {
            return;
        }
        std::set<Hex> mv(a.propCells.begin(), a.propCells.end());
        std::vector<CellEntry> es;
        for (const Hex& h : a.propCells)
        {
            CellEntry ne = a.members.at(h);
            for (auto& gs : ne.nbrSeed)
            {
                if (mv.count(gs.first))
                {
                    gs.second = a.propTo;
                }
            }
            es.push_back(ne);
            ChMsg m;
            m.type = ChMsg::NEWCLUSTER;
            m.from = a.me;
            m.to = h;
            m.a = a.propTo;
            Emit(out, m);
        }
        for (const Hex& h : a.propCells)
        {
            a.members.erase(h);
        }
        for (auto& [h, e] : a.members)
        {
            for (auto& gs : e.nbrSeed)
            {
                if (mv.count(gs.first))
                {
                    gs.second = a.propTo;
                }
            }
        }
        ChMsg m;
        m.type = ChMsg::HANDOVER;
        m.from = a.me;
        m.to = a.propTo;
        m.a = a.me;
        m.entries = es;
        Emit(out, m);
        return;
    }
    if (k == 3)
    {
        for (const auto& m : in)
        {
            if (m.type == ChMsg::NEWCLUSTER)
            {
                a.mySeed = m.a;
                a.moved = true;
                for (const Hex& g : a.nbrs)
                {
                    ChMsg u;
                    u.type = ChMsg::NBRUPDATE;
                    u.from = a.me;
                    u.to = g;
                    u.a = a.me;
                    u.b = m.a;
                    Emit(out, u);
                }
            }
            else if (m.type == ChMsg::HANDOVER && a.isSeed)
            {
                std::set<Hex> mv;
                for (const auto& e : m.entries)
                {
                    a.members[e.cell] = e;
                    mv.insert(e.cell);
                }
                for (auto& [h, e] : a.members)
                {
                    for (auto& gs : e.nbrSeed)
                    {
                        if (mv.count(gs.first))
                        {
                            gs.second = a.me;
                        }
                    }
                }
            }
        }
        return;
    }
    if (k == 4)
    {
        for (const auto& m : in)
        {
            if (m.type == ChMsg::NBRUPDATE)
            {
                a.nbrSeed[m.a] = m.b;
                if (!a.moved && a.assigned)
                {
                    ChMsg u;
                    u.type = ChMsg::UPDATEUP;
                    u.from = a.me;
                    u.to = a.mySeed;
                    u.a = m.a;
                    u.b = m.b;
                    Emit(out, u);
                }
            }
        }
        return;
    }
    if (k == 5)
    {
        Integrate(a, in, out);
        return;
    }
    // k == 6
    if (a.isSeed)
    {
        a.touchSize.clear();
    }
    for (const auto& m : in)
    {
        if (m.type == ChMsg::SIZE && a.isSeed)
        {
            a.touchSize[m.a] = m.n;
        }
        else if (m.type == ChMsg::PARENT)
        {
            a.upParent = m.a;
        }
    }
}

void
ChAgents::Centre(Agent& a, int r, const std::vector<ChMsg>& in, std::vector<ChMsg>& out)
{
    if (r == 0)
    {
        if (!a.isSeed)
        {
            return;
        }
        std::set<Hex> cells;
        std::map<Hex, std::vector<Hex>> adj;
        for (const auto& [h, e] : a.members)
        {
            cells.insert(h);
            for (const auto& [g, sd] : e.nbrSeed)
            {
                adj[h].push_back(g);
            }
        }
        bool have = false;
        std::tuple<int, bool, Hex> best;
        for (const auto& [h, e] : a.members)
        {
            if (!e.cand)
            {
                continue;
            }
            int tot = 0;
            for (const auto& kv : HopsFrom(h, cells, adj))
            {
                tot += kv.second;
            }
            auto t = std::make_tuple(tot, h != a.me, h);
            if (!have || t < best)
            {
                best = t;
                have = true;
            }
        }
        if (have)
        {
            a.centre = std::get<2>(best);
            a.hasCentre = true;
            ChMsg m;
            m.type = ChMsg::CENTRE;
            m.from = a.me;
            m.to = a.centre;
            m.a = a.me;
            Emit(out, m);
        }
    }
}

ChResult
ChAgents::Result() const
{
    ChResult res;
    res.size = m_size;
    res.msgs = m_msgs;
    res.activeRounds = m_active;
    std::vector<std::pair<Hex, Hex>> order;  // (centre, seed)
    std::map<Hex, const Agent*> seeds;
    for (const auto& a : m_agents)
    {
        if (a.isSeed && a.hasCentre)
        {
            order.emplace_back(a.centre, a.me);
            seeds[a.me] = &a;
            res.centreOf[a.me] = a.centre;
            for (const auto& [h, e] : a.members)
            {
                res.seedOf[h] = a.me;
            }
        }
    }
    std::sort(order.begin(), order.end());
    std::map<Hex, int> cid;
    for (size_t i = 0; i < order.size(); ++i)
    {
        cid[order[i].second] = i + 1;
    }
    std::ostringstream cl;
    cl << "q,r,cluster\n";
    for (const Hex& h : m_in.cells)
    {
        auto it = res.seedOf.find(h);
        cl << h.q << "," << h.r << "," << (it == res.seedOf.end() ? 0 : cid.at(it->second)) << "\n";
    }
    res.clustersCsv = cl.str();
    std::ostringstream ch;
    ch << "cluster,q,r,node,cl,is_cl,size,radius,mean_hops\n";
    for (const auto& [c, s] : order)
    {
        const Agent& a = *seeds.at(s);
        std::set<Hex> cells;
        std::map<Hex, std::vector<Hex>> adj;
        for (const auto& [h, e] : a.members)
        {
            cells.insert(h);
            for (const auto& [g, sd] : e.nbrSeed)
            {
                adj[h].push_back(g);
            }
        }
        auto d = HopsFrom(c, cells, adj);
        std::vector<int> v;
        int radius = 0;
        for (const auto& kv : d)
        {
            v.push_back(kv.second);
            radius = std::max(radius, kv.second);
        }
        // the values in the insertion order of Python's dict (BFS order) do not change the sum of small integers
        ch << cid.at(s) << "," << c.q << "," << c.r << "," << m_in.chPick.at(c) << "," << m_in.cl.at(c) << ","
           << (m_in.chPickText.at(c) == m_in.clText.at(c)) << "," << a.members.size() << "," << radius << ","
           << PyRound(NpMeanInts(v), 3) << "\n";
    }
    res.chCsv = ch.str();
    return res;
}

void
ChAgents::Emit(std::vector<ChMsg>& out, ChMsg m) const
{
    m.path = Route(m);
    out.push_back(std::move(m));
}

std::vector<Hex>
ChAgents::Route(const ChMsg& m) const
{
    // cells from m.from to m.to: adjacent, up the sender's tree, down the sender's tree, or seed to seed over a border pair
    if (m.from == m.to)
    {
        return {m.from};
    }
    const Agent& f = *m_agent.at(m.from);
    if (std::find(f.nbrs.begin(), f.nbrs.end(), m.to) != f.nbrs.end())
    {
        return {m.from, m.to};
    }
    auto upPath = [&](Hex h) {
        std::vector<Hex> p{h};
        for (int k = 0; k < 1000; ++k)
        {
            const Agent& x = *m_agent.at(p.back());
            if (x.isSeed || x.upParent == p.back())
            {
                break;
            }
            p.push_back(x.upParent);
        }
        return p;
    };
    // the sender is a seed sending down to one of its cells
    if (f.isSeed && f.members.count(m.to))
    {
        std::vector<Hex> p{m.to};
        while (p.back() != m.from)
        {
            auto it = f.bfsParent.find(p.back());
            if (it == f.bfsParent.end())
            {
                break;
            }
            p.push_back(it->second);
        }
        std::reverse(p.begin(), p.end());
        return p;
    }
    // up the sender's tree to its seed
    auto up = upPath(m.from);
    if (up.back() == m.to)
    {
        return up;
    }
    // seed to seed: the sender's border cell nearest both ends, as far as the sender knows
    if (f.isSeed)
    {
        int bestLen = std::numeric_limits<int>::max();
        std::vector<Hex> best;
        for (const auto& [h, e] : f.members)
        {
            for (const auto& [g, sd] : e.nbrSeed)
            {
                if (sd != m.to)
                {
                    continue;
                }
                std::vector<Hex> down{h};
                while (down.back() != m.from)
                {
                    auto it = f.bfsParent.find(down.back());
                    if (it == f.bfsParent.end())
                    {
                        break;
                    }
                    down.push_back(it->second);
                }
                std::reverse(down.begin(), down.end());
                auto tail = upPath(g);
                if (static_cast<int>(down.size() + tail.size()) < bestLen && tail.back() == m.to)
                {
                    bestLen = down.size() + tail.size();
                    best = down;
                    best.insert(best.end(), tail.begin(), tail.end());
                }
            }
        }
        if (!best.empty())
        {
            return best;
        }
    }
    return {m.from, m.to};
}

ChResult
RunChDirect(const ChInput& in, const ChParams& p)
{
    ChAgents ag(in, p);
    std::map<Hex, std::vector<ChMsg>> inbox;
    for (const auto& [phase, r] : ag.Schedule())
    {
        std::vector<ChMsg> out;
        ag.Round(phase, r, inbox, out);
        inbox.clear();
        for (auto& m : out)
        {
            // through the wire format, as the ns-3 transport carries it
            ChMsg d = ChMsg::Decode(m.Encode());
            inbox[d.to].push_back(d);
        }
    }
    return ag.Result();
}

} // namespace p0
