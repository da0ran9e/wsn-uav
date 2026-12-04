"""Scratch: detour p90 and lake share in hull for every candidate of forest_domain.py, to choose the selection key."""
import sys, json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import ConvexHull, Delaunay
sys.path.insert(0, "/home/user/wsn-uav/uav-l2/tools")
import forest_domain as F

SQ2 = 2 ** 0.5


def detour(mask, block=7, sources=40, min_m=1000.0):
    H, W = mask.shape
    h, w = H // block, W // block
    b = mask[:h * block, :w * block].reshape(h, block, w, block).mean(axis=(1, 3)) >= 0.5
    idx = -np.ones(b.shape, int); n = int(b.sum()); idx[b] = np.arange(n)
    rows, cols, wts = [], [], []
    for di, dj, c in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, SQ2), (1, -1, SQ2)):
        a = idx[0:h - di, max(0, -dj):w - max(0, dj)]
        bb = idx[di:h, max(0, dj):w - max(0, -dj)]
        m = (a >= 0) & (bb >= 0)
        rows += a[m].tolist(); cols += bb[m].tolist(); wts += [c] * int(m.sum())
    g = csr_matrix((wts, (rows, cols)), shape=(n, n))
    iy, ix = np.nonzero(b)
    src = np.random.default_rng(1).choice(n, min(sources, n), replace=False)
    dist = dijkstra(g, directed=False, indices=src)
    dx, dy = np.abs(ix[None, :] - ix[src][:, None]), np.abs(iy[None, :] - iy[src][:, None])
    free = np.maximum(dx, dy) + (SQ2 - 1) * np.minimum(dx, dy)
    far = np.hypot(dx, dy) * block * F.G >= min_m
    r = dist[far] / free[far]
    r = r[np.isfinite(r)]
    return float(np.median(r)), float(np.percentile(r, 90))


def run(sites):
  for site in sites:
      md = f"/home/user/wsn-uav/paper/j1/maps-forest/{site}"
      water, aoi, XX, YY, half, lat0, lon0 = F.masks(md)
      elev = F.dem(md, "", XX, YY, lat0, lon0)
      unit, _ = F.units(elev, water, 0.5)
      cands = F.candidates(unit, water, aoi, XX, YY, 25.0)
      lab, clear = F.shores(cands, water, 0.25)
      P = np.column_stack([XX.ravel(), YY.ravel()])
      for c in cands:
          c["det_med"], c["det_p90"] = detour(c["mask"])
          pts = np.column_stack([XX[c["mask"]], YY[c["mask"]]])
          hull = ConvexHull(pts)
          inh = Delaunay(pts[hull.vertices]).find_simplex(P) >= 0
          rest = inh & ~c["mask"].ravel()
          c["hull_water"] = float(water.ravel()[rest].mean()) if rest.any() else 0.0
          c["conv"] = c["mask"].sum() * F.G ** 2 / hull.volume
      rows = sorted(cands, key=lambda c: -c["det_p90"])
      print(site, len(cands), "candidates")
      print(" seed  km2  clear_km share ponds det_med det_p90 conv hull_water")
      for c in rows[:15]:
          print(f" {c['seed']:4d} {c['land_km2']:5.1f} {c['clear_km']:6.1f} {c['clear_share']:5.2f} {c['ponds']:4d} "
                f"{c['det_med']:6.2f} {c['det_p90']:6.2f} {c['conv']:5.2f} {c['hull_water']:5.2f}")
      good = [c for c in cands if c["clear_share"] >= 0.8]
      print(" with clear_share >= 0.8:", len(good), "; best detour among them:",
            [(c["seed"], round(c["det_p90"], 2), round(c["clear_km"], 1), round(c["hull_water"], 2)) for c in sorted(good, key=lambda c: -c["det_p90"])[:6]])
      old = {"kego-w20": 222, "algonquin-w20": 135, "bausau": 43}[site]
      o = [c for c in cands if c["seed"] == old][0]
      print(" current pick", old, round(o["det_med"], 2), round(o["det_p90"], 2), round(o["hull_water"], 2))
      json.dump([{k: v for k, v in c.items() if k != "mask"} for c in cands], open(f"/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/dom/cands-{site}.json", "w"))


if __name__ == "__main__":
    run(sys.argv[1:])
