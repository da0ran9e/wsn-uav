"""Figures of the new deployment step (chatlog 459-460, paper/j1/P0-DEV-vi.md section 7), each without text and -labelled.

    python3 paper/j1/analysis/fig_deploy_1204.py FOREST_DIR LEVELS_JSON [FIG_DIR]

FOREST_DIR holds pl-<site>-<density>-<uniform|disc> (forest_map.py --strong 0.05 at 816, 400, 200, 100 nodes per km2) and
cells/ (p0_cells.py on the disc maps); LEVELS_JSON is p0_place.py's output on all of them.
  n5-place-levels  Kẻ Gỗ, the same 600 m square: uniform and near-even placement at 816 and 200 nodes per km2;
  n6-mesh-levels   per density: breaks of the uniform placement, relays the near-even one needed (per 1000 nodes);
  n7-cell-build    one cell of Kẻ Gỗ at 816 per km2 built by the distributed algorithm: links, routes to the CL, CL, CGWs;
  n8-ch-select     Kẻ Gỗ at 816 per km2: cells holding a CH candidate, clusters, CHs, BS; cluster sizes against the cap.
Relays are recognised by sitting on a pixel centre (x and y at 5 m modulo 10 m), where forest_map.py's repair puts them.
"""
import collections, csv, glob, json, math, os, sys

import numpy as np

FW, LEV = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = sys.argv[3] if len(sys.argv) > 3 else f"{HERE}/../figures"
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
INK, INK2, SURF, LAKE, CELL = "#191919", "#666666", "#ffffff", "#e4e4e4", "#bdbdbd"
CAT = ["#f47230", "#257de0", "#00b894"]   # Kẻ Gỗ, Algonquin, Bàu Sấu as in rv2-boxes
ORANGE, BLUE = "#f47230", "#257de0"


def centre(h, R):
    return (math.sqrt(3) * R * (h[0] + h[1] / 2), 1.5 * R * h[1])


def corners(h, R):
    cx, cy = centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def load(W):
    mj = json.load(open(f"{W}/map.json"))
    dc = list(csv.DictReader(open(f"{W}/domain-cells.csv")))
    land = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "land"]
    lakes = [(int(r["q"]), int(r["r"])) for r in dc if r["type"] == "lake"]
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    rows = [r for k in sorted(set(own.values())) for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    xy = np.array([(float(r["x"]), float(r["y"])) for r in rows])
    cap = np.array([float(r["cap"]) for r in rows])
    cell = [(int(r["q"]), int(r["r"])) for r in rows]
    relay = np.array([abs((x % 10) - 5) < 1e-6 and abs((y % 10) - 5) < 1e-6 for x, y in xy])
    return mj, land, lakes, own, xy, cap, cell, relay


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection, LineCollection
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})

    def save(fig, name, L):
        fig.savefig(f"{FIG}/{name}{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)

    def frame(ax, c, w):
        ax.set_xlim(c[0] - w, c[0] + w); ax.set_ylim(c[1] - w, c[1] + w); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s_ in ax.spines.values():
            s_.set_color(CELL)

    # n5: placement at two densities, the same square of Kẻ Gỗ (the land cell of the 816 map with most land cells around it)
    D = {(rho, pl): load(f"{FW}/pl-kego-{rho}-{pl}") for rho in (816, 200) for pl in ("uniform", "disc")}
    mj, land, *_ = D[(816, "disc")]
    P = np.array([centre(h, mj["R"]) for h in land])
    c0 = P[np.argmax([(np.abs(P - p).max(axis=1) <= 300).sum() for p in P])]
    w = 300
    for L in (False, True):
        fig, axs = plt.subplots(2, 2, figsize=(10, 10))
        for (i, pl), (j, rho) in [((i, pl), (j, rho)) for i, pl in enumerate(("uniform", "disc")) for j, rho in enumerate((816, 200))]:
            ax = axs[i, j]
            mj, land, lakes, own, xy, cap, cell, relay = D[(rho, pl)]
            R = mj["R"]
            ax.add_collection(PolyCollection([corners(h, R) for h in lakes], facecolors=LAKE, edgecolors=SURF, linewidths=0.5))
            ax.add_collection(PolyCollection([corners(h, R) for h in land], facecolors="none", edgecolors=CELL, linewidths=0.7))
            b = (np.abs(xy - c0) <= w).all(axis=1)
            st = cap > 0.5
            ax.scatter(xy[b & ~st & ~relay, 0], xy[b & ~st & ~relay, 1], s=9, color=INK2, linewidths=0)
            ax.scatter(xy[b & st, 0], xy[b & st, 1], s=36, marker="D", color=ORANGE, edgecolors=INK, linewidths=0.4)
            ax.scatter(xy[b & relay, 0], xy[b & relay, 1], s=36, marker="s", color=BLUE, edgecolors=INK, linewidths=0.4)
            frame(ax, c0, w)
            if L:
                ax.set_title(f"{'Ngẫu nhiên đều' if pl == 'uniform' else 'Giãn cách gần đều'}, {rho} node/km², R = {R:g} m",
                             loc="left", fontsize=9)
        if L:
            fig.suptitle("Kẻ Gỗ, ô 600 m: chấm xám là node thường, thoi cam là node mạnh, vuông xanh là node chuyển tiếp thêm khi vá, "
                         "viền xám là cell, ô xám là hồ", x=0.02, ha="left", fontsize=9)
        save(fig, "n5-place-levels", L)

    # n6: mesh at each density
    lev = json.load(open(LEV))
    sites, rhos = ("kego", "algonquin", "bausau"), (816, 400, 200, 100)
    get = lambda s, rho, pl: next(r for r in lev if r["work"] == f"pl-{s}-{rho}-{pl}")
    for L in (False, True):
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
        x = np.arange(len(rhos))
        for k, s in enumerate(sites):
            br = [get(s, r, "uniform")["components"] - 1 + get(s, r, "uniform")["split_cells"] for r in rhos]
            rl = [1000 * get(s, r, "disc")["relays"] / get(s, r, "disc")["nodes"] for r in rhos]
            a1.bar(x + (k - 1) * 0.26, br, width=0.24, color=CAT[k])
            a2.bar(x + (k - 1) * 0.26, rl, width=0.24, color=CAT[k])
        for ax in (a1, a2):
            ax.set_yscale("symlog", linthresh=1)
            ax.set_xticks(x)
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
        if L:
            a1.set_xticklabels([f"{r}/km²" for r in rhos]); a2.set_xticklabels([f"{r}/km²" for r in rhos])
            a1.set_title("Rải ngẫu nhiên đều: số chỗ vỡ (mảnh thừa + cell bị chia)", loc="left", fontsize=9)
            a2.set_title("Rải giãn cách gần đều: node chuyển tiếp thêm trên 1000 node", loc="left", fontsize=9)
            for k, s in enumerate(("Kẻ Gỗ", "Algonquin", "Bàu Sấu")):
                a1.bar([0], [0], color=CAT[k], label=s)
            a1.legend(frameon=False, fontsize=8)
        else:
            a1.set_xticklabels([]); a2.set_xticklabels([]); a1.set_yticklabels([]); a2.set_yticklabels([])
        save(fig, "n6-mesh-levels", L)

    # n7: one cell of Kẻ Gỗ 816 built by the distributed algorithm
    W = f"{FW}/pl-kego-816-disc"
    mj, land, lakes, own, xy, cap, cell, relay = load(W)
    R = mj["R"]
    name = os.path.basename(W)
    crow = {(int(r["q"]), int(r["r"])): r for r in csv.DictReader(open(f"{FW}/cells/{name}-cells.csv"))}
    routes = {int(r["node"]): int(r["next"]) for r in csv.DictReader(open(f"{FW}/cells/{name}-routes.csv")) if r["role"] == "CL"}
    cgw = list(csv.DictReader(open(f"{FW}/cells/{name}-cgw.csv")))
    cands = [h for h, r in crow.items() if int(r["strong"]) > 0 and int(r["cl_strong"]) == 1 and all((h[0] + d[0], h[1] + d[1]) in crow for d in NB)]
    h0 = sorted(cands, key=lambda h: (abs(int(crow[h]["nodes"]) - 23), h))[0]
    by = collections.defaultdict(list)
    for j, h in enumerate(cell):
        by[h].append(j)
    ring = [h0] + [(h0[0] + d[0], h0[1] + d[1]) for d in NB]
    for L in (False, True):
        fig, ax = plt.subplots(figsize=(7, 7))
        ax.add_collection(PolyCollection([corners(h, R) for h in ring], facecolors="none", edgecolors=CELL, linewidths=0.8))
        ax.add_collection(PolyCollection([corners(h0, R)], facecolors="none", edgecolors=INK, linewidths=1.4))
        J = by[h0]
        segs = [(xy[j], xy[routes[j]]) for j in J if routes[j] >= 0]
        ax.add_collection(LineCollection(segs, colors=INK, linewidths=1.0))
        gw = [g for g in cgw if (int(g["qA"]), int(g["rA"])) == h0 or (int(g["qB"]), int(g["rB"])) == h0]
        ax.add_collection(LineCollection([(xy[int(g["gwA"])], xy[int(g["gwB"])]) for g in gw], colors=BLUE, linewidths=2.0))
        other = [j for h in ring[1:] for j in by.get(h, [])]
        ax.scatter(xy[other, 0], xy[other, 1], s=8, color=CELL, linewidths=0)
        st = [j for j in J if cap[j] > 0.5]
        ax.scatter(xy[J, 0], xy[J, 1], s=26, color=INK2, linewidths=0, zorder=3)
        ax.scatter(xy[st, 0], xy[st, 1], s=60, marker="D", color=ORANGE, edgecolors=INK, linewidths=0.5, zorder=4)
        gws = [int(g["gwA"]) for g in gw] + [int(g["gwB"]) for g in gw]
        ax.scatter(xy[gws, 0], xy[gws, 1], s=55, marker="s", color=BLUE, edgecolors=INK, linewidths=0.5, zorder=4)
        cl = int(crow[h0]["cl"])
        ax.scatter(*xy[cl], s=320, facecolors="none", edgecolors=INK, linewidths=2.2, zorder=5)
        c = centre(h0, R)
        frame(ax, c, 1.9 * R)
        if L:
            ax.set_title("Một cell của Kẻ Gỗ: nét đen là chặng tới CL, vòng đen là CL, thoi cam là node mạnh, vuông xanh là CGW, nét xanh là "
                         "liên kết CGW sang cell kề", loc="left", fontsize=8)
        save(fig, "n7-cell-build", L)

    # n8: CH selection on Kẻ Gỗ 816
    chs = list(csv.DictReader(open(f"{W}/ch.csv")))
    candc = {cell[j] for j in np.flatnonzero(cap > 0.5)}
    sizes = collections.Counter(own.values())
    capc = math.ceil(len(own) / len(sizes))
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
        for r in chs:
            a1.scatter(float(r["x"]), float(r["y"]), s=150, marker="*", color=INK, zorder=4)
        a1.plot(*mj["bs"], "^", color=INK, ms=9)
        a1.autoscale(); a1.set_aspect("equal"); a1.axis("off")
        v = sorted(sizes.values())
        a2.bar(range(len(v)), v, color=INK2, width=0.7)
        a2.axhline(capc, color=ORANGE, lw=1.5)
        a2.set_ylim(0, capc * 1.15)
        a2.spines[["top", "right"]].set_visible(False)
        if L:
            a1.set_title("Kẻ Gỗ, 816 node/km²: cell cam nhạt có ứng viên CH, xanh nhạt không có, xám là hồ; viền đen ranh giới cụm, sao là CH",
                         loc="left", fontsize=8)
            a2.set_title(f"Số cell mỗi cụm (xếp tăng dần), vạch cam là sức chứa {capc}", loc="left", fontsize=9)
        else:
            a2.set_xticklabels([]); a2.set_yticklabels([])
        save(fig, "n8-ch-select", L)


if __name__ == "__main__":
    main()
