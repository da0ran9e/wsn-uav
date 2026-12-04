"""Bau Sau 200/km2: medoids of partition.partition before (100 rounds) and after the cycle stop (chatlog 462).
Usage: python3 cycle_diff.py MAP_DIR OLD_PARTITION_DIR"""
import csv, glob, json, math, random, sys
sys.path[:0] = ["/home/user/wsn-uav/uav-l2/tools"]
from partition import partition as new_part
sys.path.insert(0, sys.argv[2])
from partition_old import partition as old_part
W = sys.argv[1]
mj = json.load(open(f"{W}/map.json"))
land = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "land"}
cand = {(int(r["q"]), int(r["r"])) for f in glob.glob(f"{W}/c*-nodesin.csv") for r in csv.DictReader(open(f)) if float(r["cap"]) > 0.5}
K = mj["clusters"]; cap = math.ceil(len(land) / K)
o1, m1, it1, _ = old_part(land, cap, random.Random(1), cand=cand, k=K)
o2, m2, it2, _ = new_part(land, cap, random.Random(1), cand=cand, k=K)
print("rounds old", it1, "new", it2, "; same clusters", o1 == o2, "; medoids differing in", sum(a != b for a, b in zip(m1, m2)), "of", K)
for i, (a, b) in enumerate(zip(m1, m2)):
    if a != b:
        print("  cluster", i + 1, "medoid old", a, "new", b)
