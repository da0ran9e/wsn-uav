"""Ground-to-ground channel of the forest maps of J1 and the cell radius it implies (chatlog items 444-447).

    python3 uav-l2/tools/g2g_forest.py [--vd 1,1.5,2,3] [--dl 0,5,10,15] [--rho 816,400,280] [--nmin 21]

Channel: log-distance from 1 m, static log-normal shadowing per node pair, Rayleigh blocks (the form river-bin already uses), with the
parameters of Azevedo and Santos 2011 at 2.414 GHz (research_notes/literature/papers/azevedo2011-forest.md, eqs. (10)-(15)):
n = x_n1 VD + x_n2, PL(1 m) = x_PL1 VD + 40.1 dB, sigma = 4.4 dB, for vegetation density VD (trees per m^2 times mean trunk
diameter in cm) and fitting distance d_m (100 m here). The paper's antennas stood 3 m high; devices mounted lower, with on-board
antennas, lose more: GreenOrbs (TelosB, 0 dBm, RSSI about -90 dBm at 50 m) and Ding et al. 2016 (Sensors 16(7):987; TelosB with 3 dBi
antennas 1.2 m high, P = -50.8 - 22.8 log10 d dBm up to 28 m at 0 dBm) sit 8-13 dB above the model, hence an installation loss DL
added to PL(1 m) (default 10 dB).
Cell radius, uniform over a map (chatlog 445): R = max(R_L, R_rho). R_L is the ground node's reliable range, the distance at which one
frame gets through with probability 0.9 under Rayleigh fading at the mean path loss (+10 dBm, sensitivity -100 dBm, the CC2652P
configuration of paper/j1/SIM-G2G-RADIO-vi.md). R_rho = sqrt(2 n_min / (3 sqrt(3) rho)) is the radius at which a cell holds n_min
devices on average at density rho. Printed with each R: the mean power of a frame from the first tier of co-channel cells (N = 7
colours, D = R sqrt(21)) at a cell edge, against the noise floor (-106 dBm: -111 dBm thermal in 2 MHz plus a 5 dB noise figure).
"""
import argparse, math

P_TX, SENS, NOISE = 10.0, -100.0, -106.0   # dBm
DM = 100.0                                 # Azevedo's fitting distance d_m, m


def azevedo(vd, dm=DM):
    """(PL at 1 m dB, exponent, sigma dB) at 2.414 GHz, eqs. (10)-(15); d_m below 60 m is taken as 60 m."""
    dm = max(dm, 60.0)
    n = 0.042 * (dm - 40) ** 0.47 * vd + 0.284 * (dm - 40) ** -0.11 + 2
    return (-0.026 * dm + 0.74) * vd + 40.1, n, 4.4


def channel(vd, dl, dm=DM):
    """The river-bin G2G parameters (PL at 1 m with the installation loss, exponent, sigma)."""
    pl0, n, sg = azevedo(vd, dm)
    return pl0 + dl, n, sg


def link_range(pl0, n, p=0.9, ptx=P_TX):
    """Distance at which one frame gets through with probability p under Rayleigh fading at the mean path loss."""
    return 10 ** ((ptx - (SENS - 10 * math.log10(math.log(1 / p))) - pl0) / (10 * n))


def d_floor(pl0, n, ptx=P_TX):
    """Distance at which a frame's mean power falls to the noise floor (gateway pairs on one channel stay this far apart)."""
    return 10 ** ((ptx - NOISE - pl0) / (10 * n))


def r_density(rho_km2, nmin):
    return math.sqrt(2 * nmin / (3 * math.sqrt(3) * rho_km2 / 1e6))


def radius(vd, dl, rho_km2, nmin=21, step=5.0):
    """R = max(R_L, R_rho) rounded to the nearest step, and both terms."""
    pl0, n, _ = channel(vd, dl)
    rl, rr = link_range(pl0, n), r_density(rho_km2, nmin)
    return step * round(max(rl, rr) / step), rl, rr


def cochannel_dbm(R, vd, dl, colours=7, ptx=P_TX):
    pl0, n, _ = channel(vd, dl)
    return ptx - pl0 - 10 * n * math.log10(R * (math.sqrt(3 * colours) - 1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--vd", default="1,1.5,2,3"); ap.add_argument("--dl", default="0,5,10,15")
    ap.add_argument("--rho", default="816,400,280"); ap.add_argument("--nmin", type=int, default=21)
    a = ap.parse_args()
    rhos = [float(x) for x in a.rho.split(",")]
    print(f"| VD | DL (dB) | n | PL(1 m) + DL | R_L (90 %) | tầm 50 % | " + " | ".join(f"R ở {r:g}/km²" for r in rhos)
          + " | nhiễu cùng kênh ở biên, R đầu (dBm) |")
    print("|" + "---|" * (7 + len(rhos)))
    for vd in (float(x) for x in a.vd.split(",")):
        for dl in (float(x) for x in a.dl.split(",")):
            pl0, n, _ = channel(vd, dl)
            Rs = [radius(vd, dl, r, a.nmin)[0] for r in rhos]
            print(f"| {vd:g} | {dl:g} | {n:.2f} | {pl0:.1f} | {link_range(pl0, n):.0f} m | {link_range(pl0, n, 0.5):.0f} m | "
                  + " | ".join(f"{R:.0f} m" for R in Rs) + f" | {cochannel_dbm(Rs[0], vd, dl):.1f} |")
    print(f"\nR_rho with n_min = {a.nmin}: " + ", ".join(f"{r:g}/km² -> {r_density(r, a.nmin):.0f} m" for r in rhos))
