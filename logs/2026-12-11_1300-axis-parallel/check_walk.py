"""Chatlog 512: checks of the closed walk of p0_axis.py --route passes on the 12 maps: every consecutive pair of the walk is
adjacent except at the joints where a ring or a lane was spliced in (two per ring, none for a lane, which starts and ends on the
walk), the walk closes (a ring next to the walk may join with no jump at all), the cells it covers, and every networked cell within the lateral offset of a route cell."""
import sys
sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
import p0_axis as P

S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
bad = 0
for site in ("kego", "algonquin", "bausau"):
    for d in (100, 200, 400, 816):
        m = f"pl-{site}-{d}-disc"
        c = P.run(f"{S}/c467ch-s1", S, m, P.args([f"{S}/c467ch-s1", S, "/dev/null", "--map", m, "--route", "passes"]), upto=6)
        w = c.walk
        jumps = sum(1 for u, v in zip(w, w[1:] + w[:1]) if v not in P.nbrs(u) and u != v)
        rings = len(c.steps[4]["hole_rings"]) + len(c.steps[4]["inner_rings"])
        net = set(c.cells)
        unc = [h for h in net if c.off.get(h, 99) > c.offmax]
        offroad = [h for h in w if h not in c.area]
        ok = jumps <= 2 * rings and not unc and not offroad and len(c.proj) == len(net)
        bad += not ok
        print(f"{m:22s} walk {len(w):4d} jumps {jumps} (rings {rings}) uncovered {len(unc)} off-area {len(offroad)} "
              f"projected {len(c.proj)}/{len(net)} wide {[(x['D'], x['rings']) for x in c.wides]} {'ok' if ok else 'CHECK'}")
print("all ok" if not bad else f"{bad} maps to check")
