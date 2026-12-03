#include "component-energy-model.h"

#include "ns3/abort.h"
#include "ns3/simulator.h"

#include <algorithm>

namespace ns3
{
namespace wsnenergy
{

NS_OBJECT_ENSURE_REGISTERED(ComponentEnergyModel);

TypeId
ComponentEnergyModel::GetTypeId()
{
    static TypeId tid = TypeId("ns3::wsnenergy::ComponentEnergyModel")
                            .SetParent<energy::DeviceEnergyModel>()
                            .SetGroupName("WsnEnergy")
                            .AddConstructor<ComponentEnergyModel>();
    return tid;
}

ComponentEnergyModel::ComponentEnergyModel()
{
    m_since = Simulator::Now();
}

int
ComponentEnergyModel::AddState(const std::string& name, double watts)
{
    Settle();
    m_names.push_back(name);
    m_watts.push_back(watts);
    m_time.push_back(0);
    m_energy.push_back(0);
    return (int)m_names.size() - 1;
}

void
ComponentEnergyModel::Settle() const
{
    const Time now = Simulator::Now();
    const double dt = (now - m_since).GetSeconds();
    if (dt > 0 && !m_watts.empty())
    {
        m_time[m_state] += dt;
        m_energy[m_state] += dt * m_watts[m_state];
    }
    m_since = now;
}

void
ComponentEnergyModel::ChangeState(int newState)
{
    NS_ABORT_MSG_IF(newState < 0 || newState >= (int)m_names.size(), "no such state");
    if (newState == m_state)
    {
        return;
    }
    Settle();
    if (m_source)
    {
        m_source->UpdateEnergySource(); // charge the elapsed time at the old power before switching
    }
    m_state = newState;
}

void
ComponentEnergyModel::Pulse(int state, Time duration)
{
    if (duration <= Time(0))
    {
        return;
    }
    ++m_pulses;
    const Time end = Simulator::Now() + duration;
    if (m_state != 0 && m_end.IsPending())
    {
        if (m_watts[state] > m_watts[m_state])
        {
            ChangeState(state);
        }
        if (end > m_pulseEnd)
        {
            m_end.Cancel();
            m_pulseEnd = end;
            m_end = Simulator::Schedule(duration, &ComponentEnergyModel::EndPulse, this);
        }
        return;
    }
    ChangeState(state);
    m_pulseEnd = end;
    m_end = Simulator::Schedule(duration, &ComponentEnergyModel::EndPulse, this);
}

void
ComponentEnergyModel::EndPulse()
{
    ChangeState(0);
}

void
ComponentEnergyModel::Reset()
{
    Settle();
    std::fill(m_time.begin(), m_time.end(), 0.0);
    std::fill(m_energy.begin(), m_energy.end(), 0.0);
    m_pulses = 0;
}

void
ComponentEnergyModel::SetEnergySource(Ptr<energy::EnergySource> source)
{
    m_source = source;
}

double
ComponentEnergyModel::GetTotalEnergyConsumption() const
{
    Settle();
    double e = 0;
    for (double x : m_energy)
    {
        e += x;
    }
    return e;
}

void
ComponentEnergyModel::HandleEnergyDepletion()
{
}

void
ComponentEnergyModel::HandleEnergyRecharged()
{
}

void
ComponentEnergyModel::HandleEnergyChanged()
{
}

size_t
ComponentEnergyModel::GetNStates() const
{
    return m_names.size();
}

const std::string&
ComponentEnergyModel::GetStateName(int state) const
{
    return m_names.at(state);
}

double
ComponentEnergyModel::GetTime(int state) const
{
    Settle();
    return m_time.at(state);
}

double
ComponentEnergyModel::GetEnergy(int state) const
{
    Settle();
    return m_energy.at(state);
}

uint64_t
ComponentEnergyModel::GetPulses() const
{
    return m_pulses;
}

double
ComponentEnergyModel::DoGetCurrentA() const
{
    if (m_watts.empty())
    {
        return 0;
    }
    return m_watts[m_state] / (m_source ? m_source->GetSupplyVoltage() : 3.0);
}

} // namespace wsnenergy
} // namespace ns3
