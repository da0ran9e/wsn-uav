"""Compare the files the BS wrote in ns-3 (OUT) with the Python scripts' files: AI cells (p0_aicells3.py solver, AI487),
assignment and cost (p0_aiassign.py, p0_aicost.py, STEPS493), axis clustering (p0_axis.py, AXIS480). Timings and the
solver's name are left out of the JSON comparisons.

    python3 compare_bs.py OUT AI487 STEPS493 AXIS480 MAP
"""
import filecmp, json, sys

out, ai487, steps, axis, m = sys.argv[1:6]


def same(a, b):
    return "giống từng byte" if filecmp.cmp(a, b, shallow=False) else "KHÁC"


def json_same(a, b, drop):
    x, y = json.load(open(a)), json.load(open(b))
    for o in (x, y):
        for k in drop:
            o.pop(k, None)
        for p in o.get("per_piece", []):
            p.pop("seconds", None)
    return "giống (trừ thời gian chạy)" if x == y else "KHÁC: " + str([k for k in y if x.get(k) != y[k]])


print("aicells3-solver.csv:", same(f"{out}/{m}-aicells3-solver.csv", f"{ai487}/{m}-aicells3-solver.csv"))
print("aicells3-solver.json:", json_same(f"{out}/{m}-aicells3-solver.json", f"{ai487}/{m}-aicells3-solver.json",
                                         ("seconds", "times", "scipy", "highs")))
print("aiassign.csv:", same(f"{out}/{m}-aiassign.csv", f"{steps}/{m}-aiassign.csv"))
print("aiassign.json:", json_same(f"{out}/{m}-aiassign.json", f"{steps}/{m}-aiassign.json", ("seconds",)))
for f in ("aicost.csv", "aicost.json"):
    print(f + ":", same(f"{out}/{m}-{f}", f"{steps}/{m}-{f}"))
for f in ("axis.json", "axis-clusters.csv", "axis-ch.csv"):
    print(f + ":", same(f"{out}/{m}-{f}", f"{axis}/{m}-{f}"))
