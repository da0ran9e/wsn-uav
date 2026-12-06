"""Step figures of the centralized clustering by a network axis (p0_axis.py, REVIEW mục 4.9, chatlog 480), without text and -labelled.

    python3 paper/j1/analysis/fig_axis_1206.py CELLS_DIR MAP_DIR [MAP] [FIG_DIR] [--steps 1,2,3]

Draws one figure per step, axis-s<k>-<what>-<site><density>.png (and -labelled), e.g. axis-s3-middle-axis-kego200.png: lakes from the
map file are drawn for context only; the algorithm does not read them.
"""
import math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import p0_axis as P  # noqa: E402

INK, SURF, LAKE, LAND, EMPTY = "#191919", "#ffffff", "#d6e4f0", "#eeeeee", "#fafafa"
ORANGE, RED, BLUE, GREEN, GREY = "#f47230", "#c0392b", "#257de0", "#00b894", "#9a9a9a"


def corners(h, R):
    cx, cy = P.centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def base(ax, c, fill=None, cmap=None):
    """Lakes, then networked cells (fill: cell -> colour)."""
    from matplotlib.collections import PolyCollection
    ax.add_collection(PolyCollection([corners(h, c.R) for h in c.lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.3))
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


SLUG = {1: "lora-graph", 2: "depth", 3: "middle-axis", 4: "trunk", 5: "tour", 6: "projection"}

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
}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    argv = [a for a in sys.argv[1:] if not a.startswith("--steps")]
    steps = [int(s) for a in sys.argv[1:] if a.startswith("--steps") for s in a.split("=")[1].split(",")] or [1, 2, 3, 4, 5, 6]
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
            elif k == 4:
                fig, axs = plt.subplots(1, 2, figsize=(14, 6.4))
                fig_step4(c, axs)
                axes = list(axs)
            else:
                fig, ax = plt.subplots(figsize=(8, 7))
                {1: fig_step1, 2: fig_step2, 5: fig_step5, 6: fig_step6}[k](c, ax)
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
