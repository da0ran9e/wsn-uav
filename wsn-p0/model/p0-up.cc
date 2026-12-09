#include "p0-up.h"

#include "ns3/simulator.h"

#include <chrono>
#include <fstream>
#include <sstream>

namespace ns3
{
namespace wsnp0
{

namespace
{
const uint32_t REC_TABLE = 0x10000, REC_RESULT = 0x20000;
const int TO_CL = 0xffff;

uint32_t
RecOf(const p0::Hex& h)
{
    return REC_TABLE | (static_cast<uint32_t>(h.q + 128) << 8) | static_cast<uint32_t>(h.r + 128);
}

void
PutHex(std::vector<uint8_t>& b, const p0::Hex& h)
{
    b.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.q)));
    b.push_back(static_cast<uint8_t>(static_cast<int8_t>(h.r)));
}

p0::Hex
GetHex(const std::vector<uint8_t>& b, size_t i)
{
    return p0::Hex{static_cast<int8_t>(b.at(i)), static_cast<int8_t>(b.at(i + 1))};
}

void
Write(const std::string& path, const std::string& text)
{
    std::ofstream(path) << text;
}
} // namespace

UpNet::UpNet(const p0::Deployment& dep,
             const std::vector<CellsNet::NodeRoutes>& routes,
             const std::vector<Ptr<lrwpan::LrWpanNetDevice>>& devs,
             std::function<p0::CellTable(const p0::Hex&)> tableOf,
             const p0::ChAgents& agents,
             const p0::ChResult& chr,
             const p0::ChInput& chIn,
             const std::set<int>& high,
             const UpConfig& c,
             uint64_t seed)
    : m_dep(dep),
      m_routes(routes),
      m_tableOf(tableOf),
      m_ag(agents),
      m_chr(chr),
      m_in(chIn),
      m_c(c),
      m_high(high)
{
    uint64_t state = p0::Mix(seed ^ 0x0b5eULL);
    m_jitter = [state](double lo, double hi) mutable {
        state += 0x9e3779b97f4a7c15ULL;
        return lo + (hi - lo) * ((p0::Mix(state) >> 11) * 0x1.0p-53);
    };
    m_mesh = std::make_unique<MeshNet>(routes, devs, c.meshPayload, c.meshRetries, seed);
    m_mesh->SetDeliver([this](uint8_t kind, p0::Hex src, int at, const std::vector<uint8_t>& bytes) {
        OnMesh(kind, src, at, bytes);
    });
    std::vector<LoraNet::Node> chs;
    for (const auto& [s, z] : chr.centreOf)
    {
        int ch = chIn.chPick.at(z);
        m_chOfSeed[s] = ch;
        m_seedOfCh[ch] = s;
        m_cellOfCh[ch] = z;
        const auto& nd = dep.nodes.at(ch);
        chs.push_back(LoraNet::Node{ch, nd.x, nd.y, high.count(ch) > 0});
    }
    m_lora = std::make_unique<LoraNet>(chs, dep.bsX, dep.bsY, c.lora, seed);
    m_lora->SetBsDeliver([this](int origin, uint32_t rec, const std::vector<uint8_t>& b) { OnBs(origin, rec, b); });
    m_lora->SetChDeliver([this](int ch, uint32_t rec, const std::vector<uint8_t>& b) { OnCh(ch, rec, b); });
    for (const auto& [cell, seed] : chr.seedOf)
    {
        m_expected.insert(cell);  // the cells in a cluster: the others have no CH to report through
    }
    m_st.tablesExpected = m_expected.size();
    m_st.chs = chs.size();
}

const MeshStats&
UpNet::MeshAll() const
{
    return m_mesh->Stats();
}

std::vector<p0::Hex>
UpNet::Path(const p0::Hex& from, const p0::Hex& to) const
{
    p0::ChMsg m;
    m.from = from;
    m.to = to;
    return m_ag.Route(m);
}

void
UpNet::Start()
{
    m_st.t0 = Simulator::Now().GetSeconds();
    m_lora->BuildTree(m_c.treeWindowS);
    Simulator::Schedule(Seconds(m_c.treeWindowS), &UpNet::TreeReady, this);
    // every cell's CL: its table up its cluster's tree to the seed (the seed's own table straight to the CH)
    for (const auto& [cell, seed] : m_chr.seedOf)
    {
        p0::CellTable t = m_tableOf(cell);
        std::vector<uint8_t> b;
        PutHex(b, cell);
        auto enc = t.Encode();
        b.insert(b.end(), enc.begin(), enc.end());
        m_st.tableBytes += enc.size();
        int cl = m_in.cl.at(cell);
        // each CL starts at a random time of the first two minutes, so the clusters' trees are not flooded at once
        double at = m_jitter(0.0, 120.0);
        if (cell == seed)
        {
            p0::Hex z = m_chr.centreOf.at(seed);
            Simulator::Schedule(Seconds(at), [this, cl, seed, z, b]() { m_mesh->Send(cl, Path(seed, z), m_chOfSeed.at(seed), UP2, b); });
        }
        else
        {
            Simulator::Schedule(Seconds(at), [this, cl, cell, seed, b]() { m_mesh->Send(cl, Path(cell, seed), TO_CL, UP1, b); });
        }
    }
}

void
UpNet::OnMesh(uint8_t kind, p0::Hex src, int at, const std::vector<uint8_t>& bytes)
{
    const p0::Hex here = m_routes[at].cell;
    if (kind == UP1)
    {
        // at the seed's CL: on to the CH of the cluster
        p0::Hex z = m_chr.centreOf.at(here);
        m_mesh->Send(at, Path(here, z), m_chOfSeed.at(here), UP2, bytes);
        return;
    }
    if (kind == UP2)
    {
        // at the CH node (or the CL of its cell when the CL has no route to it): the table goes on by LoRa
        p0::Hex cell = GetHex(bytes, 0);
        if (m_atCh.insert(cell).second)
        {
            m_st.atChS.push_back(Simulator::Now().GetSeconds() - m_st.t0);
        }
        m_st.tablesAtCh = m_atCh.size();
        if (m_atCh.size() == m_expected.size() && m_st.meshUpDoneS < 0)
        {
            m_st.meshUpDoneS = Simulator::Now().GetSeconds() - m_st.t0;
        }
        int ch = m_chOfSeed.at(m_chr.seedOf.at(cell));
        std::vector<uint8_t> rec(bytes.begin() + 2, bytes.end());
        if (!m_treeReady)
        {
            m_pendingUp.emplace_back(ch, bytes);
        }
        else
        {
            m_lora->SendUp(ch, RecOf(cell), rec);
        }
        return;
    }
    if (kind == DN1)
    {
        // at the seed's CL: every cell of the cluster its own line
        for (const auto& [cell, seed] : m_chr.seedOf)
        {
            if (seed != here)
            {
                continue;
            }
            auto it = m_assign.find(cell);
            if (it == m_assign.end())
            {
                continue;
            }
            std::vector<uint8_t> line;
            PutHex(line, cell);
            PutHex(line, it->second.first);
            line.push_back(it->second.second & 0xff);
            line.push_back((it->second.second >> 8) & 0xff);
            if (cell == here)
            {
                OnMesh(DN2, here, at, line);
            }
            else
            {
                m_mesh->Send(at, Path(here, cell), TO_CL, DN2, line);
            }
        }
        return;
    }
    if (kind == DN2)
    {
        p0::Hex cell = GetHex(bytes, 0);
        if (m_reached.insert(cell).second)
        {
            m_st.reachedS.push_back(Simulator::Now().GetSeconds() - m_st.t0);
        }
        m_st.cellsReached = m_reached.size();
        if (m_reached.size() == m_assign.size() && m_st.meshDownDoneS < 0)
        {
            m_st.meshDownDoneS = Simulator::Now().GetSeconds() - m_st.t0;
            Simulator::Stop();
        }
    }
}

void
UpNet::TreeReady()
{
    m_treeReady = true;
    for (const auto& [ch, seed] : m_seedOfCh)
    {
        m_st.chHops[ch] = m_lora->Hops(ch);
    }
    for (const auto& [ch, bytes] : m_pendingUp)
    {
        p0::Hex cell = GetHex(bytes, 0);
        m_lora->SendUp(ch, RecOf(cell), std::vector<uint8_t>(bytes.begin() + 2, bytes.end()));
    }
    m_pendingUp.clear();
}

void
UpNet::OnBs(int origin, uint32_t rec, const std::vector<uint8_t>& bytes)
{
    if ((rec & 0xff0000) != REC_TABLE)
    {
        return;
    }
    p0::Hex cell{static_cast<int>((rec >> 8) & 0xff) - 128, static_cast<int>(rec & 0xff) - 128};
    if (!m_bsTables.count(cell))
    {
        m_st.atBsS.push_back(Simulator::Now().GetSeconds() - m_st.t0);
    }
    m_bsTables[cell] = p0::CellTable::Decode(bytes);
    m_chCells.insert(m_cellOfCh.at(origin));
    m_st.tablesAtBs = m_bsTables.size();
    if (m_bsTables.size() == m_expected.size() && m_st.loraUpDoneS < 0)
    {
        m_st.loraUpDoneS = Simulator::Now().GetSeconds() - m_st.t0;
        Simulator::ScheduleNow(&UpNet::Compute, this);
    }
}

void
UpNet::Compute()
{
    auto wall = [](std::chrono::steady_clock::time_point t) {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - t).count();
    };
    m_meshUp = m_mesh->Stats();
    auto t0 = std::chrono::steady_clock::now();
    const std::string base = m_c.outDir + "/" + m_dep.map;
    p0::AxisInput ax = p0::AxisInputFromTables(m_bsTables, m_dep);
    auto t = std::chrono::steady_clock::now();
    p0::AxisResult ar = p0::RunAxis(ax, m_c.axis);
    m_st.computeParts["axis"] = wall(t);
    Write(base + "-axis.json", ar.json);
    if (ar.feasible)
    {
        Write(base + "-axis-clusters.csv", ar.clustersCsv);
        Write(base + "-axis-ch.csv", ar.chCsv);
    }
    p0::AiData d = p0::AiDataFromTables(m_bsTables, m_dep, m_chCells);
    t = std::chrono::steady_clock::now();
    p0::AiCellsResult cr = p0::ChooseAiCells(d, m_c.ai);
    m_st.computeParts["aicells"] = wall(t);
    Write(base + "-aicells3-solver.csv", cr.csv);
    Write(base + "-aicells3-solver.json", cr.summary.Dump());
    t = std::chrono::steady_clock::now();
    auto ball = p0::Balls(d, m_c.ai.H);
    p0::AssignResult as = p0::Assign(d, ball, cr.A, 4, 60.0);
    double asWall = wall(t);
    m_st.computeParts["aiassign"] = asWall;
    std::string csv, json;
    p0::WriteAiAssign(d, cr.A, as, m_c.ai.H, asWall, csv, json);
    Write(base + "-aiassign.csv", csv);
    Write(base + "-aiassign.json", json);
    t = std::chrono::steady_clock::now();
    p0::WriteAiCost(d, cr.A, as.x, {1.0, 5.0}, m_c.ai.fcam, csv, json);
    m_st.computeParts["aicost"] = wall(t);
    Write(base + "-aicost.csv", csv);
    Write(base + "-aicost.json", json);
    m_st.computeWallS = wall(t0);
    // the result: the AI cells, then every cell's AI cell and AI node (the CL of the AI cell)
    m_result.clear();
    m_result.push_back(cr.A.size());
    for (const auto& a : cr.A)
    {
        PutHex(m_result, a);
    }
    m_result.push_back(as.x.size() & 0xff);
    m_result.push_back((as.x.size() >> 8) & 0xff);
    for (const auto& [cell, a] : as.x)
    {
        PutHex(m_result, cell);
        PutHex(m_result, a);
        m_assign[cell] = {a, d.cl.at(a)};
    }
    m_lora->SendDownAll(REC_RESULT, m_result);
}

void
UpNet::OnCh(int ch, uint32_t rec, const std::vector<uint8_t>& bytes)
{
    if (rec != REC_RESULT || !m_chsDown.insert(ch).second)
    {
        return;
    }
    if (static_cast<int>(m_chsDown.size()) == m_st.chs && m_st.loraDownDoneS < 0)
    {
        m_st.loraDownDoneS = Simulator::Now().GetSeconds() - m_st.t0;
    }
    // to the seed of its cluster, which hands every cell its line
    p0::Hex z = m_cellOfCh.at(ch), s = m_seedOfCh.at(ch);
    if (z == s)
    {
        OnMesh(DN1, z, m_in.cl.at(s), bytes);
    }
    else
    {
        m_mesh->Send(ch, Path(z, s), TO_CL, DN1, bytes);
    }
}

} // namespace wsnp0
} // namespace ns3

namespace ns3
{
namespace wsnp0
{

std::string
UpNet::LoraCsv() const
{
    std::ostringstream o;
    o << "node,x,y,high,parent,hops,air_s,frames\n";
    const auto& st = m_lora->Stats();
    o << -1 << "," << p0::Fmt("%.2f", m_dep.bsX) << "," << p0::Fmt("%.2f", m_dep.bsY) << ",1,-1,0,"
      << p0::Fmt("%.3f", st.airS.count(-1) ? st.airS.at(-1) : 0.0) << "," << (st.framesOf.count(-1) ? st.framesOf.at(-1) : 0)
      << "\n";
    for (const auto& [ch, seed] : m_seedOfCh)
    {
        const auto& nd = m_dep.nodes.at(ch);
        auto it = st.airS.find(ch);
        o << ch << "," << p0::Fmt("%.2f", nd.x) << "," << p0::Fmt("%.2f", nd.y) << "," << m_high.count(ch) << ","
          << m_lora->Parent(ch) << "," << m_lora->Hops(ch) << "," << p0::Fmt("%.3f", it == st.airS.end() ? 0.0 : it->second)
          << "," << (st.framesOf.count(ch) ? st.framesOf.at(ch) : 0) << "\n";
    }
    return o.str();
}

} // namespace wsnp0
} // namespace ns3
