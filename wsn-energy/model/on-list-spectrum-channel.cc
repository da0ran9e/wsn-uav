#include "on-list-spectrum-channel.h"

#include "ns3/mobility-model.h"
#include "ns3/net-device.h"
#include "ns3/propagation-delay-model.h"
#include "ns3/propagation-loss-model.h"
#include "ns3/simulator.h"
#include "ns3/spectrum-signal-parameters.h"

#include <cmath>

namespace ns3
{
namespace wsnenergy
{

NS_OBJECT_ENSURE_REGISTERED(OnListSpectrumChannel);

TypeId
OnListSpectrumChannel::GetTypeId()
{
    static TypeId tid = TypeId("ns3::wsnenergy::OnListSpectrumChannel")
                            .SetParent<SpectrumChannel>()
                            .SetGroupName("WsnEnergy")
                            .AddConstructor<OnListSpectrumChannel>();
    return tid;
}

OnListSpectrumChannel::OnListSpectrumChannel()
    : m_on(32)
{
}

void
OnListSpectrumChannel::AddRx(Ptr<SpectrumPhy> phy)
{
    Ptr<lrwpan::LrWpanPhy> lp = DynamicCast<lrwpan::LrWpanPhy>(phy);
    NS_ABORT_MSG_IF(!lp, "OnListSpectrumChannel takes lr-wpan PHYs only");
    if (m_index.count(PeekPointer(phy)))
    {
        return;
    }
    const uint32_t idx = m_phys.size();
    m_index[PeekPointer(phy)] = idx;
    m_phys.push_back(Entry{lp});
    lp->TraceConnectWithoutContext(
        "TrxStateValue",
        Callback<void, lrwpan::PhyEnumeration, lrwpan::PhyEnumeration>(
            [this, idx](lrwpan::PhyEnumeration, lrwpan::PhyEnumeration to) { OnTrx(idx, to); }));
}

void
OnListSpectrumChannel::RemoveRx(Ptr<SpectrumPhy> phy)
{
    auto it = m_index.find(PeekPointer(phy));
    if (it != m_index.end())
    {
        Remove(it->second);
        m_phys[it->second].phy = nullptr;
        m_index.erase(it);
    }
}

void
OnListSpectrumChannel::Remove(uint32_t idx)
{
    Entry& e = m_phys[idx];
    if (e.list < 0)
    {
        return;
    }
    std::vector<uint32_t>& l = m_on[e.list];
    const uint32_t last = l.back();
    l[e.pos] = last;
    m_phys[last].pos = e.pos;
    l.pop_back();
    e.list = -1;
}

void
OnListSpectrumChannel::OnTrx(uint32_t idx, lrwpan::PhyEnumeration to)
{
    Entry& e = m_phys[idx];
    if (!e.phy)
    {
        return;
    }
    const bool listening =
        to == lrwpan::IEEE_802_15_4_PHY_RX_ON || to == lrwpan::IEEE_802_15_4_PHY_BUSY_RX;
    const int ch = listening ? e.phy->GetCurrentChannelNum() : -1;
    if (ch == e.list)
    {
        return;
    }
    Remove(idx);
    if (ch >= 0)
    {
        e.list = ch;
        e.pos = m_on[ch].size();
        m_on[ch].push_back(idx);
    }
}

void
OnListSpectrumChannel::StartTx(Ptr<SpectrumSignalParameters> txParams)
{
    Ptr<lrwpan::LrWpanPhy> txPhy = DynamicCast<lrwpan::LrWpanPhy>(txParams->txPhy);
    NS_ABORT_MSG_IF(!txPhy, "OnListSpectrumChannel takes lr-wpan PHYs only");
    m_txSigParamsTrace(txParams);
    Ptr<MobilityModel> txMob = txPhy->GetMobility();
    const std::vector<uint32_t>& listeners = m_on[txPhy->GetCurrentChannelNum()];
    for (uint32_t idx : listeners)
    {
        Ptr<lrwpan::LrWpanPhy> rx = m_phys[idx].phy;
        if (rx == txPhy)
        {
            continue;
        }
        Ptr<MobilityModel> rxMob = rx->GetMobility();
        double gainDb = 0;
        if (m_propagationLoss)
        {
            gainDb = m_propagationLoss->CalcRxPower(0, txMob, rxMob);
            if (-gainDb > m_maxLossDb)
            {
                continue;
            }
        }
        Ptr<SpectrumSignalParameters> rxParams = txParams->Copy();
        *(rxParams->psd) *= std::pow(10.0, gainDb / 10.0);
        rxParams->txMobility = txMob;
        const Time delay = m_propagationDelay ? m_propagationDelay->GetDelay(txMob, rxMob) : Time(0);
        Simulator::Schedule(delay, &OnListSpectrumChannel::StartRx, this, rxParams, rx);
        ++m_deliveries;
    }
}

void
OnListSpectrumChannel::StartRx(Ptr<SpectrumSignalParameters> params, Ptr<SpectrumPhy> receiver)
{
    receiver->StartRx(params);
}

std::size_t
OnListSpectrumChannel::GetNDevices() const
{
    return m_phys.size();
}

Ptr<NetDevice>
OnListSpectrumChannel::GetDevice(std::size_t i) const
{
    return m_phys.at(i).phy ? m_phys.at(i).phy->GetDevice() : nullptr;
}

uint64_t
OnListSpectrumChannel::GetDeliveries() const
{
    return m_deliveries;
}

} // namespace wsnenergy
} // namespace ns3
