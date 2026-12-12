"""Chatlog 515: how far (Euclidean, from the nearest pass point) a cell can lie and still be within offmax CGW hops of the route cells."""
import sys
import numpy as np
from scipy.spatial import cKDTree
sys.path[:0] = ["/home/user/wsn-uav/paper/j1/analysis"]
import p0_axis as P, p0_smooth as SM
S = "/tmp/claude-0/s/300327426531/scratchpad/forest"
for m in sys.argv[1].split(","):
    c = P.run(f"{S}/c467ch-s1", S, m, P.args([f"{S}/c467ch-s1", S, "/dev/null", "--map", m, "--route", "parallel"] + sys.argv[2:]))
    pts = np.vstack([SM.resample(p, 10.0) for p in c.pieces])
    tr = cKDTree(pts)
    xy = np.array([P.centre(h, c.R) for h in c.cells])
    d = tr.query(xy)[0] / c.spacing
    off = np.array([c.off.get(h, 99) for h in c.cells])
    om = c.offmax
    print(m, "spacing", round(c.spacing), "offmax", om, "cells", len(c.cells))
    for lo in np.arange(0, 6.0, 0.5):
        sel = (d >= lo) & (d < lo + 0.5)
        if sel.sum():
            print(f"  dist {lo:3.1f}-{lo+0.5:3.1f} sp: n {sel.sum():4d} beyond {np.mean(off[sel] > om):5.2f} hops mean {off[sel].mean():4.2f} max {off[sel].max()}")
