"""Chatlog 466: small cases of the two algorithms on hand-made inputs, each with what should happen.
Usage: python3 unit_cases.py"""
import random, sys
import numpy as np
sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis", "/home/user/wsn-uav/uav-l2/tools"]
from p0_cells import elect, flood_lossy  # noqa: E402
from partition import partition  # noqa: E402

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"{'pass' if cond else 'FAIL'}  {name}  {detail}")


cap = np.array([0.3, 0.9, 0.2, 0.8])
J = [0, 1, 2, 3]
c = elect([0], np.zeros((1, 1)), cap, 0.1)[0]
check("cell of one node: it is the CL", c == 0)
M = np.zeros((2, 2)); M[0, 1] = M[1, 0] = 1.2
c = elect([0, 1], M, cap, 0.1)[0]
check("two linked nodes: the stronger is the CL", c == 1)
c, lo, E, pred, mean, full, pool = elect([0, 1], np.zeros((2, 2)), cap, 0.1)
check("two nodes without a usable link: split, CL by capability, nobody reaches the other", c == 1 and not full.any(), f"full={full.tolist()}")
M = np.zeros((3, 3)); M[0, 1] = M[1, 0] = M[1, 2] = M[2, 1] = 1.0
c = elect([0, 1, 2], M, np.array([0.9, 0.3, 0.9]), 0.1)[0]
check("line of three: the middle node is the only one near the middle, so it is CL despite lower capability", c == 1)
U = np.zeros((4, 4), bool)
for a, b in ((0, 1), (1, 2), (2, 3)):
    U[a, b] = U[b, a] = True
have, sent, fixed = flood_lossy(U.astype(float), U, np.ones(4, int), np.random.default_rng(1), 3)
check("line of four, perfect links: every node gets every advertisement, no repair", have.all() and fixed == 0, f"sent={sent}")
Pm = U.astype(float); Pm[1, 2] = Pm[2, 1] = 0.0
have, sent, fixed = flood_lossy(Pm, U, np.ones(4, int), np.random.default_rng(1), 3)
check("line of four, the middle link never delivers: the halves cannot be repaired (a split cell)", not have.all() and have[:2, :2].all() and have[2:, 2:].all())
land = {(0, 0), (1, 0), (2, 0)}
o, med, it, over = partition(land, 2, random.Random(1), cand={(0, 0), (2, 0)}, k=2)
check("three cells in a row, K = 2, candidates at both ends: two clusters of 2 and 1 cells", sorted(med) == [(0, 0), (2, 0)] and len(set(o.values())) == 2)
o, med, it, over = partition(land, 1, random.Random(1), cand={(0, 0), (2, 0)}, k=3)
check("K = 3 with two candidate cells: two clusters only", len(med) == 2, f"clusters={len(med)}")
cut = frozenset({((1, 0), (2, 0)), ((2, 0), (1, 0))})
o, med, it, over = partition(land, 2, random.Random(1), cand={(0, 0)}, k=2, cut=cut)
check("CGW graph in two pieces, one without a candidate: its cell stays out of every cluster", (2, 0) not in o and set(o) == {(0, 0), (1, 0)})
o, med, it, over = partition(land, 2, random.Random(1), cand={(0, 0), (2, 0)}, k=1, cut=cut)
check("CGW graph in two pieces, each with a candidate, K = 1: each piece still gets its cluster", len(med) == 2)
o, med, it, over = partition({(0, 0)}, 1, random.Random(1), cand=set(), k=1)
check("no candidate cell at all: no cluster, no error", med == [] and o == {})
print("all pass" if ok else "SOME FAIL")
