"""Step figures of the centralized clustering by a network axis (p0_axis.py, REVIEW mục 4.9, chatlog 480), without text and -labelled.

    python3 paper/j1/analysis/fig_axis_1206.py CELLS_DIR MAP_DIR [MAP] [FIG_DIR] [--steps=1,2,...,10]

Draws one figure per step, axis-s<k>-<what>-<site><density>.png (and -labelled), e.g. axis-s3-middle-axis-kego200.png: lakes from the
map file are drawn for context only; the algorithm does not read them.
"""
import collections, math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import p0_axis as P  # noqa: E402

INK, SURF, LAKE, LAND, EMPTY = "#191919", "#ffffff", "#d6e4f0", "#eeeeee", "#fafafa"
ORANGE, RED, BLUE, GREEN, GREY = "#f47230", "#c0392b", "#257de0", "#00b894", "#9a9a9a"


def corners(h, R):
    cx, cy = P.centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def base(ax, c, fill=None, lake=LAKE):
    """Lakes, then networked cells (fill: cell -> colour)."""
    from matplotlib.collections import PolyCollection
    ax.add_collection(PolyCollection([corners(h, c.R) for h in c.lakes], facecolors=lake, edgecolors=SURF, linewidths=0.3))
    cols = [fill.get(h, LAND) if fill else LAND for h in c.cells]
    ax.add_collection(PolyCollection([corners(h, c.R) for h in c.cells], facecolors=cols, edgecolors=SURF, linewidths=0.3))
    ax.set_aspect("equal"); ax.axis("off")


def cells_xy(c, cells):
    return np.array([P.centre(h, c.R) for h in cells]) if cells else np.zeros((0, 2))


def fig_step1(c, ax):
    base(ax, c)
    xy = {j: c.nodes[j][:2] for j in c.lora_all}
    xy["BS"] = tuple(c.bs)
    from matplotlib.collections import LineCollection
    near = [(xy[u], xy[v]) for u, v in c.lora_edges if "BS" in (u, v) or (u in c.high or v in c.high)]
    ax.add_collection(LineCollection(near, colors=GREY, linewidths=0.25, alpha=0.35))
    cmap = {1: GREEN, 2: BLUE, 3: ORANGE, 4: RED, 5: INK}
    for j in c.lora_all:
        h = c.lora_hops.get(j)
        ax.scatter(*xy[j], s=46 if j in c.high else 14, marker="^" if j in c.high else "o", color=cmap.get(h, GREY),
                   edgecolors=INK if j in c.high else "none", linewidths=0.6, zorder=4)
    ax.scatter(*c.bs, s=260, marker="s", color=INK, zorder=5)
    ax.autoscale()


def fig_step2(c, ax):
    import matplotlib.cm as cm
    import matplotlib.colors as mc
    norm = mc.Normalize(1, max(c.depth.values()))
    base(ax, c, {h: cm.Greens(0.25 + 0.7 * norm(c.depth[h])) for h in c.cells})
    from matplotlib.collections import PolyCollection
    ax.add_collection(PolyCollection([corners(h, c.R) for h in c.filled], facecolors="none", edgecolors=RED, hatch="////",
                                     linewidths=0.8))
    ax.autoscale()


def axis_lines(c, cells):
    """Segments between adjacent axis cells."""
    cs = set(cells)
    return [(P.centre(h, c.R), P.centre(g, c.R)) for h in cs for g in P.nbrs(h) if g in cs and h < g]


def fig_step3(c, axs):
    from matplotlib.collections import LineCollection
    p = cells_xy(c, sorted(c.axis0))
    base(axs[0], c)
    axs[0].scatter(p[:, 0], p[:, 1], s=10, color=BLUE, zorder=4, linewidths=0)
    for ax, cells in ((axs[1], c.thin), (axs[2], c.axis)):
        base(ax, c)
        ax.add_collection(LineCollection(axis_lines(c, cells), colors=INK, linewidths=1.6, zorder=4))
    q = cells_xy(c, c.pruned)
    if len(q):
        axs[2].add_collection(LineCollection(axis_lines(c, set(c.pruned) | set(c.axis)), colors=ORANGE, linewidths=1.0, zorder=3))
    for ax in axs:
        ax.autoscale()


def fig_step4(c, axs):
    """Left: trunk, branches, lanes, the two ends, the BS. Right: lateral offset of every cell, cells beyond before the lanes."""
    from matplotlib.collections import LineCollection, PolyCollection
    import matplotlib.cm as cm
    base(axs[0], c)
    lane_cells = set().union(*[set(L["lane"]) | set(L["link"]) for L in c.lanes]) if c.lanes else set()
    br = set().union(*[b["cells"] for b in c.branches]) if c.branches else set()
    tr = list(zip(c.trunk, c.trunk[1:]))
    axs[0].add_collection(LineCollection(axis_lines(c, (br - lane_cells) | set(t for t in c.trunk if any(g in br - lane_cells
                                         for g in P.nbrs(t)))), colors=BLUE, linewidths=1.6, zorder=3))
    axs[0].add_collection(LineCollection([(P.centre(h, c.R), P.centre(g, c.R)) for h in lane_cells | set(c.trunk) | br
                                          for g in P.nbrs(h) if g in lane_cells and h < g or (h in lane_cells and g in
                                          (set(c.trunk) | br) and h < g)], colors=ORANGE, linewidths=1.6, zorder=3))
    axs[0].add_collection(LineCollection([(P.centre(h, c.R), P.centre(g, c.R)) for h, g in tr], colors=INK, linewidths=3.0, zorder=4))
    p0, p1 = P.centre(c.trunk[0], c.R), P.centre(c.trunk[-1], c.R)
    axs[0].scatter(*p0, s=120, color=GREEN, edgecolors=INK, linewidths=0.8, zorder=5)
    axs[0].scatter(*p1, s=120, color=RED, edgecolors=INK, linewidths=0.8, zorder=5)
    axs[0].scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)
    top = max(c.off.values())
    base(axs[1], c, {h: cm.Purples(0.15 + 0.75 * c.off[h] / max(top, 1)) for h in c.cells})
    over = [h for h in c.cells if c.off_before.get(h, 99) > c.offmax]
    axs[1].add_collection(PolyCollection([corners(h, c.R) for h in over], facecolors="none", edgecolors=RED, hatch="////",
                                         linewidths=0.6))
    axs[1].add_collection(LineCollection(axis_lines(c, c.full), colors=INK, linewidths=1.4, zorder=4))
    for ax in axs:
        ax.autoscale()


def fig_step5(c, ax):
    """Smoothed flight path coloured from light (start) to dark (end); transit legs dashed grey; start, end, BS."""
    from matplotlib.collections import LineCollection
    import matplotlib.cm as cm
    base(ax, c)
    total = sum(len(cu) - 1 for cu, tr in c.curves if not tr)
    k = 0
    for cu, tr in c.curves:
        if tr:
            ax.plot(cu[:, 0], cu[:, 1], color=GREY, linewidth=1.4, linestyle=(0, (3, 2)), zorder=3)
            continue
        seg = np.stack([cu[:-1], cu[1:]], axis=1)
        ax.add_collection(LineCollection(seg, colors=[cm.Blues(0.3 + 0.7 * (k + i) / total) for i in range(len(seg))],
                                         linewidths=2.2, zorder=4))
        k += len(seg)
    ax.scatter(*P.centre(c.order[0], c.R), s=120, color=GREEN, edgecolors=INK, linewidths=0.8, zorder=5)
    ax.scatter(*P.centre(c.order[-1], c.R), s=120, color=RED, edgecolors=INK, linewidths=0.8, zorder=5)
    ax.scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)
    ax.autoscale()


def fig_step6(c, ax):
    """Cells coloured by their tour position (light early, dark late), productive order drawn thin."""
    from matplotlib.collections import LineCollection
    import matplotlib.cm as cm
    n = len(c.order)
    base(ax, c, {h: cm.YlGnBu(0.08 + 0.85 * c.proj[h][1] / n) for h in c.cells if h in c.proj})
    seg = [(P.centre(u, c.R), P.centre(v, c.R)) for u, v in zip(c.order, c.order[1:]) if v in P.nbrs(u)]
    ax.add_collection(LineCollection(seg, colors=INK, linewidths=1.0, zorder=4))
    ax.autoscale()


FILLS = ["#d5efe3", "#fde3cf", "#e6dcf5", "#fff1bf", "#f5d5dc", "#e3ecc8", "#ead9c6"]   # no blue: lakes are blue
LAKE_C = "#a9c6e4"                                                                    # lakes in the cluster figures
KIND = {"neck": BLUE, "turn": ORANGE, "transit": GREY, "": INK}


def edge(h, g, R):
    return [p for p in corners(h, R) if any(math.dist(p, q) < 1e-3 for q in corners(g, R))]


def colour(own):
    """Greedy colouring of clusters so that touching clusters differ (as fig_ch_dist_1205.py)."""
    adj = collections.defaultdict(set)
    for h, k in own.items():
        for g in P.nbrs(h):
            if g in own and own[g] != k:
                adj[k].add(own[g])
    col = {}
    for k in sorted(set(own.values()), key=lambda k: (-len(adj[k]), k)):
        used = {col[j] for j in adj[k] if j in col}
        col[k] = min(x for x in range(len(FILLS)) if x not in used)
    return col


def clusters_base(ax, c, own):
    from matplotlib.collections import LineCollection, PolyCollection
    col = colour(own)
    base(ax, c, {h: FILLS[col[own[h]]] for h in own}, lake=LAKE_C)
    ax.add_collection(LineCollection([edge(h, g, c.R) for h in own for g in P.nbrs(h) if g in own and own[g] != own[h] and h < g],
                                     colors=INK, linewidths=1.3, zorder=3))


def chain_lines(ax, c, clusters):
    from matplotlib.collections import LineCollection
    xy = {o["ch"]: c.nodes[o["ch"]][:2] for o in clusters}
    up = [(xy[o["ch"]], xy[o["parent"]]) for o in clusters if o["parent"] != "BS"]
    bs = [(xy[o["ch"]], tuple(c.bs)) for o in clusters if o["parent"] == "BS"]
    ax.add_collection(LineCollection(up, colors=INK, linewidths=1.6, zorder=4))
    ax.add_collection(LineCollection(bs, colors=INK, linewidths=1.0, linestyles=(0, (4, 3)), zorder=4))
    for o in clusters:
        hi = o["ch"] in c.high
        ax.scatter(*xy[o["ch"]], s=190, marker="*", color=SURF if hi else INK, edgecolors=INK, linewidths=0.9, zorder=5)
    ax.scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)


def fig_step7(c, axs):
    """Left: clusters of the dynamic program, tour, cuts coloured by kind. Right: CHs and the LoRa chain."""
    from matplotlib.collections import LineCollection
    own, clusters = c.after7
    clusters_base(axs[0], c, own)
    seg = [(P.centre(u, c.R), P.centre(v, c.R)) for u, v in zip(c.order, c.order[1:]) if v in P.nbrs(u)]
    axs[0].add_collection(LineCollection(seg, colors=GREY, linewidths=1.0, zorder=4))
    for o in clusters[1:]:
        k = o["span"][0]
        q = np.mean([P.centre(c.order[k - 1], c.R), P.centre(c.order[k], c.R)], axis=0)
        axs[0].scatter(*q, s=60, color=KIND[c.cut_kind[k]], edgecolors=SURF, linewidths=0.8, zorder=5)
    clusters_base(axs[1], c, own)
    chain_lines(axs[1], c, clusters)
    for ax in axs:
        ax.autoscale()


def hatch(ax, c, cells, colour):
    from matplotlib.collections import PolyCollection
    ax.add_collection(PolyCollection([corners(h, c.R) for h in cells], facecolors="none", edgecolors=colour, hatch="////",
                                     linewidths=0.6, zorder=3.5))


def fig_step8(c, axs):
    """Left: clusters after the dynamic program. Right: after the connectivity fix and the balance, moved cells hatched."""
    clusters_base(axs[0], c, c.before8)
    clusters_base(axs[1], c, c.after8)
    hatch(axs[1], c, sorted(c.moved8), RED)
    for ax in axs:
        ax.autoscale()


def fig_step9(c, ax):
    """Final CHs and the LoRa chain; star area grows with the relay load; a CH changed by this step leaves a grey dot."""
    from matplotlib.collections import LineCollection
    clusters_base(ax, c, c.after8)
    xy = {o["ch"]: c.nodes[o["ch"]][:2] for o in c.clusters}
    up = [(xy[o["ch"]], xy[o["parent"]]) for o in c.clusters if o["parent"] != "BS"]
    bs = [(xy[o["ch"]], tuple(c.bs)) for o in c.clusters if o["parent"] == "BS"]
    ax.add_collection(LineCollection(up, colors=INK, linewidths=1.6, zorder=4))
    ax.add_collection(LineCollection(bs, colors=INK, linewidths=1.0, linestyles=(0, (4, 3)), zorder=4))
    top = max(o["load9"] for o in c.clusters)
    for k, o in enumerate(c.clusters):
        if c.ch_before9[k] != o["ch"]:
            ax.scatter(*c.nodes[c.ch_before9[k]][:2], s=40, color=GREY, zorder=5)
        hi = o["ch"] in c.high
        ax.scatter(*xy[o["ch"]], s=120 + 480 * o["load9"] / top, marker="*", color=SURF if hi else INK, edgecolors=INK,
                   linewidths=0.9, zorder=5)
    ax.scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)
    ax.autoscale()


def fig_step10(c, ax):
    """Final clusters, tour, CHs and chain; cells moved by the local repair hatched; clusters still violating outlined red."""
    from matplotlib.collections import LineCollection
    clusters_base(ax, c, c.cluster_of)
    hatch(ax, c, sorted(c.repaired), INK)
    for cu, tr in c.curves:
        ax.plot(cu[:, 0], cu[:, 1], color=GREY, linewidth=1.0 if not tr else 0.8, linestyle="-" if not tr else (0, (3, 2)), zorder=3.6)
    bad = {k for k, m in c.shape.items() if m["viol"] > 1e-9}
    own = c.cluster_of
    ax.add_collection(LineCollection([edge(h, g, c.R) for h in own for g in P.nbrs(h) if own[h] in bad and own.get(g) != own[h]],
                                     colors=RED, linewidths=2.4, zorder=4))
    chain_lines(ax, c, c.clusters)
    ax.autoscale()


SLUG = {1: "lora-graph", 2: "depth", 3: "middle-axis", 4: "trunk", 5: "tour", 6: "projection", 7: "dp-cut", 8: "repair",
        9: "final-ch", 10: "shape"}

TITLES = {
    1: ["Bước 1: ô vuông đen là BS; chấm tròn là node LoRa sát đất, tam giác viền đen là node LoRa đặt cao; màu theo số chặng LoRa về BS "
        "(xanh lá 1, xanh dương 2, cam 3, đỏ 4); nét xám là liên kết LoRa có đầu là BS hay node đặt cao"],
    2: ["Bước 2: màu xanh lá càng đậm thì độ sâu càng lớn (số chặng tới vùng trống gần nhất); xanh nhạt là hồ (chỉ để đối chiếu, "
        "thuật toán không đọc); gạch đỏ là vùng trống nhỏ được coi là có mạng"],
    3: ["Bước 3a: cell cực đại địa phương của độ sâu (điểm neo)", "Bước 3b: sau khi làm mảnh cả vùng có mạng, giữ điểm neo",
        "Bước 3c: trục sau khi cắt nhánh giả (nét đen); nét cam là phần bị cắt"],
    4: ["Bước 4a: thân chính (nét đen đậm) từ đầu bắt đầu tour gần BS (chấm xanh lá) tới đầu kia (chấm đỏ); nhánh (xanh dương); làn thêm "
        "cho vùng quá rộng (cam); ô vuông đen là BS",
        "Bước 4b: khoảng lệch ngang (tím càng đậm càng xa trục, tính theo chặng CGW) sau khi thêm làn; gạch đỏ là cell vượt khoảng lệch "
        "tối đa trước khi thêm làn; nét đen là trục kèm làn"],
    5: ["Bước 5: tour ước lượng đã làm trơn, xanh nhạt ở đầu tour, đậm dần về cuối; nét đứt xám là quãng chuyển (quay lại hay nối tắt "
        "qua vùng có mạng); chấm xanh lá là đầu tour, chấm đỏ là cuối tour; ô vuông đen là BS"],
    6: ["Bước 6: cell tô theo vị trí trên tour của cell trục gần nhất theo chặng CGW (vàng nhạt ở đầu tour, xanh đậm ở cuối); nét đen nối "
        "các cell trục liên tiếp theo thứ tự tour"],
    7: ["Bước 7a: cụm do quy hoạch động cắt (màu nhạt, viền đen); nét xám là tour; chấm là điểm cắt: xanh dương ở chỗ thắt, cam ở chỗ "
        "tour đổi hướng gấp, xám ở chỗ tour nhảy qua quãng chuyển, đen ở chỗ thường",
        "Bước 7b: CH của mỗi cụm (sao đen là node sát đất, sao trắng viền đen là node đặt cao); nét liền nối CH với CH nó gửi qua, nét "
        "đứt nối CH gửi thẳng về BS (ô vuông đen)"],
    8: ["Bước 8a: cụm sau quy hoạch động", "Bước 8b: sau khi sửa liền và cân lại; gạch đỏ là cell đổi cụm"],
    9: ["Bước 9: CH chốt (sao đen sát đất, sao trắng đặt cao), sao càng to thì tải chuyển tiếp càng lớn; chấm xám là CH cũ nếu bước này "
        "đổi; nét liền nối CH với CH nó gửi qua, nét đứt nối thẳng về BS"],
    10: ["Bước 10: cụm cuối cùng; gạch đen là cell đổi cụm khi sửa cục bộ; viền đỏ là cụm còn vi phạm hình dạng; nét xám là tour "
         "(đứt: quãng chuyển); sao là CH, nét đen là chuỗi LoRa"],
}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    argv = [a for a in sys.argv[1:] if not a.startswith("--steps")]
    steps = [int(s) for a in sys.argv[1:] if a.startswith("--steps") for s in a.split("=")[1].split(",")] or list(range(1, 11))
    cd, md = argv[0], argv[1]
    m = argv[2] if len(argv) > 2 else "pl-kego-200-disc"
    fig_dir = argv[3] if len(argv) > 3 else f"{sys.path[0]}/../figures"
    a = P.args([cd, md, "/dev/null", "--map", m])
    c = P.run(cd, md, m, a, upto=max(steps))
    for k in steps:
        for lab in (False, True):
            if k == 3:
                fig, axs = plt.subplots(1, 3, figsize=(16, 5.6))
                fig_step3(c, axs)
                axes = list(axs)
            elif k in (4, 7, 8):
                fig, axs = plt.subplots(1, 2, figsize=(14, 6.4))
                {4: fig_step4, 7: fig_step7, 8: fig_step8}[k](c, axs)
                axes = list(axs)
            else:
                fig, ax = plt.subplots(figsize=(8, 7))
                {1: fig_step1, 2: fig_step2, 5: fig_step5, 6: fig_step6, 9: fig_step9, 10: fig_step10}[k](c, ax)
                axes = [ax]
            if lab:
                for ax, t in zip(axes, TITLES[k]):
                    ax.set_title(t, loc="left", fontsize=7.5, wrap=True)
            tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
            fig.savefig(f"{fig_dir}/axis-s{k}-{SLUG[k]}-{tag}{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight",
                        pad_inches=0.05)
            plt.close(fig)
        print(k, c.steps[k])


if __name__ == "__main__":
    main()
