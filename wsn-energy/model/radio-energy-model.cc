#include "radio-energy-model.h"

#include "ns3/double.h"
#include "ns3/simulator.h"

namespace ns3
{
namespace wsnenergy
{

NS_OBJECT_ENSURE_REGISTERED(RadioEnergyModel);

TypeId
RadioEnergyModel::GetTypeId()
{
    static TypeId tid =
        TypeId("ns3::wsnenergy::RadioEnergyModel")
            .SetParent<energy::DeviceEnergyModel>()
            .SetGroupName("WsnEnergy")
            .AddConstructor<RadioEnergyModel>()
            .AddAttribute("OffA",
                          "Current with the transceiver off, A (the SoC floor is the MCU model's)",
                          DoubleValue(0.0),
                          MakeDoubleAccessor(&RadioEnergyModel::m_offA),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("StartupA",
                          "Current while the synthesizer starts before RX_ON, A",
                          DoubleValue(6.9e-3),
                          MakeDoubleAccessor(&RadioEnergyModel::m_startupA),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("ListenA",
                          "Current in RX_ON with no frame, A (CC2652P 6.9 mA)",
                          DoubleValue(6.9e-3),
                          MakeDoubleAccessor(&RadioEnergyModel::m_listenA),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("ReceiveA",
                          "Current in BUSY_RX, A (CC2652P 6.9 mA)",
                          DoubleValue(6.9e-3),
                          MakeDoubleAccessor(&RadioEnergyModel::m_receiveA),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("TxIdleA",
                          "Current in TX_ON with nothing on the air, A",
                          DoubleValue(6.9e-3),
                          MakeDoubleAccessor(&RadioEnergyModel::m_txIdleA),
                          MakeDoubleChecker<double>(0))
            .AddAttribute("TransmitA",
                          "Current in BUSY_TX, A (CC2652P 22 mA at +10 dBm)",
                          DoubleValue(22e-3),
                          MakeDoubleAccessor(&RadioEnergyModel::m_transmitA),
                          MakeDoubleChecker<double>(0));
    return tid;
}

RadioEnergyModel::RadioEnergyModel()
{
    m_since = Simulator::Now();
}

void
RadioEnergyModel::Attach(Ptr<lrwpan::LrWpanPhy> phy)
{
    phy->TraceConnectWithoutContext(
        "TrxStateValue",
        Callback<void, lrwpan::PhyEnumeration, lrwpan::PhyEnumeration>(
            [this](lrwpan::PhyEnumeration, lrwpan::PhyEnumeration to) { OnTrx(to); }));
}

void
RadioEnergyModel::OnTrx(lrwpan::PhyEnumeration to)
{
    switch (to)
    {
    case lrwpan::IEEE_802_15_4_PHY_TRX_OFF:
    case lrwpan::IEEE_802_15_4_PHY_FORCE_TRX_OFF:
        ChangeState(OFF);
        break;
    case lrwpan::IEEE_802_15_4_PHY_RX_ON:
        ChangeState(LISTEN);
        break;
    case lrwpan::IEEE_802_15_4_PHY_BUSY_RX:
        ChangeState(RECEIVE);
        break;
    case lrwpan::IEEE_802_15_4_PHY_TX_ON:
        ChangeState(TXIDLE);
        break;
    case lrwpan::IEEE_802_15_4_PHY_BUSY_TX:
        ChangeState(TRANSMIT);
        break;
    default:
        break;
    }
}

void
RadioEnergyModel::Starting()
{
    if (m_state == OFF)
    {
        ChangeState(STARTUP);
    }
}

void
RadioEnergyModel::Settle() const
{
    const Time now = Simulator::Now();
    const double dt = (now - m_since).GetSeconds();
    if (dt > 0)
    {
        m_time[m_state] += dt;
        m_energy[m_state] += dt * CurrentOf(m_state) * (m_source ? m_source->GetSupplyVoltage() : 3.0);
    }
    m_since = now;
}

void
RadioEnergyModel::ChangeState(int newState)
{
    if (newState == m_state)
    {
        return;
    }
    Settle();
    if (m_source)
    {
        m_source->UpdateEnergySource(); // charge the elapsed time at the old current before switching
    }
    if (m_state == OFF)
    {
        ++m_wakeups;
    }
    m_state = newState;
}

void
RadioEnergyModel::Reset()
{
    Settle();
    for (int s = 0; s < N_STATES; ++s)
    {
        m_time[s] = 0;
        m_energy[s] = 0;
    }
    m_wakeups = 0;
}

void
RadioEnergyModel::SetEnergySource(Ptr<energy::EnergySource> source)
{
    m_source = source;
}

double
RadioEnergyModel::GetTotalEnergyConsumption() const
{
    Settle();
    double e = 0;
    for (int s = 0; s < N_STATES; ++s)
    {
        e += m_energy[s];
    }
    return e;
}

void
RadioEnergyModel::HandleEnergyDepletion()
{
}

void
RadioEnergyModel::HandleEnergyRecharged()
{
}

void
RadioEnergyModel::HandleEnergyChanged()
{
}

int
RadioEnergyModel::GetState() const
{
    return m_state;
}

double
RadioEnergyModel::GetTime(int state) const
{
    Settle();
    return m_time[state];
}

double
RadioEnergyModel::GetEnergy(int state) const
{
    Settle();
    return m_energy[state];
}

uint64_t
RadioEnergyModel::GetWakeups() const
{
    return m_wakeups;
}

const char*
RadioEnergyModel::StateName(int state)
{
    static const char* names[N_STATES] = {"off", "startup", "listen", "receive", "txidle", "transmit"};
    return names[state];
}

double
RadioEnergyModel::CurrentOf(int state) const
{
    switch (state)
    {
    case STARTUP:
        return m_startupA;
    case LISTEN:
        return m_listenA;
    case RECEIVE:
        return m_receiveA;
    case TXIDLE:
        return m_txIdleA;
    case TRANSMIT:
        return m_transmitA;
    default:
        return m_offA;
    }
}

double
RadioEnergyModel::DoGetCurrentA() const
{
    return CurrentOf(m_state);
}

} // namespace wsnenergy
} // namespace ns3
