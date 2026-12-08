#include "neighbour-spectrum-channel.h"

#include "ns3/abort.h"
#include "ns3/double.h"
#include "ns3/mobility-model.h"
#include "ns3/net-device.h"
#include "ns3/propagation-delay-model.h"
#include "ns3/propagation-loss-model.h"
#include "ns3/simulator.h"
#include "ns3/spectrum-phy.h"
#include "ns3/spectrum-signal-parameters.h"

#include <cmath>
#include <map>

namespace ns3
{
namespace wsnp0
{

NS_OBJECT_ENSURE_REGISTERED(NeighbourSpectrumChannel);

TypeId
NeighbourSpectrumChannel::GetTypeId()
{
    static TypeId tid =
        TypeId("ns3::wsnp0::NeighbourSpectrumChannel")
            .SetParent<SpectrumChannel>()
            .SetGroupName("WsnP0")
            .AddConstructor<NeighbourSpectrumChannel>()
            .AddAttribute("FadingMarginDb",
                          "Fading gain above which a pair beyond MaxLossDb on its static loss is not listed",
                          DoubleValue(10.0),
                          MakeDoubleAccessor(&NeighbourSpectrumChannel::m_fadingMarginDb),
                          MakeDoubleChecker<double>());
    return tid;
}

NeighbourSpectrumChannel::NeighbourSpectrumChannel()
    : m_fadingMarginDb(10.0)
{
}

void
NeighbourSpectrumChannel::AddRx(Ptr<SpectrumPhy> phy)
{
    if (m_index.count(PeekPointer(phy)))
    {
        return;
    }
    m_index[PeekPointer(phy)] = m_phys.size();
    m_phys.push_back(phy);
}

void
NeighbourSpectrumChannel::RemoveRx(Ptr<SpectrumPhy> phy)
{
    auto it = m_index.find(PeekPointer(phy));
    if (it != m_index.end())
    {
        m_phys[it->second] = nullptr;
        m_index.erase(it);
    }
}

void
NeighbourSpectrumChannel::BuildNeighbours(const std::vector<std::pair<double, double>>& pos,
                                          const std::function<double(uint32_t, uint32_t)>& staticLossDb,
                                          double maxRangeM)
{
    NS_ABORT_MSG_IF(pos.size() != m_phys.size(), "one position per PHY, in AddRx order");
    m_nbrs.assign(m_phys.size(), {});
    std::map<std::pair<long, long>, std::vector<uint32_t>> grid;
    auto key = [&](double x, double y) {
        return std::make_pair(static_cast<long>(std::floor(x / maxRangeM)), static_cast<long>(std::floor(y / maxRangeM)));
    };
    for (uint32_t i = 0; i < pos.size(); ++i)
    {
        grid[key(pos[i].first, pos[i].second)].push_back(i);
    }
    for (uint32_t i = 0; i < pos.size(); ++i)
    {
        auto [gx, gy] = key(pos[i].first, pos[i].second);
        for (long dx = -1; dx <= 1; ++dx)
        {
            for (long dy = -1; dy <= 1; ++dy)
            {
                auto it = grid.find({gx + dx, gy + dy});
                if (it == grid.end())
                {
                    continue;
                }
                for (uint32_t j : it->second)
                {
                    if (j == i)
                    {
                        continue;
                    }
                    double ddx = pos[i].first - pos[j].first;
                    double ddy = pos[i].second - pos[j].second;
                    if (std::sqrt(ddx * ddx + ddy * ddy) > maxRangeM)
                    {
                        continue;
                    }
                    if (staticLossDb(i, j) - m_fadingMarginDb <= m_maxLossDb)
                    {
                        m_nbrs[i].push_back(j);
                    }
                }
            }
        }
    }
}

double
NeighbourSpectrumChannel::GetMeanNeighbours() const
{
    double s = 0;
    for (const auto& l : m_nbrs)
    {
        s += l.size();
    }
    return m_nbrs.empty() ? 0 : s / m_nbrs.size();
}

uint64_t
NeighbourSpectrumChannel::GetDeliveries() const
{
    return m_deliveries;
}

void
NeighbourSpectrumChannel::StartTx(Ptr<SpectrumSignalParameters> txParams)
{
    m_txSigParamsTrace(txParams);
    auto it = m_index.find(PeekPointer(txParams->txPhy));
    NS_ABORT_MSG_IF(it == m_index.end() || m_nbrs.empty(), "BuildNeighbours first");
    Ptr<MobilityModel> txMob = txParams->txPhy->GetMobility();
    for (uint32_t idx : m_nbrs[it->second])
    {
        Ptr<SpectrumPhy> rx = m_phys[idx];
        if (!rx)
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
        Simulator::Schedule(delay, &NeighbourSpectrumChannel::StartRx, this, rxParams, rx);
        ++m_deliveries;
    }
}

void
NeighbourSpectrumChannel::StartRx(Ptr<SpectrumSignalParameters> params, Ptr<SpectrumPhy> receiver)
{
    receiver->StartRx(params);
}

std::size_t
NeighbourSpectrumChannel::GetNDevices() const
{
    return m_phys.size();
}

Ptr<NetDevice>
NeighbourSpectrumChannel::GetDevice(std::size_t i) const
{
    return m_phys.at(i) ? m_phys.at(i)->GetDevice() : nullptr;
}

} // namespace wsnp0
} // namespace ns3
