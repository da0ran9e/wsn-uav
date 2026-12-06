"""Figure of layer 2 of phase 0 (chatlog 468, paper/j1/P0-DEV-vi.md section 9), without text and -labelled.

    python3 paper/j1/analysis/fig_ai_l2_1206.py FOREST_DIR CELLS_DIR OLD_AI_CSV [MAP] [FIG_DIR]

FOREST_DIR holds the map folder (domain-cells.csv), CELLS_DIR the outputs of p0_cells.py and p0_ch.py for it, OLD_AI_CSV the AI
cells of p0_ai.py --cells (ai-<map>-global-H5.csv). Default map pl-bausau-100-disc.
  n14-ai-l2   two panels, before and after at H = 5: left the AI cells of p0_ai.py, every cell to the nearest, straightest routes;
              right p0_aicells.py, p0_aiassign.py with its cost rounds, even routes inside the regions. Regions in light fills, region
              borders, lakes, adjacent pairs without a CGW, AI nodes, and the 15 nodes that spend most on the flow of records at
              rho = 5 (the same scale in both panels), the hottest one ringed.
"""
import collections, csv, math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
from p0_aicells import choose  # noqa: E402
from p0_aiassign import assign  # noqa: E402
from p0_aicost import cost, joules  # noqa: E402
from p0_ch import centre, load  # noqa: E402
from p0_energy import PKT, SIZE  # noqa: E402

FW, CD, OLD = sys.argv[1:4]
M = sys.argv[4] if len(sys.argv) > 4 else "pl-bausau-100-disc"
FIG = sys.argv[5] if len(sys.argv) > 5 else f"{sys.path[0]}/../figures"
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
INK, SURF, LAKE, ORANGE, RED = "#191919", "#ffffff", "#e4e4e4", "#f47230", "#c0392b"
FILLS = ["#cfe0f5", "#d5efe3", "#fde3cf", "#e6dcf5", "#fff1bf", "#d9e8e8", "#f5d5dc", "#e3ecc8"]
UNIT = 0.3 * 5 / 3600 * SIZE / PKT   # frames per second per device at rho = 5


def corners(h, R):
    cx, cy = centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def edge(h, g, R):
    return [p for p in corners(h, R) if any(math.dist(p, q) < 1e-3 for q in corners(g, R))]


def colour(own, pairs):
    adj = collections.defaultdict(set)
    for h, g in pairs:
        if own[h] != own[g]:
            adj[own[h]].add(own[g]); adj[own[g]].add(own[h])
    col = {}
    for k in sorted(set(own.values()), key=lambda k: (-len(adj[k]), k)):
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
    R, n = summ["R"], {c: int(info[c]["nodes"]) for c in cells}
    old = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(OLD)))
    x_old = assign(cells, adj, n, old, 5, R, nearest=True)[0]

    def judge(A):
        x = assign(cells, adj, n, A, 5, R, rounds=4, C=CD, m=M, info=info)[0]
        return max(joules(*cost(CD, M, A, x, adj, info, R)[:3]).values())
    new = choose(cells, adj, n, 5, judge=judge)[0]
    x_new = assign(cells, adj, n, new, 5, R, rounds=4, C=CD, m=M, info=info)[0]
    xy = {int(r["node"]): (float(r["x"]), float(r["y"])) for r in csv.DictReader(open(f"{CD}/{M}-nodes.csv"))}
    dc = list(csv.DictReader(open(f"{FW}/{M}/domain-cells.csv")))
    lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
    land = set(cells)
    lattice = [(h, g) for h in cells for d in NB[:3] for g in [(h[0] + d[0], h[1] + d[1])] if g in land]
    miss = [edge(h, g, R) for h, g in lattice if g not in adj[h]]
    panels = []
    for A, x, rule in ((old, x_old, "straight"), (new, x_new, "even")):
        J = {j: v * UNIT for j, v in joules(*cost(CD, M, A, x, adj, info, R, rule)[:3]).items()}
        top = sorted(J, key=J.get, reverse=True)[:15]
        panels.append((A, x, J, top))
        print({"set": "old" if A is old else "new", "ai": len(A), "hottest_kJ": round(J[top[0]] / 1000, 1),
               "max_devices": max(sum(n[c] for c in x if x[c] == a) for a in A)})
    vmax = max(p[2][p[3][0]] for p in panels)
    for L in (False, True):
        fig, axs = plt.subplots(1, 2, figsize=(13, 6.6))
        for ax, (A, x, J, top) in zip(axs, panels):
            col = colour(x, lattice)
            ax.add_collection(PolyCollection([corners(h, R) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.4))
            ax.add_collection(PolyCollection([corners(h, R) for h in cells], facecolors=[FILLS[col[x[h]]] for h in cells],
                                             edgecolors=SURF, linewidths=0.4))
            ax.add_collection(LineCollection([edge(h, g, R) for h, g in lattice if x[h] != x[g]], colors=INK, linewidths=1.3))
            ax.add_collection(LineCollection(miss, colors=ORANGE, linewidths=3.2))
            p = np.array([xy[j] for j in top])
            s = np.array([J[j] for j in top]) / vmax
            a_ = np.array([xy[int(info[a]["cl"])] for a in A])
            ax.scatter(a_[:, 0], a_[:, 1], s=150, marker="*", color=SURF, edgecolors=INK, linewidths=1.0, zorder=4)
            ax.scatter(p[:, 0], p[:, 1], s=12 + 120 * s, color=RED, alpha=0.8, zorder=5, linewidths=0)
            ax.scatter([p[0, 0]], [p[0, 1]], s=420, facecolors="none", edgecolors=INK, linewidths=1.4, zorder=6)
            ax.autoscale(); ax.set_aspect("equal"); ax.axis("off")
        if L:
            axs[0].set_title("Trước: AI cell của p0_ai.py, gán gần nhất, đường thẳng nhất; sao là AI node,\nchấm đỏ là 15 node tốn nhất (to theo năng lượng, vẽ trên sao), vòng đen là node tốn nhất",
                             loc="left", fontsize=8)
            axs[1].set_title("Sau: p0_aicells.py, p0_aiassign.py có vòng theo chi phí, đường chia đều trong vùng", loc="left", fontsize=8)
        fig.savefig(f"{FIG}/n14-ai-l2{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)


if __name__ == "__main__":
    main()
