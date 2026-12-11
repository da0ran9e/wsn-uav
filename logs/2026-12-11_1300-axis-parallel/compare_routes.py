"""Chatlog 512: the old route of the axis clustering (trunk, branches, lanes) against the new one (side passes on a closed route),
on the 12 maps, seed 1, all ten steps of p0_axis.py.

    python3 compare_routes.py OUT.json [--slack=0,1,2] [--ablation]

Per map and route: flight (smoothed, with the straight legs from the BS to the start and from the end back to the BS), transit,
turn-arounds, out-and-back legs, lateral offsets, the time by which the UAV has passed 90 % of the cells (each cell counts when the
UAV flies over the route cell it is projected onto, at 50 m/s from take-off at the BS), and the clusters of steps 7-10."""
import json, math, sys, time

import numpy as np

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
import p0_axis as P  # noqa: E402

S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
SPEED = 50.0


def metrics(c, secs):
    o = c.order
    bs_in = float(np.linalg.norm(np.array(P.centre(o[0], c.R)) - c.bs))
    bs_out = float(np.linalg.norm(np.array(P.centre(o[-1], c.R)) - c.bs))
    at = [bs_in]                                       # distance flown when the UAV reaches order[k] (cell centres, not smoothed)
    for (path, tr) in c.legs:
        at.append(at[-1] + (len(path) - 1) * c.spacing)
    t = sorted(at[c.proj[h][1]] / SPEED / 60 for h in c.cells)
    t90 = t[int(math.ceil(0.9 * len(t))) - 1]
    offs = [c.proj[h][2] for h in c.cells]
    own = c.cluster_of                                 # visits as in logs/2026-12-06_0411-clusters-axis/compare.py: runs of the
    seq = [own[h] for h in o if h in own]              # clusters of the route cells along the productive order
    entries = {k: 0 for k in set(own.values())}
    for k, prev in zip(seq, [None] + seq[:-1]):
        if k != prev:
            entries[k] += 1
    s5, s10 = c.steps[5], c.steps[10]
    sizes = [len(q["cells"]) for q in c.clusters]
    return dict(flight_km=s5["flight_km"], bs_km=round((bs_in + bs_out) / 1000, 2),
                total_km=round(s5["flight_km"] + (bs_in + bs_out) / 1000, 2), productive_km=s5["productive_km"],
                transit_km=s5["transit_km"], transit_legs=sum(1 for _, tr in c.legs if tr), turnarounds=s5["turnarounds"],
                tight=s5["tight"], offset_max=max(offs), offset_mean=round(float(np.mean(offs)), 2), beyond=sum(x > c.offmax for x in offs),
                t90_min=round(t90, 1), clusters=len(c.clusters), size_cv=round(float(np.std(sizes) / np.mean(sizes)), 3),
                viol_left=sum(s10["left"].values()), left=s10["left"], hull_min=s10["hull_min"], max_hops=s10["max_hops"],
                max_load=s10["max_load"], entries_max=max(entries.values()), entries_mean=round(float(np.mean(list(entries.values()))), 2),
                secs=round(secs, 1), step4=c.steps[4])


def main():
    out_path = sys.argv[1]
    slacks = [int(x) for a in sys.argv[2:] if a.startswith("--slack") for x in a.split("=")[1].split(",")] or [2]
    res = {}
    for site in ("kego", "algonquin", "bausau"):
        for d in (100, 200, 400, 816):
            m = f"pl-{site}-{d}-disc"
            res[m] = {}
            variants = [("old", ["--map", m])] + [(f"passes-s{k}", ["--map", m, "--route", "passes", "--slack", str(k)])
                                                   for k in slacks]
            if "--ablation" in sys.argv:            # the closed route over the axis alone: no side passes in wide pieces
                variants.append(("no-side", ["--map", m, "--route", "passes", "--side-passes", "0"]))
            for name, extra in variants:
                t0 = time.time()
                c = P.run(f"{S}/c467ch-s1", S, m, P.args([f"{S}/c467ch-s1", S, "/dev/null"] + extra))
                r = res[m][name] = metrics(c, time.time() - t0)
                print(f"{m:22s} {name:10s} total {r['total_km']:5.1f} km (flight {r['flight_km']:5.1f}, transit {r['transit_km']:5.1f}, "
                      f"legs {r['transit_legs']:2d}, U {r['turnarounds']}) t90 {r['t90_min']:4.1f} min off {r['offset_mean']:.2f}/"
                      f"{r['offset_max']} K {r['clusters']} cv {r['size_cv']:.2f} viol {r['viol_left']} hull {r['hull_min']:.2f} "
                      f"entries {r['entries_mean']:.2f}/{r['entries_max']} {r['secs']:.1f}s", flush=True)
    json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
