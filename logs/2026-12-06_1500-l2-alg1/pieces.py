"""Pieces of the CGW graph and size of the set-cover MILP (cells, nonzeros) per map, H = 5. Usage: python3 pieces.py CELLS_DIR"""
import sys, glob, os
sys.path[:0] = ["paper/j1/analysis"]
from p0_aicells import balls, pieces
from p0_ch import load
C = sys.argv[1]
for f in sorted(glob.glob(f"{C}/*-cells.csv")):
    m = os.path.basename(f)[:-10]
    summ, info, cells, adj, cand, _ = load(C, m)
    P = pieces(cells, adj); B = balls(cells, adj, 5)
    sizes = sorted((len(p) for p in P), reverse=True)
    print(f"{m}: cells {len(cells)}, pieces {len(P)} (sizes {sizes[:5]}{'...' if len(P) > 5 else ''}), nonzeros {sum(len(b) for b in B.values())}, ball mean {sum(len(b) for b in B.values())/len(cells):.1f}")
