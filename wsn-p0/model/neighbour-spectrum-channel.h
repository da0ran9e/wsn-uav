#ifndef WSN_P0_NEIGHBOUR_SPECTRUM_CHANNEL_H
#define WSN_P0_NEIGHBOUR_SPECTRUM_CHANNEL_H

#include "ns3/propagation-loss-model.h"
#include "ns3/spectrum-channel.h"

#include <functional>
#include <unordered_map>
#include <vector>

namespace ns3
{
namespace wsnp0
{

/**
 * A SpectrumChannel for a static network that hands a signal only to the PHYs in the transmitter's neighbour list, so a
 * transmission costs O(neighbours) instead of O(PHYs) as in SingleModelSpectrumChannel; with 5000 nodes that always listen
 * (CSMA/CA while the network builds itself) this is what makes a packet-level run of a whole map affordable. Otherwise it
 * does what SingleModelSpectrumChannel does: propagation loss model, MaxLossDb, propagation delay, one copy of the signal
 * per receiver.
 *
 * The lists are built once, by BuildNeighbours, from a static loss of each pair (path loss and static shadowing, no fading)
 * given by the caller: a PHY is a neighbour when that loss minus FadingMarginDb stays within MaxLossDb. A receiver left out
 * would have had the signal only with a fading gain above the margin (e^-10 for Rayleigh at 10 dB), and then only below
 * MaxLossDb, so it would have been dropped anyway in almost every case.
 */
class NeighbourSpectrumChannel : public SpectrumChannel
{
  public:
    static TypeId GetTypeId();
    NeighbourSpectrumChannel();

    void AddRx(Ptr<SpectrumPhy> phy) override;
    void RemoveRx(Ptr<SpectrumPhy> phy) override;
    void StartTx(Ptr<SpectrumSignalParameters> params) override;
    std::size_t GetNDevices() const override;
    Ptr<NetDevice> GetDevice(std::size_t i) const override;

    /**
     * Build the neighbour lists. pos: the position of each PHY added so far, in AddRx order; staticLossDb(i, j): loss of the
     * pair without fading; maxRangeM: no pair farther apart is tried (a bound that the static loss alone already implies).
     */
    void BuildNeighbours(const std::vector<std::pair<double, double>>& pos,
                         const std::function<double(uint32_t, uint32_t)>& staticLossDb,
                         double maxRangeM);
    /** Replace the propagation loss model (the neighbour lists stay): the ideal channel of cell building gives way to the
     * forest channel for the later stages. */
    void SetLossModel(Ptr<PropagationLossModel> m)
    {
        m_propagationLoss = m;
    }

    /** Mean neighbours per PHY. */
    double GetMeanNeighbours() const;
    /** Signal copies handed to receivers so far. */
    uint64_t GetDeliveries() const;

  private:
    void StartRx(Ptr<SpectrumSignalParameters> params, Ptr<SpectrumPhy> receiver);

    std::vector<Ptr<SpectrumPhy>> m_phys;
    std::unordered_map<const SpectrumPhy*, uint32_t> m_index;
    std::vector<std::vector<uint32_t>> m_nbrs;
    double m_fadingMarginDb;
    uint64_t m_deliveries{0};
};

} // namespace wsnp0
} // namespace ns3

#endif
