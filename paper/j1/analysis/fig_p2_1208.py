"""Step figures of the phase-2 verification controller (p2_verify.py, chatlog 495) on one mission, and the distribution of T* over
the Monte Carlo run, without text and -labelled.

    python3 paper/j1/analysis/fig_p2_1208.py CELLS_DIR MAP_DIR P2_CSV [FIG_DIR] [--mission 693] [--map pl-kego-200-disc]

Mission k is the k-th mission of seed 1 (p2_verify.draw), numbered as in P2_CSV (written by p2_verify.py with the same defaults);
the figure script runs it again with a trace and checks T* against P2_CSV. Writes p2-s<k>-<what>-<site><density>.png and -labelled.
"""
import argparse, csv, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import fig_axis_1206 as F  # noqa: E402
import p2_verify as P  # noqa: E402

INK, SURF, GREY, RED, BLUE, ORANGE = F.INK, F.SURF, F.GREY, F.RED, F.BLUE, F.ORANGE
STAGE_C, WAIT_C = "#f9c9a8", "#dddddd"


def base(ax, W, fill=None):
    from matplotlib.collections import PolyCollection
    ax.add_collection(PolyCollection([F.corners(h, W.R) for h in W.lakes], facecolors=F.LAKE_C, edgecolors=SURF, linewidths=0.3))
    ax.add_collection(PolyCollection([F.corners(h, W.R) for h in W.cells], edgecolors=SURF, linewidths=0.3,
                                     facecolors=[F.LAND if fill is None else fill[i] for i in range(len(W.cells))]))
    ax.set_aspect("equal")
    ax.axis("off")


def regions(ax, W, lw=1.0):
    from matplotlib.collections import LineCollection
    own = {h: W.reg[i] for i, h in enumerate(W.cells)}
    ax.add_collection(LineCollection([F.edge(h, g, W.R) for h in own for g in F.P.nbrs(h) if g in own and own[g] != own[h] and h < g],
                                     colors=INK, linewidths=lw, zorder=3))


def hatch(ax, W, cells, pattern="..", colour="#c4c4c4"):
    from matplotlib.collections import PolyCollection
    ax.add_collection(PolyCollection([F.corners(W.cells[c], W.R) for c in cells], facecolors="none", edgecolors=colour,
                                     hatch=pattern, linewidths=0.0, zorder=3.5))


def marks(ax, W, M, target=True, ai=True):
    if ai:
        for x in W.ai:
            ax.scatter(*W.XY[W.idx[x]], s=190, marker="*", color=SURF, edgecolors=INK, linewidths=0.9, zorder=6)
    ax.scatter(*W.bs, s=110, marker="s", color=INK, zorder=7)
    if target:
        ax.scatter(*W.XY[M["star"]], s=420, facecolors="none", edgecolors=RED, linewidths=2.2, zorder=8)


def shade(w, top):
    import matplotlib.cm as cm
    return [cm.Purples(0.06 + 0.9 * np.sqrt(min(v / top, 1.0))) for v in w]


def s1(W, M, ax):
    """The mission: trail, records, strong false matches, target cell, regions, AI cells, BS."""
    base(ax, W)
    regions(ax, W)
    tr = np.array([W.XY[c] for c, _ in M["trail"]])
    ax.plot(tr[:, 0], tr[:, 1], color=ORANGE, linewidth=2.6, zorder=5, solid_capstyle="round")
    ax.scatter(*tr[0], s=45, color=ORANGE, zorder=5)
    rec = np.array([W.XY[c] for c in M["rec"]])
    ax.scatter(rec[:, 0], rec[:, 1], s=95, color=ORANGE, edgecolors=INK, linewidths=0.9, zorder=6)
    false = [c for c in range(len(W.cells)) if M["lr"][c] >= 10 and c not in M["rec"]]
    if false:
        q = W.XY[false]
        ax.scatter(q[:, 0], q[:, 1], s=70, marker="D", color=GREY, edgecolors=INK, linewidths=0.6, zorder=6)
    marks(ax, W, M)
    ax.autoscale()
    return dict(trail=len(M["trail"]), records=len(M["rec"]), target_recorded=M["star"] in M["rec"], strong_false=len(false))


def s2(W, M, ax):
    """Report time of every region (actual), team 1's flight."""
    import matplotlib.cm as cm
    t = M["report"] / 60
    lo, hi = t.min(), t.max()
    base(ax, W, [cm.Oranges(0.12 + 0.78 * (t[W.reg[i]] - lo) / (hi - lo)) for i in range(len(W.cells))])
    regions(ax, W)
    ax.plot(W.tour[:, 0], W.tour[:, 1], color=INK, linewidth=1.1, alpha=0.75, zorder=4)
    marks(ax, W, M, target=False)
    ax.autoscale()
    return dict(first=round(lo, 1), last=round(hi, 1), target_region=round(float(t[W.reg[M["star"]]]), 1))


def decisions(trace):
    """(plan event or None, decide event) for every decision."""
    out, last = [], None
    for e in trace:
        if e[0] == "plan":
            last = e
        elif e[0] == "decide":
            out.append((last, e))
            last = None
    return out


def verified_before(trace, t):
    return [e[3] for e in trace if e[0] == "verify" and e[2] <= t + 1e-9 and not e[4]]


def s3(W, M, trace, axs, picks):
    """Weights at three decisions: unreported regions dotted, verified cells crossed, team 2 as a triangle."""
    dec = decisions(trace)
    top = max(dec[i][1][3].max() for i in picks)
    out = []
    for ax, i in zip(axs, picks):
        _, d = dec[i]
        t, p, pi = d[1], d[2], d[3]
        base(ax, W, shade(pi, top))
        regions(ax, W, lw=0.7)
        done = M["report"] <= t
        hatch(ax, W, [c for c in range(len(W.cells)) if not done[W.reg[c]]])
        v = verified_before(trace, t)
        if v:
            ax.scatter(W.XY[v, 0], W.XY[v, 1], s=60, marker="x", color=INK, linewidths=1.6, zorder=7)
        marks(ax, W, M, ai=False)
        ax.scatter(*p, s=120, marker="^", color=INK, edgecolors=SURF, linewidths=0.8, zorder=9)
        ax.autoscale()
        out.append(dict(t=round(t / 60, 1), top=round(float(pi.max()), 3), target=round(float(pi[M["star"]]), 3),
                        due=round(float(d[6]), 3), reported=int(done.sum())))
    return out


def path(ax, W, seq, p, colour=INK):
    pts = np.array([p] + [W.XY[c] for c in seq])
    for k in range(len(seq)):
        ax.plot(pts[k:k + 2, 0], pts[k:k + 2, 1], color=colour, linewidth=max(3.2 - 0.25 * k, 0.8), zorder=6,
                solid_capstyle="round")
    ax.scatter(pts[1:, 0], pts[1:, 1], s=28, color=SURF, edgecolors=colour, linewidths=1.0, zorder=7)


def zoom(ax, pts, pad):
    pts = np.asarray(pts)
    lo, hi = pts.min(axis=0) - pad, pts.max(axis=0) + pad
    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])


def s4(W, M, trace, axs, i):
    """Plan at decision i: the order after the ratio construction, and after Or-opt."""
    pl, d = decisions(trace)[i]
    t, p, pi = d[1], d[2], d[3]
    pts = [p, W.XY[M["star"]]]
    for ax, seq in zip(axs, (pl[1], pl[3])):
        base(ax, W, shade(pi, pi.max()))
        path(ax, W, seq, p)
        marks(ax, W, M, ai=False)
        ax.scatter(*p, s=130, marker="^", color=INK, edgecolors=SURF, linewidths=0.8, zorder=9)
        pts += [W.XY[c] for c in seq]
    for ax in axs:
        zoom(ax, pts, 2.2 * W.R)
    return dict(t=round(t / 60, 1), cells=len(pl[1]), ratio_sum_min=round(pl[2] / 60, 2), oropt_sum_min=round(pl[4] / 60, 2),
                changed=pl[1] != pl[3], first_ratio=W.cells[pl[1][0]], first_oropt=W.cells[pl[3][0]])


def bars(ax, trace, y, h=0.6):
    """Team 2's states on one row: waiting on the ground, staging, flying, verifying, back, battery change; found as a ring."""
    t0 = min(e[1] for e in trace if e[0] == "decide")
    ax.broken_barh([(0, t0 / 60)], (y - h / 4, h / 2), facecolors=WAIT_C)
    style = {"stage": STAGE_C, "fly": INK, "verify": ORANGE, "back": GREY, "swap": WAIT_C}
    for e in trace:
        if e[0] in style:
            a, b = e[1] / 60, e[2] / 60
            ax.broken_barh([(a, b - a)], (y - h / 2, h), facecolors=style[e[0]], edgecolors=SURF if e[0] == "fly" else "none",
                           linewidth=0.4)
        if e[0] == "verify" and e[4]:
            ax.scatter([e[2] / 60], [y], s=220, facecolors="none", edgecolors=RED, linewidths=2.0, zorder=5)


def s5(W, M, traces, ax):
    """Timeline: report of each region (filled: arrival; hollow: when the BS expects it; red: the target's region) and team 2 under
    the proposed controller (upper bar) and the greedy rule (lower bar)."""
    order = np.argsort(M["report"])
    for row, x in enumerate(order):
        y = 3 + row
        c = RED if x == W.reg[M["star"]] else INK
        ax.plot([M["expect"][x] / 60], [y], marker="o", markersize=7, markerfacecolor="none", markeredgecolor=GREY, linestyle="none")
        ax.plot([M["report"][x] / 60], [y], marker="o", markersize=6, color=c, linestyle="none")
    bars(ax, traces["greedy"], 0.0)
    bars(ax, traces["plan"], 1.4)
    end = max(e[2] for tr in traces.values() for e in tr if e[0] == "verify") / 60
    ax.set_xlim(0, end + 1.5)
    ax.set_ylim(-0.8, 3 + len(order))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_yticks([])
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    return {p: round(max(e[2] for e in tr if e[0] == "verify") / 60, 1) for p, tr in traces.items()}


def s6(W, M, traces, axs):
    """Flight of team 2 under the proposed controller and the greedy rule: staging dashed, flights solid, cells found empty as
    hollow circles, the target cell as a red ring, the trail faint orange."""
    pts = [W.bs, W.XY[M["star"]]] + [W.XY[c] for c, _ in M["trail"]]
    for ax, pol in zip(axs, ("plan", "greedy")):
        base(ax, W)
        regions(ax, W, lw=0.6)
        tr = np.array([W.XY[c] for c, _ in M["trail"]])
        ax.plot(tr[:, 0], tr[:, 1], color=ORANGE, linewidth=2.0, alpha=0.45, zorder=4)
        for e in traces[pol]:
            if e[0] in ("stage", "fly", "back"):
                a, b = e[3], e[4]
                ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, linewidth=1.8, linestyle="--" if e[0] == "stage" else "-", zorder=6)
                pts += [a, b]
            if e[0] == "verify" and not e[4]:
                ax.scatter(*W.XY[e[3]], s=70, facecolors=SURF, edgecolors=INK, linewidths=1.3, zorder=7)
        marks(ax, W, M, ai=False)
    for ax in axs:
        zoom(ax, pts, 1.5 * W.R)
    return {pol: sum(1 for e in traces[pol] if e[0] == "verify") for pol in traces}


CDF = (("oracle", GREY, "--", 1.6), ("weight", ORANGE, "-", 1.8), ("greedy", BLUE, "-", 1.8), ("plan", INK, "-", 2.6))


def s7(rows, ax):
    """Share of missions found by a given time after team 1's take-off, per policy."""
    out = {}
    for pol, col, ls, lw in CDF:
        T = np.sort([float(r["T"]) / 60 for r in rows if r["policy"] == pol and r["found"] == "1"])
        n = sum(r["policy"] == pol for r in rows)
        ax.step(np.r_[0, T], np.arange(len(T) + 1) / n, where="post", color=col, linestyle=ls, linewidth=lw)
        out[pol] = dict(p50=round(float(np.percentile(np.r_[T, [np.inf] * (n - len(T))], 50)), 1),
                        p90=round(float(np.percentile(np.r_[T, [np.inf] * (n - len(T))], 90)), 1))
    for y in (0.5, 0.9):
        ax.axhline(y, color="#cfcfcf", linewidth=0.8, zorder=0)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 1.0)
    ax.spines[["top", "right"]].set_visible(False)
    return out


SLUG = {1: "mission", 2: "reports", 3: "weights", 4: "plan", 5: "timeline", 6: "flight", 7: "cdf"}
TITLES = {
    1: ["Bước 0, kịch bản: nét cam là đường đi của người (chấm nhỏ ở điểm xuất phát), chấm cam viền đen là ô có bản ghi thật, hình thoi "
        "xám là ô có điểm khớp nhầm mạnh (tỉ số hợp lý từ 10), vòng đỏ là ô người dừng; nét đen là ranh giới vùng của AI cell, sao trắng "
        "là AI cell, ô vuông đen là BS"],
    2: ["Bước 0, báo cáo đến dần: màu cam đậm dần theo thời điểm báo cáo của vùng tới BS; nét đen mảnh là đường bay của đội 1 từ BS "
        "theo tour ước lượng"],
    3: ["Bước 1, trọng số ở lần quyết định đầu (lần báo cáo đầu)", "Bước 1, ở lần đầu đội 2 đi xác minh",
        "Bước 1, ở lần quyết định cuối, sau {n} ô xác minh không có người"],
    4: ["Bước 2, thứ tự theo tỉ số trọng số trên thời gian", "Bước 2, sau Or-opt"],
    5: ["Bước 3–6 theo thời gian (phút sau khi đội 1 cất cánh): mỗi hàng trên là một vùng (chấm đặc: lúc báo cáo tới BS, chấm rỗng: lúc "
        "BS chờ, đỏ: vùng có người); thanh trên: bộ điều khiển đề xuất, thanh dưới: chọn tham lam; xám nhạt mảnh: chờ ở BS, cam nhạt: "
        "chờ và dời về phía vùng sắp báo cáo, đen: bay, cam: xác minh, vòng đỏ: tìm thấy"],
    6: ["Bước 5–6, bộ điều khiển đề xuất", "Bước 5–6, chọn tham lam"],
    7: ["Phân bố thời gian tìm thấy T* trên 1000 nhiệm vụ"],
}
NOTES = {
    3: "màu tím đậm dần theo trọng số (căn bậc hai, chung thang ba hình); chấm xám là vùng chưa báo cáo; dấu x là ô đã xác minh không có "
       "người; tam giác là đội 2; vòng đỏ là ô người dừng",
    4: "nét từ tam giác (đội 2) qua các ô theo thứ tự, nét mảnh dần về sau; màu tím theo trọng số; vòng đỏ là ô người dừng",
    6: "nét đứt: chờ và dời; nét liền: bay; chấm trắng: ô xác minh không có người; vòng đỏ: ô người dừng; nét cam nhạt: đường đi của người",
}


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map_dir"); ap.add_argument("csv")
    ap.add_argument("fig_dir", nargs="?", default=f"{sys.path[0]}/../figures")
    ap.add_argument("--mission", type=int, default=693)
    ap.add_argument("--map", default="pl-kego-200-disc")
    o = ap.parse_args()
    a = P.args([o.cells_dir, o.map_dir, "/dev/null", "--map", o.map])
    W = P.World(a.cells_dir, a.map_dir, a.map, a)
    M = next(M for k, M, _ in P.draw(W, a) if k == o.mission)
    rows = list(csv.DictReader(open(o.csv)))
    traces = {}
    for pol in ("plan", "greedy"):
        traces[pol] = []
        T, _ = P.fly(W, M, a, pol, traces[pol])
        saved = next(r for r in rows if int(r["mission"]) == o.mission and r["policy"] == pol)
        assert abs(T - float(saved["T"])) < 0.1, "the run again differs from p2_verify.py's output"
    dec = decisions(traces["plan"])
    go = [i for i, (_, d) in enumerate(dec) if not any(e[0] == "stage" and abs(e[1] - d[1]) < 1e-9 for e in traces["plan"])]
    first_go = go[0]
    picks = [0, first_go, len(dec) - 1]
    changed = [i for i in go if dec[i][0][1] != dec[i][0][3]]
    shown = changed[0] if changed else first_go
    tag = o.map.replace("pl-", "").replace("-disc", "").replace("-", "")
    for k in range(1, 8):
        for lab in (False, True):
            if k in (3,):
                fig, axs = plt.subplots(1, 3, figsize=(17, 5.6))
                res = s3(W, M, traces["plan"], axs, picks)
                axes = list(axs)
            elif k in (4, 6):
                fig, axs = plt.subplots(1, 2, figsize=(13, 6.2))
                res = s4(W, M, traces["plan"], axs, shown) if k == 4 else s6(W, M, traces, axs)
                axes = list(axs)
            elif k == 5:
                fig, ax = plt.subplots(figsize=(11, 4.6))
                res = s5(W, M, traces, ax)
                axes = [ax]
            elif k == 7:
                fig, ax = plt.subplots(figsize=(7.5, 4.8))
                res = s7(rows, ax)
                axes = [ax]
            else:
                fig, ax = plt.subplots(figsize=(8, 7))
                res = (s1 if k == 1 else s2)(W, M, ax)
                axes = [ax]
            if k in (5, 7):
                axes[0].tick_params(labelbottom=lab, labelleft=lab and k == 7)
            if lab:
                n_empty = len(verified_before(traces["plan"], dec[-1][1][1]))
                for ax, t in zip(axes, [x.format(n=n_empty) for x in TITLES[k]]):
                    ax.set_title(t, loc="left", fontsize=7.5, wrap=True)
                if k in NOTES:                              # the shared note just above the panel titles
                    fig.canvas.draw()
                    r = fig.canvas.get_renderer()
                    top = max(ax.get_tightbbox(r).transformed(fig.transFigure.inverted()).y1 for ax in axes)
                    fig.text(0.01, top + 0.01, NOTES[k][0].upper() + NOTES[k][1:], ha="left", va="bottom", fontsize=7.5, wrap=True)
                if k == 5:
                    ax.set_xlabel("phút sau khi đội 1 cất cánh")
                if k == 7:
                    ax.set_xlabel("phút sau khi đội 1 cất cánh")
                    ax.set_ylabel("tỉ lệ nhiệm vụ đã tìm thấy người")
                    names = {"oracle": "biết ô có người khi vùng của nó báo cáo", "weight": "trọng số lớn nhất trước",
                             "greedy": "tham lam (tỉ số, ICC)", "plan": "đề xuất"}
                    ax.legend([plt.Line2D([], [], color=c, linestyle=s, linewidth=w) for _, c, s, w in CDF],
                              [names[p] for p, _, _, _ in CDF], frameon=False, loc="lower right", fontsize=8)
            fig.savefig(f"{o.fig_dir}/p2-s{k}-{SLUG[k]}-{tag}{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight",
                        pad_inches=0.05)
            plt.close(fig)
        print(k, SLUG[k], res)
    print("decisions", len(dec), "picks", picks, "plan shown", shown, "go decisions", go)


if __name__ == "__main__":
    main()
