"""Figure of the CH choice on the graph of CGW pairs (chatlog 465, paper/j1/P0-DEV-vi.md section 8.8), without text and -labelled.

    python3 paper/j1/analysis/fig_ch_cgw_1205.py FOREST_DIR [FIG_DIR]

FOREST_DIR holds pl-kego-100-disc (forest_map.py), cells-base/ (p0_cells.py before chatlog 465) and cells-465/ (after).
  n11-ch-cgw  Kẻ Gỗ at 100 per km2. Left: the clusters chosen on the cell lattice (before), right: on the graph of CGW pairs
              (after); adjacent pairs without a CGW, cluster borders, the smaller piece of a cluster cut in two, CHs, lakes.
"""
import csv, json, math, sys

import numpy as np

FW = sys.argv[1]
FIG = sys.argv[2] if len(sys.argv) > 2 else f"{sys.path[0]}/../figures"
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
INK, SURF, LAKE, ORANGE = "#191919", "#ffffff", "#e4e4e4", "#f47230"
FILLS = ["#cfe0f5", "#d5efe3", "#fde3cf", "#e6dcf5", "#fff1bf", "#d9e8e8"]


def centre(h, R):
    return (math.sqrt(3) * R * (h[0] + h[1] / 2), 1.5 * R * h[1])


def corners(h, R):
    cx, cy = centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def edge(h, g, R):
    C = corners(h, R)
    return [p for p in C if any(math.dist(p, q) < 1e-3 for q in corners(g, R))]


def pieces(cells, cut):
    left, out = set(cells), []
    while left:
        s0 = left.pop(); comp, st = {s0}, [s0]
        while st:
            h = st.pop()
            for d in NB:
                g = (h[0] + d[0], h[1] + d[1])
                if g in left and (h, g) not in cut:
                    left.discard(g); comp.add(g); st.append(g)
        out.append(comp)
    return sorted(out, key=len, reverse=True)


def colours(own):
    """Greedy colouring of the clusters so that touching clusters differ."""
    adj = {}
    for h, k in own.items():
        for d in NB:
            g = (h[0] + d[0], h[1] + d[1])
            if g in own and own[g] != k:
                adj.setdefault(k, set()).add(own[g])
    col = {}
    for k in sorted(set(own.values()), key=lambda k: -len(adj.get(k, ()))):
        used = {col[j] for j in adj.get(k, ()) if j in col}
        col[k] = min(c for c in range(len(FILLS)) if c not in used)
    return col


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})

    m = "pl-kego-100-disc"
    W = f"{FW}/{m}"
    R = json.load(open(f"{W}/map.json"))["R"]
    dc = list(csv.DictReader(open(f"{W}/domain-cells.csv")))
    lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
    land = sorted((int(r["q"]), int(r["r"])) for r in dc if r["type"] == "land")
    linked = {((int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"]))) for r in csv.DictReader(open(f"{FW}/cells-465/{m}-cgw.csv"))}
    cut = set()
    for h in land:
        for d in NB:
            g = (h[0] + d[0], h[1] + d[1])
            if g in land and tuple(sorted((h, g))) not in linked:
                cut |= {(h, g), (g, h)}
    rows = [r for k in sorted({int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))})
            for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    xy = np.array([(float(r["x"]), float(r["y"])) for r in rows])
    panels = []
    for tag, own_file in (("cells-base", f"{W}/clusters.csv"), ("cells-465", f"{FW}/cells-465/{m}-clusters.csv")):
        own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(own_file))}
        chs = [int(r["node"]) for r in csv.DictReader(open(f"{FW}/{tag}/{m}-ch.csv"))]
        stray = [h for k in set(own.values()) for p in pieces([h for h in own if own[h] == k], cut)[1:] for h in p]
        panels.append((own, chs, stray))

    for L in (False, True):
        fig, axs = plt.subplots(1, 2, figsize=(13, 6.4))
        for ax, (own, chs, stray) in zip(axs, panels):
            col = colours(own)
            ax.add_collection(PolyCollection([corners(h, R) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.4))
            ax.add_collection(PolyCollection([corners(h, R) for h in land], facecolors=[FILLS[col[own[h]]] for h in land],
                                             edgecolors=SURF, linewidths=0.4))
            if stray:
                ax.add_collection(PolyCollection([corners(h, R) for h in stray], facecolors="none", edgecolors=INK, hatch="////",
                                                 linewidths=0))
            border = [edge(h, g, R) for h in land for d in NB[:3] for g in [(h[0] + d[0], h[1] + d[1])]
                      if g in own and own[g] != own[h]]
            ax.add_collection(LineCollection(border, colors=INK, linewidths=1.2))
            miss = [edge(h, g, R) for h in land for d in NB[:3] for g in [(h[0] + d[0], h[1] + d[1])] if (h, g) in cut]
            ax.add_collection(LineCollection(miss, colors=ORANGE, linewidths=3.2))
            ax.scatter(xy[chs, 0], xy[chs, 1], s=140, marker="*", color=INK, zorder=4)
            ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
        if L:
            axs[0].set_title("Trước: cụm chia trên lưới cell; nét cam là cặp cell kề không có CGW,\ncell gạch chéo là mảnh nhỏ của cụm bị đứt, "
                             "viền đen là ranh giới cụm, sao là CH", loc="left", fontsize=8)
            axs[1].set_title("Sau (mục 465): cụm chia trên đồ thị cặp CGW có thật", loc="left", fontsize=8)
        fig.savefig(f"{FIG}/n11-ch-cgw{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)


if __name__ == "__main__":
    main()
