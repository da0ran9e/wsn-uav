#ifndef WSN_ENERGY_FOREST_G2G_LOSS_H
#define WSN_ENERGY_FOREST_G2G_LOSS_H

#include "ns3/propagation-loss-model.h"

#include <unordered_map>

namespace ns3
{
namespace wsnenergy
{

/**
 * Ground-to-ground channel of the forest maps (paper/j1/SIM-G2G-RADIO-vi.md, uav-l2/tools/g2g_forest.py): mean loss
 * Pl0 + 10 n log10(d) from 1 m, a static log-normal shadowing per node pair, and block fading (Rician K, Rayleigh when
 * K = 0) with a new block every CoherenceS. Every draw is a hash of (Seed, node pair, block), as PairG2gLoss in
 * uav-coop2/examples/coop2-river.cc: reciprocal, independent of what else is simulated, and nothing is stored per pair.
 */
class ForestG2gLoss : public PropagationLossModel
{
  public:
    static TypeId GetTypeId();
    ForestG2gLoss();

    /** The node id of a mobility model, the key of its pairs' draws. */
    void SetNodeId(Ptr<const MobilityModel> m, uint32_t id);
    /** Mean loss at distance d (m), dB. */
    double MeanLossDb(double d) const;

  private:
    double DoCalcRxPower(double txPowerDbm, Ptr<MobilityModel> a, Ptr<MobilityModel> b) const override;
    int64_t DoAssignStreams(int64_t stream) override;

    double m_pl0;
    double m_exp;
    double m_sigma;
    double m_coherence;
    double m_ricianK;
    uint64_t m_seed;
    std::unordered_map<const MobilityModel*, uint32_t> m_id;
};

} // namespace wsnenergy
} // namespace ns3

#endif
