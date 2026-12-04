import sys, json
import numpy as np
from scipy import ndimage
sys.path.insert(0, "/home/user/wsn-uav/uav-l2/tools")
sys.argv = ["x"]
import forest_domain as F
from cand_detour import detour
md = "/home/user/wsn-uav/paper/j1/maps-forest/kego-w20"
water, aoi, XX, YY, half, lat0, lon0 = F.masks(md)
land = ~water & aoi
inb = (np.abs(XX - 1000) <= 3000) & (np.abs(YY + 1500) <= 3000)
lab, n = ndimage.label(land & inb, structure=np.ones((3, 3)))
dom = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])
print("old box land km2", dom.sum() * 625 / 1e6, "detour (med, p90) at blocks 7:", detour(dom), "blocks 4:", detour(dom, block=4))
elev = F.dem(md, "", XX, YY, lat0, lon0)
unit, _ = F.units(elev, water, 0.5)
ids = np.unique(unit[dom]); print("units touching the old box domain", len(ids))
cut = set(np.unique(np.concatenate([unit[0, :], unit[-1, :], unit[:, 0], unit[:, -1]])).tolist())
cands = json.load(open("cands-kego-w20.json"))
seeds = {c["seed"] for c in cands}
inside = [int(u) for u in ids if (unit[dom] == u).sum() > 0.5 * (unit == u).sum()]
print("units mostly in the old box:", len(inside), "of them seeds of candidates:", len([u for u in inside if u in seeds]))
for c in cands:
    if c["seed"] in inside:
        print(c["seed"], round(c["land_km2"], 1), round(c["det_p90"], 2), round(c["clear_km"], 1))
