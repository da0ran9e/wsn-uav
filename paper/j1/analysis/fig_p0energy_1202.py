"""Figures of the phase-0 energy model (chatlog 451), paper/j1/P0-DEV-vi.md section 6.

    python3 paper/j1/analysis/fig_p0energy_1202.py SCRATCH [OUT_DIR]

SCRATCH: the session scratchpad with forest/p0energy (p0_energy.py), forest/p0b-<site> and forest/p0ai. Every figure twice:
NAME.png without text and NAME-labelled.png; palette and rules as paper/j1/analysis/fig_report_1201.py.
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
COMP = [("sleep", "ngủ"), ("sync", "đồng bộ, nghe đánh thức"), ("bg", "luồng nền"), ("setup", "dựng pha 0"),
        ("missions", "nhiệm vụ pha 1"), ("lora", "LoRa của CH")]
fmt = lambda v: f"{v:g}".replace(".", ",")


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


def summary(s):
    return list(csv.DictReader(open(f"{FW}/p0energy/energy-p0b-{s}.csv")))


def pick(s, H=5, rho=1.0, mac="tsch", role="all"):
    return next(r for r in summary(s) if int(r["H"]) == H and float(r["rho"]) == rho and r["mac"] == mac and r["role"] == role)


# 1 yearly energy by component for typical and hottest devices of each role (Kẻ Gỗ, H 5, rho 1, TSCH) ---------------------------
def f_roles(L, s="kego"):
    dev = list(csv.DictReader(open(f"{FW}/p0energy/devices-p0b-{s}-H5-rho1.csv")))
    bars = []
    for role, lab in (("other", "thiết bị thường"), ("CL", "CL"), ("gateway", "gateway"), ("AI node", "AI node")):
        v = sorted((d for d in dev if d["role"] == role), key=lambda d: float(d["total"]))
        bars.append((f"{lab}, trung vị", v[len(v) // 2]))
        if role in ("gateway", "AI node"):
            bars.append((f"{lab}, nóng nhất", v[-1]))
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    y = np.arange(len(bars))[::-1]
    left = np.zeros(len(bars))
    for (c, lab), col in zip(COMP[:5], CAT):
        w = np.array([float(d[c]) for _, d in bars])
        ax.barh(y, w, left=left, height=0.6, color=col, label=lab, edgecolor=SURF, linewidth=1)
        left += w
    ax.set_yticks(y); ax.grid(axis="y", visible=False)
    if L:
        ax.set_yticklabels([b for b, _ in bars])
        for yi, t in zip(y, left): ax.text(t + 60, yi, f"{t:,.0f}".replace(",", " ") + " J", va="center", fontsize=7.5, color=INK2)
    ax.set_xlim(0, left.max() * 1.18)
    finish(ax, L, xl="năng lượng mỗi năm (J)", title="Kẻ Gỗ, H = 5, ρ = 1 người/giờ mỗi camera, MAC theo lịch (TSCH)")
    if L: ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=5, fontsize=8)
    save(fig, "p0e-roles", L)


# 2 three MACs: life of the median and of the hottest device ----------------------------------------------------------------------
def f_mac(L):
    macs = [("tsch", "theo lịch (TSCH)"), ("window", "cửa sổ chung mỗi giờ"), ("lpl", "nghe định kỳ (LPL)")]
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True)
    x = np.arange(len(macs))
    for ax, key, title in ((axs[0], "life_median_years", "Thiết bị trung vị"), (axs[1], "life_min_years", "Thiết bị nóng nhất")):
        for i, ((s, nm), col) in enumerate(zip(SITES, CAT)):
            v = [float(pick(s, mac=m)[key]) for m, _ in macs]
            ax.bar(x + (i - 1) * 0.26, v, 0.24, color=col, label=nm)
        ax.set_yscale("log"); ax.set_xticks(x)
        ax.axhline(2, color=INK2, ls="--", lw=1)
        if L: ax.text(2.45, 2.15, "2 năm", fontsize=7.5, color=INK2, ha="right")
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: fmt(v)))
        if L: ax.set_xticklabels([m for _, m in macs])
        finish(ax, L, yl="tuổi thọ trên 2 pin AA, 30 kJ (năm)" if ax is axs[0] else "",
               title=f"{title}, H = 5, ρ = 1", legend="upper right" if ax is axs[0] else None)
    save(fig, "p0e-mac", L)


# 3 hottest device against rho, H 5 and 6, TSCH ------------------------------------------------------------------------------------
def f_rho(L):
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    for (s, nm), col in zip(SITES, CAT):
        for H, ls in ((5, "-"), (6, "--")):
            R = sorted((float(r["rho"]), float(r["max"]) / 1000) for r in summary(s)
                       if int(r["H"]) == H and r["mac"] == "tsch" and r["role"] == "all")
            ax.plot([a for a, _ in R], [b for _, b in R], color=col, ls=ls, marker="o", label=f"{nm}, H = {H}")
    for kj, lab in ((15, "2 năm trên 30 kJ"), (6, "5 năm")):
        ax.axhline(kj, color=INK2, ls=":", lw=1)
        if L: ax.text(0.21, kj * 1.08, lab, fontsize=7.5, color=INK2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xticks([0.2, 0.5, 1, 2, 5, 10]); ax.set_yticks([2, 3, 5, 10, 20, 30, 50, 80])
    for a in (ax.xaxis, ax.yaxis):
        a.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: fmt(v)))
        a.set_minor_formatter(matplotlib.ticker.NullFormatter())
    finish(ax, L, xl="ρ (người mỗi giờ mỗi camera)", yl="thiết bị nóng nhất (kJ mỗi năm)",
           title="Năng lượng của thiết bị nóng nhất theo ρ, MAC theo lịch", legend="lower right")
    save(fig, "p0e-rho", L)


# 4 map of the yearly energy of every device (Kẻ Gỗ, H 5, rho 1, TSCH) ---------------------------------------------------------------
def f_map(L, s="kego"):
    W = f"{FW}/p0b-{s}"
    own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "lake"]
    xy = []
    for k in sorted(set(own.values())):
        xy += [(float(r["x"]), float(r["y"])) for r in csv.DictReader(open(f"{W}/c{k}-nodesin.csv"))]
    xy = np.array(xy)
    e = np.array([float(d["total"]) for d in csv.DictReader(open(f"{FW}/p0energy/devices-p0b-{s}-H5-rho1.csv"))])
    ai = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{FW}/p0ai/ai-p0b-{s}-global-H5.csv"))]
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors="#e4e4e4", edgecolors=SURF, linewidths=0.15))
    o = np.argsort(e)
    sc = ax.scatter(xy[o, 0], xy[o, 1], c=e[o], s=np.where(e[o] > 500, 9, 2), cmap=ListedColormap(SEQ),
                    norm=LogNorm(vmin=180, vmax=e.max()), linewidths=0)
    P = np.array([centre(h) for h in ai])
    ax.plot(P[:, 0], P[:, 1], "*", ms=12, color=CAT[1], mec=INK, mew=0.5, ls="")
    ax.autoscale(); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for sp in ax.spines.values(): sp.set_visible(False)
    if L:
        cb = fig.colorbar(sc, ax=ax, fraction=0.04, pad=0.01, ticks=[200, 500, 1000, 2000, 5000])
        cb.ax.set_yticklabels(["200", "500", "1 000", "2 000", "5 000"]); cb.ax.minorticks_off()
        cb.set_label("năng lượng mỗi năm (J)", color=INK2)
        ax.set_title("Kẻ Gỗ, H = 5, ρ = 1, TSCH: thiết bị nóng quanh AI cell (sao cam)", loc="left", fontsize=10)
    save(fig, "p0e-map", L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (f_roles, f_mac, f_rho, f_map):
        for L in (False, True):
            f(L)
        print(f.__name__, "ok")
