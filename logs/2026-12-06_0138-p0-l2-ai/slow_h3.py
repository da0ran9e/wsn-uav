"""Chatlog 473: the one case of cases_l2.py that ran over 600 s (Bàu Sấu 816/km², H = 3, seed 1). First the time of each set cover:
the plain one (step 2 of p0_aicells.py) and those with raised costs (step 4), the latter now cut at 60 s; then the whole case again
with the checks of cases_l2.py (4 starts). Usage: python3 slow_h3.py FOREST"""
import sys, time

import numpy as np

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis", "/home/user/wsn-uav/logs/2026-12-06_0138-p0-l2-ai"]
sys.argv = [sys.argv[0], sys.argv[1], "/dev/null"]
import p0_aicells as P1  # noqa: E402
from cases_l2 import check  # noqa: E402
from p0_ch import load  # noqa: E402

F = sys.argv[1]
m, H = "pl-bausau-816-disc", 3
C = f"{F}/c467ch-s1"
summ, info, cells, adj, cand, _ = load(C, m)
R, n = summ["R"], {c: int(info[c]["nodes"]) for c in cells}
ball, parts = P1.balls(cells, adj, H), P1.pieces(cells, adj)
for k in range(4):
    t = time.time()
    s, st = P1.cover(parts[0], ball, 300.0 if k == 0 else 60.0, np.random.default_rng(k) if k else None)
    print(f"cover, start {k}: {time.time() - t:.1f} s, status {st}, AI cells {len(s) if s else None}", flush=True)
t = time.time()
r = check(cells, adj, n, H, R, (C, m, info), limit=1800)
print({k: v for k, v in r.items()}, f"{time.time() - t:.1f} s", flush=True)
