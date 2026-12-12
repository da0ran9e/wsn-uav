"""Figures of the smoothed-boundary route of the axis clustering (p0_axis.py --route smooth, p0_smooth.py, chatlog 513), without
text and -labelled.

    python3 paper/j1/analysis/fig_axis_1212.py CELLS_DIR MAP_DIR MAP [FIG_DIR] [--what=smooth,route,clusters] [--opt=VALUE ...]

MAP all:  axis513-routes-12maps[-<option><value>].png: the smooth route on the 12 maps (with --what=parallel:
          axis517-routes-12maps[...].png, the route of --route parallel);
smooth:   axis513-smooth-<site><density>.png: the networked area and its smoothed boundary; the pass region (wide pieces, skeleton,
          walk); the smoothed flight path;
route:    axis513-route-<site><density>.png: the routes of --route passes (mục 512) and --route smooth side by side;
clusters: axis513-clusters-<site><density>.png: final clusters, CHs and LoRa chain of the two;
parallel: axis517-parallel-<site><density>[-<option><value>].png: --route parallel (mục 514-518): smoothed boundary and main axis;
          the band nearer the edge than the wished distance, the main pass and the passes of the way back; the smoothed flight path.
Options --smooth=, --slack=, --grid=, --edge-min=, --min-pass= are passed to p0_axis.py. Lakes come from the map file for context only.
"""
import sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import p0_axis as P  # noqa: E402
import fig_axis_1206 as F  # noqa: E402
import fig_axis_1211 as F2  # noqa: E402

INK, GREY, ORANGE, BLUE = F.INK, F.GREY, F.ORANGE, F.BLUE


def raster_extent(Rs):
    g = Rs["g"]
    return [Rs["X"][0] - g / 2, Rs["X"][-1] + g / 2, Rs["Y"][0] - g / 2, Rs["Y"][-1] + g / 2]


def fig_smooth(c, axs):
    """Left: networked cells, smoothed boundary (black). Middle: wide pass region (light orange), skeleton kept (black), walk
    (blue). Right: the smoothed flight path."""
    from matplotlib.colors import ListedColormap
    Rs = c.raster
    ext = raster_extent(Rs)
    F.base(axs[0], c)
    axs[0].contour(Rs["X"], Rs["Y"], Rs["Ms"].astype(float), levels=[0.5], colors=INK, linewidths=1.6, zorder=4)
    F.base(axs[1], c)
    axs[1].imshow(np.ma.masked_where(~Rs["W"], Rs["W"]), origin="lower", extent=ext, cmap=ListedColormap([F2.WIDE]), alpha=0.9,
                  zorder=2, interpolation="nearest")
    sk = np.array([p for p in Rs["U"] if p in Rs["sk"]])
    if len(sk):
        axs[1].scatter(Rs["X"][sk[:, 1]], Rs["Y"][sk[:, 0]], s=0.6, color=INK, zorder=4, linewidths=0)
    w = np.array(c.walk)
    axs[1].plot(Rs["X"][w[:, 1]], Rs["Y"][w[:, 0]], color=BLUE, linewidth=0.7, zorder=3.5)
    axs[1].contour(Rs["X"], Rs["Y"], Rs["Ms"].astype(float), levels=[0.5], colors=GREY, linewidths=0.8, zorder=3)
    axs[1].scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)
    F.base(axs[2], c)
    F2.route(axs[2], c)
    for ax in axs:
        ax.autoscale()


def fig_parallel(c, axs):
    """Left: smoothed boundary (black) and the main axis (red). Middle: the band nearer the edge than the wished distance (light
    orange: the distance of the main pass on its side, the falling distance of the way back on the other), main pass pushed to one
    side (red) and the passes of the way back (blue). Right: the smoothed flight path."""
    Rs = c.raster
    DL, DR = Rs["Dside"][c.side], Rs["Dside"][-c.side]
    band = Rs["Ms"] & (((DL < c.steps[4]["edge_max_m"]) & (DL <= DR)) | ((DR < Rs["delta"]) & (DR < DL)))
    axs[1].contourf(Rs["X"], Rs["Y"], band.astype(float), levels=[0.5, 1.5], colors=[F2.WIDE], zorder=3)
    for ax in axs[:2]:
        F.base(ax, c)
        ax.contour(Rs["X"], Rs["Y"], Rs["Ms"].astype(float), levels=[0.5], colors=INK, linewidths=1.4, zorder=4)
    axs[0].plot(c.axis[:, 0], c.axis[:, 1], color=F.RED, linewidth=2.4, zorder=5)
    axs[1].plot(c.pieces[0][:, 0], c.pieces[0][:, 1], color=F.RED, linewidth=2.4, zorder=5)
    for p in c.pieces[1:]:
        axs[1].plot(p[:, 0], p[:, 1], color=BLUE, linewidth=2.4, zorder=5)
    for ax in axs[:2]:
        ax.scatter(*c.bs, s=200, marker="s", color=INK, zorder=5)
    F.base(axs[2], c)
    F2.route(axs[2], c)
    for ax in axs:
        ax.autoscale()


LEGEND = {
    "smooth": "Trái: cell có mạng (xám nhạt), hồ (xanh nhạt), nét đen là ranh giới đất liền đã làm mịn. Giữa: vùng đặt lượt bay ở dải rộng "
              "(cam nhạt), đường xương giữ lại ở chỗ hẹp (đen), đường men biên trên lưới điểm ảnh (xanh mảnh), ranh giới đã làm mịn "
              "(xám). Phải: đường bay đã làm trơn, xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; chấm xanh lá là đầu, "
              "chấm đỏ là cuối; nét chấm là đoạn bay thẳng từ BS (ô vuông đen) ra và về BS.",
    "route": "Đường bay đã làm trơn, xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; chấm xanh lá là đầu, chấm đỏ là cuối; "
             "nét chấm là đoạn bay thẳng từ BS (ô vuông đen) ra và về BS.",
    "clusters": F2.LEGEND["clusters"],
    "parallel": "Trái: ranh giới đất liền đã làm mịn (đen) và trục chính (đỏ), đường dài nhất trên đường xương. Giữa: dải gần biên hơn "
                "khoảng cách ưu tiên (cam nhạt; bên lượt chính rộng đều, bên kia hẹp dần về cuối đường về, không dưới tầm phủ của UAV), "
                "lượt bay chính (đỏ) ép sang một bên ở chỗ rộng, các lượt quay về (xanh dương) chạy theo dải, cách biên một khoảng và "
                "cách nhau gấp đôi khoảng đó. Phải: đường bay đã làm trơn, xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; "
                "chấm xanh lá là đầu, chấm đỏ là cuối; nét chấm là đoạn bay thẳng từ BS (ô vuông đen) ra và về BS.",
    "grid-parallel": "Một trục chính và các lượt quay về theo dải khoảng cách ưu tiên (mục 514-517), 12 bản đồ, hàng trên xuống: Kẻ Gỗ, "
                     "Algonquin, Bàu Sấu; cột trái sang: 100, 200, 400, 816 node/km². Xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là "
                     "quãng chuyển; nét chấm là đoạn bay thẳng từ BS và về BS.",
    "grid": "Đường bay trên ranh giới đã làm mịn, 12 bản đồ, hàng trên xuống: Kẻ Gỗ, Algonquin, Bàu Sấu; cột trái sang: 100, 200, 400, "
            "816 node/km². Xanh nhạt ở đầu, đậm dần về cuối; nét đứt xám là quãng chuyển; nét chấm là đoạn bay thẳng từ BS và về BS.",
}
PANELS = {"smooth": ["Ranh giới đã làm mịn", "Vùng đặt lượt bay", "Đường bay"],
          "parallel": ["Trục chính", "Lượt chính ép sang một bên, các lượt quay về theo dải", "Đường bay"],
          "route": ["Đường men biên (mục 512)", "Đường trên ranh giới đã làm mịn"], "clusters": ["Đường men biên", "Ranh giới đã làm mịn"]}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": F.SURF, "axes.facecolor": F.SURF})
    argv = [x for x in sys.argv[1:] if not x.startswith("--")]
    opts = [y for x in sys.argv[1:] if x.startswith("--") and not x.startswith("--what") for y in x.split("=", 1)]
    what = [w for x in sys.argv[1:] if x.startswith("--what") for w in x.split("=")[1].split(",")] or ["smooth", "route", "clusters"]
    cd, md, m = argv[0], argv[1], argv[2]
    fig_dir = argv[3] if len(argv) > 3 else f"{sys.path[0]}/../figures"
    run = lambda mm, route, extra: P.run(cd, md, mm, P.args([cd, md, "/dev/null", "--map", mm, "--route", route] + extra))  # noqa: E731
    suffix = "".join(f"-{opts[k].strip('-')}{opts[k + 1]}" for k in range(0, len(opts), 2))   # options in the name of the grid
    if m == "all":
        route = "parallel" if "parallel" in what else "smooth"
        for lab in (False, True):
            fig, axs = plt.subplots(3, 4, figsize=(18, 13.5))
            for i, (s, name) in enumerate(F2.SITES):
                for j, d in enumerate((100, 200, 400, 816)):
                    c = run(f"pl-{s}-{d}-disc", route, opts) if not lab else cache[(s, d)]
                    if not lab:
                        cache[(s, d)] = c
                    F.base(axs[i][j], c)
                    F2.route(axs[i][j], c)
                    axs[i][j].autoscale()
                    if lab:
                        axs[i][j].set_title(f"{name} {d}", fontsize=9)
            if lab:
                fig.suptitle(LEGEND["grid" if route == "smooth" else "grid-parallel"], x=0.01, ha="left", fontsize=9, wrap=True)
            fig.savefig(f"{fig_dir}/{'axis513' if route == 'smooth' else 'axis517'}-routes-12maps{suffix}{'-labelled' if lab else ''}.png",
                        dpi=110, bbox_inches="tight", pad_inches=0.05)
            plt.close(fig)
        print("grid")
        return
    tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
    new = run(m, "smooth", opts) if {"smooth", "route", "clusters"} & set(what) else None
    par = run(m, "parallel", opts) if "parallel" in what else None
    old = run(m, "passes", []) if {"route", "clusters"} & set(what) else None
    for w in what:
        for lab in (False, True):
            if w == "smooth":
                fig, axs = plt.subplots(1, 3, figsize=(21, 6.6))
                fig_smooth(new, axs)
            elif w == "parallel":
                fig, axs = plt.subplots(1, 3, figsize=(21, 6.6))
                fig_parallel(par, axs)
            else:
                fig, axs = plt.subplots(1, 2, figsize=(15, 6.6))
                for ax, c in zip(axs, (old, new)):
                    if w == "route":
                        F.base(ax, c)
                        F2.route(ax, c)
                        ax.autoscale()
                    else:
                        F.fig_step10(c, ax)
            if lab:
                for ax, t in zip(axs, PANELS[w]):
                    ax.set_title(t, loc="left", fontsize=9)
                fig.suptitle(LEGEND[w], x=0.01, y=1.02, ha="left", fontsize=8, wrap=True)
            name = f"axis517-{w}" if w == "parallel" else f"axis513-{w}"
            fig.savefig(f"{fig_dir}/{name}-{tag}{suffix if w == 'parallel' else ''}{'-labelled' if lab else ''}.png", dpi=150,
                        bbox_inches="tight", pad_inches=0.05)
            plt.close(fig)
        print(w, tag)


cache = {}

if __name__ == "__main__":
    main()
