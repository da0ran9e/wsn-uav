#ifndef WSN_ENERGY_RADIO_ENERGY_MODEL_H
#define WSN_ENERGY_RADIO_ENERGY_MODEL_H

#include "ns3/device-energy-model.h"
#include "ns3/energy-source.h"
#include "ns3/lr-wpan-phy.h"
#include "ns3/nstime.h"

namespace ns3
{
namespace wsnenergy
{

/**
 * Battery current of an IEEE 802.15.4 radio by transceiver state, an ns-3 DeviceEnergyModel fed by the TrxStateValue trace
 * source of an lr-wpan PHY. Default currents: TI CC2652P at VDDS 3.0 V (datasheet SWRS195C section 7.6): receive 6.9 mA,
 * transmit 22 mA at +10 dBm (10 dBm PA configuration). TX_ON with nothing on the air is charged at the receive current
 * (synthesizer on, PA idle). TRX_OFF draws nothing here: the SoC's standby floor belongs to its MCU model.
 *
 * Start-up: lr-wpan goes from TRX_OFF to RX_ON after aTurnaroundTime (192 us) spent in TRX_OFF, so the synthesizer start
 * would cost nothing; a MAC that asks for RX_ON from TRX_OFF calls Starting() first, and the model charges the STARTUP
 * state (receive current by default) until the PHY reports the new state. (TRX_OFF -> TX_ON is immediate in lr-wpan; a MAC
 * that turns the transmitter on before the frame gets that time charged as TX_ON.)
 */
class RadioEnergyModel : public energy::DeviceEnergyModel
{
  public:
    enum State : int
    {
        OFF = 0,
        STARTUP,
        LISTEN,
        RECEIVE,
        TXIDLE,
        TRANSMIT,
        N_STATES
    };

    static TypeId GetTypeId();
    RadioEnergyModel();

    /** Follow this PHY's transceiver state. */
    void Attach(Ptr<lrwpan::LrWpanPhy> phy);
    /** The MAC is about to ask for RX_ON with the transceiver off. */
    void Starting();
    /** Zero the time and energy counted so far (the state is kept). */
    void Reset();

    void SetEnergySource(Ptr<energy::EnergySource> source) override;
    double GetTotalEnergyConsumption() const override;
    void ChangeState(int newState) override;
    void HandleEnergyDepletion() override;
    void HandleEnergyRecharged() override;
    void HandleEnergyChanged() override;

    int GetState() const;
    /** Time in a state since the last Reset(), s. */
    double GetTime(int state) const;
    /** Energy in a state since the last Reset(), J. */
    double GetEnergy(int state) const;
    /** Times the radio left OFF since the last Reset(). */
    uint64_t GetWakeups() const;
    static const char* StateName(int state);

  private:
    double DoGetCurrentA() const override;
    double CurrentOf(int state) const;
    void Settle() const;
    void OnTrx(lrwpan::PhyEnumeration to);

    Ptr<energy::EnergySource> m_source;
    double m_offA;
    double m_startupA;
    double m_listenA;
    double m_receiveA;
    double m_txIdleA;
    double m_transmitA;
    int m_state = OFF;
    mutable Time m_since;
    mutable double m_time[N_STATES] = {};
    mutable double m_energy[N_STATES] = {};
    uint64_t m_wakeups = 0;
};

} // namespace wsnenergy
} // namespace ns3

#endif
