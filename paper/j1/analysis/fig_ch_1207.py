"""Step figures of the distributed CH choice of phase 0 (p0_ch.py, chatlog 493), one per step, without text and -labelled.

    python3 paper/j1/analysis/fig_ch_1207.py CELLS_DIR MAP_DIR MAP [FIG_DIR]

CELLS_DIR holds the p0_cells.py and p0_ch.py outputs of MAP (the CH of each cluster, ch.csv); the steps are run again with
p0_ch.choose(trace=...), which gives the seeds and the clusters after the wave, after the small clusters and after the balance.
Writes ch-s<k>-<what>-<site><density>.png and -labelled. Lakes come from the map file, for context only.
"""
import csv, math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import fig_axis_1206 as F  # noqa: E402
import p0_ch as C_  # noqa: E402
from p0_cells import cell_of  # noqa: E402

INK, SURF, GREY, RED, BLUE = F.INK, F.SURF, F.GREY, F.RED, F.BLUE


class Run:
    def __init__(self, cd, md, m):
        self.summ, self.info, self.cells, self.adj, self.cand, _ = C_.load(cd, m)
        self.R = self.summ["R"]
        self.lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{md}/{m}/domain-cells.csv")) if r["type"] == "lake"]
        self.nodes = {int(r["node"]): (float(r["x"]), float(r["y"])) for r in csv.DictReader(open(f"{cd}/{m}-nodes.csv"))}
        size = round(2.08e6 / (1.5 * math.sqrt(3) * self.R ** 2))     # p0_ch.py's default --size
        self.trace = []
        self.members, self.centres, self.cost = C_.choose(self.cells, self.adj, self.cand, self.R, size, trace=self.trace)
        self.size = size
        self.seeds = self.trace[0][1]
        self.snap = {name: {h: s for s, c in mem.items() for h in c} for name, mem in self.trace[1:]}
        Rz = self.R * math.sqrt(size)
        self.zone = {h: cell_of(*C_.centre(h, self.R), Rz) for h in self.cells}
        self.ch = [(int(r["node"]), int(r["cl"])) for r in csv.DictReader(open(f"{cd}/{m}-ch.csv"))]

    def base(self, ax, own=None, lake=F.LAKE_C):
        from matplotlib.collections import LineCollection, PolyCollection
        ax.add_collection(PolyCollection([F.corners(h, self.R) for h in self.lakes], facecolors=lake, edgecolors=SURF, linewidths=0.3))
        if own is None:
            ax.add_collection(PolyCollection([F.corners(h, self.R) for h in self.cells], facecolors=F.LAND, edgecolors=SURF,
                                             linewidths=0.3))
        else:
            col = F.colour(own)
            ax.add_collection(PolyCollection([F.corners(h, self.R) for h in self.cells], facecolors=[F.FILLS[col[own[h]]] for h in
                                             self.cells], edgecolors=SURF, linewidths=0.3))
            ax.add_collection(LineCollection([F.edge(h, g, self.R) for h in own for g in F.P.nbrs(h) if g in own and own[g] != own[h]
                                              and h < g], colors=INK, linewidths=1.2, zorder=3))
        ax.set_aspect("equal"); ax.axis("off")

    def dots(self, ax, cells, **kw):
        p = np.array([C_.centre(h, self.R) for h in cells])
        if len(p):
            ax.scatter(p[:, 0], p[:, 1], **kw)

    def hatch(self, ax, cells, colour):
        from matplotlib.collections import PolyCollection
        ax.add_collection(PolyCollection([F.corners(h, self.R) for h in cells], facecolors="none", edgecolors=colour, hatch="////",
                                         linewidths=0.6, zorder=3.5))


def fig1(r, ax):
    r.base(ax, own=r.zone)
    r.dots(ax, sorted(r.cand), s=9, color=GREY, zorder=4, linewidths=0)
    zs = sorted(set(r.zone.values()))
    Rz = r.R * math.sqrt(r.size)
    p = np.array([C_.centre(z, Rz) for z in zs])
    ax.scatter(p[:, 0], p[:, 1], s=60, marker="+", color=INK, linewidths=1.4, zorder=5)
    ax.autoscale()


def fig2(r, ax):
    r.base(ax, own=r.zone)
    r.dots(ax, sorted(r.cand), s=9, color=GREY, zorder=4, linewidths=0)
    r.dots(ax, r.seeds, s=70, color=INK, edgecolors=SURF, linewidths=0.8, zorder=5)
    ax.autoscale()


def fig3(r, ax):
    own = r.snap["wave"]
    r.base(ax, own=own)
    r.dots(ax, r.seeds, s=70, color=INK, edgecolors=SURF, linewidths=0.8, zorder=5)
    ax.autoscale()


def fig4(r, ax):
    own = r.snap["small"]
    r.base(ax, own=own)
    moved = [h for h in own if own[h] != r.snap["wave"][h]]
    r.hatch(ax, moved, RED)
    gone = [s for s in r.seeds if s not in set(own.values())]
    r.dots(ax, [s for s in r.seeds if s in set(own.values())], s=70, color=INK, edgecolors=SURF, linewidths=0.8, zorder=5)
    r.dots(ax, gone, s=90, marker="x", color=RED, linewidths=2.0, zorder=5)
    ax.autoscale()
    return len(gone), len(moved)


def fig5(r, ax):
    own = r.snap["balance"]
    r.base(ax, own=own)
    moved = [h for h in own if own[h] != r.snap["small"][h]]
    r.hatch(ax, moved, RED)
    r.dots(ax, sorted(set(own.values())), s=70, color=INK, edgecolors=SURF, linewidths=0.8, zorder=5)
    ax.autoscale()
    return len(moved)


def fig6(r, ax):
    own = r.snap["balance"]
    r.base(ax, own=own)
    for s, c in r.centres.items():
        if c != s:
            (x0, y0), (x1, y1) = C_.centre(s, r.R), C_.centre(c, r.R)
            ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.6), zorder=6)
    r.dots(ax, sorted(r.centres), s=50, color=INK, edgecolors=SURF, linewidths=0.8, zorder=5)
    r.dots(ax, sorted(r.centres.values()), s=230, marker="*", color=SURF, edgecolors=INK, linewidths=0.9, zorder=6)
    ax.autoscale()
    return sum(c != s for s, c in r.centres.items())


def fig7(r, ax):
    own = r.snap["balance"]
    r.base(ax, own=own)
    for node, cl in r.ch:
        x, y = r.nodes[node]
        ax.scatter(x, y, s=230, marker="*", color=INK if node == cl else SURF, edgecolors=INK, linewidths=0.9, zorder=6)
        if node != cl:
            ax.scatter(*r.nodes[cl], s=40, color=GREY, zorder=5)
            ax.plot([x, r.nodes[cl][0]], [y, r.nodes[cl][1]], color=GREY, linewidth=1.0, zorder=5)
    ax.autoscale()
    return sum(node == cl for node, cl in r.ch), len(r.ch)


TITLES = {
    1: "Bước 1: vùng của lưới lục giác thô, mỗi vùng chứa khoảng một cụm; dấu cộng là tâm vùng; chấm xám là cell có ứng viên CH",
    2: "Bước 2: hạt giống; trong mỗi vùng các cell lan ứng viên gần tâm vùng nhất qua cặp CGW; chấm đen là hạt giống, chấm xám là cell có "
       "ứng viên",
    3: "Bước 3: sau một lượt sóng từ mọi hạt giống, mỗi cell theo lời mời đến trước; mỗi cụm một màu, nét đen là ranh giới",
    4: "Bước 4: cụm nhỏ hơn một nửa cỡ đích tan vào cụm kề; dấu nhân đỏ là hạt giống của cụm đã tan, gạch đỏ là cell đổi cụm",
    5: "Bước 5: cân bằng; cụm lớn chuyển một mảng cell biên cho cụm kề nhỏ hơn hai cell trở lên; gạch đỏ là cell đổi cụm",
    6: "Bước 6: tâm cụm; sao là cell có ứng viên có tổng chặng tới mọi cell của cụm nhỏ nhất, chấm đen là hạt giống, mũi tên là chỗ tâm "
       "khác hạt giống",
    7: "Bước 7: CH; sao đen là CH trùng CL của cell tâm, sao trắng là CH là node mạnh khác CL (nối với CL là chấm xám)",
}
SLUG = {1: "zones", 2: "seeds", 3: "wave", 4: "small", 5: "balance", 6: "centre", 7: "ch"}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import textwrap
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    cd, md, m = sys.argv[1], sys.argv[2], sys.argv[3]
    fig_dir = sys.argv[4] if len(sys.argv) > 4 else f"{sys.path[0]}/../figures"
    r = Run(cd, md, m)
    tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
    print("size", r.size, "candidates", len(r.cand), "zones", len(set(r.zone.values())), "seeds", len(r.seeds), "clusters", len(r.members))
    for k in range(1, 8):
        for lab in (False, True):
            fig, ax = plt.subplots(figsize=(8, 7))
            out = {1: fig1, 2: fig2, 3: fig3, 4: fig4, 5: fig5, 6: fig6, 7: fig7}[k](r, ax)
            if lab:
                ax.set_title("\n".join(textwrap.wrap(TITLES[k], 110)), loc="left", fontsize=7.5)
            fig.savefig(f"{fig_dir}/ch-s{k}-{SLUG[k]}-{tag}{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight",
                        pad_inches=0.05)
            plt.close(fig)
        print(k, out if out is not None else "")


if __name__ == "__main__":
    main()
