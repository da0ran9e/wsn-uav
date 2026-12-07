"""Step figures of the distributed cell building of phase 0 (p0_cells.py, chatlog 493), without text and -labelled.

    python3 paper/j1/analysis/fig_cells_1207.py DUMP.npz OUT_DIR MAP [FIG_DIR]

DUMP.npz: p0_cells.py --dump; OUT_DIR holds that run's <map>-cgw.csv and <map>-routes.csv. A typical cell is picked (six adjacent
cells, a strong node, the median number of nodes); step 1 shows two rings of cells around it, steps 2 and 5 the cell and its six
neighbours, steps 3, 4 and 6 the cell alone. Writes cb-s<k>-<what>-<site><density>.png and -labelled.
"""
import collections, csv, math, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
from p0_ch import centre  # noqa: E402

INK, SURF, GREY, RED, BLUE, ORANGE, GREEN = "#191919", "#ffffff", "#9a9a9a", "#c0392b", "#257de0", "#f47230", "#00b894"
FILLS = ["#d5efe3", "#fde3cf", "#e6dcf5", "#fff1bf", "#f5d5dc", "#e3ecc8", "#ead9c6"]
NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


def corners(h, R):
    cx, cy = centre(h, R)
    return [(cx + R * math.cos(math.radians(30 + 60 * i)), cy + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]


def hexes(ax, cells, R, fill=None, edge="#bdbdbd", lw=0.8):
    from matplotlib.collections import PolyCollection
    ax.add_collection(PolyCollection([corners(h, R) for h in cells], facecolors=[fill(h) if fill else "none" for h in cells],
                                     edgecolors=edge, linewidths=lw, zorder=1))


def frame(ax, cells, R):
    pts = np.array([p for h in cells for p in corners(h, R)])
    lo, hi = pts.min(0), pts.max(0)
    pad = 0.08 * R
    ax.set_xlim(lo[0] - pad, hi[0] + pad); ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect("equal"); ax.axis("off")


class Data:
    def __init__(self, dump, out, m):
        z = np.load(dump)
        self.xy, self.cap, self.R = z["xy"], z["cap"], float(z["R"])
        self.cell = [tuple(int(v) for v in c) for c in z["cell"]]
        self.P, self.same, self.use, self.qual = z["P"], z["same"], z["use"], z["qual"]
        self.mean, self.pool = z["mean"], z["pool"]
        self.CL = {tuple(int(v) for v in h): int(c) for h, c in zip(z["cells"], z["cl"])}
        self.by = collections.defaultdict(list)
        for j, h in enumerate(self.cell):
            self.by[h].append(j)
        self.cgw = [((int(r["qA"]), int(r["rA"])), (int(r["qB"]), int(r["rB"])), int(r["gwA"]), int(r["gwB"]))
                    for r in csv.DictReader(open(f"{out}/{m}-cgw.csv"))]
        self.route = collections.defaultdict(dict)        # (dest, role) -> node -> next
        for r in csv.DictReader(open(f"{out}/{m}-routes.csv")):
            if int(r["next"]) >= 0:
                self.route[(int(r["dest"]), r["role"])][int(r["node"])] = int(r["next"])
        self.nbr = collections.defaultdict(set)
        for (a, b), s_, u in zip(self.P, self.same, self.use):
            if s_ and u:
                self.nbr[int(a)].add(int(b)); self.nbr[int(b)].add(int(a))

    def pick(self):
        """A typical cell: six adjacent cells, a strong node, the median number of nodes, nearest the middle of such cells."""
        land = set(self.by)
        full = [h for h in land if all((h[0] + d[0], h[1] + d[1]) in land for d in NB)
                and any(self.cap[j] > 0.5 for j in self.by[h])]
        med = float(np.median([len(self.by[h]) for h in land]))
        mid = np.mean([centre(h, self.R) for h in full], axis=0)
        return min(full, key=lambda h: (abs(len(self.by[h]) - med), float(np.linalg.norm(np.array(centre(h, self.R)) - mid)), h))


def ring(h, k):
    return [(h[0] + q, h[1] + r) for q in range(-k, k + 1) for r in range(-k, k + 1) if abs(q + r) <= k]


def nodes(ax, D, J, size=16, colour=INK, strong=True, z=4):
    J = list(J)
    weak = [j for j in J if not (strong and D.cap[j] > 0.5)]
    st = [j for j in J if strong and D.cap[j] > 0.5]
    if weak:
        ax.scatter(D.xy[weak, 0], D.xy[weak, 1], s=size, color=colour, zorder=z, linewidths=0)
    if st:
        ax.scatter(D.xy[st, 0], D.xy[st, 1], s=size * 3.2, marker="^", color=colour, edgecolors=INK, linewidths=0.6, zorder=z)


def fig1(D, ax, h0):
    cells = [h for h in ring(h0, 2) if h in D.by]
    col = {h: FILLS[(h[0] + 3 * h[1]) % 7] for h in cells}         # neighbours never share a colour
    hexes(ax, cells, D.R, fill=lambda h: col[h], edge=SURF, lw=1.2)
    from matplotlib.colors import to_rgb
    for h in cells:
        J = D.by[h]
        dark = tuple(0.55 * c for c in to_rgb(col[h]))
        ax.scatter(D.xy[J, 0], D.xy[J, 1], s=10, color=dark, zorder=3, linewidths=0)
    frame(ax, cells, D.R)


def fig2(D, ax, h0):
    from matplotlib.collections import LineCollection
    cells = [h for h in ring(h0, 1) if h in D.by]
    inside = set(j for h in cells for j in D.by[h])
    hexes(ax, cells, D.R)
    segs_in, a_in, segs_x = [], [], []
    for (a, b), s_, u, q in zip(D.P, D.same, D.use, D.qual):
        if u and a in inside and b in inside:
            if s_:
                segs_in.append((D.xy[a], D.xy[b])); a_in.append(q)
            else:
                segs_x.append((D.xy[a], D.xy[b]))
    ax.add_collection(LineCollection(segs_in, colors=[(0.1, 0.1, 0.1, 0.15 + 0.55 * q) for q in a_in], linewidths=0.6, zorder=2))
    ax.add_collection(LineCollection(segs_x, colors=ORANGE, linewidths=1.0, alpha=0.9, zorder=2))
    nodes(ax, D, inside, size=10)
    frame(ax, cells, D.R)


def coverage(D, J, u):
    """One advertisement from u spread over the cell with neighbour-coverage resending (the rule of p0_cells.cover_tx):
    the nodes that transmit it and the edge by which each node first hears it."""
    got, parent, todo, sent = {u}, {u: None}, collections.deque([u]), []
    while todo:
        v = todo.popleft()
        s = parent[v]
        if s is not None and not (D.nbr[v] - D.nbr[s] - {s}):
            continue
        sent.append(v)
        for w in D.nbr[v]:
            if w not in got and w in J:
                got.add(w); parent[w] = v; todo.append(w)
    return sent, parent


def fig3(D, ax, h0):
    from matplotlib.collections import LineCollection
    J = set(D.by[h0])
    hexes(ax, [h0], D.R)
    ax.add_collection(LineCollection([(D.xy[a], D.xy[b]) for a in J for b in D.nbr[a] if b in J and a < b], colors="#d0d0d0",
                                     linewidths=0.8, zorder=2))
    u = min(J, key=lambda j: (-np.linalg.norm(D.xy[j] - np.array(centre(h0, D.R))), j))    # an origin at the edge of the cell
    sent, parent = coverage(D, J, u)
    ax.add_collection(LineCollection([(D.xy[parent[w]], D.xy[w]) for w in parent if parent[w] is not None], colors=BLUE,
                                     linewidths=1.6, zorder=3))
    quiet = [j for j in J if j not in sent]
    ax.scatter(D.xy[quiet, 0], D.xy[quiet, 1], s=60, color=SURF, edgecolors=INK, linewidths=1.0, zorder=4)
    ax.scatter(D.xy[sent, 0], D.xy[sent, 1], s=60, color=BLUE, edgecolors=INK, linewidths=1.0, zorder=4)
    ax.scatter(*D.xy[u], s=320, facecolors="none", edgecolors=INK, linewidths=1.6, zorder=5)
    frame(ax, [h0], D.R)
    return u, len(sent), len(J)


def fig4(D, ax, h0):
    import matplotlib.cm as cm
    from matplotlib.collections import LineCollection
    J = D.by[h0]
    hexes(ax, [h0], D.R)
    ax.add_collection(LineCollection([(D.xy[a], D.xy[b]) for a in J for b in D.nbr[a] if b in J and a < b], colors="#e0e0e0",
                                     linewidths=0.8, zorder=2))
    m = D.mean[J]
    lo, hi = m.min(), m.max()
    lo_ = min(m[[i for i, j in enumerate(J) if D.pool[j]]])
    for i, j in enumerate(J):
        c = cm.Greens(0.95 - 0.75 * (m[i] - lo) / max(hi - lo, 1e-9))
        strong = D.cap[j] > 0.5
        ok = D.pool[j] and m[i] <= (1.3 if strong else 1.1) * lo_
        ax.scatter(*D.xy[j], s=170 if strong else 70, marker="^" if strong else "o", color=c, edgecolors=INK, linewidths=0.6,
                   zorder=4)
        if ok:
            ax.scatter(*D.xy[j], s=420, facecolors="none", edgecolors=BLUE, linewidths=1.4, zorder=5)
    ax.scatter(*D.xy[D.CL[h0]], s=700, marker="*", color=SURF, edgecolors=INK, linewidths=1.2, zorder=3)
    frame(ax, [h0], D.R)


def fig5(D, ax, h0):
    from matplotlib.collections import LineCollection
    cells = [h for h in ring(h0, 1) if h in D.by]
    inside = set(j for h in cells for j in D.by[h])
    hexes(ax, cells, D.R)
    near = set(D.by[h0])
    cross = [(D.xy[a], D.xy[b]) for (a, b), s_, u in zip(D.P, D.same, D.use) if u and not s_ and (a in near or b in near)
             and a in inside and b in inside]
    ax.add_collection(LineCollection(cross, colors=ORANGE, linewidths=0.9, alpha=0.8, zorder=2))
    nodes(ax, D, inside, size=8, colour=GREY)
    for hA, hB, gA, gB in D.cgw:
        if h0 in (hA, hB):
            ax.plot(*zip(D.xy[gA], D.xy[gB]), color=INK, linewidth=3.0, zorder=5)
            ax.scatter(D.xy[[gA, gB], 0], D.xy[[gA, gB], 1], s=70, marker="s", color=INK, zorder=6)
    frame(ax, cells, D.R)


def fig6(D, ax, h0):
    from matplotlib.collections import LineCollection
    J = set(D.by[h0])
    hexes(ax, [h0], D.R)
    cl = D.CL[h0]
    to_cl = D.route[(cl, "CL")]
    ax.add_collection(LineCollection([(D.xy[j], D.xy[k]) for j, k in to_cl.items() if j in J], colors=INK, linewidths=2.0, zorder=3))
    gws = sorted({gA if hA == h0 else gB for hA, hB, gA, gB in D.cgw if h0 in (hA, hB)})
    far = max(gws, key=lambda g: (float(np.linalg.norm(D.xy[g] - D.xy[cl])), g))
    to_gw = D.route[(far, "CGW")]
    ax.add_collection(LineCollection([(D.xy[j], D.xy[k]) for j, k in to_gw.items() if j in J], colors=BLUE, linewidths=1.4,
                                     linestyles=(0, (4, 2)), zorder=3))
    nodes(ax, D, J, size=40, colour=GREY, z=4)
    ax.scatter(D.xy[gws, 0], D.xy[gws, 1], s=90, marker="s", color=INK, zorder=5)
    ax.scatter(*D.xy[far], s=260, facecolors="none", edgecolors=BLUE, linewidths=1.6, zorder=6)
    ax.scatter(*D.xy[cl], s=700, marker="*", color=SURF, edgecolors=INK, linewidths=1.2, zorder=6)
    frame(ax, [h0], D.R)
    return cl, far, len(gws)


TITLES = {
    1: "Bước 1: mỗi node tự tính cell từ toạ độ; mỗi cell một màu nhạt, chấm là node mang màu đậm của cell nó tính ra",
    2: "Bước 2: liên kết dùng được sau beacon và bản tin hàng xóm; nét xám trong cell (đậm theo chất lượng), nét cam giữa hai cell kề; "
       "tam giác là node mạnh",
    3: "Bước 3: lan một bản tin trạng thái liên kết từ node có vòng đen; chấm xanh là node phát lại, chấm trắng chỉ nghe; nét xanh là lần "
       "nghe đầu tiên của mỗi node; nét xám nhạt là liên kết trong cell",
    4: "Bước 4: bầu CL; node tô xanh càng đậm thì ETX trung bình tới các node khác càng nhỏ; vòng xanh là node đủ điều kiện (trong 10 %, "
       "node mạnh 30 %); sao lớn là CL",
    5: "Bước 5: CGW; nét cam là liên kết dùng được từ cell giữa sang cell kề, nét đen đậm và ô vuông đen là cặp CGW được chọn với mỗi cell kề",
    6: "Bước 6: bảng định tuyến; nét đen là chặng kế tiếp tới CL (sao), nét đứt xanh là chặng kế tiếp tới CGW xa nhất (vòng xanh); ô "
       "vuông đen là các CGW",
}
SLUG = {1: "cell", 2: "links", 3: "flood", 4: "cl", 5: "cgw", 6: "routes"}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import textwrap
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    dump, out, m = sys.argv[1], sys.argv[2], sys.argv[3]
    fig_dir = sys.argv[4] if len(sys.argv) > 4 else f"{sys.path[0]}/../figures"
    D = Data(dump, out, m)
    h0 = D.pick()
    tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
    print("cell", h0, "nodes", len(D.by[h0]), "strong", int(sum(D.cap[j] > 0.5 for j in D.by[h0])), "CL", D.CL[h0],
          "CL strong", bool(D.cap[D.CL[h0]] > 0.5))
    for k in range(1, 7):
        for lab in (False, True):
            fig, ax = plt.subplots(figsize=(7, 7) if k in (1, 2, 5) else (6, 6))
            r = {1: fig1, 2: fig2, 3: fig3, 4: fig4, 5: fig5, 6: fig6}[k](D, ax, h0)
            if lab:
                ax.set_title("\n".join(textwrap.wrap(TITLES[k], 95)), loc="left", fontsize=7.5)
            fig.savefig(f"{fig_dir}/cb-s{k}-{SLUG[k]}-{tag}{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight",
                        pad_inches=0.05)
            plt.close(fig)
        print(k, r if r is not None else "")


if __name__ == "__main__":
    main()
