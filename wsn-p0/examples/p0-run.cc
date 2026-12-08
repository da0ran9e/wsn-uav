// Phase 0 of J1 on a forest map in ns-3, packet by packet (paper/j1/SIM-PLAN-vi.md section 10, chatlog 496-497).
// Stage "cells": cell building (p0-cells-app.h) over lr-wpan CSMA/CA and the forest channel, written as p0_cells.py writes it.
//
//   p0-run --work=WORK --out=OUT [--seed=1] [--replay=COUNTS.csv] [--ideal] [--maxLoss=122] [timeline flags]
//
// WORK: a forest_map.py folder; OUT: where <map>-{nodes,cells,cgw,routes}.csv and <map>-run.json go.
// --replay: the beacon counts of p0_cells.py --dump-counts instead of the hello phase (checks the protocol's logic);
// --ideal: every frame within reach arrives at -60 dBm (no path loss, shadowing or fading; frames still collide).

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
#include "ns3/propagation-delay-model.h"
#include "ns3/propagation-loss-model.h"

#include <chrono>
#include <fstream>

using namespace ns3;

int
main(int argc, char* argv[])
{
    std::string work, out = ".", replayPath;
    uint32_t seed = 1;
    bool ideal = false;
    double maxLoss = 122, coherence = 0.1, txPower = 10, sens = -100;
    wsnp0::CellsConfig cfg;
    CommandLine cmd(__FILE__);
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
    cmd.AddValue("floodStart", "s over which nodes send their own advertisement", cfg.floodStartS);
    cmd.AddValue("floodWindow", "s of the flood", cfg.floodWindowS);
    cmd.AddValue("fwdDelay", "max s a forwarder waits", cfg.fwdDelayMaxS);
    cmd.AddValue("repair", "repair rounds", cfg.repair);
    cmd.AddValue("repairWindow", "s per repair round", cfg.repairWindowS);
    cmd.AddValue("payload", "bytes per frame", cfg.payload);
    cmd.Parse(argc, argv);
    cfg.p.seed = seed;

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
    double tEnd = net.Start();
    Simulator::Stop(Seconds(tEnd + 1));
    Simulator::Run();

    wsnp0::CellsStats st;
    auto trueEtx = [&](int a, int b) {
        double dx = m.x[a] - m.x[b], dy = m.y[a] - m.y[b];
        return 1 / p0::Prr(m.ch, std::sqrt(dx * dx + dy * dy), p0::ShadowDb(seed, a, b, m.ch.sigma));
    };
    p0::CellsResult r = net.Collect(st, trueEtx);
    for (const auto& [suffix, text] : {std::pair<std::string, const std::string*>{"nodes", &r.nodesCsv},
                                       {"cells", &r.cellsCsv},
                                       {"cgw", &r.cgwCsv},
                                       {"routes", &r.routesCsv}})
    {
        std::ofstream f(out + "/" + m.name + "-" + suffix + ".csv");
        f << *text;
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
       << ", \"nodes_missing_adverts\": " << st.nodesMissingAdverts << ", \"cells_cl_differs\": " << st.cellsClDiffers
       << ", \"cgw_pairs_differ\": " << st.cellsCgwDiffers << ", \"split_cells\": " << r.splitCells
       << ", \"cgw_pairs\": " << r.cgw.size() << ", \"simulated_s\": " << st.endS << ", \"wall_s\": " << p0::Round(wall, 1)
       << "}\n";
    std::ofstream(out + "/" + m.name + "-run.json") << js.str();
    std::cout << js.str();
    Simulator::Destroy();
    return 0;
}
