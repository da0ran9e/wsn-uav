"""Figure of the review of the AI-node choice (chatlog 463, paper/j1/REVIEW-vi.md section 3), without text and -labelled.

    python3 paper/j1/analysis/fig_ai_review_1204.py FOREST_DIR [FIG_DIR]

FOREST_DIR holds pl-<site>-<density>-disc, cells-priorauto/ (p0_cells.py) and ai463/ (p0_ai.py).
  a1-ai-check  left: Algonquin at 100 per km2, cells shaded by cell hops to the nearest AI cell of p0_ai.py (H = 5, whole
               domain) on the graph of the CGW pairs that exist, cells farther than 5 hops, AI cells, adjacent pairs without a
               CGW; right: per density, the mean ETX inside a cell between two CGWs, from a node to a CGW and from a CGW to the
               CL (mean of the three sites), against the load model's 1.7 frames per packet in a transit cell and 1.5 in an end cell.
"""
import collections, csv, json, math, sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

FW = sys.argv[1]
FIG = sys.argv[2] if len(sys.argv) > 2 else f"{sys.path[0]}/../figures"
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
INK, INK2, SURF, LAKE = "#191919", "#666666", "#ffffff", "#e4e4e4"
ORANGE, BLUE, GREEN = "#f47230", "#257de0", "#00b894"
RAMP = ["#0b3d7a", "#1f5fae", "#4a86cf", "#7eaee3", "#b3d0f0", "#dce9f8"]   # 0 to 5 hops: dark to light
SITES, RHOS = ("kego", "algonquin", "bausau"), (816, 400, 200, 100)


def centre(h, R):
    return (math.sqrt(3) * R * (h[0] + h[1] / 2), 1.5 * R * h[1])


def corners(h, R):
    cx, cy = centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def costs(m):
    """Mean ETX between two CGWs of a cell, node to CGW, CGW to CL (p0_cells.py routing tables)."""
    cg = list(csv.DictReader(open(f"{FW}/cells-priorauto/{m}-cgw.csv")))
    gws = collections.defaultdict(set)
    for r in cg:
        gws[(int(r["qA"]), int(r["rA"]))].add(int(r["gwA"])); gws[(int(r["qB"]), int(r["rB"]))].add(int(r["gwB"]))
    tr, src, dst = [], collections.defaultdict(list), []
    for r in csv.DictReader(open(f"{FW}/cells-priorauto/{m}-routes.csv")):
        j, h, e = int(r["node"]), (int(r["q"]), int(r["r"])), float(r["etx"])
        if r["role"] == "CL":
            if j in gws[h]:
                dst.append(e)
        else:
            g = int(r["dest"])
            src[(h, g)].append(e)
            if j in gws[h] and j < g:
                tr.append(e)
    return np.mean(tr), np.mean([np.mean(v) for v in src.values()]), np.mean(dst)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})

    m = "pl-algonquin-100-disc"
    W = f"{FW}/{m}"
    R = json.load(open(f"{W}/map.json"))["R"]
    dc = list(csv.DictReader(open(f"{W}/domain-cells.csv")))
    land = sorted((int(r["q"]), int(r["r"])) for r in dc if r["type"] == "land")
    lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
    idx = {h: i for i, h in enumerate(land)}
    cg = {tuple(sorted(((int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"])))))
          for r in csv.DictReader(open(f"{FW}/cells-priorauto/{m}-cgw.csv"))}
    e = [(idx[a], idx[b]) for a, b in cg]
    N = len(land)
    A = csr_matrix((np.ones(2 * len(e)), ([x for x, y in e] + [y for x, y in e], [y for x, y in e] + [x for x, y in e])), shape=(N, N))
    D = shortest_path(A, unweighted=True, directed=False)
    ai = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{FW}/ai463/ai-{m}-global-H5.csv"))]
    d = D[[idx[h] for h in ai]].min(axis=0)
    missing = []
    for h in land:
        for dd in NB[:3]:
            g = (h[0] + dd[0], h[1] + dd[1])
            if g in idx and tuple(sorted((h, g))) not in cg:
                C = corners(h, R)
                missing.append([p for p in C if any(math.dist(p, q) < 1e-3 for q in corners(g, R))])
    cost = {rho: np.mean([costs(f"pl-{s}-{rho}-disc") for s in SITES], axis=0) for rho in RHOS}

    for L in (False, True):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.5, 1]})
        a1.add_collection(PolyCollection([corners(h, R) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.3))
        a1.add_collection(PolyCollection([corners(h, R) for h in land],
                                         facecolors=[RAMP[int(d[idx[h]])] if d[idx[h]] <= 5 else ORANGE for h in land],
                                         edgecolors=SURF, linewidths=0.4))
        a1.add_collection(LineCollection(missing, colors=INK, linewidths=3.0))
        P = np.array([centre(h, R) for h in ai])
        a1.scatter(P[:, 0], P[:, 1], s=170, marker="*", color=SURF, edgecolors=INK, linewidths=1.0, zorder=4)
        a1.autoscale(); a1.set_aspect("equal"); a1.axis("off")
        x = np.arange(len(RHOS))
        for k, (col, lab) in enumerate(((BLUE, "giữa hai CGW (cell trung chuyển)"), (GREEN, "node tới CGW (cell nguồn)"),
                                        (INK2, "CGW tới CL (cell đích)"))):
            a2.bar(x + (k - 1) * 0.26, [cost[r][k] for r in RHOS], width=0.24, color=col, label=lab)
        a2.axhline(1.7, color=INK, lw=1.4)
        a2.axhline(1.5, color=INK, lw=1.4, ls=(0, (4, 3)))
        a2.set_xticks(x)
        a2.set_ylim(0, 3)
        a2.spines[["top", "right"]].set_visible(False)
        a2.grid(axis="y", color="#e6e6e6", lw=0.6); a2.set_axisbelow(True)
        if L:
            a1.set_title("Algonquin, 100 node/km², H = 5, gán cả vùng: sao là AI cell; màu xanh đậm tới nhạt là 0–5 chặng cell tới AI cell gần\n"
                         "nhất trên đồ thị cặp CGW có thật; cam là cell xa hơn 5 chặng; nét đen đậm là cặp cell kề không có CGW", loc="left", fontsize=8)
            a2.set_title("ETX trung bình trong một cell theo mật độ (ba miền); nét liền 1,7 khung/gói (cell trung chuyển),\n"
                         "nét đứt 1,5 (cell nguồn và đích) của mô hình tải", loc="left", fontsize=8)
            a2.set_xticklabels([f"{r}/km²" for r in RHOS])
            a2.legend(frameon=False, fontsize=8, loc="upper left")
        else:
            a2.set_xticklabels([]); a2.set_yticklabels([])
        fig.savefig(f"{FIG}/a1-ai-check{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)


if __name__ == "__main__":
    main()
