// Background operation of a forest map on the scheduled MAC (paper/j1/ENERGY-MODEL-vi.md, level 1): every device's energy
// by part over a simulated period, from the radio's state in the lr-wpan PHY and from the application's events.
//
//   wsn-energy-bg --devices=DEV.csv --cells=CELLS.csv --rho=1 --seconds=3600 --out=OUT
//
// DEV.csv (paper/j1/analysis/p0_tsch.py): id,x,y,role,camera,parent,lora,sink. parent -1 marks an AI node (a sink).
// CELLS.csv: dev,offset,choff,type,peer, one line per cell of each device (type 0 TX data, 1 RX data, 2 TX EB, 3 RX EB).
//
// Per device, all on one ns-3 BasicEnergySource (the battery) through the ns-3 energy API:
//   radio   RadioEnergyModel on the PHY's TrxStateValue trace (CC2652P currents)
//   soc     the SoC's MCU: standby, active (per cell, set by the MAC)
//   board   always-on floor: the PIR of a camera, or the sensor of a sensor device, and regulators
//   vision  cameras only: camera and AI chip on for a person (tPerson) or a false trigger (tFalse)
//   lora    CH only: LoRa radio asleep, a channel-activity check every cadPeriod
//   store   AI nodes only: the storage card written once per flushPeriod with the records received
// Traffic: a camera sees people at rho per hour and false triggers at falseRate per hour (Poisson); a person gives one
// record of recordBytes (a 512-D INT8 re-ID vector and its metadata) in frames of `payload` bytes, sent up the tree of
// parents to the AI node of its cell's AI cell.
// Counting starts after --warmup seconds and lasts --seconds. Writes OUT-devices.csv (one line per device) and
// OUT-summary.txt.

#include "ns3/basic-energy-source.h"
#include "ns3/component-energy-model.h"
#include "ns3/core-module.h"
#include "ns3/forest-g2g-loss.h"
#include "ns3/lr-wpan-error-model.h"
#include "ns3/lr-wpan-phy.h"
#include "ns3/lr-wpan-spectrum-value-helper.h"
#include "ns3/mobility-module.h"
#include "ns3/on-list-spectrum-channel.h"
#include "ns3/propagation-delay-model.h"
#include "ns3/radio-energy-model.h"
#include "ns3/slot-mac.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

using namespace ns3;
using namespace ns3::wsnenergy;

namespace
{

#define CHECK(cond)                                                                                \
    do                                                                                             \
    {                                                                                              \
        if (!(cond))                                                                               \
        {                                                                                          \
            std::fprintf(stderr, "CHECK failed at line %d: %s\n", __LINE__, #cond);                \
            std::exit(1);                                                                          \
        }                                                                                          \
    } while (0)

std::vector<std::map<std::string, std::string>>
ReadCsv(const std::string& f)
{
    std::ifstream in(f);
    CHECK(in.good());
    std::vector<std::map<std::string, std::string>> rows;
    std::string line;
    std::vector<std::string> head;
    while (std::getline(in, line))
    {
        if (!line.empty() && line.back() == '\r')
        {
            line.pop_back();
        }
        std::vector<std::string> r;
        std::stringstream ss(line);
        std::string x;
        while (std::getline(ss, x, ','))
        {
            r.push_back(x);
        }
        if (head.empty())
        {
            head = r;
            continue;
        }
        std::map<std::string, std::string> m;
        for (size_t i = 0; i < head.size() && i < r.size(); ++i)
        {
            m[head[i]] = r[i];
        }
        rows.push_back(m);
    }
    return rows;
}

struct Device
{
    uint32_t id = 0;
    double x = 0, y = 0;
    std::string role;
    bool camera = false, lora = false, sink = false;
    int32_t parent = -1;
    Ptr<lrwpan::LrWpanPhy> phy;
    Ptr<energy::BasicEnergySource> src;
    Ptr<RadioEnergyModel> radio;
    Ptr<ComponentEnergyModel> soc, board, vision, lora_, store;
    Ptr<SlotMac> mac;
    Ptr<ExponentialRandomVariable> people, falses;
    uint32_t rec = 0;
    uint64_t recGen = 0;
    uint64_t sinkBytes = 0, flushBytes = 0;
    uint64_t recDelivered = 0;
    double remainingAtWarmup = 0;
};

} // namespace

int
main(int argc, char* argv[])
{
    std::string devicesCsv, cellsCsv, out = "energy-bg";
    double seconds = 3600, warmup = 120, rho = 1, falseRate = 2;
    uint32_t seed = 1, chanSeed = 0, recordBytes = 528, startAsn = 100;
    double txPower = 10, sens = -100;
    double iRx = 6.9e-3, iTx = 22e-3, iTxIdle = 6.9e-3, iStartup = 6.9e-3;
    double pl0 = 47.31, exponent = 2.6126, sigma = 4.4, coherence = 0.1, ricianK = 0, maxLoss = 130;
    double batteryJ = 30000, voltage = 3.0;
    double pStandby = 1.09e-6 * 3.0, pActive = 3.39e-3 * 3.0;
    double pFloorCamera = 2.4e-6 * 3.0, pFloorSensor = 1.5e-6 * 3.0;
    double pVision = 0.3, tPerson = 3.0, tFalse = 1.0;
    double pLoraSleep = 0.6e-6 * 3.0, pLoraCad = 4.6e-3 * 3.0, tCad = 0.010, cadPeriod = 10;
    double pStore = 0.2, storeRate = 2e6, storeInit = 0.25, flushPeriod = 3600;
    SlotNet net;
    SlotParams& P = net.P;
    uint32_t frameLen = P.frameLen, maxRetries = P.maxRetries, queueCap = P.queueCap;
    uint32_t payload = 99, macOverhead = P.macOverheadBytes, ackBytes = P.ackBytes, ebBytes = P.ebBytes;
    double cpuTx = P.cpuTxS, cpuRx = P.cpuRxS, cpuCheck = P.cpuCheckS;
    bool hopping = true;

    CommandLine cmd;
    cmd.AddValue("devices", "devices CSV (p0_tsch.py)", devicesCsv);
    cmd.AddValue("cells", "cells CSV (p0_tsch.py)", cellsCsv);
    cmd.AddValue("out", "output prefix", out);
    cmd.AddValue("seconds", "counted period, s", seconds);
    cmd.AddValue("warmup", "period before counting, s", warmup);
    cmd.AddValue("seed", "random seed of traffic and PHY", seed);
    cmd.AddValue("chanSeed", "seed of the channel's shadowing and fading (0: --seed); the plan's (p0_tsch.py --seed)", chanSeed);
    cmd.AddValue("startAsn", "first slot of the schedule", startAsn);
    cmd.AddValue("rho", "people per hour past a camera", rho);
    cmd.AddValue("falseRate", "false triggers per hour of a camera", falseRate);
    cmd.AddValue("recordBytes", "bytes of a record", recordBytes);
    cmd.AddValue("payload", "record bytes per data frame", payload);
    cmd.AddValue("frameLen", "slots per slotframe", frameLen);
    cmd.AddValue("maxRetries", "retransmissions of a data frame", maxRetries);
    cmd.AddValue("queueCap", "frames a device holds for its parent", queueCap);
    cmd.AddValue("macOverhead", "header and FCS bytes of a data frame", macOverhead);
    cmd.AddValue("ackBytes", "PSDU bytes of an ACK", ackBytes);
    cmd.AddValue("ebBytes", "PSDU bytes of a beacon", ebBytes);
    cmd.AddValue("cpuTx", "MCU active per sending cell, s", cpuTx);
    cmd.AddValue("cpuRx", "MCU active per listening cell, s", cpuRx);
    cmd.AddValue("cpuCheck", "MCU active per empty TX cell, s", cpuCheck);
    cmd.AddValue("hopping", "channel hopping over 16 channels (false: channel 11 + offset)", hopping);
    cmd.AddValue("txPower", "transmit power, dBm", txPower);
    cmd.AddValue("sens", "receiver sensitivity, dBm", sens);
    cmd.AddValue("iRx", "radio receive and listen current, A", iRx);
    cmd.AddValue("iTx", "radio transmit current, A", iTx);
    cmd.AddValue("iTxIdle", "radio TX_ON current with nothing on the air, A", iTxIdle);
    cmd.AddValue("iStartup", "radio start-up current, A", iStartup);
    cmd.AddValue("pl0", "G2G mean loss at 1 m, dB", pl0);
    cmd.AddValue("exp", "G2G path-loss exponent", exponent);
    cmd.AddValue("sigma", "G2G shadowing sigma, dB", sigma);
    cmd.AddValue("coherence", "fading block, s", coherence);
    cmd.AddValue("ricianK", "Rician K (0: Rayleigh)", ricianK);
    cmd.AddValue("maxLoss", "loss beyond which a listener is not reached, dB", maxLoss);
    cmd.AddValue("batteryJ", "battery energy, J", batteryJ);
    cmd.AddValue("voltage", "battery voltage, V", voltage);
    cmd.AddValue("pStandby", "SoC standby power, W", pStandby);
    cmd.AddValue("pActive", "SoC MCU active power, W", pActive);
    cmd.AddValue("pFloorCamera", "always-on floor of a camera device (PIR, regulators), W", pFloorCamera);
    cmd.AddValue("pFloorSensor", "always-on floor of a sensor device, W", pFloorSensor);
    cmd.AddValue("pVision", "camera and AI chip on, W at the battery", pVision);
    cmd.AddValue("tPerson", "camera on per person, s", tPerson);
    cmd.AddValue("tFalse", "camera on per false trigger, s", tFalse);
    cmd.AddValue("pLoraSleep", "LoRa asleep, W", pLoraSleep);
    cmd.AddValue("pLoraCad", "LoRa channel-activity check, W", pLoraCad);
    cmd.AddValue("tCad", "LoRa channel-activity check, s", tCad);
    cmd.AddValue("cadPeriod", "LoRa check period, s", cadPeriod);
    cmd.AddValue("pStore", "storage card writing, W", pStore);
    cmd.AddValue("storeRate", "storage write rate, B/s", storeRate);
    cmd.AddValue("storeInit", "storage power-up per flush, s", storeInit);
    cmd.AddValue("flushPeriod", "storage flush period, s", flushPeriod);
    cmd.Parse(argc, argv);
    CHECK(!devicesCsv.empty() && !cellsCsv.empty());
    CHECK(payload + macOverhead <= 127 && ebBytes <= 127 && ackBytes <= 127);
    P.frameLen = frameLen;
    P.maxRetries = maxRetries;
    P.queueCap = queueCap;
    P.macOverheadBytes = macOverhead;
    P.ackBytes = ackBytes;
    P.ebBytes = ebBytes;
    P.cpuTxS = cpuTx;
    P.cpuRxS = cpuRx;
    P.cpuCheckS = cpuCheck;
    if (hopping)
    {
        P.hop = {5, 6, 12, 7, 15, 4, 14, 11, 8, 0, 1, 2, 13, 3, 9, 10}; // a fixed permutation of the 16 channels
    }
    RngSeedManager::SetSeed(seed);
    const auto wall0 = std::chrono::steady_clock::now();

    // ---- channel ----------------------------------------------------------------------------------------------------
    Ptr<ForestG2gLoss> loss = CreateObject<ForestG2gLoss>();
    loss->SetAttribute("Pl0Db", DoubleValue(pl0));
    loss->SetAttribute("Exponent", DoubleValue(exponent));
    loss->SetAttribute("SigmaDb", DoubleValue(sigma));
    loss->SetAttribute("CoherenceS", DoubleValue(coherence));
    loss->SetAttribute("RicianK", DoubleValue(ricianK));
    loss->SetAttribute("Seed", UintegerValue(chanSeed ? chanSeed : seed));
    Ptr<OnListSpectrumChannel> chan = CreateObject<OnListSpectrumChannel>();
    chan->AddPropagationLossModel(loss);
    chan->SetPropagationDelayModel(CreateObject<ConstantSpeedPropagationDelayModel>());
    chan->SetAttribute("MaxLossDb", DoubleValue(maxLoss));
    lrwpan::LrWpanSpectrumValueHelper svh;
    net.psd.resize(27);
    for (uint32_t ch = 11; ch <= 26; ++ch)
    {
        net.psd[ch] = svh.CreateTxPowerSpectralDensity(txPower, ch);
    }

    // ---- devices ------------------------------------------------------------------------------------------------------
    std::vector<Device> dev;
    for (const auto& r : ReadCsv(devicesCsv))
    {
        Device d;
        d.id = std::stoul(r.at("id"));
        d.x = std::stod(r.at("x"));
        d.y = std::stod(r.at("y"));
        d.role = r.at("role");
        d.camera = r.at("camera") == "1";
        d.parent = std::stoi(r.at("parent"));
        d.lora = r.at("lora") == "1";
        d.sink = r.at("sink") == "1";
        CHECK(d.id == dev.size());
        dev.push_back(d);
    }
    const uint32_t N = dev.size();
    std::vector<int> socActive(N), visionOn(N), loraCad(N), storeWrite(N);
    int64_t stream = 1000;
    for (Device& d : dev)
    {
        Ptr<ConstantPositionMobilityModel> mob = CreateObject<ConstantPositionMobilityModel>();
        mob->SetPosition(Vector(d.x, d.y, 1.0));
        loss->SetNodeId(mob, d.id);
        d.phy = CreateObject<lrwpan::LrWpanPhy>();
        d.phy->SetMobility(mob);
        d.phy->SetErrorModel(CreateObject<lrwpan::LrWpanErrorModel>());
        d.phy->SetChannel(chan);
        chan->AddRx(d.phy);
        d.phy->SetRxSensitivity(sens);
        d.phy->SetTxPowerSpectralDensity(net.psd[11]);
        stream += d.phy->AssignStreams(stream);

        d.src = CreateObject<energy::BasicEnergySource>();
        d.src->SetInitialEnergy(batteryJ);
        d.src->SetSupplyVoltage(voltage);
        d.src->SetAttribute("PeriodicEnergyUpdateInterval", TimeValue(Seconds(1e8)));
        auto attach = [&d](Ptr<energy::DeviceEnergyModel> m) {
            m->SetEnergySource(d.src);
            d.src->AppendDeviceEnergyModel(m);
        };
        d.radio = CreateObject<RadioEnergyModel>();
        d.radio->SetAttribute("ListenA", DoubleValue(iRx));
        d.radio->SetAttribute("ReceiveA", DoubleValue(iRx));
        d.radio->SetAttribute("TransmitA", DoubleValue(iTx));
        d.radio->SetAttribute("TxIdleA", DoubleValue(iTxIdle));
        d.radio->SetAttribute("StartupA", DoubleValue(iStartup));
        attach(d.radio);
        d.radio->Attach(d.phy);
        d.soc = CreateObject<ComponentEnergyModel>();
        d.soc->AddState("standby", pStandby);
        socActive[d.id] = d.soc->AddState("active", pActive);
        attach(d.soc);
        d.board = CreateObject<ComponentEnergyModel>();
        d.board->AddState("floor", d.camera ? pFloorCamera : pFloorSensor);
        attach(d.board);
        if (d.camera)
        {
            d.vision = CreateObject<ComponentEnergyModel>();
            d.vision->AddState("off", 0.0);
            visionOn[d.id] = d.vision->AddState("on", pVision);
            attach(d.vision);
            d.people = CreateObject<ExponentialRandomVariable>();
            d.people->SetAttribute("Mean", DoubleValue(rho > 0 ? 3600.0 / rho : 1e30));
            d.people->SetStream(stream++);
            d.falses = CreateObject<ExponentialRandomVariable>();
            d.falses->SetAttribute("Mean", DoubleValue(falseRate > 0 ? 3600.0 / falseRate : 1e30));
            d.falses->SetStream(stream++);
        }
        if (d.lora)
        {
            d.lora_ = CreateObject<ComponentEnergyModel>();
            d.lora_->AddState("sleep", pLoraSleep);
            loraCad[d.id] = d.lora_->AddState("cad", pLoraCad);
            attach(d.lora_);
        }
        if (d.sink)
        {
            d.store = CreateObject<ComponentEnergyModel>();
            d.store->AddState("off", 0.0);
            storeWrite[d.id] = d.store->AddState("write", pStore);
            attach(d.store);
        }
        d.mac = CreateObject<SlotMac>();
        d.mac->Setup(d.id, d.parent, d.phy, d.radio, d.soc, socActive[d.id], &net);
    }
    uint64_t nCells = 0;
    for (const auto& r : ReadCsv(cellsCsv))
    {
        const uint32_t id = std::stoul(r.at("dev"));
        CHECK(id < N);
        Cell c;
        c.offset = std::stoul(r.at("offset"));
        c.choff = (uint8_t)std::stoul(r.at("choff"));
        c.type = (uint8_t)std::stoul(r.at("type"));
        c.peer = std::stoi(r.at("peer"));
        dev[id].mac->AddCell(c);
        ++nCells;
    }

    // ---- traffic ------------------------------------------------------------------------------------------------------
    const int64_t warmupNs = (int64_t)(warmup * 1e9);
    uint64_t recGenCounted = 0, recDeliveredCounted = 0, framesDropped = 0;
    std::vector<double> delays;
    std::unordered_map<uint64_t, uint32_t> frags; // (origin, rec) -> fragments at the sink
    auto deliver = [&](uint32_t self, const SlotFrame& f) {
        Device& d = dev[self];
        d.sinkBytes += f.payload;
        d.flushBytes += f.payload;
        const uint64_t key = (uint64_t)f.origin << 32 | f.rec;
        if (++frags[key] == f.nfrag)
        {
            frags.erase(key);
            ++d.recDelivered;
            if (f.bornNs >= warmupNs)
            {
                ++recDeliveredCounted;
                delays.push_back((Simulator::Now().GetNanoSeconds() - f.bornNs) * 1e-9);
            }
        }
    };
    net.receive = [&](uint32_t self, const SlotFrame& f) {
        if (dev[self].sink)
        {
            deliver(self, f);
            return;
        }
        SlotFrame g = f;
        g.seq = 0;
        g.seqSet = false;
        g.tries = 0;
        if (!dev[self].mac->Enqueue(g))
        {
            ++framesDropped;
        }
    };
    const uint8_t nfrag = (uint8_t)((recordBytes + payload - 1) / payload);
    std::function<void(uint32_t)> person;
    std::function<void(uint32_t)> falseTrigger;
    person = [&](uint32_t id) {
        Device& d = dev[id];
        d.vision->Pulse(visionOn[id], Seconds(tPerson));
        Simulator::Schedule(Seconds(tPerson), [&, id]() {
            Device& d = dev[id];
            const uint32_t rec = ++d.rec;
            ++d.recGen;
            if (Simulator::Now().GetNanoSeconds() >= warmupNs)
            {
                ++recGenCounted;
            }
            uint32_t left = recordBytes;
            for (uint8_t i = 0; i < nfrag; ++i)
            {
                SlotFrame f;
                f.origin = id;
                f.rec = rec;
                f.frag = i;
                f.nfrag = nfrag;
                f.payload = (uint16_t)std::min(left, payload);
                f.bornNs = Simulator::Now().GetNanoSeconds();
                left -= f.payload;
                if (d.sink)
                {
                    deliver(id, f);
                }
                else if (!d.mac->Enqueue(f))
                {
                    ++framesDropped;
                }
            }
        });
        Simulator::Schedule(Seconds(d.people->GetValue()), [&person, id]() { person(id); });
    };
    falseTrigger = [&](uint32_t id) {
        Device& d = dev[id];
        d.vision->Pulse(visionOn[id], Seconds(tFalse));
        Simulator::Schedule(Seconds(d.falses->GetValue()), [&falseTrigger, id]() { falseTrigger(id); });
    };
    Ptr<UniformRandomVariable> phase = CreateObject<UniformRandomVariable>();
    phase->SetStream(stream++);
    for (Device& d : dev)
    {
        if (d.camera)
        {
            if (rho > 0)
            {
                Simulator::Schedule(Seconds(d.people->GetValue()), [&person, id = d.id]() { person(id); });
            }
            if (falseRate > 0)
            {
                Simulator::Schedule(Seconds(d.falses->GetValue()), [&falseTrigger, id = d.id]() { falseTrigger(id); });
            }
        }
        d.mac->Start(startAsn);
    }
    // LoRa checks and storage flushes: one periodic event per device that needs it
    std::function<void(uint32_t)> loraTick = [&](uint32_t id) {
        dev[id].lora_->Pulse(loraCad[id], Seconds(tCad));
        Simulator::Schedule(Seconds(cadPeriod), [&loraTick, id]() { loraTick(id); });
    };
    std::function<void(uint32_t)> flush = [&](uint32_t id) {
        Device& d = dev[id];
        if (d.flushBytes > 0)
        {
            d.store->Pulse(storeWrite[id], Seconds(storeInit + d.flushBytes / storeRate));
            d.flushBytes = 0;
        }
        Simulator::Schedule(Seconds(flushPeriod), [&flush, id]() { flush(id); });
    };
    for (Device& d : dev)
    {
        if (d.lora)
        {
            Simulator::Schedule(Seconds(phase->GetValue(0, cadPeriod)), [&loraTick, id = d.id]() { loraTick(id); });
        }
        if (d.sink)
        {
            Simulator::Schedule(Seconds(phase->GetValue(0, flushPeriod)), [&flush, id = d.id]() { flush(id); });
        }
    }

    // ---- counting window ----------------------------------------------------------------------------------------------
    Simulator::Schedule(Seconds(warmup), [&]() {
        for (Device& d : dev)
        {
            d.src->UpdateEnergySource();
            d.remainingAtWarmup = d.src->GetRemainingEnergy();
            d.radio->Reset();
            d.soc->Reset();
            d.board->Reset();
            if (d.vision)
            {
                d.vision->Reset();
            }
            if (d.lora_)
            {
                d.lora_->Reset();
            }
            if (d.store)
            {
                d.store->Reset();
            }
            d.mac->ResetStats();
            d.recGen = 0;
            d.recDelivered = 0;
        }
        framesDropped = 0;
    });
    Simulator::Stop(Seconds(warmup + seconds));
    Simulator::Run();
    const double wallS =
        std::chrono::duration<double>(std::chrono::steady_clock::now() - wall0).count();

    // ---- output -------------------------------------------------------------------------------------------------------
    FILE* fd = std::fopen((out + "-devices.csv").c_str(), "w");
    CHECK(fd);
    std::fprintf(fd,
                 "id,role,camera,parent,sink,cells,conflicts,radio_J,soc_J,board_J,vision_J,lora_J,store_J,total_J,"
                 "battery_used_J,t_startup,t_listen,t_receive,t_txidle,t_transmit,wakeups,txAttempt,txOk,txNoAck,"
                 "dropRetry,dropQueue,rxData,rxDup,ackSent,ebSent,ebHeard,ebMissed,rxIdle,rxLost,overheard,txEmpty,"
                 "cellsActive,queueMax,queueEnd,recGen,recDelivered\n");
    double sumTotal = 0, sumBattery = 0;
    uint64_t conflicts = 0;
    for (Device& d : dev)
    {
        d.src->UpdateEnergySource();
        const double radioJ = d.radio->GetTotalEnergyConsumption();
        const double socJ = d.soc->GetTotalEnergyConsumption();
        const double boardJ = d.board->GetTotalEnergyConsumption();
        const double visionJ = d.vision ? d.vision->GetTotalEnergyConsumption() : 0.0;
        const double loraJ = d.lora_ ? d.lora_->GetTotalEnergyConsumption() : 0.0;
        const double storeJ = d.store ? d.store->GetTotalEnergyConsumption() : 0.0;
        const double total = radioJ + socJ + boardJ + visionJ + loraJ + storeJ;
        const double used = d.remainingAtWarmup - d.src->GetRemainingEnergy();
        sumTotal += total;
        sumBattery += used;
        conflicts += d.mac->GetConflicts();
        const SlotStats& s = d.mac->GetStats();
        std::fprintf(fd,
                     "%u,%s,%d,%d,%d,%zu,%u,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%llu,"
                     "%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%u,%zu,%llu,%llu\n",
                     d.id,
                     d.role.c_str(),
                     (int)d.camera,
                     d.parent,
                     (int)d.sink,
                     d.mac->GetNCells(),
                     d.mac->GetConflicts(),
                     radioJ,
                     socJ,
                     boardJ,
                     visionJ,
                     loraJ,
                     storeJ,
                     total,
                     used,
                     d.radio->GetTime(RadioEnergyModel::STARTUP),
                     d.radio->GetTime(RadioEnergyModel::LISTEN),
                     d.radio->GetTime(RadioEnergyModel::RECEIVE),
                     d.radio->GetTime(RadioEnergyModel::TXIDLE),
                     d.radio->GetTime(RadioEnergyModel::TRANSMIT),
                     (unsigned long long)d.radio->GetWakeups(),
                     (unsigned long long)s.txAttempt,
                     (unsigned long long)s.txOk,
                     (unsigned long long)s.txNoAck,
                     (unsigned long long)s.dropRetry,
                     (unsigned long long)s.dropQueue,
                     (unsigned long long)s.rxData,
                     (unsigned long long)s.rxDup,
                     (unsigned long long)s.ackSent,
                     (unsigned long long)s.ebSent,
                     (unsigned long long)s.ebHeard,
                     (unsigned long long)s.ebMissed,
                     (unsigned long long)s.rxIdle,
                     (unsigned long long)s.rxLost,
                     (unsigned long long)s.overheard,
                     (unsigned long long)s.txEmpty,
                     (unsigned long long)s.cellsActive,
                     s.queueMax,
                     d.mac->GetQueueLength(),
                     (unsigned long long)d.recGen,
                     (unsigned long long)d.recDelivered);
    }
    std::fclose(fd);
    std::sort(delays.begin(), delays.end());
    auto pct = [&](double q) { return delays.empty() ? NAN : delays[(size_t)(q * (delays.size() - 1))]; };
    double mean = 0;
    for (double x : delays)
    {
        mean += x;
    }
    mean = delays.empty() ? NAN : mean / delays.size();
    FILE* fs = std::fopen((out + "-summary.txt").c_str(), "w");
    CHECK(fs);
    std::fprintf(fs,
                 "devices %u\ncells %llu\nconflicts %llu\nseconds %.0f\nwarmup %.0f\nrho %.3f\nfalseRate %.3f\n"
                 "records_generated %llu\nrecords_delivered %llu\nframes_dropped_queue %llu\ndelay_mean_s %.3f\n"
                 "delay_p50_s %.3f\ndelay_p95_s %.3f\ndelay_max_s %.3f\nenergy_models_J %.3f\nbattery_used_J %.3f\n"
                 "signal_copies %llu\nwall_s %.1f\n",
                 N,
                 (unsigned long long)nCells,
                 (unsigned long long)conflicts,
                 seconds,
                 warmup,
                 rho,
                 falseRate,
                 (unsigned long long)recGenCounted,
                 (unsigned long long)recDeliveredCounted,
                 (unsigned long long)framesDropped,
                 mean,
                 pct(0.5),
                 pct(0.95),
                 delays.empty() ? NAN : delays.back(),
                 sumTotal,
                 sumBattery,
                 (unsigned long long)chan->GetDeliveries(),
                 wallS);
    std::fclose(fs);
    std::printf("devices %u, cells %llu, records %llu generated / %llu delivered, delay p50 %.1f s p95 %.1f s, "
                "energy %.1f J (battery %.1f J), wall %.1f s\n",
                N,
                (unsigned long long)nCells,
                (unsigned long long)recGenCounted,
                (unsigned long long)recDeliveredCounted,
                pct(0.5),
                pct(0.95),
                sumTotal,
                sumBattery,
                wallS);
    Simulator::Destroy();
    return 0;
}
