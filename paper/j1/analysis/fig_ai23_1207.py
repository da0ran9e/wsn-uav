"""Step figures of algorithms 2 (assignment, p0_aiassign.py) and 3 (cost, p0_aicost.py) of layer 2 (chatlog 493), without text
and -labelled.

    python3 paper/j1/analysis/fig_ai23_1207.py CELLS_DIR MAP_DIR MAP [FIG_DIR] [--rho 5] [--fcam 0.3]

CELLS_DIR holds the p0_cells.py outputs and <map>-aicells.csv (here the AI cells of p0_aicells3.py, solver version) and the
<map>-aiassign.csv written by p0_aiassign.py; algorithm 2 is run again with assign(trace=...) and must give that same assignment.
Writes as-s<k>-... (algorithm 2, steps 1-4) and co-s<k>-... (algorithm 3, steps 1-4), and -labelled.
"""
import collections, csv, math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import fig_axis_1206 as F  # noqa: E402
from p0_aiassign import assign  # noqa: E402
from p0_aicost import cost, joules, tables  # noqa: E402
from p0_ch import centre, load  # noqa: E402
from p0_energy import PKT, SIZE, TAU  # noqa: E402

INK, SURF, GREY, RED, BLUE, ORANGE = F.INK, F.SURF, F.GREY, F.RED, F.BLUE, F.ORANGE


class Run:
    def __init__(self, cd, md, m, rho, fcam):
        self.cd, self.m = cd, m
        self.summ, self.info, self.cells, self.adj, _, _ = load(cd, m)
        self.R = self.summ["R"]
        self.n = {c: int(self.info[c]["nodes"]) for c in self.cells}
        self.lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{md}/{m}/domain-cells.csv")) if r["type"] == "lake"]
        self.xy = {int(r["node"]): (float(r["x"]), float(r["y"])) for r in csv.DictReader(open(f"{cd}/{m}-nodes.csv"))}
        self.A = sorted((int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{cd}/{m}-aicells.csv")))
        self.unit = fcam * rho / 3600 * SIZE / PKT                       # frames per second per device
        self.trace = []
        self.x, self.hops, self.s = assign(self.cells, self.adj, self.n, self.A, 5, self.R, rounds=4, C=cd, m=m, info=self.info,
                                           trace=self.trace)
        saved = {(int(r["q"]), int(r["r"])): (int(r["ai_q"]), int(r["ai_r"])) for r in csv.DictReader(open(f"{cd}/{m}-aiassign.csv"))}
        assert saved == self.x, "the run again differs from p0_aiassign.py's output"
        self.route, self.gw, self.members = tables(cd, m)
        self.tree = {}
        tx, rx, rxf, self.medium, _ = cost(cd, m, self.A, self.x, self.adj, self.info, self.R, tree=self.tree)
        self.tx, self.rx = tx, rx
        self.J = {j: v * self.unit / 1000 for j, v in joules(tx, rx, rxf).items()}      # kJ a year at rho
        self.where = {j: c for c, js in self.members.items() for j in js}

    def base(self, ax, fill=None, lake=F.LAKE_C):
        from matplotlib.collections import PolyCollection
        ax.add_collection(PolyCollection([F.corners(h, self.R) for h in self.lakes], facecolors=lake, edgecolors=SURF, linewidths=0.3))
        ax.add_collection(PolyCollection([F.corners(h, self.R) for h in self.cells],
                                         facecolors=[fill.get(h, F.LAND) if fill else F.LAND for h in self.cells], edgecolors=SURF,
                                         linewidths=0.3))
        ax.set_aspect("equal"); ax.axis("off")

    def regions(self, ax, x, faint=False):
        from matplotlib.collections import LineCollection
        col = F.colour(x)
        self.base(ax, {h: F.FILLS[col[x[h]]] for h in x})
        ax.add_collection(LineCollection([F.edge(h, g, self.R) for h in x for g in F.P.nbrs(h) if g in x and x[g] != x[h] and h < g],
                                         colors=INK, linewidths=0.8 if faint else 1.2, zorder=3))

    def stars(self, ax, size=None):
        for a in self.A:
            s = 230 if size is None else 80 + 420 * size[a]
            ax.scatter(*centre(a, self.R), s=s, marker="*", color=SURF, edgecolors=INK, linewidths=0.9, zorder=6)

    def hatch(self, ax, cells, colour):
        from matplotlib.collections import PolyCollection
        ax.add_collection(PolyCollection([F.corners(h, self.R) for h in cells], facecolors="none", edgecolors=colour, hatch="////",
                                         linewidths=0.6, zorder=3.5))

    def hot(self, ax, J, top=15):
        hot = sorted(J, key=lambda j: -J[j])[:top]
        mx = J[hot[0]]
        for j in hot[::-1]:
            ax.scatter(*self.xy[j], s=12 + 160 * J[j] / mx, color=RED, edgecolors=SURF, linewidths=0.4, zorder=7)
        ax.scatter(*self.xy[hot[0]], s=420, facecolors="none", edgecolors=INK, linewidths=1.4, zorder=8)

    def get(self, name):
        return next(t for t in self.trace if t[0] == name)


def as1(r, ax):
    opts = r.get("step1")[1]
    shade = {1: "#f2b8b5", 2: "#d5efe3", 3: "#9fd8bd", 4: "#5bbf94"}   # green: the lakes are blue
    r.base(ax, {c: shade[min(len(v), 4)] for c, v in opts.items() if v})
    r.stars(ax)
    ax.autoscale()
    k = collections.Counter(min(len(v), 4) for v in opts.values())
    return dict(sorted(k.items()))


def loads(r, x):
    ld = collections.Counter()
    for c, a in x.items():
        ld[a] += r.n[c]
    return ld


def as2(r, ax):
    _, x2, L = r.get("step2")
    r.regions(ax, x2)
    ld = loads(r, x2)
    r.stars(ax, {a: ld[a] / max(ld.values()) for a in r.A})
    ax.autoscale()
    return L, min(ld.values()), max(ld.values())


def as3(r, ax):
    _, x2, _ = r.get("step2")
    _, x3, L = r.get("step3")
    r.regions(ax, x3)
    r.hatch(ax, [c for c in x3 if x3[c] != x2.get(c)], RED)
    ld = loads(r, x3)
    r.stars(ax, {a: ld[a] / max(ld.values()) for a in r.A})
    ax.autoscale()
    return sum(x3[c] != x2.get(c) for c in x3), max(ld.values())


def as4(r, axs):
    rounds = [t for t in r.trace if t[0] == "round"]
    peaks = [max(t[3].values()) * r.unit / 1000 for t in rounds]
    kept = r.s["kept_round"]
    ax = axs[0]
    ax.plot(range(len(peaks)), peaks, color=INK, marker="o", linewidth=2, markersize=7)
    ax.scatter([kept], [peaks[kept]], s=260, facecolors="none", edgecolors=BLUE, linewidths=2, zorder=5)
    from matplotlib.ticker import MaxNLocator
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.tick_params(labelbottom=False, labelleft=False)
    _, x3, _ = r.get("step3")
    r.regions(axs[1], r.x)
    r.hatch(axs[1], [c for c in r.x if r.x[c] != x3.get(c)], RED)
    r.stars(axs[1])
    r.hot(axs[1], r.J)
    axs[1].autoscale()
    return [round(p, 2) for p in peaks], kept, sum(r.x[c] != x3.get(c) for c in r.x)


def co1(r, ax):
    import matplotlib.cm as cm
    rate = {c: r.n[c] * r.unit for c in r.cells}
    lo, hi = min(rate.values()), max(rate.values())
    r.base(ax, {c: cm.Oranges(0.15 + 0.75 * (v - lo) / max(hi - lo, 1e-12)) for c, v in rate.items()}, lake=F.LAKE)
    r.stars(ax)
    ax.autoscale()
    return round(lo, 3), round(hi, 3)


def co2(r, ax):
    from matplotlib.collections import LineCollection
    r.regions(ax, r.x, faint=True)
    segs, widths = [], []
    mx = max(f for _, f in r.tree.values())
    for c, (g, f) in r.tree.items():
        if g is not None:
            segs.append((centre(c, r.R), centre(g, r.R)))
            widths.append(0.6 + 7.0 * f / mx)
    ax.add_collection(LineCollection(segs, colors=INK, linewidths=widths, zorder=5, capstyle="round"))
    r.stars(ax)
    ax.autoscale()
    return round(mx)


def window(r, a):
    return [h for h in r.cells if max(abs(h[0] - a[0]), abs(h[1] - a[1]), abs(h[0] + h[1] - a[0] - a[1])) <= 1]


def co3(r, ax):
    """The AI cell holding the hottest node and its neighbours, node by node: links used by the flow (width by frames)."""
    from matplotlib.collections import LineCollection, PolyCollection
    hot = max(r.J, key=lambda j: r.J[j])
    a = r.x[r.where[hot]]
    win = window(r, a)
    inside = {j for h in win for j in r.members[h]}
    ax.add_collection(PolyCollection([F.corners(h, r.R) for h in win], facecolors="none", edgecolors="#bdbdbd", linewidths=0.8))
    used = collections.Counter()
    ins = collections.defaultdict(set)                # entry nodes of each cell: its own nodes and the CGWs records come in by
    for u, (g, f) in r.tree.items():
        if g is not None:
            ins[g].add(r.gw[(u, g)][1])
    for c in win:                                     # the next hop each node of the cell uses toward its exit
        nx, f = r.tree.get(c, (None, 0))
        t = int(r.info[c]["cl"]) if nx is None else r.gw[(c, nx)][0]
        for j in set(r.members[c]) | ins[c]:
            s = j
            while s != t:
                s2 = r.route[(s, t)][0]
                used[(s, s2)] += 1
                s = s2
        if nx is not None and nx in win:
            used[(r.gw[(c, nx)][0], r.gw[(c, nx)][1])] += 1
    mx_tx = max(r.tx[j] for j in inside)
    segs = [(r.xy[u], r.xy[v]) for (u, v) in used if u in inside and v in inside]
    w = [0.6 + 4.0 * r.tx[u] / mx_tx for (u, v) in used if u in inside and v in inside]
    ax.add_collection(LineCollection(segs, colors=INK, linewidths=w, alpha=0.8, zorder=3))
    p = np.array([r.xy[j] for j in inside])
    ax.scatter(p[:, 0], p[:, 1], s=10, color=GREY, zorder=4, linewidths=0)
    gws = {g for (c, d), (g, _, _) in r.gw.items() if c in win and d in win}
    q = np.array([r.xy[g] for g in gws if g in inside])
    if len(q):
        ax.scatter(q[:, 0], q[:, 1], s=50, marker="s", color=INK, zorder=5)
    ax.scatter(*r.xy[int(r.info[a]["cl"])], s=600, marker="*", color=SURF, edgecolors=INK, linewidths=1.2, zorder=6)
    ax.set_aspect("equal"); ax.axis("off"); ax.autoscale()
    return a, hot


def co4(r, axs):
    import matplotlib.cm as cm
    from matplotlib.collections import LineCollection
    r.base(axs[0], lake=F.LAKE_C)
    J = r.J
    js = sorted(J, key=lambda j: J[j])
    mx = J[js[-1]]
    p = np.array([r.xy[j] for j in js])
    axs[0].scatter(p[:, 0], p[:, 1], s=[3 + 40 * J[j] / mx for j in js], c=[cm.Reds(0.2 + 0.8 * J[j] / mx) for j in js], zorder=4,
                   linewidths=0)
    r.stars(axs[0])
    r.hot(axs[0], J)
    busy = {k: v * r.unit * TAU for k, v in r.medium.items()}    # share of time busy, as p0_aicost.py
    bm = max(busy.values())
    cellb = {k: v for k, v in busy.items() if isinstance(k[0], int)}
    r.base(axs[1], {c: cm.Purples(0.1 + 0.85 * v / bm) for c, v in cellb.items()}, lake=F.LAKE)
    pairs = [(k, v) for k, v in busy.items() if not isinstance(k[0], int)]
    axs[1].add_collection(LineCollection([(centre(a, r.R), centre(b, r.R)) for (a, b), v in pairs],
                                         colors=[cm.Oranges(0.25 + 0.75 * v / bm) for _, v in pairs],
                                         linewidths=[0.5 + 4 * v / bm for _, v in pairs], zorder=4))
    r.stars(axs[1])
    for ax in axs:
        ax.autoscale()
    top = max(busy, key=busy.get)
    return round(mx, 2), round(100 * bm, 2), top


TITLES = {
    "as1": ["Thuật toán 2, bước 1: số AI cell trong tầm 5 chặng của mỗi cell; đỏ nhạt là một, xanh lá đậm dần là hai, ba, bốn trở lên; "
            "sao là AI cell"],
    "as2": ["Bước 2: phép gán làm AI cell nhận nhiều thiết bị nhất nhận ít nhất, mỗi vùng liền; mỗi vùng một màu, sao to theo số thiết "
            "bị vùng gửi về"],
    "as3": ["Bước 3: giữ mức tải đó, phép gán ít chặng nhất; gạch đỏ là cell đổi vùng so với bước 2"],
    "as4": ["Bước 4: năng lượng một năm của node tốn nhất qua các vòng gán lại theo chi phí (vòng 0 là bước 3); vòng xanh là vòng được "
            "giữ", "Bước 4: phép gán được giữ; gạch đỏ là cell đổi vùng so với bước 3; chấm đỏ là 15 node tốn nhất, vòng đen là node tốn nhất"],
    "co1": ["Thuật toán 3, bước 1: số khung mỗi giây mỗi cell sinh ra (số thiết bị × tỉ lệ camera × ρ / 3600 bản ghi, mỗi bản ghi chia "
            "thành khung), cam càng đậm càng nhiều; sao là AI cell"],
    "co2": ["Bước 2: đường cell; nét đen nối mỗi cell với cell kế tiếp trên đường về AI cell, dày theo luồng nó mang"],
    "co3": ["Bước 3: đường node quanh AI cell chứa node tốn nhất; nét đen là chặng node được dùng (dày theo số lần phát của node gửi), "
            "ô vuông đen là CGW, sao là AI node"],
    "co4": ["Bước 4: năng lượng một năm mỗi node cho luồng bản ghi ở ρ = 5, đỏ càng đậm càng tốn; vòng đen là node tốn nhất",
            "Bước 4: thời gian bận của kênh; cell tô tím theo phần thời gian bận trong cell, nét cam là cặp CGW dày theo phần thời gian bận"],
}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import textwrap
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a.lstrip("-").split("=") for a in sys.argv[1:] if a.startswith("--"))
    cd, md, m = argv[0], argv[1], argv[2]
    fig_dir = argv[3] if len(argv) > 3 else f"{sys.path[0]}/../figures"
    r = Run(cd, md, m, float(opt.get("rho", 5)), float(opt.get("fcam", 0.3)))
    tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
    plan = [("as1", "options", 1, as1), ("as2", "balance", 1, as2), ("as3", "shortest", 1, as3), ("as4", "rounds", 2, as4),
            ("co1", "rates", 1, co1), ("co2", "cell-paths", 1, co2), ("co3", "node-paths", 1, co3), ("co4", "energy", 2, co4)]
    for key, slug, panels, fn in plan:
        for lab in (False, True):
            if panels == 2:
                fig, axs = plt.subplots(1, 2, figsize=(14, 6.4), gridspec_kw=dict(width_ratios=[1, 1.4]) if key == "as4" else None)
                out = fn(r, axs)
                axes = list(axs)
                if lab and key == "as4":
                    axs[0].tick_params(labelbottom=True, labelleft=True)
                    axs[0].set_xlabel("vòng"); axs[0].set_ylabel("node tốn nhất, kJ một năm (ρ = 5)")
            else:
                fig, ax = plt.subplots(figsize=(8, 7) if key != "co3" else (6.5, 6.5))
                out = fn(r, ax)
                axes = [ax]
            if lab:
                for ax, t in zip(axes, TITLES[key]):
                    ax.set_title("\n".join(textwrap.wrap(t, 75 if panels == 2 else 105)), loc="left", fontsize=7.5)
            k = key[2]
            fig.savefig(f"{fig_dir}/{key[:2]}-s{k}-{slug}-{tag}{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight",
                        pad_inches=0.05)
            plt.close(fig)
        print(key, out, flush=True)


if __name__ == "__main__":
    main()
