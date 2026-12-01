"""Figures of the phase-0 development steps of 2026-12-01 (chatlog 450), paper/j1/P0-DEV-vi.md.

    python3 paper/j1/analysis/fig_p0dev_1201.py SCRATCH [OUT_DIR]

SCRATCH: the session scratchpad with forest/p0b-<site> (map and deploy files), forest/p0ai (p0_ai.py), forest/p0dep
(p0_deploy.py) and forest/ccb-<site>-h<H> (K9's cc_select.py of chatlog 449). Every figure twice: NAME.png without text
(chatlog item 63) and NAME-labelled.png. Palette and rules as paper/j1/analysis/fig_report_1201.py.
"""
import csv, glob, json, os, sys
from collections import deque

os.environ.setdefault("SIGDROP_R", "105")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
sys.path[:0] = [f"{ROOT}/uav-l2/tools"]
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
from map_gen import NB, centre, corners

SCR = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/paper/j1/figures"
FW = f"{SCR}/forest"
INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "legend.frameon": False, "lines.linewidth": 2, "lines.markersize": 6})
SITES = [("kego", "Kẻ Gỗ"), ("algonquin", "Algonquin"), ("bausau", "Bàu Sấu")]
HS = [3, 4, 5, 6, 8, 10]


def save(fig, name, L):
    fig.savefig(f"{OUT}/{name}{'-labelled' if L else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def finish(ax, L, xl="", yl="", title="", legend=None):
    if L:
        ax.set_xlabel(xl); ax.set_ylabel(yl)
        if title: ax.set_title(title, loc="left", fontsize=10, color=INK)
        if legend: ax.legend(loc=legend, fontsize=8)
    else:
        ax.set_xticklabels([]); ax.set_yticklabels([]); ax.set_xlabel(""); ax.set_ylabel(""); ax.set_title("")


def p0ai(s):
    return {(r["variant"], int(r["H"])): r for r in csv.DictReader(open(f"{FW}/p0ai/p0ai-p0b-{s}.csv"))}


def k9(s, h):
    return sum(int(r["m"]) for r in csv.DictReader(open(glob.glob(f"{FW}/ccb-{s}-h{h}/cc-*.csv")[0])))


# 1 phase 0 and phase 1 after the change ------------------------------------------------------------------------------------
def f_phases(L):
    lanes = [("Pha 0, trước mọi sự cố", [("Cửa sổ rừng", "osm_park.py"), ("Bản đồ", "forest_map.py"),
                                        ("Tổ chức mạng", "CL, CH, cặp gateway\np0_deploy.py"), ("Chọn AI cell", "gán cả vùng, H\np0_ai.py")]),
             ("Pha 1, khi có sự cố", [("Kế hoạch bay", "tour, chọn đường\nqua cụm"), ("Lượt bay A2G", "pass-bin"),
                                      ("River", "river-bin")])]
    fig, ax = plt.subplots(figsize=(11, 3.2))
    w, gap = 2.0, 0.45
    for row, (lab, boxes) in enumerate(lanes):
        y = 1.6 - 1.6 * row
        fc, ec = ("#cce3fd", CAT[0]) if row == 0 else ("#fde0cf", CAT[1])
        for i, (t, sub) in enumerate(boxes):
            x = 2.2 + i * (w + gap)
            ax.add_patch(FancyBboxPatch((x, y), w, 1.0, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.5))
            if L:
                ax.text(x + w / 2, y + 0.72, t, ha="center", va="center", fontsize=9, color=INK, weight="bold")
                ax.text(x + w / 2, y + 0.33, sub, ha="center", va="center", fontsize=7.5, color=INK2, linespacing=1.3)
            if i < len(boxes) - 1:
                ax.annotate("", xy=(x + w + gap - 0.03, y + 0.5), xytext=(x + w + 0.03, y + 0.5),
                            arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.2))
        if L:
            ax.text(0, y + 0.5, lab, va="center", fontsize=9, color=INK, wrap=True)
    ax.annotate("", xy=(2.2 + w / 2, 1.0), xytext=(2.2 + 3 * (w + gap) + w / 2, 1.6),
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.2, ls="--", connectionstyle="arc3,rad=0.0"))
    if L:
        ax.text(2.2 + 2.5 * (w + gap) + w / 2, 1.08, "AI cell, CL, CH là đầu vào của kế hoạch bay", ha="center", fontsize=7.5,
                color=INK2)
    ax.set_xlim(-0.1, 2.2 + 4 * (w + gap)); ax.set_ylim(-0.15, 2.75); ax.axis("off")
    save(fig, "p0d-phases", L)


# 2 number of AI cells against H -----------------------------------------------------------------------------------------------
def f_count(L):
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.4), sharey=True)
    for ax, (s, nm) in zip(axs, SITES):
        R = p0ai(s)
        ax.plot(HS, [k9(s, h) for h in HS], color=CAT[1], marker="o", ls="--", label="theo cụm, K9 (tie-break theo tour)")
        ax.plot(HS, [int(R[("cluster", h)]["ai"]) for h in HS], color=CAT[2], marker="o", label="theo cụm, tối ưu")
        ax.plot(HS, [int(R[("global", h)]["ai"]) for h in HS], color=CAT[0], marker="o", label="cả vùng, tối ưu")
        ax.set_xticks(HS); ax.set_ylim(0, 66)
        finish(ax, L, xl="giới hạn chặng H", yl="số AI cell" if ax is axs[0] else "", title=nm,
               legend="upper right" if ax is axs[0] else None)
    save(fig, "p0d-ai-count", L)


# 3 AI cells against the busiest medium ---------------------------------------------------------------------------------------
def f_tradeoff(L):
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, (s, nm) in zip(axs, SITES):
        R = p0ai(s)
        for v, col, lab in (("cluster", CAT[2], "gán theo cụm"), ("global", CAT[0], "gán cả vùng")):
            x = [int(R[(v, h)]["ai"]) for h in HS]
            y = [100 * float(R[(v, h)]["busy_rho1"]) for h in HS]
            ax.plot(x, y, color=col, marker="o", label=lab)
            if L:   # per cluster, H 8 and 10 sit on H 6
                for h, xi, yi in zip(HS, x, y):
                    if v == "global" or h <= 6:
                        ax.annotate(f"H{h}", (xi, yi), xytext=(4, 4) if v == "global" else (2, -11),
                                    textcoords="offset points", fontsize=7, color=INK2)
        ax.set_ylim(0, 2.4)
        finish(ax, L, xl="số AI cell", yl="môi trường bận nhất, ρ = 1 (% thời gian kênh)" if ax is axs[0] else "",
               title=nm, legend="upper right" if ax is axs[0] else None)
    save(fig, "p0d-ai-tradeoff", L)


# 4 global AI cells on the maps, with cluster borders ------------------------------------------------------------------------------
def f_aimap(L, H=5):
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.4))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.1, wspace=0.04)
    for ax, (s, nm) in zip(axs, SITES):
        W = f"{FW}/p0b-{s}"
        own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
        lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "lake"]
        ai = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{FW}/p0ai/ai-p0b-{s}-global-H{H}.csv"))]
        dist = {}
        for a in ai:
            d, dq = {a: 0}, deque([a])
            while dq:
                h = dq.popleft()
                for e in NB:
                    n = (h[0] + e[0], h[1] + e[1])
                    if n in own and n not in d:
                        d[n] = d[h] + 1; dq.append(n)
            for h, v in d.items():
                dist[h] = min(dist.get(h, 99), v)
        ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors="#d9d9d9", edgecolors=SURF, linewidths=0.15))
        hs = sorted(own)
        ax.add_collection(PolyCollection([corners(h) for h in hs], facecolors=[SEQ[min(dist.get(h, 6), 6)] for h in hs],
                                         edgecolors=SURF, linewidths=0.15))
        seg = []   # cluster borders: the hexagon side shared by two cells of different clusters
        for h in hs:
            C = corners(h)
            for i, e in enumerate(NB):
                n = (h[0] + e[0], h[1] + e[1])
                if n in own and own[n] != own[h] and h < n:
                    mid = (np.array(centre(h)) + np.array(centre(n))) / 2
                    side = sorted(C, key=lambda p: np.linalg.norm(np.array(p) - mid))[:2]
                    seg.append(side)
        ax.add_collection(LineCollection(seg, colors=INK, linewidths=1.0))
        P = np.array([centre(h) for h in ai])
        ax.plot(P[:, 0], P[:, 1], "*", ms=11, color=CAT[1], mec=INK, mew=0.5)
        ax.autoscale(); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        for sp in ax.spines.values(): sp.set_visible(False)
        if L: ax.set_title(f"{nm}: {len(ai)} AI cell", loc="left", fontsize=9)
    if L:
        fig.legend(handles=[Patch(color=SEQ[i], label=f"{i} chặng") for i in range(H + 1)] +
                   [plt.Line2D([], [], marker="*", ls="", ms=10, color=CAT[1], mec=INK, label="AI cell"),
                    plt.Line2D([], [], color=INK, lw=1, label="biên cụm"), Patch(color="#d9d9d9", label="hồ")],
                   loc="lower center", ncol=H + 4, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.0))
        fig.suptitle(f"AI cell gán cả vùng, H = {H}: số chặng từ mỗi cell tới AI cell gần nhất", x=0.01, y=0.98, ha="left",
                     fontsize=10)
    save(fig, "p0d-ai-map", L)


# 5 deploy: gathering cost to the CL and CH eccentricity, old rules against new ------------------------------------------------------
def f_deploy(L):
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
    for (s, nm), col in zip(SITES, CAT):
        rows = list(csv.DictReader(open(f"{FW}/p0dep/p0b-{s}-cells.csv")))
        for key, ls in (("etx_old", "--"), ("etx_new", "-")):
            v = np.sort([float(r[key]) for r in rows])
            axs[0].plot(v, 100 * np.arange(1, len(v) + 1) / len(v), color=col, ls=ls,
                        label=f"{nm}, {'CL cũ (năng lực)' if key == 'etx_old' else 'CL mới (ETX)'}")
    axs[0].set_xlim(1.0, 1.35); axs[0].set_ylim(0, 101)
    finish(axs[0], L, xl="ETX trung bình từ thiết bị trong cell tới CL", yl="cell có giá trị nhỏ hơn (%)",
           title="Chi phí gom về CL", legend="lower right")
    x0 = 0
    for (s, nm), col in zip(SITES, CAT):
        rows = list(csv.DictReader(open(f"{FW}/p0dep/p0b-{s}-clusters.csv")))
        for i, r in enumerate(rows):
            x = x0 + i
            axs[1].plot([x, x], [int(r["ecc_old"]), int(r["ecc_new"])], color=GRID, lw=2, zorder=1)
            axs[1].plot(x, int(r["ecc_old"]), "o", color="#9c9c9c", ms=7, zorder=2)
            axs[1].plot(x, int(r["ecc_new"]), "o", color=col, ms=7, zorder=3)
        if L: axs[1].text(x0 + 6, 15.2, nm, ha="center", fontsize=8, color=INK2)
        x0 += len(rows) + 2
    axs[1].set_ylim(0, 16); axs[1].set_xticks([]); axs[1].grid(axis="x", visible=False)
    if L:
        axs[1].plot([], [], "o", color="#9c9c9c", label="CH cũ (cách biên 300 m)")
        axs[1].plot([], [], "o", color=CAT[0], label="CH mới (tâm cụm), màu theo bản đồ")
    finish(axs[1], L, yl="chặng cell xa nhất từ CH trong cụm", title="Độ lệch tâm của CH, từng cụm", legend="lower right")
    if not L: axs[1].set_yticklabels([])
    save(fig, "p0d-deploy", L)


# 6 deploy on Kẻ Gỗ: old and new CH, gateway pairs across cluster borders ----------------------------------------------------------
def f_deploymap(L, s="kego"):
    W = f"{FW}/p0b-{s}"
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "lake"]
    dev = []
    for k in sorted(set(own.values())):
        dev += [(float(r["x"]), float(r["y"])) for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    dev = np.array(dev)
    cl = list(csv.DictReader(open(f"{FW}/p0dep/p0b-{s}-clusters.csv")))
    pairs = [r for r in csv.DictReader(open(f"{FW}/p0dep/p0b-{s}-pairs.csv")) if r["inter"] == "1"]
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors="#d6e6fa", edgecolors=SURF, linewidths=0.15))
    pal = ["#f6e3c7", "#e3f1e6", "#f3dde6", "#e6e1f6"]
    adj = {}
    for h, k in own.items():
        for e in NB:
            n = (h[0] + e[0], h[1] + e[1])
            if n in own and own[n] != k: adj.setdefault(k, set()).add(own[n])
    colour = {}
    for k in sorted(set(own.values()), key=lambda k: -len(adj.get(k, ()))):
        colour[k] = next(c for c in pal if c not in {colour.get(j) for j in adj.get(k, ())})
    hs = sorted(own)
    ax.add_collection(PolyCollection([corners(h) for h in hs], facecolors=[colour[own[h]] for h in hs], edgecolors=SURF,
                                     linewidths=0.15))
    seg = [(dev[int(r["gwA"])], dev[int(r["gwB"])]) for r in pairs]
    ax.add_collection(LineCollection(seg, colors=CAT[0], linewidths=1.6))
    for r in cl:
        o, n = dev[int(r["ch_old"])], dev[int(r["ch_new"])]
        ax.annotate("", xy=n, xytext=o, arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1))
        ax.plot(*o, "^", ms=9, color="#9c9c9c", mec=INK, mew=0.5)
        ax.plot(*n, "^", ms=10, color=CAT[1], mec=INK, mew=0.5)
    ax.autoscale(); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for sp in ax.spines.values(): sp.set_visible(False)
    if L:
        ax.legend(handles=[plt.Line2D([], [], marker="^", ls="", ms=9, color="#9c9c9c", mec=INK, label="CH cũ"),
                           plt.Line2D([], [], marker="^", ls="", ms=9, color=CAT[1], mec=INK, label="CH mới"),
                           plt.Line2D([], [], color=CAT[0], lw=1.6, label="cặp gateway qua biên cụm (mới)"),
                           Patch(color="#d6e6fa", label="hồ")], loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=4,
                  fontsize=8)
        ax.set_title(f"Kẻ Gỗ: CH dời về tâm cụm, {len(pairs)} cặp gateway nối các cụm", loc="left", fontsize=10)
    save(fig, "p0d-deploy-map", L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (f_phases, f_count, f_tradeoff, f_aimap, f_deploy, f_deploymap):
        for L in (False, True):
            f(L)
        print(f.__name__, "ok")
