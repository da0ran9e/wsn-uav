#ifndef WSN_ENERGY_ON_LIST_SPECTRUM_CHANNEL_H
#define WSN_ENERGY_ON_LIST_SPECTRUM_CHANNEL_H

#include "ns3/lr-wpan-phy.h"
#include "ns3/spectrum-channel.h"

#include <unordered_map>
#include <vector>

namespace ns3
{
namespace wsnenergy
{

/**
 * A SpectrumChannel for lr-wpan PHYs that delivers a signal only to the PHYs listening (RX_ON or BUSY_RX) on the signal's
 * channel when it starts. It keeps one list of listening PHYs per channel, updated from each PHY's TrxStateValue trace
 * source, so a transmission costs O(listeners) instead of O(PHYs) as in SingleModelSpectrumChannel, which matters with
 * 20 000 PHYs that are off 99.9 % of the time. Otherwise it does what SingleModelSpectrumChannel does: propagation loss
 * model, MaxLossDb, propagation delay, one copy of the signal per receiver.
 *
 * What it leaves out: a receiver that turns on after a frame began does not see that frame, neither to receive it nor as
 * interference. In a slotted network every slot starts at the same time everywhere and a receiver turns on before any
 * frame of its slot starts, so this only misses a frame of another link that is still on the air when a receiver turns on
 * later in the same slot (for an ACK); the schedule keeps such links apart.
 */
class OnListSpectrumChannel : public SpectrumChannel
{
  public:
    static TypeId GetTypeId();
    OnListSpectrumChannel();

    void AddRx(Ptr<SpectrumPhy> phy) override;
    void RemoveRx(Ptr<SpectrumPhy> phy) override;
    void StartTx(Ptr<SpectrumSignalParameters> params) override;
    std::size_t GetNDevices() const override;
    Ptr<NetDevice> GetDevice(std::size_t i) const override;

    /** Signal copies handed to receivers so far. */
    uint64_t GetDeliveries() const;

  private:
    struct Entry
    {
        Ptr<lrwpan::LrWpanPhy> phy;
        int list = -1; // channel whose list holds it, -1 if none
        size_t pos = 0;
    };

    void OnTrx(uint32_t idx, lrwpan::PhyEnumeration to);
    void Remove(uint32_t idx);
    void StartRx(Ptr<SpectrumSignalParameters> params, Ptr<SpectrumPhy> receiver);

    std::vector<Entry> m_phys;
    std::unordered_map<const SpectrumPhy*, uint32_t> m_index;
    std::vector<std::vector<uint32_t>> m_on; // channel number -> listening PHYs
    uint64_t m_deliveries = 0;
};

} // namespace wsnenergy
} // namespace ns3

#endif
