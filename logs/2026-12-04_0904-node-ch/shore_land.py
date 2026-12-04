"""Land of the terrain domain (domain.npz, 25 m) left without devices because its 10 m pixels lie in cells that are not domain
cells (lake cells, or cells with less than half their land in the domain), and water inside domain cells. Usage:
SIGDROP_R=105 python3 shore_land.py FOREST_DIR"""
import csv, os, sys
sys.path[:0] = ["/home/user/wsn-uav/uav-l2/tools"]
import numpy as np
from forest_map import cells_of
FW = sys.argv[1]
for site, md in (("kego", "kego-w20"), ("algonquin", "algonquin-w20"), ("bausau", "bausau")):
    m = np.load(f"/home/user/wsn-uav/paper/j1/maps-forest/{md}/mask.npz")
    shape, half, step = tuple(m["shape"]), float(m["half"]), float(m["step"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi, ow, om = m["lc"], unpack("aoi"), unpack("osm_water"), unpack("osm_marsh")
    hole = np.isin(lc, (80, 90)) | ow | (om & ~np.isin(lc, (10, 95)))
    g = np.arange(-half + step / 2, half, step)
    PX, PY = np.meshgrid(g, g)
    d = np.load(f"/home/user/wsn-uav/paper/j1/maps-forest/{md}/domain.npz")
    D, dh, ds = d["domain"], float(d["half"]), float(d["step"])
    inD = D[np.clip(((PY + dh) / ds).astype(int), 0, D.shape[0] - 1), np.clip(((PX + dh) / ds).astype(int), 0, D.shape[1] - 1)]
    own = {(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{FW}/dom-{site}/clusters.csv"))}
    Q, R = cells_of(PX.ravel(), PY.ravel())
    incell = np.isin(Q * 100000 + R, [h[0] * 100000 + h[1] for h in own]).reshape(PX.shape)
    land = aoi & ~hole
    a = lambda x: x.sum() * step * step / 1e6
    print(f"{site}: terrain-domain land {a(land & inD):.2f} km2, of it outside domain cells {a(land & inD & ~incell):.2f} km2 "
          f"({100 * (land & inD & ~incell).sum() / (land & inD).sum():.1f} %); land of domain cells outside the terrain domain "
          f"{a(land & ~inD & incell):.2f} km2; water and wetland inside domain cells {a(aoi & hole & incell):.2f} km2 "
          f"({100 * (aoi & hole & incell).sum() / (aoi & incell).sum():.1f} % of their area)")
