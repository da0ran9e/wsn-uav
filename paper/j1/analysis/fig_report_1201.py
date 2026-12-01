"""Figures of the report on the work of 2026-11-30 and 2026-12-01 (chatlog items 441-449), paper/j1/REPORT-2026-12-01-vi.md.

    python3 paper/j1/analysis/fig_report_1201.py SCRATCH [OUT_DIR]

SCRATCH is the session scratchpad holding the runs the logs point to (k9/S0REG, forest/p0b-<site>, forest/ccb-<site>-h<H>);
OUT_DIR defaults to paper/j1/figures. Every figure is written twice: NAME.png without text (chatlog item 63) and
NAME-labelled.png with titles, axes and legends. Colours: the reference palette of the dataviz method (categorical slots in fixed
order, blue sequential ramp, ink #191919 / #666666). Numbers come from the committed logs named in each function, or are
recomputed from the scratch runs and the formulas of uav-l2/tools/g2g_forest.py.
"""
import csv, glob, json, math, os, re, sys
from collections import deque

os.environ.setdefault("SIGDROP_R", "105")   # the forest maps' cell radius, for map_gen's geometry
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f"{HERE}/../../..")
sys.path[:0] = [f"{ROOT}/uav-l2/tools"]
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, Rectangle
import g2g_forest as G
from map_gen import AREA, NB, centre, corners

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


def table(path):
    """Rows of the markdown table(s) in a runlog step file (cells stripped)."""
    rows = []
    for line in open(path):
        if line.startswith("|") and not line.startswith("|---"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


# 1 the simulation chain and what changed --------------------------------------------------------------------------------------
def f_pipeline(L):
    steps = [("Cửa sổ rừng", "OSM, WorldCover\n10 m, địa hình\nosm_park.py", "new"),
             ("Bản đồ", "lưới R = 105 m,\nlỗ, cụm, node\nforest_map.py", "new"),
             ("Deploy", "CL, CH,\ncặp gateway\ndeploy-bin --radius", "changed"),
             ("Tour", "đường bay\nqua các cụm\nmission.py", "same"),
             ("AI cell (P0)", "loại b, H = 6\ncc_select.py", "new"),
             ("Lượt bay A2G", "pass-bin\nchưa chạy\ntrên rừng", "held"),
             ("River", "kênh rừng, --probe\nchưa chạy\ntrên rừng", "held")]
    style = {"new": ("#cce3fd", CAT[0], "-"), "changed": ("#fde0cf", CAT[1], "-"), "same": ("#efefef", INK2, "-"),
             "held": (SURF, INK2, "--")}
    fig, ax = plt.subplots(figsize=(12, 2.6))
    w, gap = 1.6, 0.3
    for i, (t, sub, kind) in enumerate(steps):
        x = i * (w + gap)
        fc, ec, ls = style[kind]
        ax.add_patch(FancyBboxPatch((x, 0), w, 1.1, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.5, ls=ls))
        if L:
            ax.text(x + w / 2, 0.88, t, ha="center", va="center", fontsize=9, color=INK, weight="bold")
            ax.text(x + w / 2, 0.4, sub, ha="center", va="center", fontsize=7.5, color=INK2, linespacing=1.3)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + w + gap - 0.03, 0.55), xytext=(x + w + 0.03, 0.55),
                        arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.2))
    if L:
        for j, (lab, kind) in enumerate((("mới", "new"), ("đã sửa", "changed"), ("giữ nguyên", "same"), ("pha 1, chưa chạy", "held"))):
            fc, ec, ls = style[kind]
            ax.add_patch(Rectangle((j * 2.2, -0.42), 0.25, 0.18, fc=fc, ec=ec, ls=ls))
            ax.text(j * 2.2 + 0.35, -0.33, lab, va="center", fontsize=8, color=INK2)
        ax.text(0, 1.3, "Chuỗi giả lập nhiệm vụ cho bản đồ rừng", fontsize=10, color=INK)
    ax.set_xlim(-0.1, len(steps) * (w + gap)); ax.set_ylim(-0.5, 1.45); ax.axis("off")
    save(fig, "rp1201-pipeline", L)


# 2 the lr-wpan bug of S0 (logs/2026-11-30_1039-s0-ns3/README.md); times are schematic ------------------------------------------
def f_bug(L):
    fig, axs = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    PHY, MAC, FR = 2.4, 1.4, 0.4
    for ax, patched in zip(axs, (False, True)):
        ax.barh(FR, 600, left=0, height=0.5, color="#9c9c9c"); ax.barh(FR, 200, left=760, height=0.5, color="#9c9c9c")
        ax.barh(PHY, 600, left=0, height=0.5, color=CAT[0])
        ax.add_patch(Rectangle((150, PHY - 0.25), 192, 0.5, fill=False, ec=CAT[1], ls="--", lw=1.5))
        ax.plot([150], [MAC], "v", color=CAT[1], ms=9); ax.plot([250], [MAC], "v", color=CAT[6], ms=9)
        if patched:
            ax.barh(PHY, 160, left=600, height=0.5, color=CAT[2]); ax.barh(PHY, 200, left=760, height=0.5, color=CAT[0])
            ax.barh(PHY, 80, left=960, height=0.5, color=CAT[2])
        else:
            ax.barh(PHY, 440, left=600, height=0.5, color=CAT[7], hatch="//", ec=SURF)
            ax.plot([770], [FR], "x", color=CAT[7], ms=10, mew=2.5)
        ax.set_yticks([PHY, MAC, FR]); ax.set_ylim(-0.45, 2.95); ax.set_xlim(0, 1100); ax.grid(axis="y", visible=False)
        if L:
            ax.set_yticklabels(["PHY", "MAC", "khung tới"])
            ax.set_title("ns-3 có bản vá" if patched else "ns-3.46 và 3.49 chưa vá", loc="left", fontsize=10)
            ax.text(300, FR, "khung A (đang nhận)", ha="center", va="center", color=SURF, fontsize=8)
            ax.text(860, FR, "khung B", ha="center", va="center", color=SURF, fontsize=8)
            ax.text(75, PHY, "BUSY_RX", ha="center", va="center", color=SURF, fontsize=8)
            ax.text(470, PHY, "BUSY_RX", ha="center", va="center", color=SURF, fontsize=8)
            ax.text(246, PHY + 0.33, "192 µs chuyển mạch", ha="center", fontsize=7.5, color=INK2)
            ax.text(150, MAC + 0.2, "1", ha="center", fontsize=8, color=INK); ax.text(250, MAC + 0.2, "2", ha="center", fontsize=8, color=INK)
            ax.text(330, MAC + 0.12, "1  MAC đòi TX_ON: khung A bị đánh dấu huỷ, PHY chờ hết 192 µs", fontsize=7.5, color=INK2, va="center")
            ax.text(330, MAC - 0.2, "2  MAC đòi lại RX_ON trước khi hết 192 µs: việc chuyển sang phát bị huỷ", fontsize=7.5,
                    color=INK2, va="center")
            if patched:
                ax.text(680, PHY, "RX_ON", ha="center", va="center", color=SURF, fontsize=8)
                ax.text(860, PHY, "BUSY_RX (khung B)", ha="center", va="center", color=SURF, fontsize=8)
                ax.text(600, PHY + 0.33, "EndRx đưa PHY về RX_ON", ha="left", fontsize=7.5, color=INK2)
            else:
                ax.text(820, PHY + 0.33, "kẹt BUSY_RX, không giữ khung nào", ha="center", fontsize=7.5, color=INK)
                ax.text(600, FR - 0.5, "khung B: 3.46 làm tiến trình chết, 3.49 bỏ khung không báo", ha="left", fontsize=7.5, color=INK)
        else:
            ax.set_yticklabels([])
    finish(axs[1], L, xl="thời gian (µs, minh hoạ)")
    if not L: axs[0].set_xticklabels([])
    save(fig, "rp1201-s0-bug", L)


# 3 cluster 10 of the C4 failure under the four builds (same README) ---------------------------------------------------------
def f_builds(L):
    names = ["ns-3.46\nchưa vá", "ns-3.46\ncó vá", "ns-3.49\nchưa vá", "ns-3.49\ncó vá"]
    done = [0, 8, 1, 8]
    note = ["tiến trình chết", "8/8, xong lúc 57,9 s", "1/8, 398 nghìn lần\nMAC bỏ cuộc", "8/8, xong lúc 57,7 s"]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.bar(range(4), done, width=0.55, color=CAT[0])
    ax.set_xticks(range(4)); ax.set_ylim(0, 9.5)
    if L:
        ax.set_xticklabels(names)
        for i, t in enumerate(note):
            ax.text(i, done[i] + 0.25, t, ha="center", va="bottom", fontsize=8, color=INK)
    finish(ax, L, yl="critical cell xong (trên 8)", title="Cụm 10 (lượt từng làm C4 chết), bốn bản dựng")
    save(fig, "rp1201-s0-builds", L)


# 4 G2G path loss: models and the two field measurements (paper/j1/SIM-G2G-RADIO-vi.md 1a) -------------------------------
def f_pathloss(L):
    d = np.logspace(0, math.log10(400), 200)
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    series = [("phố (bài ICC): n 3,5", 40.05, 3.5),
              ("rừng VD 1,5 (Azevedo, cao 3 m)", *G.azevedo(1.5)[:2]),
              ("rừng VD 3 (mặc định cũ)", *G.azevedo(3)[:2]),
              ("rừng VD 1,5 + 10 dB lắp đặt (mặc định)", *G.channel(1.5, 10)[:2])]
    for (lab, pl0, n), col in zip(series, CAT):
        ax.plot(d, pl0 + 10 * n * np.log10(d), color=col, label=lab)
    ding = np.logspace(0, math.log10(28), 40)   # P = -50.8 - 22.8 log10 d dBm at 0 dBm, two 3 dBi antennas taken out
    ax.plot(ding, 56.8 + 22.8 * np.log10(ding), ls=":", color=INK, lw=2, label="Ding 2016: TelosB, cao 1,2 m, khớp tới 28 m")
    ax.plot([50], [90], "s", color=INK, ms=8, label="GreenOrbs: TelosB, 0 dBm, RSSI −90 dBm ở 50 m")
    ax.axhline(100.2, color=INK2, ls="--", lw=1)
    if L: ax.text(1.1, 101.5, "suy hao tối đa để một khung qua với xác suất 0,9 (+10 dBm, −100 dBm)", fontsize=7.5, color=INK2)
    ax.set_xscale("log"); ax.set_xlim(1, 400); ax.set_ylim(30, 125)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    finish(ax, L, xl="khoảng cách (m)", yl="suy hao trung bình (dB)", title="Kênh mặt đất: mô hình và số đo thật")
    if L: ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8)
    save(fig, "rp1201-g2g-pathloss", L)


# 5 reference radio currents (SIM-G2G-RADIO-vi.md section 4; CC2420 from general knowledge) -----------------------------------
def f_radio(L):
    chips = ["CC2652P\n+10 dBm", "EFR32MG21\n+10 dBm", "nRF52840\n+8 dBm", "XBee3\n+8 dBm", "CC2420\n0 dBm"]
    tx, rx = [22, 33.8, 16.4, 40, 17], [6.9, 9.4, 6.26, 17, 19]
    x = np.arange(len(chips))
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.bar(x - 0.18, tx, 0.34, color=CAT[0], label="phát"); ax.bar(x + 0.18, rx, 0.34, color=CAT[1], label="thu")
    ax.set_xticks(x)
    if L:
        ax.set_xticklabels(chips)
        for xi, v in zip(x, tx): ax.text(xi - 0.18, v + 0.6, f"{v:g}", ha="center", fontsize=7.5)
        for xi, v in zip(x, rx): ax.text(xi + 0.18, v + 0.6, f"{v:g}", ha="center", fontsize=7.5)
    finish(ax, L, yl="dòng điện (mA)", title="Radio 802.15.4 có thể làm radio tham chiếu", legend="upper left")
    save(fig, "rp1201-radio", L)


# 6 the lake and wetland survey (paper/j1/maps-forest/<site>/stats.json) ------------------------------------------------------
def f_sites(L):
    names = {"bausau": "Bàu Sấu", "dongnai": "Đồng Nai", "uminhthuong": "U Minh Thượng", "babe": "Ba Bể", "kego": "Kẻ Gỗ",
             "chitwan": "Chitwan", "kaziranga": "Kaziranga", "tanjungputing": "Tanjung Puting", "bialowieza": "Białowieża",
             "hossa": "Hossa", "muritz": "Müritz", "plitvice": "Plitvice", "algonquin": "Algonquin", "quetico": "Quetico",
             "okefenokee": "Okefenokee"}
    fig, ax = plt.subplots(figsize=(6.6, 4))
    for s, nm in names.items():
        st = json.load(open(f"{ROOT}/paper/j1/maps-forest/{s}/stats.json"))
        x, y = 100 * st["cells_hole_share"], st["detour_p90"]
        chosen = s in ("kego", "algonquin", "bausau")
        ax.plot(x, y, "o", color=CAT[1] if chosen else CAT[0], ms=8 if chosen else 6, mec=SURF, mew=1)
        if L and (x >= 3 or s == "bausau"):
            ax.annotate(nm, (x, y), xytext=(4, -10 if s == "bausau" else 3), textcoords="offset points", fontsize=7.5, color=INK2)
    if L: ax.text(3, 1.12, "cùng chỗ với Bàu Sấu: U Minh Thượng, Chitwan,\nTanjung Puting, Białowieża, Plitvice", fontsize=7.5,
                  color=INK2)
    if L:
        ax.plot([], [], "o", color=CAT[1], label="chọn cho bản đồ S1"); ax.plot([], [], "o", color=CAT[0], label="khu khác")
    finish(ax, L, xl="cell là lỗ (%)", yl="độ vòng đường nhiều chặng, p90",
           title="15 khu rừng có hồ, đầm: lỗ và độ vòng (cửa sổ 10 km, R = 100 m)", legend="upper left")
    save(fig, "rp1201-sites", L)


# 7 M1: planning on probed links (logs/2026-11-30_1235-p0-mech/probe.md) --------------------------------------------------------
def f_probe(L):
    rows = [r for r in table(f"{ROOT}/logs/2026-11-30_1235-p0-mech/probe.md") if len(r) == 8 and r[2].isdigit()]
    ks = [0, 1, 3, 10, 30]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for (key, lab), col in zip((("urban", "phố (ICC)"), ("VD = 6", "rừng dày VD 6"), ("VD = 3", "rừng VD 3")), CAT):
        for est, ls in (("count", "-"), ("RSSI", "--")):
            pts = []
            for k in ks:
                r = next(r for r in rows if key in r[0] and int(r[2]) == k and (r[1] == est or k == 0))
                pts.append(max(float(r[6].rstrip(" %")), 0.005))
            ax.plot(range(len(ks)), pts, ls=ls, color=col, marker="o", label=f"{lab}, {'đếm beacon' if est == 'count' else 'RSSI'}")
    ax.set_yscale("log"); ax.set_xticks(range(len(ks)))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    if L: ax.set_xticklabels([f"k = {k}" + (" (theo\nkhoảng cách)" if k == 0 else "") for k in ks])
    finish(ax, L, xl="số beacon mỗi node (0 % vẽ ở 0,005 %)", yl="node có ETX tới CL ≥ 1,5 lần tối ưu (%)",
           title="M1: lập kế hoạch trên liên kết đo bằng beacon", legend="upper right")
    save(fig, "rp1201-p0-probe", L)


# 8 M2: wake windows (logs/2026-11-30_1235-p0-mech/wake.md) -----------------------------------------------------------------------
def f_wake(L):
    rows = [r for r in table(f"{ROOT}/logs/2026-11-30_1235-p0-mech/wake.md") if r[0][:2] in ("A:", "B:", "C:")]
    roles = ["CL", "gateway", "node khác", "ngoài River"]
    x = np.arange(len(roles))
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    labs = ["A: thức suốt nhiệm vụ", "B: cửa sổ theo cụm", "C: cửa sổ theo vai"]
    for i, (r, col, lab) in enumerate(zip(rows, CAT, labs)):
        v = [float(c) for c in r[4:8]]
        ax.bar(x + (i - 1) * 0.26, v, 0.24, color=col, label=lab)
    ax.set_xticks(x)
    if L: ax.set_xticklabels(roles)
    finish(ax, L, yl="năng lượng mỗi node một nhiệm vụ (J)", title="M2: cửa sổ thức lấy từ kế hoạch (k8, CC2652P, 3 V)",
           legend="upper right")
    save(fig, "rp1201-p0-wake", L)


# 9 M3: smallest R with silent co-channel cells, R >= d_floor / (sqrt(3N) - 1) (p0_mech.py reuse; the first four groups are
# logs/2026-11-30_1235-p0-mech/reuse.md, the last is the forest default chosen afterwards in chatlog 447) ------------------------
def f_reuse(L):
    chans = [("phố (ICC)", (40.05, 3.5)), ("rừng VD 1", G.azevedo(1)[:2]), ("rừng VD 3", G.azevedo(3)[:2]),
             ("rừng VD 6", G.azevedo(6)[:2]), ("mặc định: VD 1,5\n+ 10 dB lắp đặt", G.channel(1.5, 10)[:2])]
    x = np.arange(len(chans))
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for j, (N, col) in enumerate(zip((3, 4, 7), CAT)):
        v = [G.d_floor(*c) / (math.sqrt(3 * N) - 1) for _, c in chans]
        ax.bar(x + (j - 1) * 0.26, v, 0.24, color=col, label=f"{N} màu kênh")
    ax.axhline(105, color=INK2, ls="--", lw=1)
    ax.set_xticks(x)
    if L:
        ax.set_xticklabels([c for c, _ in chans]); ax.text(-0.42, 118, "R = 105 m", fontsize=7.5, color=INK2, ha="left")
    finish(ax, L, yl="R nhỏ nhất (m)", title="M3: R nhỏ nhất để cell cùng kênh không nghe thấy nhau (+10 dBm)",
           legend="upper right")
    save(fig, "rp1201-p0-reuse", L)


# M4: busy share of gateway nodes over their cluster's River run, k8 mission of S0 (logs/2026-11-30_1235-p0-mech/extra.py) ---
def f_gwbusy(L):
    D = f"{SCR}/k9/S0REG/r100-k8-s1"
    busy = []
    for f in sorted(glob.glob(f"{D}/r*-rf-energy.csv")):
        e = np.genfromtxt(f, delimiter=",", names=True)
        sim = float(np.genfromtxt(f.replace("-energy", "-runs"), delimiter=",", names=True)["simS"])
        g = e[e["radios"] > 1]
        busy += list((g["txS"] + g["rxS"]) / sim)
    b = np.sort(np.array(busy))
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.plot(100 * b, 100 * np.arange(1, len(b) + 1) / len(b), color=CAT[0])
    ax.axvline(50, color=INK2, ls="--", lw=1)
    ax.set_xlim(0, 100); ax.set_ylim(0, 101)
    if L: ax.text(51, 8, "trên 50 %: một radio khó gánh", fontsize=7.5, color=INK2)
    finish(ax, L, xl="thời gian phát + thu của mọi radio trên node, so với thời gian River của cụm (%)",
           yl="gateway có tỉ lệ nhỏ hơn (%)", title=f"M4: {len(b)} node gateway của nhiệm vụ k8 (S0)")
    save(fig, "rp1201-p0-gwbusy", L)
    return len(b), float(np.median(b)), float(np.percentile(b, 90)), float(b.max())


# M5: share of land cells within 5 hops of a sunny candidate, 15 sites, R = 100 m (logs/2026-11-30_1235-p0-mech/aisites.md) ----
def f_aisites(L):
    names = {"bausau": "Bàu Sấu", "dongnai": "Đồng Nai", "uminhthuong": "U Minh Thượng", "babe": "Ba Bể", "kego": "Kẻ Gỗ",
             "chitwan": "Chitwan", "kaziranga": "Kaziranga", "tanjungputing": "Tanjung Puting", "bialowieza": "Białowieża",
             "hossa": "Hossa", "muritz": "Müritz", "plitvice": "Plitvice", "algonquin": "Algonquin", "quetico": "Quetico",
             "okefenokee": "Okefenokee"}
    rows = [r for r in table(f"{ROOT}/logs/2026-11-30_1235-p0-mech/aisites.md") if r[0] in names]
    rows.sort(key=lambda r: float(r[3].rstrip(" %")))
    v = [float(r[3].rstrip(" %")) for r in rows]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.barh(range(len(rows)), v, height=0.6,
            color=[CAT[1] if r[0] in ("kego", "algonquin", "bausau") else CAT[0] for r in rows])
    ax.set_yticks(range(len(rows))); ax.set_xlim(0, 105); ax.grid(axis="y", visible=False)
    if L:
        ax.set_yticklabels([names[r[0]] for r in rows])
        for i, x in enumerate(v): ax.text(x + 1, i, f"{x:.0f}", va="center", fontsize=7.5, color=INK2)
    finish(ax, L, xl="cell đất trong 5 chặng của một cell trời thoáng (%)",
           title="M5: AI node chỉ đặt ở cell trời thoáng (cam: khu chọn cho S1)")
    save(fig, "rp1201-p0-aisites", L)


# 10 R from channel and density (uav-l2/tools/g2g_forest.py) ----------------------------------------------------------------------
def f_radius(L):
    rho = np.linspace(100, 1000, 200)
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    ax.plot(rho, [G.r_density(r, 21) for r in rho], color=INK, label="R_ρ: 21 node mỗi cell")
    cases = [("R_L, VD 1,5 + 5 dB lắp đặt", [(1.5, 5)]), ("R_L, VD 1,5 + 10 dB (mặc định)", [(1.5, 10)]),
             ("R_L, VD 1,5 + 15 dB và VD 3 + 10 dB", [(1.5, 15), (3, 10)])]
    for (lab, cs), col in zip(cases, CAT):
        rl = [G.link_range(*G.channel(vd, dl)[:2]) for vd, dl in cs]
        ax.axhline(sum(rl) / len(rl), color=col, ls="--", label=f"{lab}: {' / '.join(f'{v:.0f}' for v in rl)} m")
    ax.plot([816], [G.radius(1.5, 10, 816)[0]], "o", color=INK, ms=8)
    if L: ax.annotate("816 node/km²: R = max(106, 100) → 105 m", (816, 105), xytext=(330, 84), textcoords="data",
                      fontsize=8, arrowprops=dict(arrowstyle="-", color=INK2))
    ax.set_ylim(50, 290)
    finish(ax, L, xl="mật độ node (node/km²)", yl="bán kính (m)", title="R = max(R_L tầm tin cậy 90 %, R_ρ theo mật độ)",
           legend="upper right")
    save(fig, "rp1201-radius", L)


# 11 building the Kẻ Gỗ mission map step by step (forest_map.py on maps-forest/kego/mask.npz; run p0b-kego) ---------------------
def colouring(owner):
    adj = {}
    for h, k in owner.items():
        for d in NB:
            n = (h[0] + d[0], h[1] + d[1])
            if n in owner and owner[n] != k: adj.setdefault(k, set()).add(owner[n])
    col = {}
    for k in sorted(set(owner.values()), key=lambda k: -len(adj.get(k, ()))):
        used = {col[j] for j in adj.get(k, ()) if j in col}
        col[k] = next(c for c in CAT[1:] if c not in used)
    return col


def f_mapsteps(L):
    W = f"{FW}/p0b-kego"
    m = np.load(f"{ROOT}/paper/j1/maps-forest/kego/mask.npz")
    shape, half = tuple(m["shape"]), float(m["half"])
    unpack = lambda k: np.unpackbits(m[k])[:shape[0] * shape[1]].reshape(shape).astype(bool)
    lc, aoi = m["lc"], unpack("aoi")
    dom = {(int(r["q"]), int(r["r"])): r["type"] for r in csv.DictReader(open(f"{W}/domain-cells.csv"))}
    owner = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
    fj = json.load(open(f"{W}/forest.json"))
    cx, cy, b = fj["centre_m"][0], fj["centre_m"][1], fj["box_km"] * 1000
    # all lattice cells of the window, land or lake, from the mask: the rule of forest_map.build step 1
    import forest_map as FM
    hole = np.isin(lc, (80, 90)) | unpack("osm_water") | (unpack("osm_marsh") & ~np.isin(lc, (10, 95)))
    g = np.arange(-half + 5, half, 10.0)
    PX, PY = np.meshgrid(g, g)
    Q, Rr = FM.cells_of(PX.ravel(), PY.ravel())
    uk, inv, npx = np.unique(Q * 100000 + Rr, return_inverse=True, return_counts=True)
    n_aoi = np.bincount(inv, weights=aoi.ravel(), minlength=len(uk))
    n_hole = np.bincount(inv, weights=(hole & aoi).ravel(), minlength=len(uk))
    hexes = [(int(round(k / 100000)), int(k - round(k / 100000) * 100000)) for k in uk]
    allc = {h: ("lake" if nh >= 0.5 * na else "land") for h, n, na, nh in zip(hexes, npx, n_aoi, n_hole)
            if n >= 0.5 * AREA / 100 and na >= 0.5 * n}
    fig, axs = plt.subplots(2, 3, figsize=(12, 8.8))
    axs = axs.ravel()
    pal = np.ones(256 * 4).reshape(256, 4)
    for v, c in ((10, "#7fbf8a"), (95, "#2f6b4f"), (20, "#f6d68f"), (30, "#f6d68f"), (40, "#f6d68f"), (60, "#f6d68f"),
                 (100, "#f6d68f"), (50, "#9c9c9c"), (80, CAT[0]), (90, CAT[2])):
        pal[v, :3] = [int(c[k:k + 2], 16) / 255 for k in (1, 3, 5)]
    img = pal[lc].copy(); img[~aoi] = [0.93, 0.93, 0.93, 1]
    axs[0].imshow(img, extent=(-half, half, -half, half), origin="lower", interpolation="nearest")
    def cellpoly(ax, cs, fc, ec="white", lw=0.15):
        ax.add_collection(PolyCollection([corners(h) for h in cs], facecolors=fc, edgecolors=ec, linewidths=lw))
    cellpoly(axs[1], [h for h, t in allc.items() if t == "land"], "#7fbf8a")
    cellpoly(axs[1], [h for h, t in allc.items() if t == "lake"], CAT[0])
    inbox = lambda h: abs(centre(h)[0] - cx) <= b / 2 and abs(centre(h)[1] - cy) <= b / 2
    cellpoly(axs[2], [h for h, t in allc.items() if t == "land" and h not in owner and inbox(h)], "#c9c7c2")
    cellpoly(axs[2], [h for h, t in allc.items() if t == "land" and not inbox(h)], "#ececec")
    cellpoly(axs[2], list(owner), "#7fbf8a")
    cellpoly(axs[2], [h for h, t in dom.items() if t == "lake"], CAT[0])
    axs[2].add_patch(Rectangle((cx - b / 2, cy - b / 2), b, b, fill=False, ec=INK, lw=1.2))
    cl = colouring(owner)
    for ax in axs[3:]:
        cellpoly(ax, [h for h, t in dom.items() if t == "lake"], SEQ[0])
    cellpoly(axs[3], list(owner), [cl[owner[h]] for h in owner])
    nodes = []
    for f in sorted(glob.glob(f"{W}/c*-nodes-s35.csv")):
        nodes += [(float(r["x"]), float(r["y"]), r["isCH"] == "1") for r in csv.DictReader(open(f))]
    cellpoly(axs[4], list(owner), "#f4f4f4", ec="#dddddd")
    sub = np.array([(x, y) for x, y, _ in nodes])[np.random.default_rng(1).choice(len(nodes), 5000, replace=False)]
    axs[4].plot(sub[:, 0], sub[:, 1], ".", ms=1.2, color=INK2)
    ch = np.array([(x, y) for x, y, c in nodes if c])
    axs[4].plot(ch[:, 0], ch[:, 1], "^", ms=7, color=CAT[1], mec=INK, mew=0.5)
    cellpoly(axs[5], list(owner), [cl[owner[h]] for h in owner], lw=0.1)
    for pc in axs[5].collections[-1:]: pc.set_alpha(0.35)
    t = json.load(open(f"{W}/tour.json"))
    bs = json.load(open(f"{W}/map.json"))["bs"]
    pts = [tuple(bs)]
    for leg in t["legs"]:
        axs[5].plot([leg["start"][0], leg["end"][0]], [leg["start"][1], leg["end"][1]], color=INK, lw=2)
        pts += [tuple(leg["start"]), tuple(leg["end"])]
    pts.append(tuple(bs))
    for (x0, y0), (x1, y1) in zip(pts[0::2], pts[1::2]):
        axs[5].plot([x0, x1], [y0, y1], color=INK2, lw=1, ls="--")
    axs[5].plot(*bs, "^", color=INK, ms=8)
    titles = ["a. Lớp phủ WorldCover 10 m trong khu bảo tồn", "b. Lưới lục giác R = 105 m: cell đất, cell hồ",
              "c. Hộp 6 km, phần đất liền lớn nhất", "d. 13 cụm (tối đa 72 cell, 2,08 km²)",
              f"e. {len(nodes):,} node".replace(",", " ") + " (vẽ 5 000), CH tam giác cam",
              "f. Tour: đoạn bay qua cụm, đường nối nét đứt, trạm gốc"]
    for i, (ax, ti) in enumerate(zip(axs, titles)):
        ax.set_aspect("equal")
        if i < 3:
            ax.set_xlim(-half, half); ax.set_ylim(-half, half)
        else:   # the box, with room for the base station below it
            ax.set_xlim(cx - b / 2 - 300, cx + b / 2 + 300); ax.set_ylim(cy - b / 2 - 1200, cy + b / 2 + 300)
        ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        for sp in ax.spines.values(): sp.set_visible(False)
        if L: ax.set_title(ti, loc="left", fontsize=9)
    save(fig, "rp1201-forestmap-steps", L)


# 12 river-bin flags on k8 cluster 1 (logs/2026-11-30_1530-forest-maps/flags.md) --------------------------------------------------
def f_flags(L):
    base = dict(simS=89.88, hops=375909, macFail=16774)
    runs = {"kênh rừng (VD 1,5, lắp đặt 10 dB)": dict(simS=100.48, hops=294752, macFail=22197),
            "--probe=10, kênh phố": dict(simS=88.37, hops=356063, macFail=21622)}
    metrics = [("simS", "thời gian mô phỏng"), ("hops", "khung-chặng"), ("macFail", "MAC bỏ cuộc")]
    x = np.arange(3)
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    for i, ((lab, r), col) in enumerate(zip(runs.items(), CAT)):
        ax.bar(x + (i - 0.5) * 0.34, [r[k] / base[k] for k, _ in metrics], 0.32, color=col, label=lab)
    ax.axhline(1, color=INK2, ls="--", lw=1)
    ax.set_xticks(x)
    if L: ax.set_xticklabels([m for _, m in metrics])
    finish(ax, L, yl="so với kênh phố, kênh biết trước (= 1)", title="Chạy thử cờ mới của river-bin, k8 cụm 1",
           legend="upper left")
    save(fig, "rp1201-flags", L)


# 13 and 14 AI cells on the forest maps (runs forest/p0b-<site>, forest/ccb-<site>-h<H>) -----------------------------------------
def coverage(own, cand, hmax, glob_):
    def ball(src, cells):
        d, dq = {src: 0}, deque([src])
        while dq:
            h = dq.popleft()
            if d[h] == hmax: continue
            for e in NB:
                n = (h[0] + e[0], h[1] + e[1])
                if n in cells and n not in d: d[n] = d[h] + 1; dq.append(n)
        return set(d)
    if glob_:
        reach = set().union(*(ball(c, set(own)) for c in cand)) if cand else set()
    else:
        reach = set()
        for k in set(own.values()):
            cells = {h for h in own if own[h] == k}
            for c in cand:
                if own[c] == k: reach |= ball(c, cells)
    return len(reach) / len(own)


def f_sunny(L):
    Hs = [3, 4, 5, 6, 8, 10]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    out = {}
    for (s, nm), col in zip(SITES, CAT):
        own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{FW}/p0b-{s}/clusters.csv"))}
        sky = {(int(r["q"]), int(r["r"])): float(r["sky"]) for r in csv.DictReader(open(f"{FW}/p0b-{s}/sky.csv"))}
        cand = [h for h in own if sky[h] >= 0.25]
        cov = {}
        for glob_, ls in ((True, "-"), (False, "--")):
            cov[glob_] = [100 * coverage(own, cand, h, glob_) for h in Hs]
            ax.plot(Hs, cov[glob_], ls=ls, color=col, marker="o", label=f"{nm}, {'gán toàn vùng' if glob_ else 'gán trong cụm'}")
        out[s] = dict(sunny=len(cand), cells=len(own), no_cand=len(set(own.values()) - {own[h] for h in cand}),
                      cluster_H5=round(cov[False][2], 1), global_H5=round(cov[True][2], 1), global_H8=round(cov[True][4], 1),
                      global_H10=round(cov[True][5], 1))
    ax.set_ylim(40, 101); ax.set_xticks(Hs)
    finish(ax, L, xl="giới hạn chặng H (cell)", yl="cell có AI node trong H chặng (%)",
           title="Phủ tối đa khi mọi cell ≥ 25 % trời thoáng có AI node")
    if L: ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8)
    save(fig, "rp1201-p0-sunny", L)
    return out


def ccb(s, h):
    return list(csv.DictReader(open(glob.glob(f"{FW}/ccb-{s}-h{h}/cc-*.csv")[0])))


def f_typeb(L):
    Hs = [3, 4, 5, 6, 8, 10]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    for (s, nm), col in zip(SITES, CAT):
        rows = {h: ccb(s, h) for h in Hs}
        axs[0].plot(Hs, [sum(int(r["m"]) for r in rows[h]) for h in Hs], color=col, marker="o", label=nm)
        axs[1].plot(Hs, [100 * max(float(r["busy_per_unit"]) for r in rows[h]) * 0.3 / 3600 * 528 for h in Hs], color=col,
                    marker="o", label=nm)
    for ax in axs:
        ax.axvline(6, color=INK2, ls="--", lw=1); ax.set_xticks(Hs)
    axs[0].set_ylim(0, 70); axs[1].set_ylim(0, 1)
    finish(axs[0], L, xl="giới hạn chặng H (cell)", yl="số AI cell", title="AI node loại b: số AI cell theo H", legend="upper right")
    finish(axs[1], L, xl="giới hạn chặng H (cell)", yl="môi trường bận nhất (% thời gian kênh)",
           title="Tải luồng nền, ρ = 1 người/giờ mỗi camera", legend="lower right")
    save(fig, "rp1201-p0-typeb", L)


def f_aimap(L):
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.4))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.1, wspace=0.04)
    for ax, (s, nm) in zip(axs, SITES):
        W = f"{FW}/p0b-{s}"
        own = {(int(r["q"]), int(r["r"])): int(r["cluster"]) for r in csv.DictReader(open(f"{W}/clusters.csv"))}
        lakes = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(f"{W}/domain-cells.csv")) if r["type"] == "lake"]
        ai = [(int(r["q"]), int(r["r"])) for r in csv.DictReader(open(glob.glob(f"{FW}/ccb-{s}-h6/crit-*-u0.1-rho1.csv")[0]))]
        dist = {}
        for a in ai:   # hops to the nearest AI cell of the same cluster, over that cluster's cells
            d, dq = {a: 0}, deque([a])
            while dq:
                h = dq.popleft()
                for e in NB:
                    n = (h[0] + e[0], h[1] + e[1])
                    if own.get(n) == own[a] and n not in d: d[n] = d[h] + 1; dq.append(n)
            for h, v in d.items(): dist[h] = min(dist.get(h, 99), v)
        ax.add_collection(PolyCollection([corners(h) for h in lakes], facecolors="#d9d9d9", edgecolors=SURF, linewidths=0.15))
        hs = sorted(own)
        ax.add_collection(PolyCollection([corners(h) for h in hs], facecolors=[SEQ[min(dist.get(h, 6), 6)] for h in hs],
                                         edgecolors=SURF, linewidths=0.15))
        P = np.array([centre(h) for h in ai])
        ax.plot(P[:, 0], P[:, 1], "*", ms=10, color=CAT[1], mec=INK, mew=0.5)
        ax.autoscale(); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
        for sp in ax.spines.values(): sp.set_visible(False)
        if L: ax.set_title(f"{nm}: {len(ai)} AI cell", loc="left", fontsize=9)
    if L:
        from matplotlib.patches import Patch
        fig.legend(handles=[Patch(color=SEQ[i], label=f"{i} chặng") for i in range(7)] +
                   [plt.Line2D([], [], marker="*", ls="", ms=10, color=CAT[1], mec=INK, label="AI cell"),
                    Patch(color="#d9d9d9", label="hồ")], loc="lower center", ncol=9, fontsize=8, frameon=False,
                   bbox_to_anchor=(0.5, 0.0))
        fig.suptitle("AI node loại b, H = 6: số chặng từ mỗi cell tới AI cell của nó", x=0.01, y=0.98, ha="left", fontsize=10)
    save(fig, "rp1201-p0-aimap", L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (f_pipeline, f_bug, f_builds, f_pathloss, f_radio, f_sites, f_probe, f_wake, f_reuse, f_gwbusy, f_aisites, f_radius,
              f_mapsteps, f_flags, f_sunny, f_typeb, f_aimap):
        for L in (False, True):
            out = f(L)
        print(f.__name__, "ok", out if out is not None else "")
