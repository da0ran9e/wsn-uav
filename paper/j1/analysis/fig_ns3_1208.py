"""Figures of phase 0 run in ns-3 packet by packet (wsn-p0, chatlog 496-497, SIM-PLAN 10.6), without text and -labelled.

    python3 paper/j1/analysis/fig_ns3_1208.py CELLS_DIR MAP_DIR RUN_DIR [ENERGY_DIR] [FIG_DIR] [--map pl-kego-200-disc]

CELLS_DIR: p0_cells.py's files (base map); RUN_DIR: the output of wsn-p0's p0-run with --stages=cells,ch,up (cells-frames.csv,
lora.csv, up-times.csv, up.json, clusters.csv); ENERGY_DIR: p0_tsch2.py's plan (plan.csv) and wsn-energy-bg's output
(<map>-rho1-devices.csv, -summary.txt) with algorithm 3's aicost.csv. Writes ns3-p0-s<k>-<what>-<site><density>.png:
  s1 frames each node sent while the cells were built; s2 the LoRa tree of the CHs; s3 the tables on their way up and the
  results on their way down, over time; s4 yearly radio energy of every device, ns-3 against the plan's expectation and
  against algorithm 3.
"""
import argparse, csv, json, sys

import numpy as np

sys.path[:0] = [sys.path[0]]
import fig_axis_1206 as F  # noqa: E402
import p0_axis as P  # noqa: E402

INK, SURF, GREY, RED, BLUE, ORANGE, GREEN = F.INK, F.SURF, F.GREY, F.RED, F.BLUE, F.ORANGE, F.GREEN
YEAR = 365 * 86400.0


def rows(path):
    return list(csv.DictReader(open(path)))


def plain(ax):
    ax.set_xticklabels([]); ax.set_yticklabels([]); ax.set_xlabel(""); ax.set_ylabel(""); ax.set_title("")


def s1(c, run, m, ax, lab):
    """Frames each node sent during cell building, on the map."""
    F.base(ax, c)
    fr = rows(f"{run}/{m}-cells-frames.csv")
    types = [k for k in fr[0] if k not in ("node", "x", "y", "q", "r")]
    tot = np.array([sum(int(r[t]) for t in types) for r in fr], float)
    xy = np.array([(float(r["x"]), float(r["y"])) for r in fr])
    import matplotlib.cm as cm
    top = np.percentile(tot, 99)
    sc = ax.scatter(xy[:, 0], xy[:, 1], s=3, c=np.minimum(tot, top), cmap=cm.Purples, vmin=0, vmax=top, linewidths=0, zorder=3)
    ax.scatter(*c.bs, s=90, marker="s", color=INK, zorder=7)
    if lab:
        import matplotlib.pyplot as plt
        cb = plt.colorbar(sc, ax=ax, fraction=0.035, pad=0.01)
        cb.set_label("khung đã gửi")
        per = {t: int(sum(int(r[t]) for r in fr)) for t in types}
        ax.set_title("Dựng cell trong ns-3: số khung mỗi node gửi (tím đậm là nhiều); " +
                     ", ".join(f"{t} {v}" for t, v in per.items()), loc="left", fontsize=7.5, wrap=True)
    return tot


def s2(c, run, m, ax, lab):
    """The LoRa tree of the CHs: high CHs as triangles, others as circles, links to the parent, the BS."""
    F.base(ax, c)
    from matplotlib.collections import LineCollection
    lr = {int(r["node"]): r for r in rows(f"{run}/{m}-lora.csv")}
    pos = {k: (float(r["x"]), float(r["y"])) for k, r in lr.items()}
    fr = np.array([float(r["frames"]) for k, r in lr.items() if k >= 0])
    top = max(fr.max(), 1)
    segs, widths = [], []
    for k, r in lr.items():
        p = int(r["parent"])
        if k >= 0 and p in pos:
            segs.append([pos[k], pos[p]])
            widths.append(0.8 + 4.0 * float(r["frames"]) / top)
    ax.add_collection(LineCollection(segs, colors=ORANGE, linewidths=widths, zorder=4))
    for k, r in lr.items():
        if k < 0:
            ax.scatter(*pos[k], s=110, marker="s", color=INK, zorder=7)
        else:
            ax.scatter(*pos[k], s=70 if r["high"] == "1" else 45, marker="^" if r["high"] == "1" else "o", color=SURF,
                       edgecolors=INK, linewidths=1.0, zorder=6)
    ax.autoscale()
    if lab:
        hops = {}
        for k, r in lr.items():
            if k >= 0:
                hops[int(r["hops"])] = hops.get(int(r["hops"]), 0) + 1
        air = [float(r["air_s"]) for k, r in lr.items() if k >= 0]
        ax.set_title(f"Cây LoRa của {len(air)} CH (tam giác: đặt cao, tầm 5 km; tròn: sát đất, 1,5 km; vuông đen: BS); nét cam nối "
                     f"CH với CH cha, dày theo số khung CH con gửi; số CH theo số chặng {dict(sorted(hops.items()))}; thời gian phát "
                     f"lớn nhất {max(air):.0f} s", loc="left", fontsize=7.5, wrap=True)


def s3(run, m, ax, lab):
    """Cumulative share over time: tables at their CH, tables at the BS, cells holding their result line."""
    t = {}
    for r in rows(f"{run}/{m}-up-times.csv"):
        t.setdefault(r["event"], []).append(float(r["t_s"]) / 3600)
    js = json.load(open(f"{run}/{m}-up.json"))
    n = js["tables_expected"]
    for ev, col in (("at_ch", BLUE), ("at_bs", ORANGE), ("reached", GREEN)):
        v = np.sort(t.get(ev, []))
        if len(v):
            ax.step(np.r_[0, v], np.r_[0, np.arange(1, len(v) + 1) / n], where="post", color=col, linewidth=1.8)
    ax.set_ylim(0, 1.02)
    ax.grid(alpha=0.3)
    if lab:
        ax.set_xlabel("giờ từ lúc bắt đầu tải bảng cell")
        ax.set_ylabel("tỉ lệ cell")
        ax.set_title(f"Xanh dương: bảng cell tới CH qua lưới; cam: tới BS qua LoRa; xanh lá: cell nhận kết quả. BS tính "
                     f"{sum(js['bs_compute_wall_s'].values()):.0f} s máy (không tính vào giờ mô phỏng)", loc="left", fontsize=8,
                     wrap=True)
    else:
        plain(ax)


def s4(edir, m, axs, lab):
    """Yearly radio energy per device: ns-3 (energy-bg) against the plan's level-0 expectation, and against algorithm 3."""
    plan = rows(f"{edir}/{m}-plan.csv")
    sim = rows(f"{edir}/{m}-rho1-devices.csv")
    summ = dict(l.split() for l in open(f"{edir}/{m}-rho1-summary.txt") if l.strip())
    sec = float(summ["seconds"])
    role = np.array([p["role"] for p in plan])
    e0 = np.array([float(p["radio_J"]) for p in plan])
    e1 = np.array([float(s["radio_J"]) for s in sim]) * YEAR / sec
    col = {"AI": RED, "CH": GREEN, "CL": BLUE, "gateway": ORANGE, "other": GREY}
    for r in ("other", "gateway", "CL", "CH", "AI"):
        k = role == r
        axs[0].scatter(e0[k], e1[k], s=6 if r == "other" else 14, color=col[r], linewidths=0, alpha=0.8, zorder=3 if r != "other" else 2)
    lo, hi = min(e0.min(), e1.min()) * 0.8, max(e0.max(), e1.max()) * 1.2
    axs[0].plot([lo, hi], [lo, hi], color=INK, linewidth=0.8)
    axs[0].set_xscale("log"); axs[0].set_yscale("log"); axs[0].grid(alpha=0.3)
    cost = {int(r["node"]): float(r["J_rho1"]) for r in rows(f"{edir}/{m}-aicost.csv")}
    ids = np.array(sorted(cost))
    ca = np.array([cost[j] for j in ids])
    axs[1].scatter(ca, e1[ids], s=8, color=[col.get(x, GREY) for x in role[ids]], linewidths=0, alpha=0.8)
    lo2, hi2 = max(ca.min(), 1e-3) * 0.8, max(ca.max(), e1[ids].max()) * 1.2
    axs[1].plot([lo2, hi2], [lo2, hi2], color=INK, linewidth=0.8)
    axs[1].set_xscale("log"); axs[1].set_yscale("log"); axs[1].grid(alpha=0.3)
    if lab:
        axs[0].set_xlabel("J/năm, kỳ vọng mức 0 trên lịch (p0_tsch2.py)"); axs[0].set_ylabel("J/năm, ns-3 energy-bg")
        axs[0].set_title("ns-3 so với kỳ vọng trên lịch", loc="left", fontsize=9)
        axs[1].set_xlabel("J/năm, thuật toán 3 (chỉ luồng bản ghi)"); axs[1].set_ylabel("J/năm, ns-3 energy-bg")
        axs[1].set_title("ns-3 so với thuật toán 3: cao hơn vì còn beacon và khe nghe rỗng", loc="left", fontsize=9)
        axs[0].figure.suptitle("Năng lượng radio một năm của từng thiết bị, ρ = 1; đỏ AI node, xanh lá CH, xanh dương CL, cam "
                               "gateway, xám còn lại; nét đen y = x", x=0.07, ha="left", fontsize=9)
    else:
        for ax in axs:
            plain(ax)
    return e0, e1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells_dir"); ap.add_argument("map_dir"); ap.add_argument("run")
    ap.add_argument("energy", nargs="?", default=""); ap.add_argument("fig_dir", nargs="?", default=f"{sys.path[0]}/../figures")
    ap.add_argument("--map", default="pl-kego-200-disc")
    A = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    m = A.map
    a = P.args([A.cells_dir, A.map_dir, "/dev/null", "--map", m])
    c = P.Ctx(A.cells_dir, A.map_dir, m, a)
    tag = m.replace("pl-", "").replace("-disc", "").replace("-", "")
    for lab in (False, True):
        suffix = "-labelled" if lab else ""
        fig, ax = plt.subplots(figsize=(8, 7)); s1(c, A.run, m, ax, lab)
        fig.savefig(f"{A.fig_dir}/ns3-p0-s1-cellframes-{tag}{suffix}.png", dpi=150, bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        fig, ax = plt.subplots(figsize=(8, 7)); s2(c, A.run, m, ax, lab)
        fig.savefig(f"{A.fig_dir}/ns3-p0-s2-loratree-{tag}{suffix}.png", dpi=150, bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        fig, ax = plt.subplots(figsize=(7, 4)); s3(A.run, m, ax, lab)
        fig.savefig(f"{A.fig_dir}/ns3-p0-s3-timeline-{tag}{suffix}.png", dpi=150, bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        if A.energy:
            fig, axs = plt.subplots(1, 2, figsize=(12, 5)); s4(A.energy, m, axs, lab)
            fig.savefig(f"{A.fig_dir}/ns3-p0-s4-energy-{tag}{suffix}.png", dpi=150, bbox_inches="tight", pad_inches=0.05); plt.close(fig)
    print("done")


if __name__ == "__main__":
    main()
