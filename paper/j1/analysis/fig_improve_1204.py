"""Figures of the improved cell building and CH choice (chatlog 463, paper/j1/P0-DEV-vi.md section 8.7), each without text and
-labelled.

    python3 paper/j1/analysis/fig_improve_1204.py FOREST_DIR CELLS_DIR LOG_BEFORE LOG_AFTER [FIG_DIR]

FOREST_DIR holds pl-<site>-<density>-disc after the lift; CELLS_DIR the p0_cells.py summaries prior<0|4|8|auto>-<map>-cells.json
and FOREST_DIR/cells-priorauto/ the default run; LOG_BEFORE and LOG_AFTER are ch_check.py logs (.md) before and after the lift.
  n9-ch-lift      left: Kẻ Gỗ at 816 per km2, clusters after the lift, CHs of the merged CH/CL rule, BS; right: per map, the range
                  of cluster sizes over the cap, before the lift and after;
  n10-prior-flood left: p90 of the relative ETX error of usable links per density, fixed priors 0, 4, 8 and the shadowing
                  prior; right: frames per node per density, every node resending vs neighbour-coverage resending.
"""
import collections, csv, json, math, re, sys

import numpy as np

FW, CD, LB, LA = sys.argv[1:5]
FIG = sys.argv[5] if len(sys.argv) > 5 else f"{sys.path[0]}/../figures"
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
INK, INK2, SURF, LAKE, CELL = "#191919", "#666666", "#ffffff", "#e4e4e4", "#bdbdbd"
ORANGE, BLUE = "#f47230", "#257de0"
GREYS = ["#c7c7c7", "#8f8f8f", "#4d4d4d"]   # fixed prior 0, 4, 8: light to dark
SITES, RHOS = ("kego", "algonquin", "bausau"), (816, 400, 200, 100)


def centre(h, R):
    return (math.sqrt(3) * R * (h[0] + h[1] / 2), 1.5 * R * h[1])


def corners(h, R):
    cx, cy = centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def sizes(log):
    pat = re.compile(r"pl-(\w+)-(\d+)-disc\s+n\s+\d+ K\s+\d+ cap\s+(\d+) floor\s+\d+ sizes (\d+)-(\d+)")
    return {(m[1], int(m[2])): (int(m[3]), int(m[4]), int(m[5])) for m in pat.finditer(open(log).read())}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})

    def save(fig, name, L):
        fig.savefig(f"{FIG}/{name}{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)

    # n9
    W = f"{FW}/pl-kego-816-disc"
    mj = json.load(open(f"{W}/map.json"))
    R = mj["R"]
    dc = list(csv.DictReader(open(f"{W}/domain-cells.csv")))
    lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    rows = [r for k in sorted(set(own.values())) for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    xy = np.array([(float(r["x"]), float(r["y"])) for r in rows])
    candc = {(int(r["q"]), int(r["r"])) for r in rows if float(r["cap"]) > 0.5}
    chs = [int(r["node"]) for r in csv.DictReader(open(f"{FW}/cells-priorauto/pl-kego-816-disc-ch.csv"))]
    before, after = sizes(LB), sizes(LA)
    for L in (False, True):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.6, 1]})
        a1.add_collection(PolyCollection([corners(h, R) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.15))
        hs = sorted(own)
        a1.add_collection(PolyCollection([corners(h, R) for h in hs], facecolors=["#fbd3b5" if h in candc else "#cfe6d8" for h in hs],
                                         edgecolors=SURF, linewidths=0.15))
        segs = []
        for h in hs:
            C = corners(h, R)
            for d in NB:
                n2 = (h[0] + d[0], h[1] + d[1])
                if n2 in own and own[n2] != own[h] and h < n2:
                    sh = [p for p in C if any(math.dist(p, q) < 1e-3 for q in corners(n2, R))]
                    if len(sh) == 2:
                        segs.append(sh)
        a1.add_collection(LineCollection(segs, colors=INK, linewidths=1.0))
        a1.scatter(xy[chs, 0], xy[chs, 1], s=150, marker="*", color=INK, zorder=4)
        a1.plot(*mj["bs"], "^", color=INK, ms=9)
        a1.autoscale(); a1.set_aspect("equal"); a1.axis("off")
        x = 0
        ticks = []
        for site in SITES:
            for rho in RHOS:
                for k, (src, col) in enumerate(((before, CELL), (after, INK))):
                    cap, lo, hi = src[(site, rho)]
                    a2.plot([x + 0.32 * k] * 2, [lo / cap, hi / cap], color=col, lw=4, solid_capstyle="butt")
                ticks.append(x + 0.16)
                x += 1
            x += 0.6
        a2.axhline(1.0, color=ORANGE, lw=1.2)
        a2.set_ylim(0.5, 1.03)
        a2.set_xticks(ticks)
        a2.spines[["top", "right"]].set_visible(False)
        if L:
            a1.set_title("Kẻ Gỗ, 816 node/km², sau bước nâng cụm: cell cam nhạt có ứng viên CH, xanh nhạt không có,\n"
                         "xám là hồ; viền đen ranh giới cụm, sao là CH (kiêm CL của cell), tam giác là trạm gốc", loc="left", fontsize=8)
            a2.set_title("Kích thước cụm chia cho sức chứa, từ nhỏ nhất tới lớn nhất:\nxám trước, đen sau bước nâng cụm; vạch cam là sức chứa",
                         loc="left", fontsize=8)
            a2.set_xticklabels([f"{s[:2]} {r}" for s in SITES for r in RHOS], rotation=90, fontsize=7)
        else:
            a2.set_xticklabels([]); a2.set_yticklabels([])
        save(fig, "n9-ch-lift", L)

    # n10
    S = {}
    for pr in ("0", "4", "8", "auto"):
        for site in SITES:
            for rho in RHOS:
                S[(pr, site, rho)] = json.load(open(f"{CD}/prior{pr}-pl-{site}-{rho}-disc-cells.json"))
    xs = np.arange(len(RHOS))
    for L in (False, True):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
        for pr, col, lw in (("0", GREYS[0], 2), ("4", GREYS[1], 2), ("8", GREYS[2], 2), ("auto", ORANGE, 2.6)):
            v = [np.mean([S[(pr, s, r)]["links"]["etx_error"]["p90"] for s in SITES]) for r in RHOS]
            a1.plot(xs, v, color=col, lw=lw, marker="o", ms=6, label={"auto": "theo shadowing"}.get(pr, f"cố định {pr}"))
        for key, col, lab in (("per_node_all", INK2, "mọi node phát lại"), ("per_node", BLUE, "phát lại theo vùng phủ")):
            v = [np.mean([S[("auto", s, r)]["frames"][key] for s in SITES]) for r in RHOS]
            a2.plot(xs, v, color=col, lw=2.2, marker="o", ms=6, label=lab)
        for ax in (a1, a2):
            ax.set_xticks(xs)
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
        a1.set_ylim(0, None); a2.set_ylim(0, None)
        if L:
            a1.set_xticklabels([f"{r}/km²" for r in RHOS]); a2.set_xticklabels([f"{r}/km²" for r in RHOS])
            a1.set_title("Sai số tương đối của ETX ước lượng, phân vị 90 % (trung bình ba miền)", loc="left", fontsize=9)
            a2.set_title("Số khung mỗi node khi dựng cell (hello, bản tin hàng xóm, quảng bá)", loc="left", fontsize=9)
            a1.legend(frameon=False, fontsize=8); a2.legend(frameon=False, fontsize=8)
        else:
            a1.set_xticklabels([]); a2.set_xticklabels([]); a1.set_yticklabels([]); a2.set_yticklabels([])
        save(fig, "n10-prior-flood", L)


if __name__ == "__main__":
    main()
