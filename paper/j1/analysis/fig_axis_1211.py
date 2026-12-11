"""Figures of the route variant of the axis clustering (p0_axis.py --route passes, chatlog 512), without text and -labelled.

    python3 paper/j1/analysis/fig_axis_1211.py CELLS_DIR MAP_DIR MAP [FIG_DIR] [--what=passes,route,clusters] [--slack=2]

MAP all:  axis512-routes-12maps.png: the new route on the 12 maps;
passes:   axis512-passes-<site><density>.png: the pass region (wide pieces, axis lines kept and peeled, lanes) and the walk;
route:    axis512-route-<site><density>.png: the old tour (trunk, branches, lanes) next to the new route, both smoothed;
clusters: axis512-clusters-<site><density>.png: final clusters, CHs and LoRa chain of the old and of the new.
Lakes come from the map file for context only; the algorithm does not read them.
"""
import sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import p0_axis as P  # noqa: E402
import fig_axis_1206 as F  # noqa: E402

INK, GREY, ORANGE, RED, GREEN, BLUE = F.INK, F.GREY, F.ORANGE, F.RED, F.GREEN, F.BLUE
WIDE = "#fde3cf"            # wide pieces: light orange


def route(ax, c):
    """Smoothed flight from light (start) to dark (end); transit legs dashed grey; straight legs from and to the BS dotted."""
    from matplotlib.collections import LineCollection
    import matplotlib.cm as cm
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
    p0, p1 = np.array(P.centre(c.order[0], c.R)), np.array(P.centre(c.order[-1], c.R))
    for p in (p0, p1):
        ax.plot([c.bs[0], p[0]], [c.bs[1], p[1]], color=GREY, linewidth=1.0, linestyle=(0, (1, 2)), zorder=2)
    ax.scatter(*p0, s=120, color=GREEN, edgecolors=INK, linewidths=0.8, zorder=5)
    ax.scatter(*p1, s=120, color=RED, edgecolors=INK, linewidths=0.8, zorder=5)
    ax.scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)


def fig_passes(c, axs):
    """Left: wide pieces (light orange), axis lines kept (black) and peeled (grey), lanes (orange), cells beyond the lateral
    offset before the lanes (red hatch). Right: the route."""
    from matplotlib.collections import LineCollection
    W = set().union(*(w["cells"] for w in c.wides))
    F.base(axs[0], c, {h: WIDE for h in W if h in set(c.cells)})
    keep = set(c.U) - W
    axs[0].add_collection(LineCollection(F.axis_lines(c, set(c.peeled) | keep), colors=GREY, linewidths=1.0, zorder=3))
    axs[0].add_collection(LineCollection(F.axis_lines(c, keep | {h for h in W if any(g in keep for g in P.nbrs(h))}), colors=INK,
                                         linewidths=1.8, zorder=4))
    lanes = [(P.centre(u, c.R), P.centre(v, c.R)) for L in c.lanes for path in (L["lane"],) for u, v in zip(path, path[1:])]
    lanes += [(P.centre(u, c.R), P.centre(v, c.R)) for L in c.lanes for u, v in zip(L["link"], L["link"][1:])]
    axs[0].add_collection(LineCollection(lanes, colors=ORANGE, linewidths=1.8, zorder=4))
    F.hatch(axs[0], c, [h for h in c.cells if c.off_before.get(h, 99) > c.offmax], RED)
    walk = [(P.centre(u, c.R), P.centre(v, c.R)) for u, v in zip(c.walk, c.walk[1:] + c.walk[:1]) if v in P.nbrs(u)]
    axs[0].add_collection(LineCollection(walk, colors=BLUE, linewidths=0.8, zorder=3.5))
    axs[0].scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)
    F.base(axs[1], c)
    route(axs[1], c)
    for ax in axs:
        ax.autoscale()


LEGEND = {
    "passes": "Trái: dải rộng tô cam nhạt; nét xanh mảnh là đường men biên, chạy dọc hai mép dải rộng (trục chính ép sang một bên, trục "
              "phụ song song ở bên kia) và theo trục giữ lại ở chỗ hẹp (nét đen); nét xám là phần trục bỏ vì các lượt khác đã phủ; nét "
              "cam là làn cho chỗ còn sót; gạch đỏ là cell vượt khoảng lệch tối đa trước khi thêm làn. Phải: đường bay mới đã làm trơn, "
              "xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; chấm xanh lá là đầu, chấm đỏ là cuối; nét chấm là đoạn "
              "bay thẳng từ BS (ô vuông đen) tới đầu và từ cuối về BS.",
    "route": "Đường bay đã làm trơn, xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển (bay lại hay nối tắt); chấm xanh lá "
             "là đầu, chấm đỏ là cuối; nét chấm là đoạn bay thẳng từ BS (ô vuông đen) tới đầu và từ cuối về BS.",
    "clusters": "Cụm cuối cùng sau bước 10 (màu nhạt, viền đen); viền đỏ là cụm còn vi phạm hình dạng; gạch đen là cell đổi cụm khi sửa "
                "cục bộ; nét xám là đường bay (đứt: quãng chuyển); sao là CH (trắng: node đặt cao), nét đen là chuỗi LoRa, nét đứt nối "
                "thẳng về BS.",
    "grid": "Đường bay mới trên 12 bản đồ, hàng trên xuống: Kẻ Gỗ, Algonquin, Bàu Sấu; cột trái sang: 100, 200, 400, 816 node/km². "
            "Xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; nét chấm là đoạn bay thẳng từ BS và về BS.",
}
PANELS = {"passes": ["Vùng đặt lượt bay", "Đường bay mới"], "route": ["Bản cũ: thân chính, nhánh và làn", "Bản mới: đường men biên"],
          "clusters": ["Bản cũ", "Bản mới"]}
SITES = [("kego", "Kẻ Gỗ"), ("algonquin", "Algonquin"), ("bausau", "Bàu Sấu")]


def grid(cd, md, slack, fig_dir, plt):
    """The new route on the 12 maps, sites in rows, densities in columns."""
    runs = {(s, d): P.run(cd, md, f"pl-{s}-{d}-disc", P.args([cd, md, "/dev/null", "--map", f"pl-{s}-{d}-disc", "--route", "passes",
                                                              "--slack", slack])) for s, _ in SITES for d in (100, 200, 400, 816)}
    for lab in (False, True):
        fig, axs = plt.subplots(3, 4, figsize=(18, 13.5))
        for i, (s, name) in enumerate(SITES):
            for j, d in enumerate((100, 200, 400, 816)):
                c = runs[(s, d)]
                F.base(axs[i][j], c)
                route(axs[i][j], c)
                axs[i][j].autoscale()
                if lab:
                    axs[i][j].set_title(f"{name} {d}", fontsize=9)
        if lab:
            fig.suptitle(LEGEND["grid"], x=0.01, ha="left", fontsize=9, wrap=True)
        fig.savefig(f"{fig_dir}/axis512-routes-12maps{'-labelled' if lab else ''}.png", dpi=110, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": F.SURF, "axes.facecolor": F.SURF})
    argv = [x for x in sys.argv[1:] if not x.startswith("--")]
    slack = [x.split("=")[1] for x in sys.argv[1:] if x.startswith("--slack")] or ["2"]
    what = [w for x in sys.argv[1:] if x.startswith("--what") for w in x.split("=")[1].split(",")] or ["passes", "route", "clusters"]
    cd, md, m = argv[0], argv[1], argv[2]
    fig_dir = argv[3] if len(argv) > 3 else f"{sys.path[0]}/../figures"
    if m == "all":
        grid(cd, md, slack[0], fig_dir, plt)
        print("grid")
        return
    tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
    new = P.run(cd, md, m, P.args([cd, md, "/dev/null", "--map", m, "--route", "passes", "--slack", slack[0]]))
    old = P.run(cd, md, m, P.args([cd, md, "/dev/null", "--map", m])) if {"route", "clusters"} & set(what) else None
    for w in what:
        for lab in (False, True):
            fig, axs = plt.subplots(1, 2, figsize=(15, 6.6))
            if w == "passes":
                fig_passes(new, axs)
            elif w == "route":
                for ax, c in zip(axs, (old, new)):
                    F.base(ax, c)
                    route(ax, c)
                    ax.autoscale()
            else:
                for ax, c in zip(axs, (old, new)):
                    F.fig_step10(c, ax)
            if lab:
                for ax, t in zip(axs, PANELS[w]):
                    ax.set_title(t, loc="left", fontsize=9)
                fig.suptitle(LEGEND[w], x=0.01, y=1.02, ha="left", fontsize=8, wrap=True)
            fig.savefig(f"{fig_dir}/axis512-{w}-{tag}{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
            plt.close(fig)
        print(w, tag)


if __name__ == "__main__":
    main()
