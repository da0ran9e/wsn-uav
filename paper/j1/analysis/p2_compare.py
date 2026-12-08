"""Paired comparison of the phase-2 policies over the missions of p2_verify.py (P2-DEV-vi.md mục 5).

    python3 p2_compare.py P2_CSV [--boot 2000]

Per policy: T* percentiles split by whether the target cell holds a record, the share found at the first verification, the share
needing a battery change. Against the proposed controller (plan): the share of missions where it is faster, slower or equal, and the
differences of the 50th and 90th percentiles of T* with a bootstrap 95 % interval over missions (a mission not found counts as
infinite).
"""
import argparse, csv

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.csv)))
    pols = list(dict.fromkeys(r["policy"] for r in rows))
    by = {p: sorted((r for r in rows if r["policy"] == p), key=lambda r: int(r["mission"])) for p in pols}
    T = {p: np.array([float(r["T"]) / 60 if r["found"] == "1" else np.inf for r in by[p]]) for p in pols}
    rec = np.array([int(r["target_recorded"]) for r in by["plan"]]) == 1
    print(f"missions {len(rec)}, target cell recorded {rec.mean():.3f}")
    for p in pols:
        x = T[p]
        first = np.mean([r["found"] == "1" and int(r["verifications"]) == 1 for r in by[p]])
        swap = np.mean([float(r["swaps"]) > 0 for r in by[p]])
        print(f"{p:16s} recorded P50 {np.percentile(x[rec], 50):6.1f} P90 {np.percentile(x[rec], 90):6.1f} | not recorded P50 "
              f"{np.percentile(x[~rec], 50):6.1f} P90 {np.percentile(x[~rec], 90):6.1f} found {np.isfinite(x[~rec]).mean():.3f} | "
              f"found at the first verification {first:.3f} | battery change {swap:.3f}")
    ok = [r for r in by["plan"] if r["found"] == "1"]
    no_swap = [float(r["T"]) / 60 for r in ok if float(r["swaps"]) == 0]
    with_swap = [float(r["T"]) / 60 for r in ok if float(r["swaps"]) > 0]
    print(f"plan: found without a battery change up to {max(no_swap):.1f} min; with one from {min(with_swap):.1f} min")
    rng = np.random.default_rng(0)
    B = rng.integers(0, len(rec), (a.boot, len(rec)))
    for p in pols:
        if p == "plan":
            continue
        x, y = T["plan"], T[p]
        faster, slower = np.mean(x < y - 1e-9), np.mean(x > y + 1e-9)
        out = []
        for q in (50, 90):
            d = np.percentile(x, q) - np.percentile(y, q)
            v = np.sort(np.percentile(x[B], q, axis=1) - np.percentile(y[B], q, axis=1))
            out.append(f"P{q} {d:+.2f} [{v[int(0.025 * a.boot)]:+.2f}, {v[int(0.975 * a.boot) - 1]:+.2f}]")
        print(f"plan vs {p:16s} faster {faster:.3f} slower {slower:.3f} equal {1 - faster - slower:.3f}; " + "; ".join(out))


if __name__ == "__main__":
    main()
