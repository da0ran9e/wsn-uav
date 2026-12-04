"""Re-run the CH choice of forest_map.py --strong (partition.partition with cand) on the near-even maps: same clusters as the
files? rounds, sizes against cap = ceil(n / K) and the floor n - (K - 1) cap. Usage: python3 ch_check.py FOREST_DIR"""
import csv, glob, json, math, random, sys
sys.path[:0] = ["/home/user/wsn-uav/uav-l2/tools"]
from partition import partition
for W in sorted(glob.glob(f"{sys.argv[1]}/pl-*-disc")):
    mj = json.load(open(f"{W}/map.json"))
    land = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "land"}
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    cand = {(int(r["q"]), int(r["r"])) for f in glob.glob(f"{W}/c*-nodesin.csv") for r in csv.DictReader(open(f)) if float(r["cap"]) > 0.5}
    K, n = mj["clusters"], len(land)
    cap = math.ceil(n / K)
    owner, med, it, over = partition(land, cap, random.Random(1), cand=cand, k=K)
    sizes = sorted(sum(1 for v in owner.values() if v == i) for i in range(K))
    same = all(owner[h] + 1 == own[h] for h in land)
    print(f"{W.split('/')[-1]:24s} n {n:4d} K {K:2d} cap {cap:3d} floor {n - (K - 1) * cap:3d} sizes {sizes[0]}-{sizes[-1]} "
          f"rounds {it:2d} over {over} same_as_files {same} medoids_in_cand {all(m in cand for m in med)} cand_cells {len(cand)}")
