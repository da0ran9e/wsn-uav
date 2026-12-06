"""Where the hottest node of a set of AI cells sits: inside an AI cell or in a neighbour cell, and its role.
Usage: python3 hotspot.py CELLS_DIR MAP AICELLS_CSV"""
import csv, sys, collections
sys.path[:0] = ["paper/j1/analysis"]
from p0_aiassign import assign
from p0_aicost import cost, joules, tables
from p0_ch import load
from p0_energy import PKT, SIZE
C, m, f = sys.argv[1:4]
summ, info, cells, adj, cand, _ = load(C, m)
n = {c: int(info[c]["nodes"]) for c in cells}
A = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f)))
x = assign(cells, adj, n, A, 5, summ["R"], rounds=4, C=C, m=m, info=info)[0]
J = joules(*cost(C, m, A, x, adj, info, summ["R"])[:3])
u = 0.3 * 5 / 3600 * SIZE / PKT / 1000
where = {int(r["node"]): (int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{C}/{m}-nodes.csv"))}
gws = {int(r["gwA"]) for r in csv.DictReader(open(f"{C}/{m}-cgw.csv"))} | {int(r["gwB"]) for r in csv.DictReader(open(f"{C}/{m}-cgw.csv"))}
top = sorted(J, key=J.get, reverse=True)[:5]
for j in top:
    c = where[j]; ai = c in A
    role = "AI" if ai and int(info[c]["cl"]) == j else ("CL" if int(info[c]["cl"]) == j else ("CGW" if j in gws else "relay"))
    nb = (not ai) and any(g in A for g in adj[c])
    print(f"{m} node {j} {J[j]*u:.2f} kJ cell {c} in_AI_cell={ai} next_to_AI_cell={nb} role={role}")
