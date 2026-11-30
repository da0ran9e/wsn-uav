"""Two numbers for paper/j1/P0-INSIGHTS-vi.md (chatlog item 445), from the models of paper/j1/analysis/p0_mech.py.
    python3 logs/2026-11-30_1235-p0-mech/extra.py DEPLOY_DIR
1. For R = 100 m and N = 7 colours: the largest transmit power that keeps a co-channel frame below the noise floor at D - R, and
   the 90 % link range at that power (Rayleigh, no shadowing), per G2G model.
2. Gateway nodes of the k8 mission (2 or 3 radios): busy time (TX + RX) of all their radios over the River duration of their
   cluster; a share above 1 cannot fit on one radio even with perfect switching."""
import glob, math, sys
import numpy as np
sys.argv, D = sys.argv[:1] + ["reuse"], sys.argv[1]
src = open("paper/j1/analysis/p0_mech.py").read().split("\nap = argparse.ArgumentParser()")[0]
exec(src)
R, N = 100.0, 7
for name, (pl0, n, sg) in MODELS.items():
    pmax = NOISE + pl0 + 10 * n * math.log10(R * (math.sqrt(3 * N) - 1))
    d90 = 10 ** ((pmax - (SENS - 10 * math.log10(math.log(1 / 0.9))) - pl0) / (10 * n))
    print(f"{name}: P_tx <= {pmax:.1f} dBm, 90 % range there {d90:.0f} m")
busy = []
for f in sorted(glob.glob(f"{D}/r*-rf-energy.csv")):
    e = np.genfromtxt(f, delimiter=",", names=True)
    sim = float(np.genfromtxt(f.replace("-energy", "-runs"), delimiter=",", names=True)["simS"])
    g = e[e["radios"] > 1]
    busy += list((g["txS"] + g["rxS"]) / sim)
b = np.array(busy)
print(f"gateway nodes {len(b)}: busy/River median {np.median(b):.3f}, p90 {np.percentile(b, 90):.3f}, max {b.max():.3f}, "
      f"share > 0.5: {100 * (b > 0.5).mean():.1f} %, > 1: {100 * (b > 1).mean():.1f} %")
