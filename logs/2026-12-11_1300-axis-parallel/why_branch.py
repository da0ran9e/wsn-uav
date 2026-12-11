"""Chatlog 512: why the current axis (p0_axis.py steps 3-5) needs branches and lanes, per map.

For every map: the lattice width of the networked area along the trunk (depth of the trunk cells against the reach of one pass),
the cells beyond the lateral offset before lanes, split by cause (beyond in lattice hops too, or only in CGW hops), and every
branch and lane with its length, how deep the area it serves is, and the share of transit it causes on the tour."""
import collections, json, math, sys
sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
import p0_axis as P

S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
out = {}
for site in ("kego", "algonquin", "bausau"):
    for d in (100, 200, 400, 816):
        m = f"pl-{site}-{d}-disc"
        a = P.args([f"{S}/c467ch-s1", S, "/tmp/x", "--map", m])
        c = P.run(f"{S}/c467ch-s1", S, m, a, upto=5)
        om = c.offmax
        ax = set(c.axis)
        lat = lambda h: [g for g in P.nbrs(h) if g in c.area]
        dl, _ = P.bfs(sorted(ax), lat)                       # lattice hops to the pruned axis
        net = set(c.cells)
        beyond = {h for h in net if c.off_before.get(h, 99) > om}
        lat_far = {h for h in beyond if dl.get(h, 99) > om}
        tdep = [c.depth.get(h, 0) for h in c.trunk]
        wide = [h for h in c.trunk if c.depth.get(h, 0) >= om + 2]
        rows = []
        for b in c.branches:
            cells = b["cells"]
            lane = any(h not in ax for h in cells)
            rows.append(dict(cells=len(cells), lane_cells=sum(h not in ax for h in cells), attach=len(b["attach"]),
                             max_depth=max(c.depth.get(h, 0) for h in cells)))
        st5 = c.steps[5]
        out[m] = dict(offmax=om, max_depth=max(c.depth.values()), trunk=len(c.trunk), trunk_depth=dict(collections.Counter(tdep)),
                      wide_trunk=len(wide), area_wide=sum(1 for h in net if c.depth.get(h, 0) >= om + 2),
                      beyond=len(beyond), beyond_lattice=len(lat_far), beyond_cgw_only=len(beyond - lat_far),
                      lanes=len(c.lanes), branches=rows, transit_km=st5["transit_km"], flight_km=st5["flight_km"],
                      productive_km=st5["productive_km"], turnarounds=st5["turnarounds"])
        r = out[m]
        print(f"{m:22s} offmax {om} maxdep {r['max_depth']:2d} trunk {r['trunk']:3d} wide-trunk {r['wide_trunk']:3d} "
              f"area-wide {r['area_wide']:3d} beyond {r['beyond']:3d} (lattice {r['beyond_lattice']:3d}, cgw-only {r['beyond_cgw_only']:2d}) "
              f"lanes {r['lanes']} branches {len(rows)} transit {r['transit_km']}/{r['flight_km']} km")
        for b in sorted(rows, key=lambda b: -b["cells"]):
            print(f"      branch {b['cells']:3d} cells (lane {b['lane_cells']:3d}) attach {b['attach']} maxdepth {b['max_depth']}")
json.dump(out, open(__file__.replace("why_branch.py", "why_branch.json"), "w"), indent=1)
