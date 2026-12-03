"""Figures of the full energy model (chatlog 452), paper/j1/ENERGY-MODEL-vi.md.

    python3 paper/j1/analysis/fig_energy_1203.py SCRATCH [OUT_DIR]

SCRATCH: the session scratchpad with forest/tsch (p0_tsch.py, wsn-energy-bg and energy_year.py at rho 1), forest/tsch5
(Kẻ Gỗ at rho 5), forest/p0b-<site> and forest/p0ai. Every figure twice: NAME.png without text and NAME-labelled.png;
palette and rules as fig_p0energy_1202.py.
"""
import csv, os, sys

os.environ.setdefault("SIGDROP_R", "105")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
sys.path[:0] = [f"{ROOT}/uav-l2/tools"]
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LogNorm, ListedColormap
import yaml
from map_gen import centre, corners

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
PARTS = [(("radio",), "radio 2,4 GHz"), (("soc",), "MCU của SoC"), (("board",), "nền luôn bật (PIR, cảm biến)"),
         (("vision",), "camera và chip AI"), (("lora", "store", "setup", "mission"), "LoRa, thẻ nhớ, dựng pha 0, nhiệm vụ")]
P = {s: {k: v["value"] for k, v in d.items()} for s, d in yaml.safe_load(open(f"{HERE}/energy_params.yaml")).items()}
fmt = lambda v: f"{v:g}".replace(".", ",")
sp = lambda v: f"{v:,.0f}".replace(",", " ")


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


def year(site, rho=1):
    d = f"{FW}/tsch" if rho == 1 else f"{FW}/tsch{rho:g}"
    return list(csv.DictReader(open(f"{d}/year-{site}-rho{rho:g}-devices.csv")))


def part(r, keys, lv="L1"):
    return sum(float(r[f"{lv}_{k}"]) for k in keys)


# 1 yearly energy by part, devices without and with a camera (Kẻ Gỗ, rho 1, level 1) -----------------------------------------
def f_parts(L, site="kego"):
    Y = year(site)
    pick = lambda rows, q: sorted(rows, key=lambda r: float(r["L1_total"]))[int(q * (len(rows) - 1))]
    groups = []
    for cam, title in (("0", "Thiết bị không có camera (70 %)"), ("1", "Thiết bị có camera (30 %)")):
        bars = []
        for role, lab in (("other", "thường"), ("CL", "CL"), ("gateway", "gateway"), ("CH", "CH"), ("AI", "AI node")):
            v = [r for r in Y if r["role"] == role and r["camera"] == cam]
            if not v:
                continue
            bars.append((f"{lab}, trung vị", pick(v, 0.5)))
            if role in ("gateway", "AI") and cam == "0":
                bars.append((f"{lab}, nóng nhất", pick(v, 1.0)))
        groups.append((title, bars))
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.8), gridspec_kw={"width_ratios": [1, 1]})
    for ax, (title, bars) in zip(axs, groups):
        y = np.arange(len(bars))[::-1]
        left = np.zeros(len(bars))
        for (keys, lab), col in zip(PARTS, CAT):
            w = np.array([part(r, keys) for _, r in bars])
            ax.barh(y, w, left=left, height=0.62, color=col, label=lab, edgecolor=SURF, linewidth=1)
            left += w
        ax.set_yticks(y); ax.grid(axis="y", visible=False)
        ax.set_xlim(0, left.max() * 1.22)
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: sp(v)))
        if L:
            ax.set_yticklabels([b for b, _ in bars])
            for yi, t in zip(y, left):
                ax.text(t + left.max() * 0.01, yi, f"{sp(t)} J", va="center", fontsize=7.5, color=INK2)
        finish(ax, L, xl="năng lượng mỗi năm (J)", title=title)
    if L:
        axs[0].legend(loc="upper center", bbox_to_anchor=(1.05, -0.17), ncol=5, fontsize=8)
    save(fig, "e1-parts", L)


# 2 radio energy of every device, ns-3 (level 1) against the expectation on the same plan (level 0) --------------------------
def f_levels(L):
    fig, ax = plt.subplots(figsize=(5.6, 5.0))
    a, b = [], []
    for s, _ in SITES:
        for r in year(s):
            a.append(float(r["L0_radio"])); b.append(float(r["L1_radio"]))
    a, b = np.array(a), np.array(b)
    hb = ax.hexbin(a, b, gridsize=70, xscale="log", yscale="log", bins="log", mincnt=1, cmap=ListedColormap(SEQ),
                   linewidths=0)
    lo, hi = min(a.min(), b.min()) * 0.8, max(a.max(), b.max()) * 1.25
    ax.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls="--")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: sp(v)))
    if L:
        cb = fig.colorbar(hb, ax=ax, fraction=0.045, pad=0.02)
        cb.set_label("số thiết bị", color=INK2)
        r = b / a
        ax.text(0.03, 0.97, f"tỉ số ns-3 / mức 0: tổng {fmt(round(b.sum() / a.sum(), 3))}, trung vị {fmt(round(np.median(r), 3))}\n"
                f"5–95 %: {fmt(round(np.percentile(r, 5), 2))}–{fmt(round(np.percentile(r, 95), 2))}, {sp(len(a))} thiết bị",
                transform=ax.transAxes, va="top", fontsize=8, color=INK2)
    finish(ax, L, xl="kỳ vọng mức 0 trên cùng lịch (J mỗi năm)", yl="ns-3, mức 1 (J mỗi năm)",
           title="Năng lượng radio từng thiết bị, ba bản đồ, ρ = 1")
    save(fig, "e2-levels", L)


# 3 map of the network energy (radio and MCU) of every device, Kẻ Gỗ, rho 1, level 1 -----------------------------------------
def f_map(L, site="kego"):
    W = f"{FW}/p0b-{site}"
    lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "lake"]
    dev = list(csv.DictReader(open(f"{FW}/tsch/p0b-{site}-devices.csv")))
    xy = np.array([(float(d["x"]), float(d["y"])) for d in dev])
    e = np.array([part(r, ("radio", "soc")) for r in year(site)])
    ai = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{FW}/p0ai/ai-p0b-{site}-global-H5.csv"))]
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors="#e4e4e4", edgecolors=SURF, linewidths=0.15))
    o = np.argsort(e)
    sc = ax.scatter(xy[o, 0], xy[o, 1], c=e[o], s=np.where(e[o] > 400, 9, 2), cmap=ListedColormap(SEQ),
                    norm=LogNorm(vmin=150, vmax=e.max()), linewidths=0)
    C = np.array([centre(h) for h in ai])
    ax.plot(C[:, 0], C[:, 1], "*", ms=12, color=CAT[1], mec=INK, mew=0.5, ls="")
    ax.autoscale(); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    if L:
        cb = fig.colorbar(sc, ax=ax, fraction=0.04, pad=0.01, ticks=[200, 500, 1000, 2000, 5000])
        cb.ax.set_yticklabels(["200", "500", "1 000", "2 000", "5 000"]); cb.ax.minorticks_off()
        cb.set_label("radio và MCU, J mỗi năm (ns-3)", color=INK2)
        ax.set_title("Kẻ Gỗ, H = 5, ρ = 1: các nhánh chuyển tiếp về AI node (sao cam) tốn hơn, nóng nhất sát AI node",
                     loc="left", fontsize=10)
    save(fig, "e3-map", L)


# 4 battery life against rho: cameras under three vision settings, and the hottest network devices from ns-3 --------------
def f_life(L):
    B, Y, V = P["battery"], P["year"], P["vision"]
    usable, sd = B["usable_J"], B["self_discharge_per_year"]
    life = lambda E: usable / (E + sd * usable)
    rhos = np.geomspace(0.2, 10, 40)
    Y1 = year("kego")
    base = np.median([part(r, ("radio", "soc", "board", "lora", "store", "setup", "mission")) for r in Y1 if r["camera"] == "1"
                      and r["role"] == "other"])
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for (pw, tp, fa, tf), lab, col, ls in (((0.1, 1.0, 0.0, 1.0), "camera, 0,1 W, 1 s mỗi người, không báo nhầm", CAT[2], "-"),
                                          ((V["p_on_W"], V["t_person_s"], V["false_per_h"], V["t_false_s"]),
                                           f"camera, {fmt(V['p_on_W'])} W, {fmt(V['t_person_s'])} s, {fmt(V['false_per_h'])} báo nhầm/giờ (mặc định)", CAT[0], "-"),
                                          ((0.5, 5.0, 10.0, 1.0), "camera, 0,5 W, 5 s, 10 báo nhầm/giờ", CAT[7], "-")):
        E = base + 8760 * pw * (rhos * tp + fa * tf)
        ax.plot(rhos, life(E), color=col, ls=ls, label=lab)
    for rho, mk in ((1, "o"), (5, "s")):
        for s, nm in SITES if rho == 1 else SITES[:1]:
            Yr = year(s, rho)
            ai = max(float(r["L1_total"]) for r in Yr if r["role"] == "AI" and r["camera"] == "0")
            gwm = max(float(r["L1_total"]) for r in Yr if r["role"] == "gateway" and r["camera"] == "0")
            ax.plot([rho], [life(ai)], mk, color=CAT[1], mec=INK, mew=0.4, ls="",
                    label="AI node nóng nhất, không camera (ns-3)" if (s, rho) == ("kego", 1) else None)
            ax.plot([rho * 1.06], [life(gwm)], mk, color=CAT[3], mec=INK, mew=0.4, ls="",
                    label="gateway nóng nhất, không camera (ns-3)" if (s, rho) == ("kego", 1) else None)
    for yrs in (2, 5):
        ax.axhline(yrs, color=INK2, ls=":", lw=1)
        if L: ax.text(0.205, yrs * 1.07, f"{yrs} năm", fontsize=7.5, color=INK2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xticks([0.2, 0.5, 1, 2, 5, 10]); ax.set_yticks([0.2, 0.5, 1, 2, 5, 10, 20])
    for a in (ax.xaxis, ax.yaxis):
        a.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: fmt(v)))
        a.set_minor_formatter(matplotlib.ticker.NullFormatter())
    finish(ax, L, xl="ρ (người mỗi giờ mỗi camera)", yl="tuổi thọ trên 30 kJ (năm)",
           title="Tuổi thọ pin: camera theo thông số phần nhìn, thiết bị mạng nóng nhất theo ρ")
    if L: ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=7.5)
    save(fig, "e4-life", L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (f_parts, f_levels, f_map, f_life):
        for L in (False, True):
            f(L)
        print(f.__name__, "ok")
