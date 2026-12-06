"""Step figures of algorithm 1 of layer 2 as stated in P0-DEV 9.10 (p0_aicells3.py, chatlog 487), without text and -labelled.

    python3 paper/j1/analysis/fig_ai_alg1_1206.py CELLS_DIR MAP_DIR OUT_DIR [MAP] [FIG_DIR]

Reads OUT_DIR/<map>-aicells3-solver.json and -heuristic.json; scores again the few sets it draws (algorithms 2 and 3). Writes
ai1-s<k>-<what>-<site><density>.png and -labelled: step 1 ranges, 2 covers of both versions, 3 the chosen cover, 4 a swap around
the hot AI cell, 5 the hottest node against the number of AI cells, 6 an added AI cell on the hot branch, 7-8 the final set and
its redundancy. Lakes come from the map file, for context only.
"""
import collections, csv, json, math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import fig_axis_1206 as F  # noqa: E402
import p0_aicells3 as Q  # noqa: E402
from p0_aicost import cost, joules  # noqa: E402
from p0_ch import centre, load  # noqa: E402

INK, SURF, GREY, RED, BLUE, ORANGE, GREEN = F.INK, F.SURF, F.GREY, F.RED, F.BLUE, F.ORANGE, F.GREEN


class Map:
    def __init__(self, cd, md, m):
        self.cd, self.m = cd, m
        self.summ, self.info, self.cells, self.adj, _, _ = load(cd, m)
        self.R = self.summ["R"]
        self.n = {c: int(self.info[c]["nodes"]) for c in self.cells}
        self.lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{md}/{m}/domain-cells.csv")) if r["type"] == "lake"]
        self.xy = {int(r["node"]): (float(r["x"]), float(r["y"])) for r in csv.DictReader(open(f"{cd}/{m}-nodes.csv"))}
        self.judge = Q.Judge(cd, m, self.cells, self.adj, self.n, self.info, self.R, 5, 5.0, 0.3)

    def base(self, ax, fill=None, lake=F.LAKE_C):
        from matplotlib.collections import PolyCollection
        ax.add_collection(PolyCollection([F.corners(h, self.R) for h in self.lakes], facecolors=lake, edgecolors=SURF, linewidths=0.3))
        ax.add_collection(PolyCollection([F.corners(h, self.R) for h in self.cells],
                                         facecolors=[fill.get(h, F.LAND) if fill else F.LAND for h in self.cells], edgecolors=SURF,
                                         linewidths=0.3))
        ax.set_aspect("equal"); ax.axis("off")

    def missing(self, ax):
        """Adjacent cells without a CGW pair: thick orange edge."""
        from matplotlib.collections import LineCollection
        cs = set(self.cells)
        segs = [F.edge(h, g, self.R) for h in self.cells for g in [(h[0] + d[0], h[1] + d[1]) for d in F.P.NB]
                if g in cs and h < g and g not in self.adj[h]]
        ax.add_collection(LineCollection(segs, colors=ORANGE, linewidths=2.4, zorder=3))

    def regions(self, ax, A, x, J=None, top=15, added=()):
        """Regions of the assignment in pastel colours, AI cells as stars, the hottest nodes as red dots."""
        from matplotlib.collections import LineCollection
        col = F.colour(x)
        self.base(ax, {h: F.FILLS[col[x[h]]] for h in x})
        ax.add_collection(LineCollection([F.edge(h, g, self.R) for h in x for g in self.adj[h] if x.get(g, x[h]) != x[h] and h < g],
                                         colors=INK, linewidths=1.2, zorder=3))
        cs = set(self.cells)
        ax.add_collection(LineCollection([F.edge(h, g, self.R) for h in x for g in [(h[0] + d[0], h[1] + d[1]) for d in F.P.NB]
                                          if g in cs and h < g and g not in self.adj[h] and x.get(g) != x[h]],
                                         colors=INK, linewidths=1.2, zorder=3))
        for a in A:
            ax.scatter(*centre(a, self.R), s=220, marker="*", color=INK if a in added else SURF, edgecolors=INK, linewidths=0.9,
                       zorder=5)
        if J:
            hot = sorted(J, key=lambda j: -J[j])[:top]
            mx = J[hot[0]]
            for j in hot[::-1]:
                ax.scatter(*self.xy[j], s=12 + 160 * J[j] / mx, color=RED, edgecolors=SURF, linewidths=0.4, zorder=6)
            ax.scatter(*self.xy[hot[0]], s=420, facecolors="none", edgecolors=INK, linewidths=1.4, zorder=7)

    def score(self, A):
        s = self.judge(A)
        J = joules(*cost(self.cd, self.m, sorted(A), s["x"], self.adj, self.info, self.R)[:3])
        return s, {j: v * self.judge.unit for j, v in J.items()}


def T(c):
    return tuple(c)


def fig1(M, ax):
    import matplotlib.cm as cm
    size = {c: len(M.judge.ball[c]) for c in M.cells}
    lo, hi = min(size.values()), max(size.values())
    M.base(ax, {c: cm.Greens(0.15 + 0.75 * (size[c] - lo) / max(1, hi - lo)) for c in M.cells}, lake=F.LAKE)
    M.missing(ax)
    edge_cell = min(M.cells, key=lambda c: (size[c], c))
    mid = max(M.cells, key=lambda c: (size[c], c))
    from matplotlib.collections import LineCollection
    for c0, colr in ((edge_cell, BLUE), (mid, INK)):
        rng = set(M.judge.ball[c0])
        ax.add_collection(LineCollection([F.edge(h, g, M.R) for h in rng for g in [(h[0] + d[0], h[1] + d[1]) for d in F.P.NB]
                                          if g not in rng], colors=colr, linewidths=2.0, zorder=4))
        ax.scatter(*centre(c0, M.R), s=60, color=colr, zorder=5)
    ax.autoscale()


def fig2(M, axs, runs):
    import matplotlib.cm as cm
    for ax, v in zip(axs, ("heuristic", "solver")):
        cov = [[T(c) for c in S] for S in runs[v]["covers"]]
        freq = collections.Counter(c for S in cov for c in S)
        M.base(ax, {c: cm.Purples(0.25 + 0.7 * freq[c] / len(cov)) for c in freq}, lake=F.LAKE)
        for c in runs[v]["per_piece"][0]["bound_cells"]:
            ax.scatter(*centre(T(c), M.R), s=70, color=INK, edgecolors=SURF, linewidths=0.8, zorder=5)
        ax.autoscale()


def fig3(M, ax, run):
    A = [T(c) for c in run["covers"][run["trail"][0]["cover"]]]
    s, J = M.score(A)
    M.regions(ax, A, s["x"], J)
    ax.autoscale()


def fig4(M, axs, run):
    row = next((r for r in run["trail"] if r["step"] == 4 and r["kept"]), None)
    A = [T(c) for c in row["before"]]
    B = sorted((set(A) - {T(row["hot_ai"])}) | {T(row["best"])})
    from matplotlib.collections import LineCollection
    for ax, S in zip(axs, (A, B)):
        s, J = M.score(S)
        M.regions(ax, S, s["x"], J)
    cand = [T(c) for c in row["candidates"]]
    axs[0].add_collection(LineCollection([F.edge(h, g, M.R) for h in cand for g in [(h[0] + d[0], h[1] + d[1]) for d in F.P.NB]
                                          if g not in cand], colors=BLUE, linewidths=1.6, zorder=4))
    axs[0].scatter(*centre(T(row["hot_ai"]), M.R), s=700, facecolors="none", edgecolors=BLUE, linewidths=2.0, zorder=6)
    axs[1].scatter(*centre(T(row["best"]), M.R), s=700, facecolors="none", edgecolors=BLUE, linewidths=2.0, zorder=6)
    for ax in axs:
        ax.autoscale()
    return row


def fig5(ax, runs, budget):
    for v, colr, mk in (("solver", INK, "o"), ("heuristic", BLUE, "s")):
        t = runs[v]["table"]
        ax.plot([r["ai"] for r in t], [r["peak"] for r in t], color=colr, marker=mk, linewidth=2, markersize=7)
    ax.axhline(budget, color=RED, linestyle=(0, (5, 3)), linewidth=1.4)
    from matplotlib.ticker import MaxNLocator
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.tick_params(labelbottom=False, labelleft=False)


def fig6(M, axs, run):
    row = next(r for r in run["trail"] if r["step"] == 6)
    A = [T(c) for c in row["before"]]
    B = sorted(set(A) | {T(row["added"])})
    import matplotlib.cm as cm
    flow = {tuple(int(v) for v in k.split(",")): f for k, f in row["flow"].items()}
    mx = max(flow.values())
    s, J = M.score(A)
    M.base(axs[0], {c: cm.Reds(0.15 + 0.75 * f / mx) for c, f in flow.items()})
    for a in A:
        axs[0].scatter(*centre(a, M.R), s=220, marker="*", color=SURF, edgecolors=INK, linewidths=0.9, zorder=5)
    axs[0].scatter(*M.xy[s["hot"]], s=420, facecolors="none", edgecolors=INK, linewidths=1.4, zorder=7)
    axs[0].scatter(*M.xy[s["hot"]], s=40, color=RED, zorder=7)
    from matplotlib.collections import LineCollection
    cand = [T(c) for c in row["candidates"]]
    for c in cand:
        axs[0].add_collection(LineCollection([F.edge(c, g, M.R) for g in [(c[0] + d[0], c[1] + d[1]) for d in F.P.NB]],
                                             colors=BLUE, linewidths=1.8, zorder=4))
    s2, J2 = M.score(B)
    M.regions(axs[1], B, s2["x"], J2, added={T(row["added"])})
    for ax in axs:
        ax.autoscale()
    return row


def fig78(M, axs, run):
    A = [T(c) for c in run["table"][-1]["cells"]]
    first = {T(c) for c in run["table"][0]["cells"]}
    s, J = M.score(A)
    M.regions(axs[0], A, s["x"], J, added=set(A) - first)
    import matplotlib.cm as cm
    k = {c: sum(a in M.judge.ball[c] for a in A) for c in M.cells}
    shade = {1: "#f2b8b5", 2: "#dfe7f3", 3: "#b6cbe6", 4: "#8eaed8"}
    M.base(axs[1], {c: shade.get(min(k[c], 4)) for c in M.cells}, lake=F.LAKE)
    for a in A:
        axs[1].scatter(*centre(a, M.R), s=220, marker="*", color=INK if a not in first else SURF, edgecolors=INK, linewidths=0.9,
                       zorder=5)
    for ax in axs:
        ax.autoscale()


TITLES = {
    1: ["Bước 1: cell tô xanh lá theo số cell trong tầm 5 chặng CGW (đậm là nhiều); nét cam là cặp cell kề không có CGW; viền xanh dương "
        "là tầm của cell có ít cell trong tầm nhất, viền đen là tầm của cell có nhiều nhất"],
    2: ["Bước 2, bản heuristic: tím càng đậm thì cell càng nằm trong nhiều bộ phủ (trong 8 bộ); chấm đen là tập cell rời cho cận dưới",
        "Bước 2, bản bộ giải: như bên trái"],
    3: ["Bước 3: bộ phủ được chấm thật tốt nhất; mỗi vùng một màu nhạt, nét đen là ranh giới vùng; sao trắng là AI cell; chấm đỏ là 15 node "
        "tốn nhất (to theo năng lượng), vòng đen là node tốn nhất"],
    4: ["Bước 4a: trước khi đổi; vòng xanh dương là AI cell nóng, viền xanh dương là các cell ứng viên đổi tới",
        "Bước 4b: sau khi đổi AI cell nóng sang ứng viên tốt nhất (vòng xanh dương)"],
    5: ["Bước 5: năng lượng một năm của node tốn nhất theo số AI cell; đen tròn là bản bộ giải, xanh vuông là bản heuristic; nét đứt đỏ là "
        "ngân sách 10 kJ"],
    6: ["Bước 6a: nhánh nóng, cell tô đỏ theo lượng luồng đi qua node tốn nhất (vòng đen); viền xanh dương là 8 cell ứng viên",
        "Bước 6b: sau khi thêm AI cell (sao đen) và chấm lại"],
    7: ["Bước 7: bộ cuối; sao trắng là AI cell của bộ tối thiểu, sao đen là AI cell thêm; chấm đỏ là 15 node tốn nhất",
        "Bước 8: số AI cell trong tầm của mỗi cell; đỏ nhạt là chỉ một (mất nếu AI node đó hỏng), xanh đậm dần là hai, ba, bốn trở lên"],
}
SLUG = {1: "ranges", 2: "covers", 3: "scored", 4: "swap", 5: "budget", 6: "add", 7: "final"}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    cd, md, od = sys.argv[1], sys.argv[2], sys.argv[3]
    m = sys.argv[4] if len(sys.argv) > 4 else "pl-kego-200-disc"
    fig_dir = sys.argv[5] if len(sys.argv) > 5 else f"{sys.path[0]}/../figures"
    runs = {v: json.load(open(f"{od}/{m}-aicells3-{v}.json")) for v in ("heuristic", "solver")}
    M = Map(cd, md, m)
    tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
    for k in (1, 2, 3, 4, 5, 6, 7):
        for lab in (False, True):
            if k in (2, 4, 6, 7):
                fig, axs = plt.subplots(1, 2, figsize=(14, 6.4))
                axes = list(axs)
                {2: lambda: fig2(M, axs, runs), 4: lambda: fig4(M, axs, runs["solver"]), 6: lambda: fig6(M, axs, runs["solver"]),
                 7: lambda: fig78(M, axs, runs["solver"])}[k]()
            elif k == 5:
                fig, ax = plt.subplots(figsize=(6.4, 4.2))
                fig5(ax, runs, runs["solver"]["budget"])
                axes = [ax]
                if lab:
                    ax.tick_params(labelbottom=True, labelleft=True)
                    ax.set_xlabel("số AI cell"); ax.set_ylabel("node tốn nhất, kJ một năm (ρ = 5)")
            else:
                fig, ax = plt.subplots(figsize=(8, 7))
                {1: lambda: fig1(M, ax), 3: lambda: fig3(M, ax, runs["solver"])}[k]()
                axes = [ax]
            if lab:
                import textwrap
                for ax, t in zip(axes, TITLES[k]):
                    ax.set_title("\n".join(textwrap.wrap(t, 75 if len(axes) > 1 else 110)), loc="left", fontsize=7.5)
            fig.savefig(f"{fig_dir}/ai1-s{k}-{SLUG[k]}-{tag}{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight",
                        pad_inches=0.05)
            plt.close(fig)
        print(k, "done", flush=True)


if __name__ == "__main__":
    main()
