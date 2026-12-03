"""Yearly energy and battery life of every device from the full energy model (paper/j1/ENERGY-MODEL-vi.md, chatlog 452).

    python3 energy_year.py PLAN_CSV SIM_DEVICES_CSV SIM_SUMMARY OUT_PREFIX [--params energy_params.yaml]

PLAN_CSV the <map>-plan.csv of p0_tsch.py (level 0 on the plan: the expectation of background operation per year);
SIM_DEVICES_CSV and SIM_SUMMARY the output of wsn-energy-bg on the same plan (level 1: background operation simulated for
`seconds`, scaled to a year). Level 1 takes from ns-3 the parts the simulation adds something to, the radio and the MCU
(real slot timing, losses, retransmissions, missed beacons, queues); the event-driven parts (board floor, vision, LoRa,
storage) are rates times energies, and an hour holds too few events per device (a camera sees about three), so their
yearly value is the expectation at both levels and the simulated hour only checks the sums (OUT_PREFIX-compare.csv).
Both levels get the same yearly additions: `setups_per_year` phase-0 setups (`probe_s`
awake at the receive current, beacons left out) and `missions_per_year` missions (energy per role from M2 policy C, an
urban result until phase 1 runs on the forest maps); battery self-discharge counts against the usable energy.
Writes OUT_PREFIX-devices.csv (every device, both levels, by part, life in years), OUT_PREFIX-roles.csv (median, p90 and
max by role and camera, both levels) and OUT_PREFIX-compare.csv (level 1 over level 0 by part), and prints a summary.
"""
import argparse, csv, os

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
YEAR = 365 * 86400.0
PARTS = ["radio", "soc", "board", "vision", "lora", "store"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("sim"); ap.add_argument("summary"); ap.add_argument("out")
    ap.add_argument("--params", default=f"{HERE}/energy_params.yaml")
    A = ap.parse_args()
    P = {s: {k: v["value"] for k, v in d.items()} for s, d in yaml.safe_load(open(A.params)).items()}
    Y, B, R = P["year"], P["battery"], P["radio"]
    seconds = float(dict(l.split() for l in open(A.summary) if l.strip())["seconds"])
    plan = list(csv.DictReader(open(A.plan)))
    sim = list(csv.DictReader(open(A.sim)))
    assert len(plan) == len(sim) and all(p["id"] == s["id"] for p, s in zip(plan, sim))
    N = len(plan)
    role = np.array([p["role"] for p in plan])
    cam = np.array([p["camera"] == "1" for p in plan])
    L0 = {k: np.array([float(p[f"{k}_J"]) for p in plan]) for k in PARTS}
    raw = {k: np.array([float(s[f"{k}_J"]) for s in sim]) * YEAR / seconds for k in PARTS}   # the simulated hour, scaled
    L1 = {k: (raw[k] if k in ("radio", "soc") else L0[k]) for k in PARTS}
    setup = np.full(N, Y["setups_per_year"] * Y["probe_s"] * R["i_rx_A"] * B["voltage_V"])
    per = {"CL": Y["mission_CL_J"], "AI": Y["mission_CL_J"], "CH": Y["mission_CL_J"], "gateway": Y["mission_gateway_J"],
           "other": Y["mission_other_J"]}
    mission = np.array([Y["missions_per_year"] * per[r] for r in role])
    for L in (L0, L1):
        L["setup"], L["mission"] = setup, mission
        L["total"] = sum(L[k] for k in PARTS + ["setup", "mission"])
        L["life"] = B["usable_J"] / (L["total"] + B["self_discharge_per_year"] * B["usable_J"])
    keys = PARTS + ["setup", "mission", "total", "life"]
    with open(f"{A.out}-devices.csv", "w") as f:
        f.write("id,role,camera," + ",".join(f"L0_{k}" for k in keys) + "," + ",".join(f"L1_{k}" for k in keys) + "\n")
        for j in range(N):
            f.write(f"{j},{role[j]},{int(cam[j])}," + ",".join(f"{L0[k][j]:.3f}" for k in keys) + "," +
                    ",".join(f"{L1[k][j]:.3f}" for k in keys) + "\n")
    rows = []
    for r in ["other", "gateway", "CL", "CH", "AI", "all"]:
        for c in (False, True):
            m = (role == r if r != "all" else np.ones(N, bool)) & (cam == c)
            if not m.any():
                continue
            for lv, L in (("L0", L0), ("L1", L1)):
                j = np.flatnonzero(m)[np.argmax(L["total"][m])]
                rows.append(dict(role=r, camera=int(c), level=lv, devices=int(m.sum()),
                                 **{f"median_{k}": float(np.median(L[k][m])) for k in keys},
                                 p90_total=float(np.percentile(L["total"][m], 90)), max_total=float(L["total"][m].max()),
                                 min_life=float(L["life"][m].min()),
                                 **{f"maxdev_{k}": float(L[k][j]) for k in PARTS + ["setup", "mission"]}))
    with open(f"{A.out}-roles.csv", "w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(f"{A.out}-compare.csv", "w") as f:
        f.write("part,sum_L0_kJ,sum_L1_kJ,ratio_of_sums,median_ratio,p5_ratio,p95_ratio\n")
        raw["total"], base = sum(raw[k] for k in PARTS), sum(L0[k] for k in PARTS)
        for k in PARTS + ["total"]:
            b = L0[k] if k != "total" else base
            m = b > 0
            rr = raw[k][m] / b[m] if m.any() else np.array([np.nan])
            f.write(f"{k},{b.sum() / 1e3:.2f},{raw[k].sum() / 1e3:.2f},{raw[k].sum() / max(b.sum(), 1e-12):.4f},"
                    f"{np.median(rr):.4f},{np.percentile(rr, 5):.4f},{np.percentile(rr, 95):.4f}\n")
            print(f"{k:7s} L0 {b.sum() / 1e3:9.1f} kJ/yr  ns-3 {raw[k].sum() / 1e3:9.1f}  ratio {raw[k].sum() / max(b.sum(), 1e-12):.3f}"
                  f"  per device median {np.median(rr):.3f} (p5 {np.percentile(rr, 5):.3f}, p95 {np.percentile(rr, 95):.3f})")
    for r in rows:
        if r["level"] == "L1":
            print(f"{r['role']:8s} cam {r['camera']} n {r['devices']:6d}  median {r['median_total']:8.0f} J/yr "
                  f"(radio {r['median_radio']:6.0f}, vision {r['median_vision']:6.0f})  max {r['max_total']:8.0f}  "
                  f"life median {r['median_life']:6.1f} yr, min {r['min_life']:5.1f} yr")


if __name__ == "__main__":
    main()
