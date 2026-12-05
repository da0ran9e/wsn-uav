"""Chatlog 465: the CH choice on the graph of CGW pairs (p0_cells.py, cells-465) against the baseline (forest_map.py's clusters,
cells-base), and the AI choice of p0_ai.py --cells at H = 5 on each. Usage: python3 result.py FOREST_DIR"""
import csv, json, sys
F = sys.argv[1]
print("map            pairs_noCGW  split_before -> after  cells_moved rounds  sizes(cap)   CH: strong/in_cluster/was_cl  "
      "| AI H5 global base->new  cluster base->new  AI∩CH  busy%rho5 new")
for rho in (816, 400, 200, 100):
    for site in ("kego", "algonquin", "bausau"):
        m = f"pl-{site}-{rho}-disc"
        j = json.load(open(f"{F}/cells-465/{m}-cells.json"))["ch"]
        ch = list(csv.DictReader(open(f"{F}/cells-465/{m}-ch.csv")))
        capd = {int(r["node"]): float(r["cap"]) for r in ch}
        n = sum(1 for _ in csv.DictReader(open(f"{F}/{m}/clusters.csv")))
        K = json.load(open(f"{F}/{m}/map.json"))["clusters"]
        ai = {}
        for tag in ("ai-base", "ai-465"):
            for r in csv.DictReader(open(f"{F}/{tag}/p0ai-{m}.csv")):
                if r["H"] == "5":
                    ai[(tag, r["variant"])] = r
        print(f"{site[:4]}-{rho:<4d}      {j['pairs_without_cgw']:4d}        {j['split_on_cgw_graph_before']:2d} -> "
              f"{0 if j['connected'] else 'X':>2}       {j['cells_moved']:4d}     {j['rounds']:3d}   {j['sizes']} ({-(-n // K)})   "
              f"{sum(c > 0.5 for c in capd.values())}/{K} {j['all_in_cluster']} {j['was_cl']:2d}            "
              f"| {ai[('ai-base', 'global')]['ai']:>3s} -> {ai[('ai-465', 'global')]['ai']:>3s}           "
              f"{ai[('ai-base', 'cluster')]['ai']:>3s} -> {ai[('ai-465', 'cluster')]['ai']:>3s}       "
              f"{ai[('ai-465', 'global')]['ai_on_ch']:>2s}    {100 * float(ai[('ai-465', 'global')]['busy_rho5']):.1f}")
