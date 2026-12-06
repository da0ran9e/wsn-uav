"""Chatlog 473: time of every set cover p0_aicells.py solves at H = 5 (plain and the 7 with raised costs) on the 12 maps x 5 seeds of
compare.py; if none with raised costs takes over 60 s, the cut at 60 s added after compare.py changes none of its results.
Usage: python3 cover_times.py FOREST"""
import sys, time
from multiprocessing import Pool

import numpy as np

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
import p0_aicells as P1  # noqa: E402
from p0_ch import load  # noqa: E402

F = sys.argv[1]
MAPS = [f"pl-{s}-{r}-disc" for r in (816, 400, 200, 100) for s in ("kego", "algonquin", "bausau")]


def run(task):
    seed, m = task
    summ, info, cells, adj, cand, _ = load(f"{F}/c467ch-s{seed}", m)
    ball, parts = P1.balls(cells, adj, 5), P1.pieces(cells, adj)
    out = []
    for k in range(8):
        t = time.time()
        for p in parts:
            s, st = P1.cover(p, ball, 300.0, np.random.default_rng(k) if k else None)
        out.append(round(time.time() - t, 1))
    return seed, m, out


if __name__ == "__main__":
    worst = 0
    with Pool(3) as pool:
        for seed, m, out in pool.imap_unordered(run, [(s, m) for s in range(1, 6) for m in MAPS]):
            worst = max(worst, max(out[1:]))
            if max(out) > 10:
                print(seed, m, out, flush=True)
    print("longest cover with raised costs:", worst, "s")
