// Minimal reproduction of an lr-wpan PHY bug (ns-3.46 to 3.49 and master of 2026-11-30): a PLME-SET-TRX-STATE.request(TX_ON)
// that cancels an ongoing reception, overridden by a PLME-SET-TRX-STATE.request(RX_ON) before the 192 us turnaround ends, leaves
// the PHY in BUSY_RX with no packet once the cancelled frame ends. The PHY then ignores every later frame until it transmits.
// Report: tools/ns3-patches/lr-wpan-phy-rx-cancel-REPORT.md. Built for ns-3.47 and later (PdDataIndication carries the RSSI).
//
// Run: copy to scratch/ of an ns-3 tree with lr-wpan enabled, then ./ns3 run lr-wpan-rx-cancel-repro
// Expected: the receiver goes back to RX_ON when frame A ends and receives frame B (exit 0).
// Without the fix: the receiver stays in BUSY_RX and frame B is lost (exit 1); on ns-3.46 frame B makes the process crash
// (null packet in LrWpanPhy::CheckInterference).

#include "ns3/core-module.h"
#include "ns3/lr-wpan-module.h"
#include "ns3/packet.h"
#include "ns3/single-model-spectrum-channel.h"

#include <iostream>

using namespace ns3;
using namespace ns3::lrwpan;

static uint32_t g_received = 0;

static void
Indication(uint32_t size, Ptr<Packet>, uint8_t, int8_t)
{
    g_received++;
    std::cout << Simulator::Now().GetMicroSeconds() << " us  receiver: frame of " << size << " B received" << std::endl;
}

static void
State(PhyEnumeration from, PhyEnumeration to)
{
    std::cout << Simulator::Now().GetMicroSeconds() << " us  receiver PHY: " << from << " -> " << to << std::endl;
}

static void
Request(Ptr<LrWpanPhy> phy, PhyEnumeration state, const char* who)
{
    std::cout << Simulator::Now().GetMicroSeconds() << " us  " << who << ": PLME-SET-TRX-STATE.request(" << state << ")"
              << std::endl;
    phy->PlmeSetTRXStateRequest(state);
}

int
main(int argc, char* argv[])
{
    Ptr<LrWpanPhy> sender = CreateObject<LrWpanPhy>();
    Ptr<LrWpanPhy> receiver = CreateObject<LrWpanPhy>();
    Ptr<SingleModelSpectrumChannel> channel = CreateObject<SingleModelSpectrumChannel>();
    sender->SetChannel(channel);
    receiver->SetChannel(channel);
    channel->AddRx(receiver);
    receiver->TraceConnectWithoutContext("TrxStateValue", MakeCallback(&State));
    receiver->SetPdDataIndicationCallback(MakeCallback(&Indication));
    sender->PlmeSetTRXStateRequest(IEEE_802_15_4_PHY_TX_ON);
    receiver->PlmeSetTRXStateRequest(IEEE_802_15_4_PHY_RX_ON);

    Ptr<Packet> a = Create<Packet>(100);
    Ptr<Packet> b = Create<Packet>(100);
    const Time t0 = Seconds(1);
    // frame A: 100 B, about 3.4 ms on air
    Simulator::Schedule(t0, &LrWpanPhy::PdDataRequest, sender, a->GetSize(), a);
    // 1 ms into frame A the receiver's MAC asks for TX_ON: the reception is cancelled, the change waits 192 us ...
    Simulator::Schedule(t0 + MicroSeconds(1000), &Request, receiver, IEEE_802_15_4_PHY_TX_ON, "receiver MAC");
    // ... and 100 us later, before the turnaround ends, the MAC asks for RX_ON again (cancels the pending TX_ON)
    Simulator::Schedule(t0 + MicroSeconds(1100), &Request, receiver, IEEE_802_15_4_PHY_RX_ON, "receiver MAC");
    // frame B 10 ms after frame A started: the receiver should be in RX_ON again
    Simulator::Schedule(t0 + MilliSeconds(10), &LrWpanPhy::PdDataRequest, sender, b->GetSize(), b);

    Simulator::Stop(Seconds(2));
    Simulator::Run();
    std::cout << "frames received after the cancelled one: " << g_received << " (expected 1)" << std::endl;
    Simulator::Destroy();
    return g_received == 1 ? 0 : 1;
}
