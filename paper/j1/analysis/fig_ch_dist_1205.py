"""Figure of the steps of the distributed CH choice (chatlog 467, paper/j1/P0-DEV-vi.md section 8.11), without text and
-labelled.

    python3 paper/j1/analysis/fig_ch_dist_1205.py FOREST_DIR CELLS_DIR [MAP] [FIG_DIR]

FOREST_DIR holds the map folder (domain-cells.csv, map.json), CELLS_DIR the outputs of p0_cells.py for it (default map
pl-kego-200-disc, cells of channel seed 1).
  n13-ch-dist-steps  four panels: (a) zones, candidate cells and seeds; (b) clusters after the wave; (c) after small clusters
                     dissolve, their cells hatched; (d) after balancing, moved cells hatched, CHs. Lakes, adjacent pairs without a
                     CGW pair and cluster borders in every panel.
"""
import collections, csv, json, math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
from p0_ch import centre, choose, load  # noqa: E402
from p0_cells import cell_of  # noqa: E402

FW, CD = sys.argv[1], sys.argv[2]
M = sys.argv[3] if len(sys.argv) > 3 else "pl-kego-200-disc"
FIG = sys.argv[4] if len(sys.argv) > 4 else f"{sys.path[0]}/../figures"
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
INK, SURF, LAKE, ORANGE, DOT = "#191919", "#ffffff", "#e4e4e4", "#f47230", "#6b6b6b"
FILLS = ["#cfe0f5", "#d5efe3", "#fde3cf", "#e6dcf5", "#fff1bf", "#d9e8e8", "#f5d5dc", "#e3ecc8"]


def corners(h, R):
    cx, cy = centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def edge(h, g, R):
    return [p for p in corners(h, R) if any(math.dist(p, q) < 1e-3 for q in corners(g, R))]


def colour(groups, pairs):
    """Greedy colouring of group ids so that groups in pairs differ."""
    adj = collections.defaultdict(set)
    for a, b in pairs:
        if a != b:
            adj[a].add(b); adj[b].add(a)
    col = {}
    for k in sorted(groups, key=lambda k: (-len(adj[k]), k)):
        used = {col[j] for j in adj[k] if j in col}
        col[k] = min(c for c in range(len(FILLS)) if c not in used)
    return col


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection, PolyCollection
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})

    summ, info, cells, adj, cand, _ = load(CD, M)
    R = summ["R"]
    size = int(2.08e6 / (1.5 * math.sqrt(3) * R * R))
    trace = []
    members, centres, cost = choose(cells, adj, cand, R, size, trace=trace)
    seeds = trace[0][1]
    snaps = {name: {h: s for s, c in mem.items() for h in c} for name, mem in trace[1:]}
    dc = list(csv.DictReader(open(f"{FW}/{M}/domain-cells.csv")))
    lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
    xy = {int(r["node"]): (float(r["x"]), float(r["y"])) for r in csv.DictReader(open(f"{CD}/{M}-nodes.csv"))}
    land = set(cells)
    lattice = [(h, g) for h in cells for d in NB[:3] for g in [(h[0] + d[0], h[1] + d[1])] if g in land]
    miss = [edge(h, g, R) for h, g in lattice if g not in adj[h]]
    zone = {h: cell_of(*centre(h, R), R * math.sqrt(size)) for h in cells}
    zcol = colour(set(zone.values()), [(zone[h], zone[g]) for h, g in lattice])
    scol = colour(set(seeds), [(own[h], own[g]) for own in snaps.values() for h, g in lattice if h in own and g in own])
    ch = [xy[int(info[c]["ch_pick"])] for c in centres.values()]
    moved_small = [h for h in cells if snaps["wave"].get(h) != snaps["small"].get(h)]
    moved_bal = [h for h in cells if snaps["small"].get(h) != snaps["balance"].get(h)]
    panels = [("a", zone, zcol, None), ("b", snaps["wave"], scol, None), ("c", snaps["small"], scol, moved_small),
              ("d", snaps["balance"], scol, moved_bal)]
    print({"map": M, "R": R, "size": size, "cells": len(cells), "candidates": len(cand), "seeds": len(seeds),
           "after_small": len(set(snaps["small"].values())), "moved_small": len(moved_small), "moved_balance": len(moved_bal),
           "missing_pairs": len(miss), "cost": dict(cost)})

    for L in (False, True):
        fig, axs = plt.subplots(2, 2, figsize=(11, 9.6))
        for ax, (tag, own, col, hatch) in zip(axs.flat, panels):
            ax.add_collection(PolyCollection([corners(h, R) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.4))
            ax.add_collection(PolyCollection([corners(h, R) for h in cells], facecolors=[FILLS[col[own[h]]] for h in cells],
                                             edgecolors=SURF, linewidths=0.4))
            if hatch:
                ax.add_collection(PolyCollection([corners(h, R) for h in hatch], facecolors="none", edgecolors=INK, hatch="////",
                                                 linewidths=0))
            ax.add_collection(LineCollection([edge(h, g, R) for h, g in lattice if own[h] != own[g]], colors=INK,
                                             linewidths=1.0 if tag == "a" else 1.3))
            ax.add_collection(LineCollection(miss, colors=ORANGE, linewidths=3.2))
            if tag == "a":
                c_ = np.array([centre(h, R) for h in sorted(cand)])
                ax.scatter(c_[:, 0], c_[:, 1], s=7, color=DOT, zorder=3, linewidths=0)
            if tag in "abc":
                live = seeds if tag in "ab" else sorted(set(own.values()))
                s_ = np.array([centre(h, R) for h in live])
                ax.scatter(s_[:, 0], s_[:, 1], s=60, color=INK, zorder=4, edgecolors=SURF, linewidths=1.0)
            else:
                c_ = np.array(ch)
                ax.scatter(c_[:, 0], c_[:, 1], s=170, marker="*", color=INK, zorder=4, edgecolors=SURF, linewidths=0.8)
            ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
            if L:
                ax.set_title({"a": "(a) vùng lục giác thô (màu), cell ứng viên (chấm xám), seed (chấm đen)",
                              "b": "(b) cụm sau sóng lan từ các seed",
                              "c": "(c) sau khi giải tán cụm nhỏ; cell gạch chéo đổi cụm",
                              "d": "(d) sau cân bằng; cell gạch chéo đổi cụm, sao là CH"}[tag], loc="left", fontsize=8)
        fig.tight_layout()
        fig.savefig(f"{FIG}/n13-ch-dist-steps{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)


if __name__ == "__main__":
    main()
