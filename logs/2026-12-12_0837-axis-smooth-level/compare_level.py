"""Chatlog 518 (after 514-517): routes of the axis clustering on the 12 maps, seed 1, all ten steps of p0_axis.py: the old trunk with branches
and lanes, the passes along the cell edge (mục 512), the route on the smoothed land boundary (mục 513) and one main axis with the
passes of the way back in bands of a wished distance (p0_smooth.py --route parallel), with the options given.

    python3 compare_level.py OUT.json VARIANT=OPTIONS [VARIANT=OPTIONS ...]
    e.g. old= passes=--route,passes smooth=--route,smooth parallel=--route,parallel

Per map and variant: flight (smoothed, with the straight legs from the BS to the start and from the end back to the BS), transit,
turn-arounds, sharp turns (places bending tighter than the turn radius) and turning in degrees per km, cells beyond the lateral offset,
the time by which the UAV has passed 90 % of the cells (each cell counts when the UAV first flies over the route cell it is projected
onto, 50 m/s from take-off), the mean relay hops of the quarter of the cells the UAV passes first and of the quarter it passes last,
the clusters of steps 7-10, and for --route parallel the passes of the way back shorter than the productive flight per cluster (too
short to hold a cluster of their own)."""
import json, math, sys, time

import numpy as np

sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
import p0_axis as P  # noqa: E402
import p0_smooth as SM  # noqa: E402

S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
SPEED = 50.0


def metrics(c, secs):
    o = c.order
    bs_in = float(np.linalg.norm(np.array(P.centre(o[0], c.R)) - c.bs))
    bs_out = float(np.linalg.norm(np.array(P.centre(o[-1], c.R)) - c.bs))
    if getattr(c, "at_m", None) is not None:          # smooth route: distance along the pixel path at the first entry of each cell
        at = list(c.at_m)
        bs_in, bs_out = c.bs_legs
    else:
        at = [bs_in]
        for (path, tr) in c.legs:
            at.append(at[-1] + (len(path) - 1) * c.spacing)
    t = sorted(at[c.proj[h][1]] / SPEED / 60 for h in c.cells)
    t90 = t[int(math.ceil(0.9 * len(t))) - 1]
    offs = [c.proj[h][2] for h in c.cells]
    by_t = [c.proj[h][2] for h in sorted(c.cells, key=lambda h: (at[c.proj[h][1]], h))]
    q = max(1, len(by_t) // 4)
    own = c.cluster_of
    seq = [own[h] for h in o if h in own]
    entries = {k: 0 for k in set(own.values())}
    for k, prev in zip(seq, [None] + seq[:-1]):
        if k != prev:
            entries[k] += 1
    line = np.vstack([cu for cu, _ in c.curves])
    kk = SM.kinks(line, c.a.turn)
    s5, s10 = c.steps[5], c.steps[10]
    sizes = [len(q["cells"]) for q in c.clusters]
    per = s5["productive_km"] * 1000 / len(c.clusters)       # productive flight per cluster
    lens = [float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()) for p in getattr(c, "pieces", [None])[1:]]
    small = [x for x in lens if x < per]
    return dict(flight_km=s5["flight_km"], bs_km=round((bs_in + bs_out) / 1000, 2), total_km=round(s5["flight_km"] + (bs_in + bs_out) / 1000, 2),
                transit_km=s5["transit_km"], transit_pieces=sum(1 for _, tr in c.curves if tr), turnarounds=s5["turnarounds"],
                sharp=kk["sharp"], turn_deg_per_km=kk["turn_deg_per_km"], reversals=kk["reversals"],
                offset_max=max(offs), offset_mean=round(float(np.mean(offs)), 2), beyond=sum(x > c.offmax for x in offs),
                t90_min=round(t90, 1), hops_first=round(float(np.mean(by_t[:q])), 2), hops_last=round(float(np.mean(by_t[-q:])), 2),
                clusters=len(c.clusters), size_cv=round(float(np.std(sizes) / np.mean(sizes)), 3),
                viol_left=sum(s10["left"].values()), left=s10["left"], hull_min=s10["hull_min"], max_hops=s10["max_hops"],
                entries_max=max(entries.values()), passes=len(lens), small=len(small), small_km=round(sum(small) / 1000, 2),
                per_cluster_km=round(per / 1000, 2), secs=round(secs, 1), step4=c.steps[4])


def main():
    out_path = sys.argv[1]
    variants = [(v.split("=", 1)[0], [x for x in v.split("=", 1)[1].split(",") if x]) for v in sys.argv[2:]]
    res = {}
    for site in ("kego", "algonquin", "bausau"):
        for d in (100, 200, 400, 816):
            m = f"pl-{site}-{d}-disc"
            res[m] = {}
            for name, extra in variants:
                t0 = time.time()
                try:
                    c = P.run(f"{S}/c467ch-s1", S, m, P.args([f"{S}/c467ch-s1", S, "/dev/null", "--map", m] + extra))
                except AttributeError as e:          # step 7 found no cut (feasible False) and step 8 has no clusters to repair
                    res[m][name] = dict(failed=str(e))
                    print(f"{m:22s} {name:10s} failed: {e}", flush=True)
                    continue
                r = res[m][name] = metrics(c, time.time() - t0)
                print(f"{m:22s} {name:10s} total {r['total_km']:5.1f} km (flight {r['flight_km']:5.1f}, transit {r['transit_km']:5.1f}, "
                      f"U {r['turnarounds']}) sharp {r['sharp']:3d} turn {r['turn_deg_per_km']:6.1f} deg/km t90 {r['t90_min']:4.1f} "
                      f"off {r['offset_mean']:.2f}/{r['offset_max']} first/last {r['hops_first']:.2f}/{r['hops_last']:.2f} beyond {r['beyond']:2d} K {r['clusters']} cv {r['size_cv']:.2f} "
                      f"viol {r['viol_left']} hull {r['hull_min']:.2f} entries {r['entries_max']} small {r['small']}/{r['passes']} "
                      f"({r['small_km']} km, cluster {r['per_cluster_km']} km) {r['secs']:.1f}s", flush=True)
    json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
