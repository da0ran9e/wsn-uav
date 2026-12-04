"""Scratch: is land on both sides of the Ke Go reservoir's SE arm connected at 25 m? Crop figure of water and AOI."""
import sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, "/home/user/wsn-uav/uav-l2/tools")
import forest_domain as F
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
md = "/home/user/wsn-uav/paper/j1/maps-forest/kego-w20"
water, aoi, XX, YY, half, lat0, lon0 = F.masks(md)
land = ~water & aoi
lab, n = ndimage.label(land, structure=np.ones((3, 3)))
sz = np.bincount(lab.ravel()); sz[0] = 0
print("land components", n, "largest km2", sz.max() * 625 / 1e6, "second", np.sort(sz)[-2] * 625 / 1e6, "third", np.sort(sz)[-3] * 625 / 1e6)
# the old box in the 10 km window: centre 1000,-1500, side 6 km
inb = (np.abs(XX - 1000) <= 3000) & (np.abs(YY + 1500) <= 3000)
ids, cnt = np.unique(lab[inb & land], return_counts=True)
print("components in the old box:", [(int(i), round(c * 625 / 1e6, 2)) for i, c in sorted(zip(ids, cnt), key=lambda t: -t[1])[:5]])
# opening of water by a 5x5 square: water narrower than ~125 m disappears
wide = ndimage.binary_opening(water, structure=np.ones((5, 5)))
land2 = (~wide) & aoi
lab2, n2 = ndimage.label(land2, structure=np.ones((3, 3)))
ids2, cnt2 = np.unique(lab2[inb & land2], return_counts=True)
print("with narrow water passable, components in the old box:", [(int(i), round(c * 625 / 1e6, 2)) for i, c in sorted(zip(ids2, cnt2), key=lambda t: -t[1])[:5]])
fig, ax = plt.subplots(1, 2, figsize=(12, 6))
for a, L in zip(ax, (lab, lab2)):
    img = np.where(water, 0, np.where(aoi, 1, 2)).astype(float)
    sub = (slice(int((-4500 + half) / 25), int((1500 + half) / 25)), slice(int((-2000 + half) / 25), int((4000 + half) / 25)))
    a.imshow(img[sub], origin="lower", cmap="Pastel1")
    a.contour(L[sub] == np.bincount(L[sub].ravel())[1:].argmax() + 1, levels=[0.5], colors="k", linewidths=0.6)
    a.axis("off")
fig.savefig("tip.png", dpi=80, bbox_inches="tight")
