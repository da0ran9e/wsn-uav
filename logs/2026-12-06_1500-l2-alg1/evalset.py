"""Judge a set of AI cells the way p0_aicells2.py does: algorithm 2 with 4 cost rounds, algorithm 3, hottest node in kJ a year at
rho 5, and the cells lost when one AI node fails. Usage: python3 evalset.py CELLS_DIR MAP AICELLS_CSV"""
import csv, sys
sys.path[:0] = ["paper/j1/analysis"]
from p0_aicells import balls
from p0_aicells2 import lost_if_fails
from p0_aiassign import assign
from p0_aicost import cost, joules
from p0_ch import load
from p0_energy import PKT, SIZE
C, m, f = sys.argv[1:4]
summ, info, cells, adj, cand, _ = load(C, m)
n = {c: int(info[c]["nodes"]) for c in cells}
A = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f)))
x = assign(cells, adj, n, A, 5, summ["R"], rounds=4, C=C, m=m, info=info)[0]
peak = max(joules(*cost(C, m, A, x, adj, info, summ["R"])[:3]).values()) * 0.3 * 5 / 3600 * SIZE / PKT / 1000
lm, la = lost_if_fails(A, cells, balls(cells, adj, 5))
print(f"{m} ai={len(A)} peak_kJ={peak:.2f} lost_max={lm} lost_mean={la:.1f}")
