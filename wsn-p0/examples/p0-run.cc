// Phase 0 of J1 on a forest map in ns-3, packet by packet (paper/j1/SIM-PLAN-vi.md section 10, chatlog 496-497).
// Stage "cells": cell building (p0-cells-app.h) over lr-wpan CSMA/CA and the forest channel, written as p0_cells.py writes it.
// Stage "ch": the distributed CH choice (p0-ch-app.h) over the routes the nodes built, written as p0_ch.py writes it.
// Stage "up": every cell's table to its CH over the mesh and to the BS over LoRa, the centralized algorithms at the BS
// (their files, as the Python scripts write them), the results back to every cell (p0-up.h); counts in <map>-up.json.
//
//   p0-run --work=WORK --out=OUT [--stages=cells,ch] [--seed=1] [--replay=COUNTS.csv] [--ideal] [--maxLoss=122] [flags]
//
// WORK: a forest_map.py folder; OUT: where <map>-{nodes,cells,cgw,routes,clusters,ch}.csv and <map>-run.json go.
// --replay: the beacon counts of p0_cells.py --dump-counts instead of the hello phase (checks the protocol's logic);
// --ideal: during cell building every frame within reach arrives at -60 dBm (no path loss, shadowing or fading; frames still
// collide); the later stages run on the forest channel.
// --trace=FILE: one CSV row per event (p0-trace.h); --traceRx also every broadcast reception of cell building.
// --chE2e: end-to-end ACK of the CH step (default on); --loraBand: g1 (868.1 MHz, 1 %), g3 (869.525 MHz, 10 %), or g1ackg3
// (data on g1, ACKs on g3).

#include "ns3/constant-position-mobility-model.h"
#include "ns3/core-module.h"
#include "ns3/forest-g2g-loss.h"
#include "ns3/lr-wpan-error-model.h"
#include "ns3/lr-wpan-net-device.h"
#include "ns3/lr-wpan-phy.h"
#include "ns3/lr-wpan-spectrum-value-helper.h"
#include "ns3/neighbour-spectrum-channel.h"
#include "ns3/node-container.h"
#include "ns3/p0-cells-app.h"
#include "ns3/p0-ch-app.h"
#include "ns3/p0-trace.h"
#include "ns3/p0-up.h"
#include "ns3/propagation-delay-model.h"
#include "ns3/propagation-loss-model.h"

#include <algorithm>
#include <chrono>
#include <fstream>
#include <memory>
#include <set>
#include <sstream>

using namespace ns3;

int
main(int argc, char* argv[])
{
    std::string work, out = ".", replayPath;
    uint32_t seed = 1;
    bool ideal = false;
    double maxLoss = 122, coherence = 0.1, txPower = 10, sens = -100;
    wsnp0::CellsConfig cfg;
    p0::ChParams chp;
    wsnp0::ChNetConfig chc;
    std::string stages = "cells,ch";
    wsnp0::UpConfig upc;
    std::string cellsFrom;
    std::string tracePath, loraBand = "g1";
    bool traceRx = false;
    CommandLine cmd(__FILE__);
    cmd.AddValue("trace", "write one CSV row per event to this file (.gz: compressed)", tracePath);
    cmd.AddValue("traceRx", "also every broadcast reception of cell building (millions of rows)", traceRx);
    cmd.AddValue("chE2e", "end-to-end ACK and resend of whole messages in the CH step", chc.e2e);
    cmd.AddValue("chE2eTimeout", "s a CL waits for the end-to-end ACK before resending", chc.e2eTimeoutS);
    cmd.AddValue("chE2eRetries", "whole-message resends at most", chc.e2eRetries);
    cmd.AddValue("meshE2e", "end-to-end ACK and resend of whole messages on the mesh of the up stage", upc.meshE2e);
    cmd.AddValue("loraBand", "g1 (868.1 MHz, 1 %), g3 (869.525 MHz, 10 %), g1ackg3 (data on g1, ACKs on g3)", loraBand);
    cmd.AddValue("stages", "cells or cells,ch", stages);
    cmd.AddValue("cellsFrom",
                 "skip cell building: take cells, CGW pairs and every node's routes from p0_cells.py files in this folder",
                 cellsFrom);
    cmd.AddValue("chRound", "s per round of the CH choice", chc.roundS);
    cmd.AddValue("treeWindow", "s the LoRa tree is given before the tables go up", upc.treeWindowS);
    cmd.AddValue("loraDuty", "duty cycle of a LoRa node", upc.lora.duty);
    cmd.AddValue("loraRetries", "resends of a LoRa frame without ACK", upc.lora.retries);
    cmd.AddValue("deadline", "s the up stage may last at most", upc.deadlineS);
    cmd.AddValue("chRetries", "resends of a frame after the MAC gives up", chc.retries);
    cmd.AddValue("size", "cells per cluster (0: 2.08 km2 as p0_ch.py)", chp.size);
    cmd.AddValue("work", "forest_map.py folder", work);
    cmd.AddValue("out", "output folder", out);
    cmd.AddValue("seed", "channel seed (the map's shadowing draws) and the protocol's jitter", seed);
    cmd.AddValue("replay", "beacon counts of p0_cells.py --dump-counts instead of the hello phase", replayPath);
    cmd.AddValue("ideal", "every frame within reach at -60 dBm", ideal);
    cmd.AddValue("maxLoss", "loss beyond which a frame is not delivered, dB", maxLoss);
    cmd.AddValue("coherence", "fading block, s", coherence);
    cmd.AddValue("hello", "beacons per node", cfg.p.hello);
    cmd.AddValue("beaconPeriod", "s between two beacons of a node", cfg.beaconPeriodS);
    cmd.AddValue("reportWindow", "s", cfg.reportWindowS);
    cmd.AddValue("reports", "copies of each report", cfg.reports);
    cmd.AddValue("reportRepair", "rounds of the report repair", cfg.reportRepair);
    cmd.AddValue("reportRepairWindow", "s per round of the report repair", cfg.reportRepairWindowS);
    cmd.AddValue("floodStart", "s over which nodes send their own advertisement", cfg.floodStartS);
    cmd.AddValue("floodWindow", "s of the flood", cfg.floodWindowS);
    cmd.AddValue("fwdDelay", "max s a forwarder waits", cfg.fwdDelayMaxS);
    cmd.AddValue("repair", "repair rounds", cfg.repair);
    cmd.AddValue("repairWindow", "s per repair round", cfg.repairWindowS);
    cmd.AddValue("payload", "bytes per frame", cfg.payload);
    cmd.Parse(argc, argv);
    cfg.p.seed = seed;
    if (loraBand == "g3")
    {
        upc.lora.freqHz = 869525000;
        upc.lora.duty = 0.1;
    }
    else if (loraBand == "g1ackg3")
    {
        upc.lora.ackFreqHz = 869525000;
        upc.lora.ackDuty = 0.1;
    }
    else
    {
        NS_ABORT_MSG_IF(loraBand != "g1", "--loraBand is g1, g3 or g1ackg3");
    }
    if (!tracePath.empty())
    {
        wsnp0::Trace::Open(tracePath, traceRx);
    }

    auto wall0 = std::chrono::steady_clock::now();
    p0::ForestMap m = p0::LoadForestMap(work);
    const size_t N = m.x.size();

    std::map<std::pair<int, int>, std::pair<int, int>> replay;
    if (!replayPath.empty())
    {
        for (const auto& q : p0::ReadPairs(replayPath, m, cfg.p, true))
        {
            replay[{q.a, q.b}] = {q.nab, q.nba};
        }
    }

    Ptr<wsnenergy::ForestG2gLoss> forest = CreateObject<wsnenergy::ForestG2gLoss>();
    forest->SetAttribute("Pl0Db", DoubleValue(m.ch.pl0));
    forest->SetAttribute("Exponent", DoubleValue(m.ch.n));
    forest->SetAttribute("SigmaDb", DoubleValue(m.ch.sigma));
    forest->SetAttribute("CoherenceS", DoubleValue(coherence));
    forest->SetAttribute("RicianK", DoubleValue(0.0));
    forest->SetAttribute("Seed", UintegerValue(seed));
    Ptr<wsnp0::NeighbourSpectrumChannel> chan = CreateObject<wsnp0::NeighbourSpectrumChannel>();
    if (ideal)
    {
        Ptr<FixedRssLossModel> fixed = CreateObject<FixedRssLossModel>();
        fixed->SetRss(-60 - txPower);  // the model returns this as received power for 0 dBm sent; gain = rss
        chan->AddPropagationLossModel(fixed);
    }
    else
    {
        chan->AddPropagationLossModel(forest);
    }
    chan->SetPropagationDelayModel(CreateObject<ConstantSpeedPropagationDelayModel>());
    chan->SetAttribute("MaxLossDb", DoubleValue(maxLoss));

    NodeContainer nodes;
    nodes.Create(N);
    lrwpan::LrWpanSpectrumValueHelper svh;
    Ptr<SpectrumValue> psd = svh.CreateTxPowerSpectralDensity(txPower, 11);
    std::vector<Ptr<lrwpan::LrWpanNetDevice>> devs;
    std::vector<std::pair<double, double>> pos;
    for (size_t i = 0; i < N; ++i)
    {
        Ptr<ConstantPositionMobilityModel> mob = CreateObject<ConstantPositionMobilityModel>();
        mob->SetPosition(Vector(m.x[i], m.y[i], 0));
        nodes.Get(i)->AggregateObject(mob);
        forest->SetNodeId(mob, i);
        Ptr<lrwpan::LrWpanNetDevice> dev = CreateObject<lrwpan::LrWpanNetDevice>();
        dev->SetChannel(chan);
        dev->GetPhy()->SetMobility(mob);
        dev->GetPhy()->SetErrorModel(CreateObject<lrwpan::LrWpanErrorModel>());
        dev->GetPhy()->SetRxSensitivity(sens);
        dev->GetPhy()->SetTxPowerSpectralDensity(psd);
        nodes.Get(i)->AddDevice(dev);
        devs.push_back(dev);
        pos.emplace_back(m.x[i], m.y[i]);
    }
    // a pair is listed when its loss without fading, less a 10 dB fading margin, stays within MaxLossDb
    double range = std::pow(10.0, (maxLoss + 10 + 4 * m.ch.sigma - m.ch.pl0) / (10 * m.ch.n));
    chan->BuildNeighbours(
        pos,
        [&](uint32_t a, uint32_t b) {
            double dx = m.x[a] - m.x[b], dy = m.y[a] - m.y[b];
            return forest->MeanLossDb(std::sqrt(dx * dx + dy * dy)) + p0::ShadowDb(seed, a, b, m.ch.sigma);
        },
        range);

    wsnp0::CellsNet net(m, cfg, devs, replay.empty() ? nullptr : &replay, seed);
    double tEnd = cellsFrom.empty() ? net.Start() : 0.0;
    wsnp0::CellsStats st;
    auto trueEtx = [&](int a, int b) {
        double dx = m.x[a] - m.x[b], dy = m.y[a] - m.y[b];
        return 1 / p0::Prr(m.ch, std::sqrt(dx * dx + dy * dy), p0::ShadowDb(seed, a, b, m.ch.sigma));
    };
    p0::CellsResult r;
    p0::ChInput chIn;
    std::vector<wsnp0::CellsNet::NodeRoutes> routes;
    std::unique_ptr<wsnp0::ChNet> chNet;
    double chEnd = tEnd;
    // when the cells are built: their files, then the CH choice on the routes the nodes made
    Simulator::Schedule(Seconds(tEnd + 1), [&]() {
        if (cellsFrom.empty())
        {
            r = net.Collect(st, trueEtx);
            routes = net.Routes();
        }
        else
        {
            // the cells as p0_cells.py wrote them; every node's routes from routes.csv, its CGW pairs from cgw.csv
            p0::ChInput fin = p0::LoadChInput(cellsFrom, m.name);
            routes.assign(N, wsnp0::CellsNet::NodeRoutes{});
            for (size_t i = 0; i < N; ++i)
            {
                routes[i].cell = m.cell[i];
            }
            for (const auto& h : fin.cells)
            {
                r.cl[h] = fin.cl.at(h);
                r.chPick[h] = fin.chPick.at(h);
            }
            for (size_t i = 0; i < N; ++i)
            {
                routes[i].cl = r.cl.count(routes[i].cell) ? r.cl.at(routes[i].cell) : -1;
                routes[i].chPick = r.chPick.count(routes[i].cell) ? r.chPick.at(routes[i].cell) : -1;
            }
            std::ifstream rf(cellsFrom + "/" + m.name + "-routes.csv");
            std::string line;
            std::getline(rf, line);
            while (std::getline(rf, line))
            {
                auto v = p0::SplitCsv(line);
                if (v.size() < 8)
                {
                    continue;
                }
                routes[std::stoi(v[0])].next[std::stoi(v[4])] = std::stoi(v[7]);
            }
            std::ifstream gf(cellsFrom + "/" + m.name + "-cgw.csv");
            std::getline(gf, line);
            while (std::getline(gf, line))
            {
                auto v = p0::SplitCsv(line);
                if (v.size() < 6)
                {
                    continue;
                }
                p0::Hex a{std::stoi(v[0]), std::stoi(v[1])}, b{std::stoi(v[2]), std::stoi(v[3])};
                int ga = std::stoi(v[4]), gb = std::stoi(v[5]);
                r.cgw[{a, b}] = {ga, gb};
                for (size_t i = 0; i < N; ++i)
                {
                    if (routes[i].cell == a)
                    {
                        routes[i].cgw[b] = {ga, gb};
                    }
                    else if (routes[i].cell == b)
                    {
                        routes[i].cgw[a] = {gb, ga};
                    }
                }
            }
        }
        if (stages.find("ch") == std::string::npos)
        {
            return;
        }
        if (ideal)
        {
            chan->SetLossModel(forest);  // the ideal channel served the replayed cell building only
        }
        chIn.R = m.R;
        for (const auto& [h, c] : r.cl)
        {
            chIn.cells.push_back(h);
            chIn.adj[h];
            chIn.cl[h] = c;
            chIn.clText[h] = std::to_string(c);
            chIn.chPick[h] = r.chPick.at(h);
            chIn.chPickText[h] = std::to_string(r.chPick.at(h));
            if (r.chPick.at(h) >= 0)
            {
                chIn.cand.insert(h);
            }
        }
        for (const auto& [hp, xy] : r.cgw)
        {
            chIn.adj[hp.first].push_back(hp.second);
            chIn.adj[hp.second].push_back(hp.first);
        }
        for (auto& kv : chIn.adj)
        {
            std::sort(kv.second.begin(), kv.second.end());
        }
        chNet = std::make_unique<wsnp0::ChNet>(chIn, chp, routes, devs, chc, seed);
        wsnp0::Trace::Row("run", "stage_start", wsnp0::Trace::NA, wsnp0::Trace::NA, "ch", wsnp0::Trace::NA, wsnp0::Trace::NA,
                          "cells=" + std::to_string(chIn.cells.size()) + " e2e=" + std::to_string(chc.e2e));
        chEnd = chNet->Start();
        Simulator::Stop(Seconds(chEnd - Simulator::Now().GetSeconds() + 1));
    });
    Simulator::Stop(Seconds(tEnd + 2));
    Simulator::Run();
    if (chNet)
    {
        Simulator::Run();  // the stop set by the CH stage
        // no more resends, and every frame of the stage confirmed by its MAC before the next stage takes the MACs over
        chNet->Finish();
        for (int k = 0; k < 120 && chNet->PendingFrames() > 0; ++k)
        {
            Simulator::Stop(Seconds(1));
            Simulator::Run();
        }
        wsnp0::Trace::Row("run", "stage_end", wsnp0::Trace::NA, wsnp0::Trace::NA, "ch", wsnp0::Trace::NA, wsnp0::Trace::NA,
                          "pending=" + std::to_string(chNet->PendingFrames()));
    }
    // stage "up": tables to the BS over the mesh and LoRa, the centralized algorithms at the BS, results back down
    std::unique_ptr<wsnp0::UpNet> up;
    p0::Deployment dep;
    p0::ChResult chrUp;
    std::map<p0::Hex, p0::CellTable> fileTables;
    if (chNet && stages.find("up") != std::string::npos && chNet->Stats().failed.empty())
    {
        chrUp = chNet->Result();
        dep.map = m.name;
        dep.R = m.R;
        dep.bsX = m.bsX;
        dep.bsY = m.bsY;
        for (size_t i = 0; i < N; ++i)
        {
            dep.nodes.push_back(p0::AxisInput::Node{static_cast<int>(i), m.x[i], m.y[i], m.cell[i], m.cap[i]});
        }
        p0::AxisInput axIn;
        axIn.map = m.name;
        axIn.R = m.R;
        axIn.cells = chIn.cells;
        axIn.adj = chIn.adj;
        axIn.nodes = dep.nodes;
        std::set<int> high = p0::HighLoraNodes(axIn, upc.axis);
        if (!cellsFrom.empty())
        {
            fileTables = p0::TablesFromFiles(cellsFrom, m.name);
        }
        std::function<p0::CellTable(const p0::Hex&)> tableOf = [&](const p0::Hex& h) {
            return cellsFrom.empty() ? net.Table(chIn.cl.at(h)) : fileTables.at(h);
        };
        upc.outDir = out;
        up = std::make_unique<wsnp0::UpNet>(dep, routes, devs, tableOf, chNet->Agents(), chrUp, chIn, high, upc, seed);
        double upStart = Simulator::Now().GetSeconds();
        wsnp0::Trace::Row("run", "stage_start", wsnp0::Trace::NA, wsnp0::Trace::NA, "up", wsnp0::Trace::NA, wsnp0::Trace::NA,
                          "lora_band=" + loraBand);
        up->Start();
        Simulator::Stop(Seconds(upc.deadlineS));
        Simulator::Run();
        const auto& us = up->Stats();
        const auto& ls = up->Lora();
        auto meshJs = [](const wsnp0::MeshStats& x) {
            std::ostringstream o;
            o << "{\"msgs_sent\": " << x.msgsSent << ", \"msgs_delivered\": " << x.msgsDelivered
              << ", \"frags\": " << x.fragsSent << ", \"frames\": " << x.framesData << ", \"resent\": " << x.framesResent
              << ", \"bytes\": " << x.bytesSent << ", \"dropped_no_route\": " << x.droppedNoRoute
              << ", \"dropped_retries\": " << x.droppedRetries << ", \"false_acks\": " << x.falseAcks
              << ", \"unmatched_confirms\": " << x.unmatchedConfirms << ", \"at_cl_not_target\": " << x.atClNotTarget
              << ", \"dup_dropped\": " << x.dupDropped << ", \"e2e_acks_sent\": " << x.e2eAcksSent
              << ", \"e2e_acked\": " << x.e2eAcked << ", \"e2e_retx\": " << x.e2eRetx << ", \"e2e_gave_up\": " << x.e2eGaveUp
              << ", \"max_delay_s\": " << p0::Round(x.maxDelayS, 2) << "}";
            return o.str();
        };
        std::ostringstream uj;
        uj << "{\"map\": \"" << m.name << "\", \"lora_band\": \"" << loraBand << "\", \"start_s\": " << p0::Round(upStart, 1)
           << ", \"chs\": " << us.chs
           << ", \"ch_hops\": {";
        bool f1 = true;
        for (const auto& [ch, h] : us.chHops)
        {
            uj << (f1 ? "" : ", ") << "\"" << ch << "\": " << h;
            f1 = false;
        }
        uj << "}, \"tables_expected\": " << us.tablesExpected << ", \"tables_at_ch\": " << us.tablesAtCh
           << ", \"tables_at_bs\": " << us.tablesAtBs << ", \"table_bytes\": " << us.tableBytes
           << ", \"cells_reached\": " << us.cellsReached << ", \"mesh_up_done_s\": " << p0::Round(us.meshUpDoneS, 1)
           << ", \"lora_up_done_s\": " << p0::Round(us.loraUpDoneS, 1) << ", \"bs_compute_wall_s\": {";
        f1 = true;
        for (const auto& [k, v] : us.computeParts)
        {
            uj << (f1 ? "" : ", ") << "\"" << k << "\": " << p0::Round(v, 1);
            f1 = false;
        }
        uj << "}, \"lora_down_done_s\": " << p0::Round(us.loraDownDoneS, 1)
           << ", \"mesh_down_done_s\": " << p0::Round(us.meshDownDoneS, 1) << ", \"mesh_up\": " << meshJs(up->MeshUp())
           << ", \"mesh_all\": " << meshJs(up->MeshAll()) << ", \"lora\": {\"frames\": {";
        f1 = true;
        for (const auto& [k, v] : ls.frames)
        {
            uj << (f1 ? "" : ", ") << "\"" << k << "\": " << v;
            f1 = false;
        }
        uj << "}, \"bytes\": {";
        f1 = true;
        for (const auto& [k, v] : ls.bytes)
        {
            uj << (f1 ? "" : ", ") << "\"" << k << "\": " << v;
            f1 = false;
        }
        double airMax = 0, airSum = 0, airBs = 0;
        int nAir = 0;
        for (const auto& [id, a] : ls.airS)
        {
            if (id < 0)
            {
                airBs = a;
                continue;
            }
            airMax = std::max(airMax, a);
            airSum += a;
            ++nAir;
        }
        uj << "}, \"retries\": " << ls.retries << ", \"series\": " << ls.series << ", \"held\": " << ls.held
           << ", \"ack_skipped\": " << ls.ackSkipped
           << ", \"rx_ok\": " << ls.rxOk << ", \"rx_lost\": " << ls.rxLost << ", \"air_ch_max_s\": " << p0::Round(airMax, 1)
           << ", \"air_ch_mean_s\": " << p0::Round(nAir ? airSum / nAir : 0, 1) << ", \"air_bs_s\": " << p0::Round(airBs, 1)
           << "}, \"done\": " << (up->Done() ? "true" : "false") << "}\n";
        std::ofstream(out + "/" + m.name + "-up.json") << uj.str();
        std::ofstream(out + "/" + m.name + "-lora.csv") << up->LoraCsv();
        std::ofstream tf(out + "/" + m.name + "-up-times.csv");
        tf << "event,t_s\n";
        for (double t : us.atChS)
        {
            tf << "at_ch," << p0::Fmt("%.3f", t) << "\n";
        }
        for (double t : us.atBsS)
        {
            tf << "at_bs," << p0::Fmt("%.3f", t) << "\n";
        }
        for (double t : us.reachedS)
        {
            tf << "reached," << p0::Fmt("%.3f", t) << "\n";
        }
        std::cout << uj.str();
    }
    if (cellsFrom.empty())
    {
        std::ofstream(out + "/" + m.name + "-cells-frames.csv") << net.FramesCsv();
        if (replay.empty())
        {
            std::ofstream(out + "/" + m.name + "-counts.csv") << net.CountsCsv();
        }
        // what p0_ch.load reads of p0_cells.py's summary
        std::ofstream(out + "/" + m.name + "-cells.json") << "{\"map\": \"" << m.name << "\", \"R\": " << p0::PyRepr(m.R) << "}\n";
    }
    for (const auto& [suffix, text] : {std::pair<std::string, const std::string*>{"nodes", &r.nodesCsv},
                                       {"cells", &r.cellsCsv},
                                       {"cgw", &r.cgwCsv},
                                       {"routes", &r.routesCsv}})
    {
        if (!cellsFrom.empty())
        {
            break;  // the cells came from these files elsewhere; nothing built here to write
        }
        std::ofstream f(out + "/" + m.name + "-" + suffix + ".csv");
        f << *text;
    }
    p0::ChResult chr;
    wsnp0::ChNetStats chs;
    if (chNet)
    {
        chr = chNet->Result();
        chs = chNet->Stats();
        std::ofstream(out + "/" + m.name + "-clusters.csv") << chr.clustersCsv;
        std::ofstream(out + "/" + m.name + "-ch.csv") << chr.chCsv;
    }
    double wall = std::chrono::duration<double>(std::chrono::steady_clock::now() - wall0).count();
    std::ostringstream js;
    js << "{\"map\": \"" << m.name << "\", \"nodes\": " << N << ", \"cells\": " << r.cl.size() << ", \"seed\": " << seed
       << ", \"replay\": " << (replay.empty() ? "false" : "true") << ", \"ideal\": " << (ideal ? "true" : "false")
       << ", \"max_loss_db\": " << maxLoss << ", \"mean_neighbours\": " << p0::Round(chan->GetMeanNeighbours(), 1)
       << ", \"deliveries\": " << chan->GetDeliveries() << ", \"frames\": {";
    bool first = true;
    uint64_t total = 0;
    for (const auto& [k, v] : st.framesSent)
    {
        js << (first ? "" : ", ") << "\"" << k << "\": " << v;
        first = false;
        total += v;
    }
    js << "}, \"frames_total\": " << total << ", \"frames_per_node\": " << p0::Round(double(total) / N, 1)
       << ", \"bytes\": {";
    first = true;
    for (const auto& [k, v] : st.bytesSent)
    {
        js << (first ? "" : ", ") << "\"" << k << "\": " << v;
        first = false;
    }
    js << "}, \"channel_access_failures\": " << st.accessFailures << ", \"frames_received\": " << st.framesReceived
       << ", \"reports_missing_before_repair\": " << st.reportsMissingBefore
       << ", \"reports_missing_after_repair\": " << st.reportsMissingAfter
       << ", \"nodes_missing_adverts\": " << st.nodesMissingAdverts << ", \"cells_cl_differs\": " << st.cellsClDiffers
       << ", \"cgw_pairs_differ\": " << st.cellsCgwDiffers << ", \"split_cells\": " << r.splitCells
       << ", \"cgw_pairs\": " << r.cgw.size() << ", \"cgw_differ_detail\": [";
    for (size_t i = 0; i < st.cgwDiffers.size(); ++i)
    {
        js << (i ? ", " : "") << "\"" << st.cgwDiffers[i] << "\"";
    }
    js << "], \"simulated_s\": " << st.endS;
    if (chNet)
    {
        js << ", \"ch\": {\"clusters\": " << chr.centreOf.size() << ", \"msgs_sent\": " << chs.msgsSent
           << ", \"msgs_delivered\": " << chs.msgsDelivered << ", \"msgs_late\": " << chs.msgsLate
           << ", \"frags_sent\": " << chs.fragsSent << ", \"frags_dropped\": " << chs.fragsDropped
           << ", \"dropped_no_route\": " << chs.droppedNoRoute << ", \"rerouted\": " << chs.rerouted << ", \"mac_failures\": " << chs.macFailures
           << ", \"false_acks\": " << chs.falseAcks << ", \"unmatched_confirms\": " << chs.unmatchedConfirms
           << ", \"e2e\": " << (chc.e2e ? "true" : "false") << ", \"e2e_acks_sent\": " << chs.e2eAcksSent
           << ", \"e2e_acked\": " << chs.e2eAcked << ", \"e2e_retx\": " << chs.e2eRetx << ", \"e2e_gave_up\": " << chs.e2eGaveUp
           << ", \"dup_frags\": " << chs.dupFrags << ", \"dup_dropped\": " << chs.dupDropped
           << ", \"max_delay_s\": " << p0::Round(chs.maxDelayS, 2) << ", \"failed\": \"" << chs.failed << "\", \"undelivered\": [";
        for (size_t i = 0; i < chs.undelivered.size(); ++i)
        {
            js << (i ? ", " : "") << "\"" << chs.undelivered[i] << "\"";
        }
        js << "], \"frames\": {";
        bool f1 = true;
        for (const auto& [k, v] : chs.frames)
        {
            js << (f1 ? "" : ", ") << "\"" << k << "\": " << v;
            f1 = false;
        }
        js << "}, \"msgs_by_type\": {";
        f1 = true;
        for (const auto& [k, v] : chr.msgs)
        {
            js << (f1 ? "" : ", ") << "\"" << k << "\": " << v;
            f1 = false;
        }
        js << "}, \"end_s\": " << chs.endS << "}";
    }
    js << ", \"wall_s\": " << p0::Round(wall, 1) << "}\n";
    std::ofstream(out + "/" + m.name + "-run.json") << js.str();
    std::cout << js.str();
    wsnp0::Trace::Close();
    Simulator::Destroy();
    return 0;
}
