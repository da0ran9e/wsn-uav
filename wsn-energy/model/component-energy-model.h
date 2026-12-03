#ifndef WSN_ENERGY_COMPONENT_ENERGY_MODEL_H
#define WSN_ENERGY_COMPONENT_ENERGY_MODEL_H

#include "ns3/device-energy-model.h"
#include "ns3/energy-source.h"
#include "ns3/event-id.h"
#include "ns3/nstime.h"

#include <string>
#include <vector>

namespace ns3
{
namespace wsnenergy
{

/**
 * A device part with named states and the power drawn from the battery in each (W, already divided by the efficiency of
 * the part's supply), an ns-3 DeviceEnergyModel driven by the application: the SoC's MCU, the camera with its AI chip, the
 * LoRa radio, the storage card, the board's always-on floor. A part sits in its base state and leaves it for pulses: Pulse()
 * puts it in a state for a time, and a pulse that comes while another runs extends it (the part stays in the more
 * power-hungry of the two states). More detail later means more states, or a subclass driven by a finer state machine.
 */
class ComponentEnergyModel : public energy::DeviceEnergyModel
{
  public:
    static TypeId GetTypeId();
    ComponentEnergyModel();

    /** Add a state drawing `watts` from the battery; returns its index. The first state added is the base. */
    int AddState(const std::string& name, double watts);
    /** Busy in `state` for `duration` from now, then back to the base state. */
    void Pulse(int state, Time duration);
    /** Zero the time and energy counted so far (the state is kept). */
    void Reset();

    void SetEnergySource(Ptr<energy::EnergySource> source) override;
    double GetTotalEnergyConsumption() const override;
    void ChangeState(int newState) override;
    void HandleEnergyDepletion() override;
    void HandleEnergyRecharged() override;
    void HandleEnergyChanged() override;

    size_t GetNStates() const;
    const std::string& GetStateName(int state) const;
    double GetTime(int state) const;
    double GetEnergy(int state) const;
    uint64_t GetPulses() const;

  private:
    double DoGetCurrentA() const override;
    void Settle() const;
    void EndPulse();

    Ptr<energy::EnergySource> m_source;
    std::vector<std::string> m_names;
    std::vector<double> m_watts;
    int m_state = 0;
    Time m_pulseEnd;
    EventId m_end;
    mutable Time m_since;
    mutable std::vector<double> m_time;
    mutable std::vector<double> m_energy;
    uint64_t m_pulses = 0;
};

} // namespace wsnenergy
} // namespace ns3

#endif
