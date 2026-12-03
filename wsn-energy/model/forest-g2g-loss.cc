#include "forest-g2g-loss.h"

#include "ns3/double.h"
#include "ns3/mobility-model.h"
#include "ns3/simulator.h"
#include "ns3/uinteger.h"

#include <algorithm>
#include <cmath>

namespace ns3
{
namespace wsnenergy
{

NS_OBJECT_ENSURE_REGISTERED(ForestG2gLoss);

namespace
{
uint64_t
Mix(uint64_t x) // splitmix64
{
    x += 0x9e3779b97f4a7c15ULL;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
}

double
Unit(uint64_t h)
{
    return ((h >> 11) + 0.5) * 0x1.0p-53;
}

double
Normal(uint64_t h)
{
    return std::sqrt(-2 * std::log(Unit(h))) * std::cos(2 * M_PI * Unit(Mix(h)));
}
} // namespace

TypeId
ForestG2gLoss::GetTypeId()
{
    static TypeId tid =
        TypeId("ns3::wsnenergy::ForestG2gLoss")
            .SetParent<PropagationLossModel>()
            .SetGroupName("WsnEnergy")
            .AddConstructor<ForestG2gLoss>()
            .AddAttribute("Pl0Db",
                          "Mean loss at 1 m, dB (forest maps: Azevedo VD 1.5 plus 10 dB installation loss)",
                          DoubleValue(47.31),
                          MakeDoubleAccessor(&ForestG2gLoss::m_pl0),
                          MakeDoubleChecker<double>())
            .AddAttribute("Exponent",
                          "Path-loss exponent",
                          DoubleValue(2.6126),
                          MakeDoubleAccessor(&ForestG2gLoss::m_exp),
                          MakeDoubleChecker<double>())
            .AddAttribute("SigmaDb",
                          "Static log-normal shadowing per node pair, dB",
                          DoubleValue(4.4),
                          MakeDoubleAccessor(&ForestG2gLoss::m_sigma),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("CoherenceS",
                          "Fading block, s",
                          DoubleValue(0.1),
                          MakeDoubleAccessor(&ForestG2gLoss::m_coherence),
                          MakeDoubleChecker<double>(1e-6))
            .AddAttribute("RicianK",
                          "Rician K factor of the fading (0: Rayleigh)",
                          DoubleValue(0.0),
                          MakeDoubleAccessor(&ForestG2gLoss::m_ricianK),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("Seed",
                          "Seed of the shadowing and fading hashes",
                          UintegerValue(1),
                          MakeUintegerAccessor(&ForestG2gLoss::m_seed),
                          MakeUintegerChecker<uint64_t>());
    return tid;
}

ForestG2gLoss::ForestG2gLoss()
{
}

void
ForestG2gLoss::SetNodeId(Ptr<const MobilityModel> m, uint32_t id)
{
    m_id[PeekPointer(m)] = id;
}

double
ForestG2gLoss::MeanLossDb(double d) const
{
    return m_pl0 + 10 * m_exp * std::log10(std::max(d, 1.0));
}

double
ForestG2gLoss::DoCalcRxPower(double txPowerDbm, Ptr<MobilityModel> a, Ptr<MobilityModel> b) const
{
    const uint32_t ia = m_id.at(PeekPointer(a));
    const uint32_t ib = m_id.at(PeekPointer(b));
    const uint64_t key =
        Mix(Mix(m_seed) ^ ((uint64_t)std::min(ia, ib) << 32 | (uint64_t)std::max(ia, ib)));
    const double shadowDb = m_sigma * Normal(Mix(key ^ 1));
    const double phase = Unit(Mix(key ^ 2)) * m_coherence;
    const int64_t blk = (int64_t)std::floor((Simulator::Now().GetSeconds() + phase) / m_coherence);
    const uint64_t h = Mix(key ^ Mix((uint64_t)blk + 3));
    const double k = m_ricianK;
    const double i = std::sqrt(k / (k + 1)) + std::sqrt(0.5 / (k + 1)) * Normal(h);
    const double q = std::sqrt(0.5 / (k + 1)) * Normal(Mix(h ^ 0x5bd1e9955bd1e995ULL));
    const double fadeDb = 10 * std::log10(i * i + q * q);
    return txPowerDbm - MeanLossDb(a->GetDistanceFrom(b)) - shadowDb + fadeDb;
}

int64_t
ForestG2gLoss::DoAssignStreams(int64_t)
{
    return 0;
}

} // namespace wsnenergy
} // namespace ns3
