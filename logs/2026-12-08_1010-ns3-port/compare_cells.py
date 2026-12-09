"""Compare the cell files of two runs (p0_cells.py's format): how many cells pick another CL or CH candidate, how many CGW pairs
and routing rows differ. Used on the real-channel run in ns-3 against the C++ logic of cell building run with every report and
advertisement delivered on the same beacon counts (p0-cells-check).

    python3 compare_cells.py A_DIR B_DIR MAP
"""
import csv
import sys

a, b, m = sys.argv[1:4]


def rows(d, what):
    return list(csv.DictReader(open(f"{d}/{m}-{what}.csv")))


ca = {(r["q"], r["r"]): r for r in rows(a, "cells")}
cb = {(r["q"], r["r"]): r for r in rows(b, "cells")}
print(f"cells: {len(ca)} and {len(cb)}; CL differs in {sum(ca[k]['cl'] != cb[k]['cl'] for k in ca if k in cb)}, "
      f"CH candidate differs in {sum(ca[k]['ch_pick'] != cb[k]['ch_pick'] for k in ca if k in cb)}")
ga = {(r["qA"], r["rA"], r["qB"], r["rB"]): (r["gwA"], r["gwB"]) for r in rows(a, "cgw")}
gb = {(r["qA"], r["rA"], r["qB"], r["rB"]): (r["gwA"], r["gwB"]) for r in rows(b, "cgw")}
print(f"CGW pairs: {len(ga)} and {len(gb)}; same cell pair with other nodes {sum(ga[k] != gb[k] for k in ga if k in gb)}, "
      f"only in the first {len(set(ga) - set(gb))}, only in the second {len(set(gb) - set(ga))}")
ra = {(r["node"], r["dest"]): (r["next"], r["etx"]) for r in rows(a, "routes")}
rb = {(r["node"], r["dest"]): (r["next"], r["etx"]) for r in rows(b, "routes")}
both = set(ra) & set(rb)
print(f"routing rows: {len(ra)} and {len(rb)}; other next hop {sum(ra[k][0] != rb[k][0] for k in both)}, "
      f"other ETX {sum(ra[k][1] != rb[k][1] for k in both)}, only in the first {len(set(ra) - set(rb))}, "
      f"only in the second {len(set(rb) - set(ra))}")
