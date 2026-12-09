"""Sơ đồ và hình cắt cho bộ slide J1 (chatlog mục 492, 494, 498, 499, 503).

Sơ đồ nội bộ có chữ tiếng Anh (quy tắc mục 470: có script sinh lại được). Hình cắt lấy ô con của hình cũ, không thêm chữ.

    python3 paper/j1/analysis/fig_slides_1208.py [OUT_DIR]      # mặc định paper/j1/figures

Mỗi hình một hàm `fig_<tên>()`; sửa chữ hay màu ở đó rồi chạy lại. Ảnh nền trong suốt, 2 lần độ phân giải.
"""
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, RegularPolygon, Circle
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.normpath(os.path.join(HERE, "..", "figures"))
OUT = sys.argv[1] if len(sys.argv) > 1 else FIG

# Bảng màu theo deck.css của bộ slide
INK = "#14302A"
BODY = "#3E4B46"
ACCENT = "#A84A17"
SOFT = "#F0A46E"
LINE = "#CDD6CE"
BG2 = "#E6ECE6"
PAPER = "#FBFBF8"
# Ba loại layer
STRUCT = "#6B5CA5"
RECOG = "#2E7D9A"
TRANS = "#B8862B"
TYPE_FILL = {"structure": "#E7E3F3", "recognition": "#DCEEF4", "transport": "#F5EBD5"}
TYPE_EDGE = {"structure": STRUCT, "recognition": RECOG, "transport": TRANS}
# Màu vùng nhạt
REGION = ["#F6DCC8", "#D5E8DC", "#E3DDF0", "#F7EDC2", "#D6E4F2", "#F2D6DD"]

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"],
    "font.size": 16,
    "text.color": INK,
    "savefig.transparent": True,
})


def new(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print(path)


def box(ax, x, y, w, h, text="", fc="white", ec=INK, lw=2.0, fs=16, color=INK, weight="normal", r=0.12, ls="-"):
    """Hộp bo góc, (x, y) là góc dưới trái."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color, weight=weight,
                linespacing=1.25)


def arrow(ax, p, q, color=INK, lw=2.2, style="-|>", ms=18, ls="-", rad=0.0, zorder=None):
    a = FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, color=color, lw=lw, ls=ls,
                        connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0)
    if zorder is not None:
        a.set_zorder(zorder)
    ax.add_patch(a)


# ---------- lưới lục giác (đỉnh nhọn ở trên) ----------
def hxy(q, r, s=1.0):
    return (s * math.sqrt(3) * (q + r / 2), s * 1.5 * r)


def hexagon(ax, q, r, s=1.0, fc="white", ec=LINE, lw=1.2, ox=0, oy=0, alpha=1.0, hatch=None):
    x, y = hxy(q, r, s)
    ax.add_patch(RegularPolygon((x + ox, y + oy), 6, radius=s * 0.98, orientation=0, fc=fc, ec=ec, lw=lw, alpha=alpha,
                                hatch=hatch))
    return x + ox, y + oy


def hex_dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return (abs(dq) + abs(dr) + abs(dq + dr)) // 2


def hex_disk(rad):
    return [(q, r) for q in range(-rad, rad + 1) for r in range(-rad, rad + 1) if abs(q + r) <= rad]


NB = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]


# =====================================================================
# Phần 1, 2: bối cảnh và phát biểu bài toán
# =====================================================================
def fig_system():
    fig, ax = new(16, 7.6)
    # mặt đất và tán rừng
    ax.add_patch(Polygon([(0, 0), (16, 0), (16, 1.6), (0, 1.6)], fc="#E3EDE2", ec="none"))
    import random
    rnd = random.Random(3)
    for i in range(46):
        x = 0.4 + i * 0.34 + rnd.uniform(-0.08, 0.08)
        h = rnd.uniform(0.7, 1.15)
        ax.add_patch(Polygon([(x - 0.24, 1.35), (x + 0.24, 1.35), (x, 1.35 + h)], fc="#9DBF9A", ec="none", alpha=0.9))
    # thiết bị mặt đất
    devs = [(1.2 + i * 0.62 + rnd.uniform(-0.15, 0.15), 0.75 + rnd.uniform(-0.3, 0.3)) for i in range(23)]
    for x, y in devs:
        ax.add_patch(Circle((x, y), 0.09, fc=BODY, ec="none"))
    # AI node
    ai = (9.6, 0.8)
    ax.add_patch(Polygon([(ai[0] - 0.2, ai[1] - 0.2), (ai[0] + 0.2, ai[1] - 0.2), (ai[0] + 0.2, ai[1] + 0.2),
                          (ai[0] - 0.2, ai[1] + 0.2)], fc=ACCENT, ec=INK, lw=1.5))
    # BS ở bìa rừng
    bs = (0.7, 1.6)
    ax.plot([bs[0], bs[0] - 0.35], [bs[1] + 2.2, bs[1]], color=INK, lw=3)
    ax.plot([bs[0], bs[0] + 0.35], [bs[1] + 2.2, bs[1]], color=INK, lw=3)
    ax.plot([bs[0] - 0.2, bs[0] + 0.2], [bs[1] + 1.1, bs[1] + 1.1], color=INK, lw=2)
    ax.add_patch(Circle((bs[0], bs[1] + 2.3), 0.13, fc=INK))
    # LoRa từ AI node về BS
    arrow(ax, (ai[0], ai[1] + 0.25), (bs[0] + 0.2, bs[1] + 2.25), color=ACCENT, lw=2, ls=(0, (5, 4)), rad=0.25)
    # UAV cánh bằng và vùng phát
    u = (6.0, 6.3)
    ax.add_patch(Polygon([(u[0] - 0.9, u[1]), (u[0] + 0.9, u[1]), (u[0] + 0.2, u[1] + 0.12), (u[0] - 0.2, u[1] + 0.12)],
                         fc=INK))
    ax.add_patch(Polygon([(u[0] - 0.12, u[1] - 0.12), (u[0] + 0.12, u[1] - 0.12), (u[0] + 0.12, u[1] + 0.5),
                          (u[0] - 0.12, u[1] + 0.5)], fc=INK))
    ax.add_patch(Polygon([(u[0] - 0.08, u[1] - 0.05), (u[0] + 0.08, u[1] - 0.05), (u[0] + 2.0, 1.5), (u[0] - 2.0, 1.5)],
                         fc="#2E7D9A", ec="none", alpha=0.13))
    arrow(ax, (u[0] - 2.6, u[1] + 0.3), (u[0] - 1.3, u[1] + 0.3), color=BODY, lw=1.8)
    # UAV cánh quay
    r = (12.4, 5.0)
    ax.add_patch(Polygon([(r[0] - 0.25, r[1] - 0.15), (r[0] + 0.25, r[1] - 0.15), (r[0] + 0.25, r[1] + 0.15),
                          (r[0] - 0.25, r[1] + 0.15)], fc=INK))
    for dx in (-0.55, 0.55):
        ax.plot([r[0], r[0] + dx], [r[1], r[1] + 0.2], color=INK, lw=2)
        ax.add_patch(Circle((r[0] + dx, r[1] + 0.22), 0.28, fc="none", ec=INK, lw=1.5))
    arrow(ax, (r[0], r[1] - 0.3), (r[0], 1.5), color="#8A5A9E", lw=2, ls=(0, (2, 3)))
    # người mất tích
    ax.plot([r[0]], [1.0], marker="*", ms=26, color=SOFT, mec=INK, mew=1.2)
    # nhãn
    lab = dict(fontsize=17, color=INK)
    ax.text(u[0] + 1.1, u[1] + 0.35, "fixed-wing UAV\ncarries the query", va="center", **lab)
    ax.text(r[0] + 1.0, r[1] + 0.1, "rotary-wing UAV\nverifies", va="center", **lab)
    ax.text(bs[0] + 0.5, bs[1] + 2.75, "base station", **lab)
    ax.text(ai[0] + 0.35, ai[1] - 0.55, "AI node", **lab)
    ax.text(3.0, -0.0 + 0.12, "low-power ground devices (802.15.4)", **lab)
    ax.text(4.6, 3.95, "LoRa report", color=ACCENT, fontsize=17)
    ax.text(r[0], 0.3, "missing person", ha="center", va="center", **lab)
    ax.text(u[0] - 1.45, 2.4, "short reception\nwindow", ha="center", color="#2E7D9A", fontsize=15)
    save(fig, "sl-system.png")


def fig_phases():
    """Dòng thời gian một nhiệm vụ; vẽ lại draft2-phases với nhãn pha 0 theo mục 451."""
    fig, ax = new(16, 6.4)
    lanes = ["Base station", "Fixed-wing UAV", "Ground network", "AI nodes", "Rotary-wing UAV"]
    ys = [5.4, 4.3, 3.2, 2.1, 1.0]
    for lab, y in zip(lanes, ys):
        ax.plot([3.0, 15.8], [y, y], color=LINE, lw=1.2)
        ax.text(2.8, y, lab, ha="right", va="center", fontsize=17)
    ax.plot([5.75, 5.75], [0.4, 6.0], color=BODY, lw=1.2, ls=(0, (4, 4)))
    ax.text(5.75, 6.1, "incident reported", ha="center", fontsize=14, color=BODY)
    def bar(x0, x1, y, txt, fc):
        box(ax, x0, y - 0.32, x1 - x0, 0.64, txt, fc=fc, ec=BODY, lw=1.4, fs=14, r=0.1)
    bar(3.2, 5.55, ys[0], "phase 0 (offline):\ncells, clusters, AI cells", "#D3DBDF")
    bar(5.95, 6.75, ys[0], "LoRa\nwake-up", "#F7E08A")
    bar(10.0, 14.0, ys[0], "update location estimate", "#E2C8E8")
    bar(7.0, 11.4, ys[1], "phase 1: one pass, broadcast query", "#9CCBF0")
    bar(7.4, 12.6, ys[2], "planned ground relay + repair", "#A9D8A8")
    bar(8.8, 13.0, ys[3], "match, report over LoRa", "#FBCB86")
    bar(10.2, 15.0, ys[4], "phase 2: visit, verify", "#CC9AD8")
    for p, q in [((5.55, ys[0]), (5.95, ys[0])), ((6.6, ys[0] - 0.32), (7.1, ys[1] + 0.32)),
                 ((7.2, ys[1] - 0.32), (7.6, ys[2] + 0.32)), ((9.0, ys[2] - 0.32), (9.0, ys[3] + 0.32)),
                 ((10.4, ys[3] - 0.32), (10.4, ys[4] + 0.32)), ((10.9, ys[3] + 0.32), (10.9, ys[0] - 0.32))]:
        arrow(ax, p, q, color=INK, lw=1.6, ms=14)
    ax.plot([15.15], [ys[4]], marker="*", ms=24, color=SOFT, mec=INK)
    ax.text(15.15, ys[4] + 0.4, "person\nconfirmed", fontsize=12, ha="center", va="bottom")
    ax.plot([3.0, 15.8], [0.4, 0.4], color=INK, lw=1.6)
    ax.text(9.4, 0.05, "time (not to scale)", ha="center", fontsize=15)
    save(fig, "sl-phases.png")


def fig_root_pillars():
    fig, ax = new(16, 6.0)
    box(ax, 4.0, 4.2, 8.0, 1.4, "Find and confirm a missing person\nground network as sensors, UAV carries the query",
        fc=INK, ec=INK, color="white", fs=18, weight="bold")
    items = [("Placement of\nprocessing points", "phase 0, before the incident", STRUCT),
             ("Data delivery from\na mobile source", "phase 1, central pillar", RECOG),
             ("Search with incrementally\narriving information", "phase 2, after reports", TRANS)]
    for i, (t, s, c) in enumerate(items):
        x = 0.5 + i * 5.2
        box(ax, x, 1.1, 4.8, 1.9, t, fc="white", ec=c, lw=3, fs=19, weight="bold")
        ax.text(x + 2.4, 0.6, s, ha="center", fontsize=16, color=BODY)
        arrow(ax, (8.0, 4.2), (x + 2.4, 3.0), color=BODY, lw=2)
    save(fig, "sl-root-pillars.png")


def fig_handoff():
    fig, ax = new(16, 5.2)
    names = [("P0", "Placement of\nprocessing points"), ("P1", "Data delivery\nfrom a mobile source"),
             ("P2", "Search with\narriving information")]
    xs = [0.4, 5.9, 11.4]
    for (p, t), x in zip(names, xs):
        box(ax, x, 1.9, 4.2, 1.9, "", fc="white", ec=INK, lw=2.5)
        ax.text(x + 0.3, 3.4, p, fontsize=22, weight="bold", color=ACCENT, va="center")
        ax.text(x + 2.35, 2.7, t, fontsize=17, ha="center", va="center")
    arrow(ax, (4.6, 2.85), (5.9, 2.85), lw=2.6)
    arrow(ax, (10.1, 2.85), (11.4, 2.85), lw=2.6)
    ax.text(5.25, 4.25, "AI cells, CL, CH,\nCGW pairs, region weights", ha="center", fontsize=14, color=BODY)
    ax.text(10.75, 4.25, "scores,\nreport times", ha="center", fontsize=14, color=BODY)
    ax.plot([0.4, 10.1], [1.45, 1.45], color=STRUCT, lw=3)
    ax.text(5.25, 0.85, "solved before the incident, one way: P0 fixed when solving P1", ha="center", fontsize=15,
            color=STRUCT)
    ax.plot([11.4, 15.6], [1.45, 1.45], color=TRANS, lw=3)
    ax.text(13.5, 0.85, "driven by reports", ha="center", fontsize=15, color=TRANS)
    save(fig, "sl-handoff.png")


def subtree(name, phase, layers, done_legend=True):
    """layers: list of (title, type, [(sub, has_method)])."""
    n = len(layers)
    W = 16
    fig, ax = new(W, 7.6)
    box(ax, W / 2 - 2.2, 6.4, 4.4, 0.95, phase, fc=INK, ec=INK, color="white", fs=20, weight="bold")
    colw = (W - 0.8) / n
    for i, (title, typ, subs) in enumerate(layers):
        x = 0.4 + i * colw + 0.2
        w = colw - 0.4
        box(ax, x, 4.75, w, 1.0, title, fc=TYPE_FILL[typ], ec=TYPE_EDGE[typ], lw=2.6, fs=18, weight="bold")
        arrow(ax, (W / 2, 6.4), (x + w / 2, 5.75), color=BODY, lw=1.6, ms=14)
        for j, (s, has) in enumerate(subs):
            y = 3.85 - j * 0.95
            if has:
                box(ax, x + 0.25, y, w - 0.5, 0.75, s, fc=TYPE_EDGE[typ], ec=TYPE_EDGE[typ], color="white", fs=15,
                    r=0.3)
            else:
                box(ax, x + 0.25, y, w - 0.5, 0.75, s, fc="white", ec=TYPE_EDGE[typ], color=INK, fs=15, r=0.3,
                    ls=(0, (4, 3)))
    if done_legend:
        box(ax, 0.6, 0.12, 0.6, 0.4, "", fc=BODY, ec=BODY, r=0.15)
        ax.text(1.35, 0.32, "has a method", va="center", fontsize=14, color=BODY)
        box(ax, 4.0, 0.12, 0.6, 0.4, "", fc="white", ec=BODY, r=0.15, ls=(0, (4, 3)))
        ax.text(4.75, 0.32, "open", va="center", fontsize=14, color=BODY)
    save(fig, name)


def fig_trees():
    subtree("sl-tree-p0.png", "Phase 0", [
        ("Network\norganization", "structure", [("cell structure", True), ("clusters and CH", True),
                                                 ("radio channels", True)]),
        ("Recognition\nplacement", "recognition", [("open AI cells", True), ("assign cells", True),
                                                   ("cost estimate", True)]),
        ("Background\noperation", "transport", [("background routing", False), ("transmission schedule", True),
                                                ("energy, battery life", True), ("setup cost", False)]),
    ])
    subtree("sl-tree-p1.png", "Phase 1", [
        ("Recognition", "recognition", [("query content, size", False), ("matching at AI node", True),
                                        ("LoRa report", True)]),
        ("Flight path", "structure", [("reception map", True), ("cluster order,\npath geometry", True)]),
        ("Ground\ncooperation", "transport", [("source-to-target\nassignment", True), ("relay schedule,\nenergy", True),
                                              ("online repair", True)]),
    ])
    subtree("sl-tree-p2.png", "Phase 2", [
        ("Location\ninference", "recognition", [("current location", False), ("update after a miss", False)]),
        ("Verification\nflight", "structure", [("go or wait", False), ("check order", True)]),
    ])


def fig_layer_types():
    fig, ax = new(16, 6.6)
    cols = ["Phase 0", "Phase 1", "Phase 2"]
    rows = [("Structure", "structure", ["Network organization", "Flight path", "Verification flight"]),
            ("Recognition", "recognition", ["Recognition placement", "Recognition", "Location inference"]),
            ("Transport", "transport", ["Background operation", "Ground cooperation", "—"])]
    x0, cw, rh = 3.4, 4.1, 1.55
    for j, c in enumerate(cols):
        box(ax, x0 + j * cw + 0.1, 5.0, cw - 0.2, 0.9, c, fc=INK, ec=INK, color="white", fs=19, weight="bold")
    for i, (t, typ, cells) in enumerate(rows):
        y = 3.3 - i * rh
        box(ax, 0.2, y, 3.0, rh - 0.2, t, fc=TYPE_EDGE[typ], ec=TYPE_EDGE[typ], color="white", fs=19, weight="bold")
        for j, s in enumerate(cells):
            if s == "—":
                box(ax, x0 + j * cw + 0.1, y, cw - 0.2, rh - 0.2, "", fc="white", ec=LINE, lw=1.5, ls=(0, (4, 3)))
            else:
                box(ax, x0 + j * cw + 0.1, y, cw - 0.2, rh - 0.2, s, fc=TYPE_FILL[typ], ec=TYPE_EDGE[typ], lw=2,
                    fs=17)
    save(fig, "sl-layer-types.png")


# =====================================================================
# Hình minh hoạ cho từng layer
# =====================================================================
def fig_p0_l1():
    import random
    rnd = random.Random(7)
    fig, ax = new(16, 6.2)
    s = 0.5
    cells = hex_disk(2)
    panels = [2.4, 8.0, 13.6]
    # node rải trong ba ô
    pts = []
    for q, r in cells:
        cx, cy = hxy(q, r, s)
        for _ in range(7):
            a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, s * 0.75)
            pts.append((q, r, cx + d * math.cos(a), cy + d * math.sin(a), rnd.random() < 0.08))
    clusters = {c: (0 if hxy(*c)[0] < -0.4 else (1 if hxy(*c)[1] > 0 else 2)) for c in cells}
    for k, ox in enumerate(panels):
        oy = 3.3
        for q, r in cells:
            fc = "white"
            if k == 2:
                fc = REGION[clusters[(q, r)]]
            hexagon(ax, q, r, s, fc=fc, ec=LINE if k else "none", ox=ox, oy=oy)
        for q, r, x, y, strong in pts:
            if strong:
                ax.plot(x + ox, y + oy, marker="D", ms=7, color=ACCENT, mec="none")
            else:
                ax.plot(x + ox, y + oy, marker="o", ms=3.5, color=BODY, mec="none")
        if k == 1:
            # CL ở giữa mỗi cell, cặp CGW giữa các cell kề
            for q, r in cells:
                cx, cy = hxy(q, r, s)
                ax.plot(cx + ox, cy + oy, marker="o", ms=10, mfc="none", mec=INK, mew=2)
            for q, r in cells:
                for dq, dr in NB[:3]:
                    if (q + dq, r + dr) in cells:
                        a, b = hxy(q, r, s), hxy(q + dq, r + dr, s)
                        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                        v = ((b[0] - a[0]) * 0.18, (b[1] - a[1]) * 0.18)
                        ax.plot([m[0] - v[0] + ox, m[0] + v[0] + ox], [m[1] - v[1] + oy, m[1] + v[1] + oy],
                                color="#2E7D9A", lw=2.4, solid_capstyle="round")
        if k == 2:
            for c, xy in [((-1, 0), None), ((1, 1), None), ((1, -1), None)]:
                cx, cy = hxy(*c, s)
                ax.plot(cx + ox, cy + oy, marker="*", ms=20, color=INK)
    for a, b in [(panels[0] + 2.3, panels[1] - 2.3), (panels[1] + 2.3, panels[2] - 2.3)]:
        arrow(ax, (a, 3.3), (b, 3.3), lw=2.4)
    for ox, t in zip(panels, ["deployed devices", "cells: CL and CGW pairs", "clusters and CH"]):
        ax.text(ox, 0.75, t, ha="center", fontsize=18, weight="bold")
    ax.text(panels[0], 0.2, "strong device (LoRa) in orange", ha="center", fontsize=14, color=BODY)
    ax.text(panels[1], 0.2, "ring = CL, blue = CGW pair", ha="center", fontsize=14, color=BODY)
    ax.text(panels[2], 0.2, "star = CH", ha="center", fontsize=14, color=BODY)
    save(fig, "sl-p0-l1.png")


def region_map(ax, ais, cells, s, ox, oy, colors=None):
    """Gán mỗi cell cho AI cell gần nhất (hoà theo thứ tự), trả dict."""
    asg = {}
    for c in cells:
        asg[c] = min(range(len(ais)), key=lambda i: (hex_dist(c, ais[i]), i))
    return asg


def fig_p0_l2():
    fig, ax = new(16, 7.0)
    s = 0.46
    cells = hex_disk(4)
    ais = [(-2, 1), (2, -1)]
    asg = region_map(ax, ais, cells, s, 0, 0)
    ox, oy = 6.2, 3.5
    for c in cells:
        hexagon(ax, *c, s, fc=REGION[asg[c]], ec="white", ox=ox, oy=oy)
    # cây luồng: mỗi cell trỏ về cell kề gần AI cell hơn một chặng
    for c in cells:
        a = ais[asg[c]]
        dcur = hex_dist(c, a)
        if dcur == 0:
            continue
        nxt = min([(c[0] + dq, c[1] + dr) for dq, dr in NB if (c[0] + dq, c[1] + dr) in asg
                   and hex_dist((c[0] + dq, c[1] + dr), a) == dcur - 1], key=lambda t: (t[0], t[1]))
        p, q = hxy(*c, s), hxy(*nxt, s)
        arrow(ax, (p[0] + ox, p[1] + oy), (p[0] + (q[0] - p[0]) * 0.8 + ox, p[1] + (q[1] - p[1]) * 0.8 + oy),
              color=BODY, lw=1.1, ms=8)
    for a in ais:
        x, y = hxy(*a, s)
        ax.plot(x + ox, y + oy, marker="*", ms=26, color="white", mec=INK, mew=1.5)
    # điểm nóng ở cửa vào AI cell bên phải
    hx, hy = hxy(1, -1, s)
    ax.add_patch(Circle((hx + ox + 0.25, hy + oy), 0.2, fc="#C0392B", ec=INK, lw=1.5))
    lab = dict(fontsize=17)
    ax.text(12.0, 6.3, "AI cell (AI node)", **lab)
    arrow(ax, (11.95, 6.4), (hxy(2, -1, s)[0] + ox + 0.3, hxy(2, -1, s)[1] + oy + 0.2), color=INK, lw=1.4, ms=12,
          rad=-0.2)
    ax.text(12.0, 4.4, "busiest device:\nentrance of the AI cell", **lab, color="#C0392B")
    arrow(ax, (11.95, 4.6), (hx + ox + 0.45, hy + oy + 0.05), color="#C0392B", lw=1.4, ms=12, rad=0.2)
    ax.text(12.0, 2.4, "record flow\nalong cell paths", **lab, color=BODY)
    ax.text(0.2, 6.3, "region of one\nAI cell", **lab)
    ax.text(0.2, 1.0, "every cell within\n5 cell hops of its AI cell", fontsize=15, color=BODY)
    save(fig, "sl-p0-l2.png")


def fig_p0_l3():
    fig, ax = new(16, 6.4)
    nslot, nch = 14, 4
    x0, y0, cw, ch = 2.4, 1.2, 0.8, 0.9
    links = {(1, 0): "A→B", (2, 2): "B→C", (4, 1): "C→CL", (6, 0): "D→CL", (7, 3): "CGW", (9, 1): "E→B",
             (11, 2): "B→C", (12, 0): "sync"}
    for i in range(nslot):
        for j in range(nch):
            k = (i, j)
            fc = "#F5EBD5" if k in links else "white"
            ec = TRANS if k in links else LINE
            box(ax, x0 + i * cw, y0 + j * ch, cw - 0.06, ch - 0.06, links.get(k, ""), fc=fc, ec=ec, lw=1.4, fs=12,
                r=0.06)
    ax.text(x0 - 0.25, y0 + nch * ch / 2, "channel\noffset", ha="right", va="center", fontsize=16)
    ax.text(x0 + nslot * cw / 2, y0 - 0.55, "timeslot", ha="center", fontsize=16)
    ax.annotate("", xy=(x0 + nslot * cw, y0 + nch * ch + 0.35), xytext=(x0, y0 + nch * ch + 0.35),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=1.6))
    ax.text(x0 + nslot * cw / 2, y0 + nch * ch + 0.5, "one slotframe, repeats", ha="center", fontsize=16)
    ax.text(x0 + nslot * cw + 0.35, y0 + 2.6, "scheduled\ntransmission", fontsize=15, color=TRANS)
    ax.text(x0 + nslot * cw + 0.35, y0 + 0.9, "empty slot:\nradio sleeps", fontsize=15, color=BODY)
    save(fig, "sl-p0-l3.png")


def fig_p1_l1():
    fig, ax = new(16, 5.0)
    steps = [("query\nimages", "~400 KB"), ("fountain-coded\npackets", "from the UAV and\nground relay"),
             ("AI node:\nopen-set re-ID", "against stored\ncamera records"), ("score and\nrecord time", "per cell"),
             ("LoRa report\nto BS", "duty-cycle limit")]
    w, gap = 2.6, 0.58
    for i, (t, s) in enumerate(steps):
        x = 0.3 + i * (w + gap)
        box(ax, x, 2.2, w, 1.6, t, fc=TYPE_FILL["recognition"], ec=RECOG, lw=2.4, fs=17, weight="bold")
        ax.text(x + w / 2, 1.6, s, ha="center", va="top", fontsize=14, color=BODY)
        if i:
            arrow(ax, (x - gap + 0.05, 3.0), (x - 0.05, 3.0), lw=2.2)
    save(fig, "sl-p1-l1.png")


def fig_p1_l3():
    fig, ax = new(16, 6.6)
    s = 0.5
    cells = [(q, r) for q in range(-9, 10) for r in range(-3, 4) if abs(q + r / 2) <= 9]
    ox, oy = 7.6, 3.3
    path_y = 0.0
    ai = [(-6, 3), (4, -3), (7, 2)]
    for c in cells:
        x, y = hxy(*c, s)
        d = abs(y - path_y)
        frac = max(0.0, 1 - d / 1.6)
        fc = "#BFDCEB" if frac > 0.55 else ("#E3F0F6" if frac > 0.05 else "white")
        hexagon(ax, *c, s, fc=fc, ec=LINE, ox=ox, oy=oy)
    ax.plot([ox - 8.4, ox + 8.4], [oy + path_y, oy + path_y], color=INK, lw=3)
    arrow(ax, (ox + 7.6, oy), (ox + 8.4, oy), lw=3, ms=22)
    # chuyển tiếp mặt đất tới AI cell xa đường bay
    for a in ai:
        x, y = hxy(*a, s)
        ax.plot(x + ox, y + oy, marker="*", ms=24, color="white", mec=INK, mew=1.5)
        sx = x * 0.9
        arrow(ax, (sx + ox, oy + (0.35 if y > 0 else -0.35)), (x + ox, y + oy - (0.25 if y > 0 else -0.25)),
              color=ACCENT, lw=2.2, ms=14)
    ax.text(0.2, 6.25, "UAV flight path", fontsize=17)
    ax.text(0.2, 0.2, "cells near the path receive part of the query (blue)", fontsize=15, color=BODY)
    ax.text(10.3, 6.25, "AI cell far from the path", fontsize=17)
    ax.text(10.8, 0.2, "missing part relayed\non the ground (orange)", fontsize=15, color=ACCENT)
    save(fig, "sl-p1-l3.png")


def fig_p2_l1():
    fig, ax = new(16, 7.0)
    s = 0.48
    cells = [c for c in hex_disk(7)]
    ox, oy = 7.0, 3.5
    trail = [(-5, 2), (-3, 2), (-1, 1), (1, 0)]
    times = ["t-60 min", "t-40 min", "t-20 min", "latest record"]
    est = (3, -1)
    checked = (2, 0)
    import matplotlib.colors as mc
    cmap = mc.LinearSegmentedColormap.from_list("p", ["#FFFFFF", "#F0A46E", "#A84A17"])
    for c in cells:
        d = hex_dist(c, est)
        p = math.exp(-d * d / 6.0)
        if c == checked:
            p *= 0.15
        hexagon(ax, *c, s, fc=cmap(p * 0.95), ec=LINE, ox=ox, oy=oy, hatch="///" if c == checked else None)
    xs = [hxy(*t, s)[0] + ox for t in trail]
    ys = [hxy(*t, s)[1] + oy for t in trail]
    ax.plot(xs, ys, color=INK, lw=1.5, ls=(0, (3, 3)))
    for x, y, t in zip(xs, ys, times):
        ax.plot(x, y, marker="o", ms=10, color=INK)
        ax.text(x, y + 0.35, t, ha="center", fontsize=13, color=INK)
    ex, ey = hxy(*est, s)
    ax.plot(ex + ox, ey + oy, marker="*", ms=24, color=SOFT, mec=INK)
    ax.text(12.2, 6.2, "reports: score and\nrecord time per cell", fontsize=16)
    ax.text(12.2, 4.2, "probability spreads\nas time passes", fontsize=16, color=ACCENT)
    ax.text(12.2, 2.0, "checked, not found:\nprobability lowered", fontsize=16, color=BODY)
    cx, cy = hxy(*checked, s)
    arrow(ax, (12.1, 2.25), (cx + ox + 0.3, cy + oy - 0.1), color=BODY, lw=1.4, ms=12, rad=-0.2)
    ax.text(0.2, 0.3, "star: likely current location", fontsize=15, color=BODY)
    save(fig, "sl-p2-l1.png")


# =====================================================================
# Sơ đồ luồng thuật toán pha 0
# =====================================================================
def fig_l1_overview():
    fig, ax = new(16, 6.2)
    box(ax, 0.2, 3.3, 2.6, 1.3, "deployed\ndevices", fc=BG2, ec=BODY, fs=17)
    box(ax, 3.6, 3.1, 5.0, 1.7, "Algorithm 1\ncell structure", fc=TYPE_FILL["structure"], ec=STRUCT, lw=2.6, fs=18,
        weight="bold")
    box(ax, 9.6, 3.1, 5.6, 1.7, "Algorithm 2\nclusters and CH", fc=TYPE_FILL["structure"], ec=STRUCT, lw=2.6, fs=18,
        weight="bold")
    box(ax, 9.6, 0.5, 5.6, 1.5, "centralized option at BS\naxis-based clustering", fc="white", ec=STRUCT, lw=2,
        fs=16, ls=(0, (5, 3)))
    arrow(ax, (2.8, 3.95), (3.6, 3.95))
    arrow(ax, (8.6, 3.95), (9.6, 3.95))
    arrow(ax, (6.1, 3.1), (9.6, 1.25), rad=0.25)
    ax.text(6.1, 5.25, "distributed, every device\ncells, CL, CGW pairs, routing", ha="center", fontsize=14,
            color=BODY)
    ax.text(12.4, 5.25, "distributed between cells\nclusters, CH", ha="center", fontsize=14, color=BODY)
    save(fig, "sl-l1-overview.png")


def fig_l2_overview():
    fig, ax = new(16, 6.0)
    box(ax, 0.2, 2.4, 3.2, 1.6, "layer 1 output\nCGW graph, devices,\nrouting tables", fc=BG2, ec=BODY, fs=15)
    xs = [4.2, 8.2, 12.2]
    names = ["Algorithm 1\nchoose AI cells", "Algorithm 2\nassign cells", "Algorithm 3\nestimate cost"]
    for x, t in zip(xs, names):
        box(ax, x, 2.3, 3.4, 1.8, t, fc=TYPE_FILL["recognition"], ec=RECOG, lw=2.6, fs=18, weight="bold")
    arrow(ax, (3.4, 3.2), (4.2, 3.2))
    arrow(ax, (7.6, 3.2), (8.2, 3.2))
    arrow(ax, (11.6, 3.2), (12.2, 3.2))
    arrow(ax, (13.9, 4.1), (5.9, 4.1), color=ACCENT, rad=0.35, lw=2)
    arrow(ax, (13.9, 2.3), (9.9, 2.3), color=ACCENT, rad=-0.4, lw=2)
    ax.text(9.9, 5.75, "score: energy per device per year", ha="center", fontsize=15, color=ACCENT)
    ax.text(11.9, 0.75, "score", ha="center", fontsize=15, color=ACCENT)
    save(fig, "sl-l2-overview.png")


def fig_alg1_flow():
    fig, ax = new(16, 7.4)
    bw, bh = 2.9, 1.05
    row1 = [("1  ranges", 0.3), ("2  minimum covers", 3.7), ("3  score,\nkeep best", 7.1), ("4  swap the\nhot AI cell", 10.5)]
    y1 = 5.6
    for t, x in row1:
        box(ax, x, y1, bw, bh, t, fc=TYPE_FILL["recognition"], ec=RECOG, lw=2.2, fs=16)
    for a, b in zip(row1[:-1], row1[1:]):
        arrow(ax, (a[1] + bw, y1 + bh / 2), (b[1], y1 + bh / 2))
    ax.text(3.7 + bw / 2, y1 - 0.35, "heuristic | solver", ha="center", fontsize=14, color=BODY)
    # quyết định
    dx, dy = 12.0, 3.35
    ax.add_patch(Polygon([(dx, dy + 0.85), (dx + 1.6, dy), (dx, dy - 0.85), (dx - 1.6, dy)], fc="white", ec=INK, lw=2.2))
    ax.text(dx, dy, "5  within\nbudget?", ha="center", va="center", fontsize=15)
    arrow(ax, (10.5 + bw / 2, y1), (dx, dy + 0.85))
    box(ax, 14.1, dy - 0.45, 1.7, 0.9, "stop", fc=INK, ec=INK, color="white", fs=16, weight="bold")
    arrow(ax, (dx + 1.6, dy), (14.1, dy))
    ax.text(dx + 1.75, dy + 0.5, "yes", fontsize=14, color=BODY)
    box(ax, 6.2, dy - 0.55, 3.8, 1.1, "6  add an AI cell\non the hot branch", fc=TYPE_FILL["recognition"], ec=RECOG,
        lw=2.2, fs=16)
    arrow(ax, (dx - 1.6, dy), (10.0, dy))
    ax.text(dx - 1.95, dy + 0.15, "no", fontsize=14, color=BODY)
    arrow(ax, (8.1, dy + 0.55), (11.0, y1), rad=-0.25)
    box(ax, 6.2, 0.6, 3.8, 1.1, "7  limit reached:\nreturn best seen", fc="white", ec=RECOG, lw=2, fs=15)
    box(ax, 11.0, 0.6, 3.8, 1.1, "8  count cells served\nby one AI cell only", fc="white", ec=RECOG, lw=2, fs=15)
    arrow(ax, (8.1, dy - 0.55), (8.1, 1.7))
    arrow(ax, (10.0, 1.15), (11.0, 1.15))
    save(fig, "sl-alg1-flow.png")


def fig_contiguity():
    fig, ax = new(16, 7.0)
    s = 0.62
    cells = [(q, r) for q in range(-5, 6) for r in range(-3, 4) if abs(q + r / 2) <= 5.2]
    ais = [(-3, 1), (3, -1)]
    asg = region_map(ax, ais, cells, s, 0, 0)
    ox, oy = 6.4, 3.5
    for c in cells:
        hexagon(ax, *c, s, fc=REGION[asg[c]], ec="white", ox=ox, oy=oy)
    for c in cells:
        a = ais[asg[c]]
        d = hex_dist(c, a)
        if d == 0:
            continue
        nxt = min([(c[0] + dq, c[1] + dr) for dq, dr in NB if (c[0] + dq, c[1] + dr) in asg
                   and asg[(c[0] + dq, c[1] + dr)] == asg[c] and hex_dist((c[0] + dq, c[1] + dr), a) == d - 1])
        p, q = hxy(*c, s), hxy(*nxt, s)
        arrow(ax, (p[0] + ox, p[1] + oy), (p[0] + (q[0] - p[0]) * 0.75 + ox, p[1] + (q[1] - p[1]) * 0.75 + oy),
              color=INK, lw=1.4, ms=10)
    for a in ais:
        x, y = hxy(*a, s)
        ax.plot(x + ox, y + oy, marker="*", ms=26, color="white", mec=INK, mew=1.5)
    ax.text(12.6, 5.6, "AI cell", fontsize=17)
    ax.text(12.6, 3.6, "each cell points to a\nneighbour one hop closer\nwith the same assignment", fontsize=15,
            color=BODY)
    ax.text(12.6, 1.4, "so every region\nstays connected", fontsize=15, color=BODY)
    save(fig, "sl-contiguity.png")


def fig_p0_pipeline():
    fig, ax = new(16, 4.6)
    items = [("map and\ndeployment", BG2, BODY), ("cell\nstructure", TYPE_FILL["structure"], STRUCT),
             ("clusters\nand CH", TYPE_FILL["structure"], STRUCT), ("choose\nAI cells", TYPE_FILL["recognition"], RECOG),
             ("assign\ncells", TYPE_FILL["recognition"], RECOG), ("estimate\ncost", TYPE_FILL["recognition"], RECOG),
             ("hand-off\nto phase 1", INK, INK)]
    w, gap = 1.85, 0.36
    for i, (t, fc, ec) in enumerate(items):
        x = 0.2 + i * (w + gap)
        box(ax, x, 1.5, w, 1.6, t, fc=fc, ec=ec, lw=2.2, fs=15, color="white" if fc == INK else INK,
            weight="bold" if fc == INK else "normal")
        if i:
            arrow(ax, (x - gap + 0.03, 2.3), (x - 0.03, 2.3), lw=2)
    ax.plot([0.2 + 1 * (w + gap), 0.2 + 2 * (w + gap) + w], [3.45, 3.45], color=STRUCT, lw=3)
    ax.text(0.2 + 1.5 * (w + gap) + w / 2, 3.65, "layer 1, on the network", ha="center", fontsize=14, color=STRUCT)
    ax.plot([0.2 + 3 * (w + gap), 0.2 + 5 * (w + gap) + w], [3.45, 3.45], color=RECOG, lw=3)
    ax.text(0.2 + 4 * (w + gap) + w / 2, 3.65, "layer 2, at the BS on measured data", ha="center", fontsize=14,
            color=RECOG)
    ax.text(8.0, 0.6, "run once, one way, before any incident", ha="center", fontsize=15, color=BODY)
    save(fig, "sl-p0-pipeline.png")


# =====================================================================
# Hình cắt từ hình cũ (không thêm chữ)
# =====================================================================
def crop(src, name, frac):
    """frac = (trái, trên, phải, dưới) theo tỉ lệ kích thước ảnh."""
    im = Image.open(os.path.join(FIG, src))
    w, h = im.size
    box_ = (int(frac[0] * w), int(frac[1] * h), int(frac[2] * w), int(frac[3] * h))
    im.crop(box_).save(os.path.join(OUT, name))
    print(os.path.join(OUT, name))


def fig_crops():
    crop("n5-place-levels.png", "sl-crop-n5-spaced.png", (0, 0.5, 1, 1))
    crop("axis-s4-trunk-kego200.png", "sl-crop-axis-s4-trunk.png", (0, 0, 0.5, 1))
    crop("ai1-s2-covers-kego200.png", "sl-crop-ai1-s2-heuristic.png", (0, 0, 0.5, 1))
    crop("ai1-s2-covers-kego200.png", "sl-crop-ai1-s2-solver.png", (0.5, 0, 1, 1))


# =====================================================================
# Hình minh hoạ cho slide 4, 5 (mục 498)
# =====================================================================
def links_within(pts, rng):
    return [(i, j) for i in range(len(pts)) for j in range(i + 1, len(pts))
            if math.dist(pts[i], pts[j]) <= rng]


def cell_panel(ax, cx, cy, R, pts, rng, title, parts=None):
    ax.add_patch(RegularPolygon((cx, cy), 6, radius=R, orientation=0, fc="#F4F7F3", ec=BODY, lw=2))
    for i, j in links_within(pts, rng):
        ax.plot([pts[i][0], pts[j][0]], [pts[i][1], pts[j][1]], color=BODY, lw=1.8, zorder=2)
    for k, (x, y) in enumerate(pts):
        fc = BODY if parts is None else parts[k]
        ax.add_patch(Circle((x, y), 0.11, fc=fc, ec="white", lw=1, zorder=3))
    ax.text(cx, cy - R - 0.55, title, ha="center", va="top", fontsize=17)


def fig_spacing():
    fig, ax = new(16, 7.4)
    R, rng = 2.7, 1.45
    # trái: giãn cách vừa đủ, mọi node nối được với nhau trong cell
    c1 = (4.0, 4.3)
    g = [(-1.6, -0.7), (-0.4, -1.5), (0.9, -1.4), (1.8, -0.4), (-1.9, 0.6), (-0.6, -0.2), (0.7, -0.1),
         (1.6, 0.9), (-1.0, 1.2), (0.3, 1.3), (-0.1, 2.2), (1.2, 2.0), (-1.4, -1.9)]
    p1 = [(c1[0] + x, c1[1] + y) for x, y in g]
    cell_panel(ax, *c1, R, p1, rng, "spacing close to the radio range:\nevery device reaches the others")
    ax.add_patch(Circle(p1[6], rng, fc="none", ec=ACCENT, lw=1.8, ls=(0, (4, 3)), zorder=1))
    ax.text(p1[6][0] + 1.1, p1[6][1] - 1.75, "radio range", fontsize=15, color=ACCENT)
    # phải: thưa hơn, cell vỡ thành hai mảnh
    c2 = (12.0, 4.3)
    g2 = [(-1.7, -0.6), (-0.6, -1.3), (-1.4, 0.7), (-0.3, 0.1), (1.4, 0.4), (1.9, 1.5), (1.0, 1.7), (1.2, -1.4)]
    p2 = [(c2[0] + x, c2[1] + y) for x, y in g2]
    parts = [ACCENT] * 4 + [STRUCT] * 3 + ["#8A8F8C"]
    cell_panel(ax, *c2, R, p2, rng, "too sparse: the cell splits,\nno path between the parts", parts)
    ax.add_patch(Circle(p2[3], rng, fc="none", ec=ACCENT, lw=1.8, ls=(0, (4, 3)), zorder=1))
    ax.text(c2[0] + 0.15, c2[1] - 2.1, "isolated", fontsize=15, color="#6A706D")
    arrow(ax, (c2[0] + 0.9, c2[1] - 1.95), (p2[7][0] - 0.12, p2[7][1] - 0.05), color="#6A706D", lw=1.4, ms=12)
    ax.plot([c2[0] + 0.45, c2[0] + 0.45], [c2[1] - 0.9, c2[1] + 1.2], color=INK, lw=2.2, ls=(0, (2, 3)))
    ax.text(c2[0] + 0.45, c2[1] + 1.45, "gap", ha="center", fontsize=15)
    save(fig, "sl-spacing.png")


def tree_crown(ax, x, base, w, h, rnd):
    for k in range(5):
        ax.add_patch(Circle((x + rnd.uniform(-w / 3, w / 3), base + rnd.uniform(0.25, h - 0.25)),
                            rnd.uniform(0.32, 0.5), fc="#9DBF9A", ec="none", alpha=0.85, zorder=1))


def fig_canopy():
    import random
    rnd = random.Random(5)
    fig, ax = new(16, 8.0)
    ground, c0, c1 = 0.9, 1.9, 3.3
    ax.add_patch(Polygon([(0, 0), (16, 0), (16, ground), (0, ground)], fc="#E3EDE2", ec="none"))
    for i in range(23):
        x = 0.4 + i * 0.7
        ax.plot([x, x], [ground, c0 + 0.2], color="#7A6A55", lw=3, zorder=1)
        tree_crown(ax, x, c0, 0.8, c1 - c0, rnd)
    u = (3.2, 7.2)
    ax.add_patch(Polygon([(u[0] - 0.9, u[1]), (u[0] + 0.9, u[1]), (u[0] + 0.2, u[1] + 0.12), (u[0] - 0.2, u[1] + 0.12)],
                         fc=INK, zorder=4))
    ax.add_patch(Polygon([(u[0] - 0.12, u[1] - 0.1), (u[0] + 0.12, u[1] - 0.1), (u[0] + 0.12, u[1] + 0.45),
                          (u[0] - 0.12, u[1] + 0.45)], fc=INK, zorder=4))
    ax.text(u[0] + 1.1, u[1] + 0.1, "UAV, about 100 m above ground", fontsize=16, va="center")
    devs = [(3.6, "near"), (8.4, "mid"), (14.6, "far")]
    for x, tag in devs:
        y = ground + 0.12
        ax.add_patch(Polygon([(x - 0.16, y - 0.1), (x + 0.16, y - 0.1), (x + 0.16, y + 0.16), (x - 0.16, y + 0.16)],
                             fc=ACCENT, ec=INK, lw=1.2, zorder=5))
        # đoạn trong tán tô đậm
        ux, uy = u[0], u[1] - 0.1
        t0 = (uy - c1) / (uy - y)
        t1 = (uy - c0) / (uy - y)
        pa = (ux + (x - ux) * t0, c1)
        pb = (ux + (x - ux) * t1, c0)
        ax.plot([ux, pa[0]], [uy, pa[1]], color=RECOG, lw=2.2, zorder=3)
        ax.plot([pa[0], pb[0]], [pa[1], pb[1]], color="#C0392B", lw=5, zorder=3, solid_capstyle="butt")
        ax.plot([pb[0], x], [pb[1], y + 0.16], color=RECOG, lw=2.2, ls=(0, (3, 2)), zorder=3)
    ax.text(4.6, 0.35, "short path through foliage: small loss", fontsize=15, color=INK)
    ax.text(10.2, 4.2, "long, slanted path through foliage:\nlarge loss, the link may fail", fontsize=15, color="#C0392B")
    arrow(ax, (12.2, 4.05), (12.3, 2.75), color="#C0392B", lw=1.6, ms=13)
    ax.text(0.2, 3.55, "canopy", fontsize=16, color="#4E7A4B")
    ax.text(0.2, 0.3, "device", fontsize=15, color=ACCENT)
    save(fig, "sl-canopy.png")


# =====================================================================
# Hình cho slide bài con của từng layer (mục 498); tên sl-sp-<pha><bài>
# =====================================================================
def hex_patch(ax, cells, s, ox, oy, fc_of, ec=LINE, lw=1.2, hatch_of=None):
    for c in cells:
        hexagon(ax, *c, s, fc=fc_of(c), ec=ec, lw=lw, ox=ox, oy=oy, hatch=hatch_of(c) if hatch_of else None)


def at(c, s, ox, oy):
    x, y = hxy(*c, s)
    return x + ox, y + oy


def star(ax, p, ms=22, fc="white"):
    ax.plot(*p, marker="*", ms=ms, color=fc, mec=INK, mew=1.5, zorder=6)


def fig_sp_p0_cells():
    fig, ax = new(16, 6.6)
    cx, cy, R = 4.0, 3.3, 3.0
    ax.add_patch(RegularPolygon((cx, cy), 6, radius=R, orientation=0, fc="#F4F7F3", ec=BODY, lw=2))
    g = [(-1.9, -0.8), (-0.7, -1.7), (0.8, -1.6), (2.0, -0.5), (-2.1, 0.7), (-0.6, -0.3), (0.8, -0.2),
         (1.8, 1.0), (-1.1, 1.4), (0.4, 1.3), (0.0, 2.4), (1.3, 2.2)]
    p = [(cx + x, cy + y) for x, y in g]
    E = links_within(p, 1.65)
    for i, j in E:
        ax.plot([p[i][0], p[j][0]], [p[i][1], p[j][1]], color=LINE, lw=1.6, zorder=2)
    # cây đường ngắn nhất về CL (node 6)
    import heapq
    adj = {k: [] for k in range(len(p))}
    for i, j in E:
        d = math.dist(p[i], p[j])
        adj[i].append((j, d))
        adj[j].append((i, d))
    cl = 5
    dist, par, pq = {cl: 0}, {}, [(0, cl)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist.get(v, 1e9):
                dist[v], par[v] = d + w, u
                heapq.heappush(pq, (d + w, v))
    for v, u in par.items():
        arrow(ax, p[v], p[u], color=INK, lw=2.2, ms=14, zorder=4)
    for k, q in enumerate(p):
        if k != cl:
            ax.add_patch(Circle(q, 0.12, fc=BODY, ec="white", zorder=5))
    star(ax, p[cl], ms=26)
    ax.text(8.0, 5.4, "every device floods its links in the cell", fontsize=17)
    ax.text(8.0, 4.3, "all devices hold the same link map,\nso they compute the same CL\nand the same routes", fontsize=17)
    ax.text(8.0, 2.0, "black arrows: next hop towards the CL", fontsize=15, color=BODY)
    ax.text(8.0, 1.3, "star: CL, grey lines: usable links", fontsize=15, color=BODY)
    save(fig, "sl-sp-p0-cells.png")


def hex_voronoi(cells, seeds):
    return {c: min(range(len(seeds)), key=lambda k: (hex_dist(c, seeds[k]), k)) for c in cells}


def fig_sp_p0_partition():
    fig, ax = new(16, 6.8)
    s, ox, oy = 0.42, 4.2, 3.4
    cells = hex_disk(6)
    seeds = [(-3, 0), (3, -3), (1, 3), (4, 0), (-2, 4), (-1, -3)]
    lab = hex_voronoi(cells, seeds)
    hex_patch(ax, cells, s, ox, oy, lambda c: REGION[lab[c]])
    for k in seeds:
        star(ax, at(k, s, ox, oy), ms=20)
    ax.text(9.6, 5.4, "split the cells into clusters", fontsize=17)
    ax.text(9.6, 4.3, "each cluster connected,\nsizes close to each other", fontsize=17)
    ax.text(9.6, 2.9, "one CH per cluster,\nin a cell with a LoRa device", fontsize=17)
    ax.text(9.6, 1.4, "colour: cluster, star: CH", fontsize=15, color=BODY)
    save(fig, "sl-sp-p0-partition.png")


def fig_sp_p0_coloring():
    fig, ax = new(16, 6.6)
    s, ox, oy = 0.5, 4.2, 3.3
    pal = ["#F6DCC8", "#D5E8DC", "#E3DDF0", "#F7EDC2", "#D6E4F2", "#F2D6DD", "#E2E2DA"]
    cells = hex_disk(5)
    hex_patch(ax, cells, s, ox, oy, lambda c: pal[(c[0] + 3 * c[1]) % 7], ec="white", lw=1.5)
    c0 = (0, 0)
    hexagon(ax, *c0, s, fc=REGION[asg[c0]], ec=INK, lw=2.8, ox=ox, oy=oy)
    for d in NB:
        hexagon(ax, *d, s, fc="none", ec=INK, lw=1.2, ox=ox, oy=oy)
    ax.text(9.6, 5.2, "7 radio channels, one per cell", fontsize=17)
    ax.text(9.6, 4.0, "a cell and its 6 neighbours\nall use different channels", fontsize=17)
    ax.text(9.6, 2.5, "same colour = same channel,\nat least two cells apart", fontsize=17)
    save(fig, "sl-sp-p0-coloring.png")


def fig_sp_p0_cover():
    fig, ax = new(16, 6.8)
    s, ox, oy = 0.40, 4.3, 3.4
    cells = hex_disk(7)
    ais = [(-3, 1), (2, -4), (3, 1), (-2, 5), (-4, -2)]
    H = 3
    def fc(c):
        n = sum(hex_dist(c, a) <= H for a in ais)
        return ["#F7D4D0", "#D5E8DC", "#B6D8C1", "#94C7A6"][min(n, 3)]
    hex_patch(ax, cells, s, ox, oy, fc)
    for a in ais:
        star(ax, at(a, s, ox, oy), ms=20)
    ax.text(9.8, 5.5, "choose the fewest AI cells", fontsize=17)
    ax.text(9.8, 4.4, "so that every cell is within\nH cell hops of one of them", fontsize=17)
    ax.text(9.8, 2.6, "green: covered (darker = by more)", fontsize=15, color=BODY)
    ax.text(9.8, 1.9, "red: not covered yet", fontsize=15, color="#B0453A")
    ax.text(9.8, 1.2, "star: AI cell, here H = 3", fontsize=15, color=BODY)
    save(fig, "sl-sp-p0-cover.png")


def fig_sp_p0_gap():
    fig, ax = new(16, 6.8)
    cells = [(1.4, 6.0 - i * 0.82, n) for i, n in enumerate([6, 4, 9, 5, 7, 3, 8])]
    ais = [(7.6, 5.0, 22), (7.6, 2.4, 20)]
    opts = {0: [0], 1: [0], 2: [0, 1], 3: [0, 1], 4: [1, 0], 5: [1], 6: [1]}
    pick = {0: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 1, 6: 1}
    for i, (x, y, n) in enumerate(cells):
        for a in opts[i]:
            ax2, ay2, _ = ais[a]
            on = pick[i] == a
            ax.plot([x + 0.35, ax2 - 0.5], [y, ay2], color=INK if on else LINE, lw=2.4 if on else 1.4,
                    ls="-" if on else (0, (4, 3)), zorder=1)
        ax.add_patch(RegularPolygon((x, y), 6, radius=0.34, orientation=0, fc=BG2, ec=BODY, lw=1.5, zorder=2))
        ax.text(x - 0.55, y, f"{n}", ha="right", va="center", fontsize=15, color=BODY)
    for a, (x, y, cap) in enumerate(ais):
        load = sum(cells[i][2] for i in pick if pick[i] == a)
        star(ax, (x, y), ms=30)
        ax.add_patch(Polygon([(x + 0.6, y - 0.3), (x + 0.6 + 2.6, y - 0.3), (x + 3.2, y + 0.3), (x + 0.6, y + 0.3)],
                             fc="white", ec=BODY, lw=1.4))
        w = 2.6 * load / 30
        ax.add_patch(Polygon([(x + 0.6, y - 0.3), (x + 0.6 + w, y - 0.3), (x + 0.6 + w, y + 0.3), (x + 0.6, y + 0.3)],
                             fc=SOFT, ec="none"))
        cx = x + 0.6 + 2.6 * cap / 30
        ax.plot([cx, cx], [y - 0.45, y + 0.45], color=ACCENT, lw=2.4)
    ax.text(0.2, 6.55, "cells (devices)", fontsize=15, color=BODY)
    ax.text(7.0, 6.2, "AI cells: load vs. limit", fontsize=15, color=BODY)
    ax.text(11.9, 4.6, "each cell to exactly one\nAI cell in range", fontsize=17)
    ax.text(11.9, 3.0, "load of an AI cell\nstays under its limit", fontsize=17)
    ax.text(11.9, 1.5, "dashed: allowed, solid: chosen\norange tick: limit", fontsize=14, color=BODY)
    save(fig, "sl-sp-p0-gap.png")


def fig_sp_p0_estimate():
    fig, ax = new(16, 5.2)
    box(ax, 0.2, 2.9, 3.4, 1.4, "AI cells and\nassignment", fc=TYPE_FILL["recognition"], ec=RECOG, fs=16)
    box(ax, 0.2, 0.9, 3.4, 1.4, "routes and ETX\nfrom layer 1", fc=TYPE_FILL["structure"], ec=STRUCT, fs=16)
    box(ax, 5.0, 1.6, 3.6, 2.0, "flow of camera\nrecords per link", fc="white", ec=INK, fs=17)
    arrow(ax, (3.65, 3.6), (4.95, 2.9))
    arrow(ax, (3.65, 1.6), (4.95, 2.3))
    arrow(ax, (8.65, 2.6), (9.85, 2.6))
    # biểu đồ năng lượng từng node, minh hoạ
    import random
    rnd = random.Random(2)
    vals = sorted([rnd.uniform(0.15, 0.6) for _ in range(13)] + [1.0, 0.82])
    for k, v in enumerate(vals):
        x = 10.0 + k * 0.38
        ax.add_patch(Polygon([(x, 0.9), (x + 0.28, 0.9), (x + 0.28, 0.9 + 2.8 * v), (x, 0.9 + 2.8 * v)],
                             fc="#C0392B" if v > 0.9 else SOFT, ec="none"))
    ax.plot([9.9, 15.8], [0.9 + 2.8 * 0.9, 0.9 + 2.8 * 0.9], color=INK, lw=1.6, ls=(0, (4, 3)))
    ax.text(10.0, 4.3, "energy per device per year", fontsize=15)
    ax.text(10.0, 0.9 + 2.8 * 0.9 + 0.12, "budget", fontsize=14)
    ax.text(10.0, 0.35, "illustration, not data", fontsize=12, color=BODY)
    save(fig, "sl-sp-p0-estimate.png")


def fig_sp_p0_mcf():
    fig, ax = new(16, 6.6)
    pts = {(i, j): (1.0 + i * 1.5, 1.0 + j * 1.4) for i in range(6) for j in range(4)}
    for (i, j), p in pts.items():
        for d in [(1, 0), (0, 1)]:
            q = pts.get((i + d[0], j + d[1]))
            if q:
                ax.plot([p[0], q[0]], [p[1], q[1]], color=LINE, lw=1.6, zorder=1)
    routes = [([(0, 3), (1, 3), (2, 3), (3, 3), (3, 2), (4, 2), (5, 2)], RECOG),
              ([(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (3, 2), (4, 2), (5, 2)], TRANS),
              ([(0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2)], STRUCT)]
    for k, (r, col) in enumerate(routes):
        off = (k - 1) * 0.08
        xs = [pts[c][0] + off for c in r]
        ys = [pts[c][1] + off for c in r]
        ax.plot(xs, ys, color=col, lw=3, zorder=2)
        ax.add_patch(Circle(pts[r[0]], 0.2, fc=col, ec=INK, zorder=4))
    a, b = pts[(3, 2)], pts[(4, 2)]
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#C0392B", lw=9, alpha=0.35, zorder=1)
    star(ax, pts[(5, 2)], ms=26)
    for p in pts.values():
        ax.add_patch(Circle(p, 0.07, fc=BODY, zorder=3))
    ax.text(a[0] + 0.1, a[1] + 0.55, "busiest link", fontsize=15, color="#C0392B")
    ax.text(10.2, 5.2, "several flows share the links", fontsize=17)
    ax.text(10.2, 4.1, "route them so that the\nbusiest link carries least", fontsize=17)
    ax.text(10.2, 2.4, "circles: sources\nstar: sink", fontsize=15, color=BODY)
    save(fig, "sl-sp-p0-mcf.png")


def fig_sp_p0_schedule():
    fig, ax = new(16, 6.0)
    # chuỗi node và liên kết
    xs = [0.6 + k * 1.3 for k in range(6)]
    y = 4.6
    names = "ABCDEF"
    cols = [STRUCT, RECOG, TRANS, STRUCT, RECOG]
    for k in range(5):
        arrow(ax, (xs[k] + 0.2, y), (xs[k + 1] - 0.2, y), color=cols[k], lw=3, ms=16)
        ax.text((xs[k] + xs[k + 1]) / 2, y + 0.3, names[k] + names[k + 1], ha="center", fontsize=14, color=cols[k])
    for x in xs:
        ax.add_patch(Circle((x, y), 0.16, fc=BODY, zorder=3))
    ax.text(0.4, 3.4, "neighbouring links interfere:\nthey must not share a slot", fontsize=15, color=BODY)
    # lưới khe
    x0, y0, cw, chh = 8.8, 1.0, 1.1, 1.0
    table = {(0, 0): 0, (1, 0): 1, (2, 0): 2, (0, 1): 3, (1, 1): 4}
    for i in range(6):
        for j in range(3):
            box(ax, x0 + i * cw, y0 + j * chh, cw - 0.08, chh - 0.08, fc="white", ec=LINE, lw=1.2, r=0.06)
    for (i, j), k in table.items():
        box(ax, x0 + i * cw, y0 + j * chh, cw - 0.08, chh - 0.08, names[k] + names[k + 1], fc="white", ec=cols[k],
            lw=2.4, fs=14, color=cols[k], r=0.06)
    ax.text(x0 + 3 * cw, y0 + 3 * chh + 0.25, "slot × channel", ha="center", fontsize=15)
    ax.text(x0 - 0.2, 0.35, "AB and DE share a slot: far apart", fontsize=14, color=BODY)
    save(fig, "sl-sp-p0-schedule.png")


def fig_sp_p0_lifetime():
    fig, ax = new(16, 6.0)
    x0, y0, W, Hh = 1.2, 0.9, 9.5, 4.3
    ax.plot([x0, x0 + W], [y0, y0], color=INK, lw=1.8)
    ax.plot([x0, x0], [y0, y0 + Hh], color=INK, lw=1.8)
    slopes = [0.35, 0.5, 0.62, 1.0]
    cols = [LINE, LINE, SOFT, "#C0392B"]
    for sl, c in zip(slopes, cols):
        ax.plot([x0, x0 + W], [y0 + Hh, y0 + Hh - sl * Hh], color=c, lw=3)
    ax.plot([x0 + W, x0 + W], [y0, y0 + Hh], color="#C0392B", lw=1.4, ls=(0, (3, 3)))
    ax.text(x0 + W, y0 - 0.45, "first device empty", ha="center", fontsize=15, color="#C0392B")
    ax.text(x0 - 0.15, y0 + Hh, "full", ha="right", va="center", fontsize=14)
    ax.text(x0 - 0.15, y0, "empty", ha="right", va="center", fontsize=14)
    ax.text(x0 + W / 2, y0 + Hh + 0.3, "battery of each device over time", ha="center", fontsize=15)
    ax.text(11.4, 4.2, "network lifetime =\ntime until the busiest\ndevice runs out", fontsize=17)
    ax.text(11.4, 1.8, "red: busiest device\n(relay next to the sink)", fontsize=15, color=BODY)
    save(fig, "sl-sp-p0-lifetime.png")


def fig_sp_p0_setup():
    fig, ax = new(16, 4.8)
    steps = [("8 beacons", "measure links"), ("2 neighbour\nreports", "list neighbours"),
             ("link-state\nflood", "+ up to 3\nrepair rounds"), ("CH wave", "invitations,\nreplies, balancing")]
    w, gap = 3.0, 0.9
    for i, (t, s) in enumerate(steps):
        x = 0.4 + i * (w + gap)
        box(ax, x, 2.2, w, 1.5, t, fc=TYPE_FILL["transport"], ec=TRANS, fs=17, weight="bold")
        ax.text(x + w / 2, 1.9, s, ha="center", va="top", fontsize=14, color=BODY)
        if i:
            arrow(ax, (x - gap + 0.06, 2.95), (x - 0.06, 2.95))
    ax.text(8.0, 4.25, "cost of setting up phase 0 = frames sent and heard by each device", ha="center", fontsize=16)
    save(fig, "sl-sp-p0-setup.png")


def fig_sp_p1_query():
    fig, ax = new(16, 5.4)
    for k in range(3):
        box(ax, 0.3 + k * 0.25, 2.0 + k * 0.25, 1.6, 1.9, fc="#DCEEF4", ec=RECOG, lw=1.6)
    ax.text(1.35, 1.5, "query images", ha="center", fontsize=15)
    arrow(ax, (2.6, 3.1), (3.6, 3.1))
    for k in range(4):
        box(ax, 3.8 + k * 0.7, 2.6, 0.55, 1.0, fc="white", ec=INK, lw=1.6, r=0.05)
    ax.text(5.2, 1.9, "k source blocks", ha="center", fontsize=15)
    arrow(ax, (6.7, 3.1), (7.7, 3.1))
    import random
    rnd = random.Random(1)
    for k in range(9):
        lost = k in (2, 5, 7)
        box(ax, 7.9 + k * 0.62, 2.6, 0.48, 1.0, "×" if lost else "", fc="#EEEEEE" if lost else "#F5EBD5",
            ec=LINE if lost else TRANS, lw=1.6, fs=16, color="#B0453A", r=0.05)
    ax.text(10.6, 1.9, "coded packets, any order, some lost", ha="center", fontsize=15)
    arrow(ax, (13.6, 3.1), (14.4, 3.1))
    box(ax, 14.5, 2.5, 1.3, 1.2, "decode", fc="white", ec=RECOG, fs=14)
    ax.text(8.0, 4.7, "any slightly more than k packets rebuild the query", ha="center", fontsize=16)
    save(fig, "sl-sp-p1-query.png")


def fig_sp_p1_match():
    fig, ax = new(16, 6.0)
    import numpy as np
    x = np.linspace(-4, 6, 400)
    f0 = np.exp(-x ** 2 / 2)
    f1 = 0.8 * np.exp(-(x - 2.6) ** 2 / (2 * 1.3 ** 2))
    X = lambda v: 1.0 + (v + 4) * 1.0
    Y = lambda v: 1.0 + v * 3.6
    ax.plot(X(x), Y(f0), color=BODY, lw=3)
    ax.plot(X(x), Y(f1), color=RECOG, lw=3)
    th = 1.3
    m = x >= th
    ax.fill_between(X(x[m]), Y(0), Y(f0[m]), color="#C0392B", alpha=0.3)
    m2 = x <= th
    ax.fill_between(X(x[m2]), Y(0), Y(f1[m2]), color=RECOG, alpha=0.25)
    ax.plot([X(th), X(th)], [Y(0), Y(1.08)], color=INK, lw=2, ls=(0, (4, 3)))
    ax.plot([X(-4), X(6)], [Y(0), Y(0)], color=INK, lw=1.6)
    ax.text(X(th), Y(1.12), "threshold", ha="center", fontsize=15)
    ax.text(X(-1.2), Y(1.02), "other people", ha="center", fontsize=15, color=BODY)
    ax.text(X(3.6), Y(0.86), "missing person", ha="center", fontsize=15, color=RECOG)
    ax.text(X(6) - 0.5, Y(0) - 0.45, "match score", ha="right", fontsize=14)
    ax.text(11.9, 4.8, "blue area: missed match", fontsize=16, color=RECOG)
    ax.text(11.9, 3.9, "red area: false alarm", fontsize=16, color="#C0392B")
    ax.text(11.9, 2.6, "threshold set so that\nmisses stay rare", fontsize=16)
    save(fig, "sl-sp-p1-match.png")


def fig_sp_p1_report():
    fig, ax = new(16, 5.4)
    x0, x1 = 2.0, 15.6
    rows = [("node 1", [2.4, 8.6]), ("node 2", [3.0, 11.2]), ("node 3", [8.8, 14.0])]
    for k, (name, ts) in enumerate(rows):
        y = 3.9 - k * 1.1
        ax.plot([x0, x1], [y, y], color=LINE, lw=1.4)
        ax.text(x0 - 0.2, y, name, ha="right", va="center", fontsize=15)
        for t in ts:
            ax.add_patch(Polygon([(t, y - 0.3), (t + 0.5, y - 0.3), (t + 0.5, y + 0.3), (t, y + 0.3)], fc=ACCENT,
                                 ec=INK, lw=1.0))
            te = min(t + 5.6, x1)
            ax.add_patch(Polygon([(t + 0.5, y - 0.12), (te, y - 0.12), (te, y + 0.12), (t + 0.5, y + 0.12)],
                                 fc="#EDEDED", ec="none"))
    ax.text(5.6, 4.55, "must stay silent (duty-cycle limit)", fontsize=14, color=BODY)
    ax.add_patch(Polygon([(8.6, 1.2), (9.3, 1.2), (9.3, 4.4), (8.6, 4.4)], fc="#C0392B", ec="none", alpha=0.15))
    ax.text(9.6, 0.55, "node 1 and node 3 overlap at the receiver: both lost", fontsize=15, color="#C0392B")
    arrow(ax, (9.4, 0.85), (9.0, 1.25), color="#C0392B", lw=1.5, ms=12)
    ax.text(x1, 0.55, "time", ha="right", fontsize=14)
    save(fig, "sl-sp-p1-report.png")


def fig_sp_p1_recvmap():
    fig, ax = new(16, 6.6)
    s, ox, oy = 0.42, 5.0, 3.3
    cells = [(q, r) for q in range(-12, 13) for r in range(-6, 7) if abs(q + r / 2) <= 7]
    import matplotlib.colors as mc
    cmap = mc.LinearSegmentedColormap.from_list("b", ["#FFFFFF", "#9FCBE0", "#2E7D9A"])
    def path_y(x):
        return 0.9 * math.sin(x / 2.2)
    def fc(c):
        x, y = hxy(*c, s)
        d = abs(y - path_y(x))
        return cmap(math.exp(-(d / 1.0) ** 2) * 0.95)
    hex_patch(ax, cells, s, ox, oy, fc)
    import numpy as np
    xs = np.linspace(-5.2, 5.2, 100)
    ax.plot(xs + ox, [path_y(x) + oy for x in xs], color=INK, lw=3)
    arrow(ax, (4.9 + ox, path_y(4.9) + oy), (5.3 + ox, path_y(5.3) + oy), lw=3, ms=22)
    ax.text(11.4, 5.0, "for a given flight path:", fontsize=17)
    ax.text(11.4, 3.9, "chance that each cell\nreceives a packet", fontsize=17)
    ax.text(11.4, 2.2, "darker blue = higher,\nfalls with distance\nand canopy", fontsize=15, color=BODY)
    save(fig, "sl-sp-p1-recvmap.png")


def chaikin(pts, it=4):
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]),
                    (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
        pts = out
    return pts


def fig_sp_p1_dtspn():
    fig, ax = new(16, 6.8)
    disks = [(2.4, 4.8, 0.9), (5.2, 5.6, 0.8), (8.2, 4.6, 1.0), (7.6, 2.0, 0.9), (4.4, 1.6, 0.8)]
    for x, y, r in disks:
        ax.add_patch(Circle((x, y), r, fc="#E7E3F3", ec=STRUCT, lw=1.8))
    bs = (1.0, 1.0)
    way = [bs, (2.7, 4.3), (5.0, 5.2), (7.6, 4.4), (7.2, 2.4), (4.6, 2.0)]
    path = chaikin(way)
    ax.plot([p[0] for p in path] + [path[0][0]], [p[1] for p in path] + [path[0][1]], color=INK, lw=3)
    ax.add_patch(Polygon([(bs[0] - 0.25, bs[1] - 0.25), (bs[0] + 0.25, bs[1] - 0.25), (bs[0] + 0.25, bs[1] + 0.25),
                          (bs[0] - 0.25, bs[1] + 0.25)], fc=INK))
    ax.text(bs[0] + 0.4, bs[1] - 0.45, "BS", fontsize=15)
    ax.text(10.4, 5.3, "visit a neighbourhood of\neach cluster", fontsize=17)
    ax.text(10.4, 3.7, "smooth path: the UAV\ncannot turn sharply", fontsize=17)
    ax.text(10.4, 2.1, "order and shape chosen\ntogether", fontsize=17)
    save(fig, "sl-sp-p1-dtspn.png")


def fig_sp_p1_transport():
    fig, ax = new(16, 6.9)
    src = [(1.6, 5.2, 0.9), (1.6, 3.6, 0.6), (1.6, 2.0, 0.8)]
    dst = [(8.4, 4.8, 0.7), (8.4, 2.4, 0.9)]
    flows = [(0, 0, 0.5), (0, 1, 0.4), (1, 0, 0.2), (1, 1, 0.3), (2, 1, 0.5)]
    for i, j, f in flows:
        ax.plot([src[i][0] + 0.5, dst[j][0] - 0.6], [src[i][1], dst[j][1]], color=ACCENT, lw=2 + 10 * f, alpha=0.75,
                solid_capstyle="round")
    for x, y, v in src:
        ax.add_patch(RegularPolygon((x, y), 6, radius=0.45, orientation=0, fc="#BFDCEB", ec=RECOG, lw=1.8, zorder=3))
    for x, y, v in dst:
        star(ax, (x, y), ms=30)
    ax.text(0.4, 5.9, "cells that received\nfrom the UAV", fontsize=15, color=RECOG)
    ax.text(7.6, 5.6, "AI cells still\nmissing data", fontsize=15)
    ax.text(10.4, 4.4, "who sends how much\nto which AI cell", fontsize=17)
    ax.text(10.4, 2.8, "the busiest sender\nfinishes as early as possible", fontsize=17)
    ax.text(10.4, 1.2, "width: amount sent", fontsize=15, color=BODY)
    save(fig, "sl-sp-p1-transport.png")


def fig_sp_p1_mlbs():
    fig, ax = new(16, 6.4)
    nodes = {"s": (1.0, 3.2), "a": (3.0, 4.6), "b": (3.0, 1.8), "c": (5.0, 5.6), "d": (5.0, 3.6), "e": (5.0, 1.0),
             "f": (7.0, 4.6), "g": (7.0, 2.2)}
    tree = [("s", "a", 1), ("s", "b", 1), ("a", "c", 2), ("a", "d", 2), ("b", "e", 3), ("d", "f", 3), ("d", "g", 3)]
    for u, v, t in tree:
        p, q = nodes[u], nodes[v]
        arrow(ax, (p[0] + 0.3, p[1] + (q[1] - p[1]) * 0.12), (q[0] - 0.3, q[1] - (q[1] - p[1]) * 0.12), color=TRANS,
              lw=2.4, ms=14)
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.25, str(t), ha="center", fontsize=15, color=TRANS,
                weight="bold")
    for k, p in nodes.items():
        ax.add_patch(Circle(p, 0.26, fc="#BFDCEB" if k == "s" else "white", ec=INK, lw=1.6, zorder=3))
    ax.text(0.5, 0.3, "number on an arrow: slot of that transmission", fontsize=14, color=BODY)
    ax.text(9.4, 4.6, "every target gets the data", fontsize=17)
    ax.text(9.4, 3.9, "in the fewest slots,", fontsize=17)
    ax.text(9.4, 2.8, "without two nearby senders\nin the same slot", fontsize=17)
    save(fig, "sl-sp-p1-mlbs.png")


def fig_sp_p1_takeover():
    fig, ax = new(16, 6.6)
    s, ox, oy = 0.45, 4.6, 3.3
    cells = [(q, r) for q in range(-10, 11) for r in range(-4, 5) if abs(q + r / 2) <= 6]
    miss = (3, 1)
    help_ = (3, 0)
    hex_patch(ax, cells, s, ox, oy, lambda c: "#F7D4D0" if c == miss else ("#D5E8DC" if c == help_ else "white"))
    import numpy as np
    xs = np.linspace(-4.4, 4.4, 80)
    ax.plot(xs + ox, [oy + 0.9 for _ in xs], color=INK, lw=2.2, ls=(0, (5, 4)))
    ax.plot(xs + ox, [oy + 0.9 - 0.9 * max(0, math.sin((x + 1.2) / 2.0)) * (x > -1.2) for x in xs], color=INK, lw=3)
    mx, my = at(miss, s, ox, oy)
    hx, hy = at(help_, s, ox, oy)
    arrow(ax, (hx + 0.1, hy - 0.1), (mx - 0.05, my + 0.1), color=ACCENT, lw=2.4, ms=14)
    ax.text(10.0, 5.4, "dashed: planned path", fontsize=16)
    ax.text(10.0, 4.6, "solid: path actually flown", fontsize=16)
    ax.text(10.0, 3.5, "red: cell that now misses\nits planned packets", fontsize=16, color="#B0453A")
    ax.text(10.0, 2.0, "green: neighbour that\ntakes over (orange arrow)", fontsize=16, color="#3C7A52")
    save(fig, "sl-sp-p1-takeover.png")


def fig_sp_p2_moving():
    fig, ax = new(16, 5.6)
    import matplotlib.colors as mc
    cmap = mc.LinearSegmentedColormap.from_list("p", ["#FFFFFF", "#F0A46E", "#A84A17"])
    s = 0.34
    src = (0, 0)
    for k, (spread, lab) in enumerate([(0.8, "at the record"), (2.0, "20 min later"), (4.0, "40 min later")]):
        ox, oy = 2.6 + k * 5.2, 3.0
        cells = hex_disk(4)
        hex_patch(ax, cells, s, ox, oy, lambda c: cmap(math.exp(-hex_dist(c, src) ** 2 / spread) * 0.95 / (0.6 + 0.4 * k)))
        ax.text(ox, 0.5, lab, ha="center", fontsize=16)
        if k:
            arrow(ax, (ox - 2.95, oy), (ox - 2.35, oy), lw=2)
    ax.text(8.0, 5.25, "probability of where the person is spreads out with time", ha="center", fontsize=16)
    save(fig, "sl-sp-p2-moving.png")


def fig_sp_p2_miss():
    fig, ax = new(16, 6.0)
    before = [0.10, 0.18, 0.34, 0.20, 0.12, 0.06]
    chk = 2
    pd = 0.8
    after = [b * (1 - pd) if i == chk else b for i, b in enumerate(before)]
    tot = sum(after)
    after = [a / tot for a in after]
    for side, vals, x0, title in [(0, before, 0.8, "before the check"), (1, after, 8.6, "checked cell 3, not found")]:
        for i, v in enumerate(vals):
            x = x0 + i * 1.0
            h = v * 11
            c = "#C0392B" if (i == chk) else SOFT
            ax.add_patch(Polygon([(x, 1.0), (x + 0.7, 1.0), (x + 0.7, 1.0 + h), (x, 1.0 + h)], fc=c, ec="none",
                                 hatch="///" if (side and i == chk) else None))
            ax.text(x + 0.35, 0.55, str(i + 1), ha="center", fontsize=14, color=BODY)
        ax.plot([x0 - 0.2, x0 + 6.0], [1.0, 1.0], color=INK, lw=1.5)
        ax.text(x0 + 2.9, 5.4, title, ha="center", fontsize=16)
    arrow(ax, (6.9, 3.0), (8.3, 3.0), lw=2.4)
    ax.text(8.0, 0.0 + 0.05, "", fontsize=1)
    save(fig, "sl-sp-p2-miss.png")


def fig_sp_p2_stopping():
    fig, ax = new(16, 6.2)
    import numpy as np
    t = np.linspace(0, 1, 200)
    x0, y0, W, Hh = 1.2, 1.0, 9.0, 4.2
    gain = 1 - np.exp(-4 * t)
    drift = 0.9 * t
    cost = 1.0 - 0.75 * gain + 0.8 * drift
    cost = (cost - cost.min()) / (cost.max() - cost.min())
    X = x0 + W * t
    ax.plot(X, y0 + Hh * gain * 0.95, color=RECOG, lw=3)
    ax.plot(X, y0 + Hh * drift, color=BODY, lw=3, ls=(0, (5, 3)))
    ax.plot(X, y0 + Hh * (0.25 + 0.6 * cost), color=ACCENT, lw=3.5)
    k = int(np.argmin(cost))
    ax.plot(X[k], y0 + Hh * (0.25 + 0.6 * cost[k]), marker="o", ms=12, color=ACCENT, mec=INK)
    ax.plot([X[k], X[k]], [y0, y0 + Hh * (0.25 + 0.6 * cost[k])], color=ACCENT, lw=1.4, ls=(0, (3, 3)))
    ax.plot([x0, x0 + W], [y0, y0], color=INK, lw=1.6)
    ax.plot([x0, x0], [y0, y0 + Hh], color=INK, lw=1.6)
    ax.text(X[k], y0 - 0.45, "launch", ha="center", fontsize=15, color=ACCENT)
    ax.text(x0 + W, y0 - 0.45, "waiting time", ha="right", fontsize=14)
    ax.text(11.0, 4.9, "blue: what new reports add", fontsize=15, color=RECOG)
    ax.text(11.0, 4.1, "grey dashed: how far the\nperson may have moved", fontsize=15, color=BODY)
    ax.text(11.0, 2.8, "orange: expected time to\nconfirm; launch at its low", fontsize=15, color=ACCENT)
    ax.text(11.0, 1.4, "schematic, not data", fontsize=12, color=BODY)
    save(fig, "sl-sp-p2-stopping.png")


def fig_sp_p2_latency():
    fig, ax = new(16, 6.4)
    bs = (1.0, 1.0)
    pts = [(3.0, 4.8, 0.9), (5.4, 3.0, 0.5), (7.6, 5.2, 0.35), (8.4, 1.8, 0.7), (2.6, 2.6, 0.25)]
    order = [4, 0, 1, 3, 2]
    prev = bs
    for n, i in enumerate(order):
        x, y, w = pts[i]
        arrow(ax, prev, (x, y), color=RECOG, lw=2.2, ms=14)
        prev = (x, y)
    for n, i in enumerate(order):
        x, y, w = pts[i]
        ax.add_patch(Circle((x, y), 0.2 + 0.5 * w, fc="#F7D4D0", ec="#B0453A", lw=1.6, zorder=3))
        ax.text(x, y, str(n + 1), ha="center", va="center", fontsize=15, zorder=4)
    ax.add_patch(Polygon([(bs[0] - 0.25, bs[1] - 0.25), (bs[0] + 0.25, bs[1] - 0.25), (bs[0] + 0.25, bs[1] + 0.25),
                          (bs[0] - 0.25, bs[1] + 0.25)], fc=INK, zorder=4))
    ax.text(bs[0] + 0.4, bs[1] - 0.45, "BS", fontsize=15)
    ax.text(10.2, 4.8, "circle size: probability\nthe person is there", fontsize=16)
    ax.text(10.2, 3.2, "visit order chosen so that\nlikely cells are reached early", fontsize=16)
    ax.text(10.2, 1.6, "number: visit order", fontsize=15, color=BODY)
    save(fig, "sl-sp-p2-latency.png")


SP = [fig_sp_p0_cells, fig_sp_p0_partition, fig_sp_p0_coloring, fig_sp_p0_cover, fig_sp_p0_gap, fig_sp_p0_estimate,
      fig_sp_p0_mcf, fig_sp_p0_schedule, fig_sp_p0_lifetime, fig_sp_p0_setup, fig_sp_p1_query, fig_sp_p1_match,
      fig_sp_p1_report, fig_sp_p1_recvmap, fig_sp_p1_dtspn, fig_sp_p1_transport, fig_sp_p1_mlbs, fig_sp_p1_takeover,
      fig_sp_p2_moving, fig_sp_p2_miss, fig_sp_p2_stopping, fig_sp_p2_latency]


# =====================================================================
# Hình bài toán cổ điển cho slide bài con, kiểu related works (mục 499): ý tưởng tổng quát, không dùng lưới lục giác
# =====================================================================
def scatter(n, w, h, seed, dmin=0.45, x0=0.0, y0=0.0):
    import random
    rnd = random.Random(seed)
    pts = []
    while len(pts) < n:
        p = (x0 + rnd.uniform(0.3, w - 0.3), y0 + rnd.uniform(0.3, h - 0.3))
        if all(math.dist(p, q) >= dmin for q in pts):
            pts.append(p)
    return pts


def dot(ax, p, r=0.09, fc=BODY, ec="white", z=4):
    ax.add_patch(Circle(p, r, fc=fc, ec=ec, lw=1, zorder=z))


def sink(ax, p, label="sink", fs=15):
    ax.add_patch(Polygon([(p[0] - 0.25, p[1] - 0.25), (p[0] + 0.25, p[1] - 0.25), (p[0] + 0.25, p[1] + 0.25),
                          (p[0] - 0.25, p[1] + 0.25)], fc=INK, zorder=5))
    ax.text(p[0], p[1] - 0.5, label, ha="center", va="top", fontsize=fs)


def caption(ax, x, y, text, fs=15, color=BODY):
    ax.text(x, y, text, fontsize=fs, color=color, va="top", linespacing=1.3)


def fig_rw_gaf():
    fig, ax = new(16, 7.0)
    W, H, g = 9.0, 6.0, 2.0
    ox, oy = 0.5, 0.6
    pts = scatter(40, W, H, 4, x0=ox, y0=oy)
    for i in range(int(W / g) + 1):
        ax.plot([ox + i * g, ox + i * g], [oy, oy + H], color=STRUCT, lw=1.4, ls=(0, (4, 3)))
    for j in range(int(H / g) + 1):
        ax.plot([ox, ox + min(W, int(W / g) * g)], [oy + j * g, oy + j * g], color=STRUCT, lw=1.4, ls=(0, (4, 3)))
    cells = {}
    for p in pts:
        k = (int((p[0] - ox) // g), int((p[1] - oy) // g))
        if k[0] < int(W / g):
            cells.setdefault(k, []).append(p)
    leaders = {}
    for k, ps in cells.items():
        c = (ox + (k[0] + 0.5) * g, oy + (k[1] + 0.5) * g)
        leaders[k] = min(ps, key=lambda p: math.dist(p, c))
    for k, l in leaders.items():
        for d in [(1, 0), (0, 1)]:
            m = leaders.get((k[0] + d[0], k[1] + d[1]))
            if m:
                ax.plot([l[0], m[0]], [l[1], m[1]], color=INK, lw=2.2, zorder=3)
    for k, ps in cells.items():
        for p in ps:
            if p is leaders[k]:
                dot(ax, p, r=0.16, fc=ACCENT, ec=INK)
            else:
                dot(ax, p, r=0.09, fc="white", ec=BODY)
    caption(ax, 10.3, 6.4, "virtual grid over the field", fs=17, color=INK)
    caption(ax, 10.3, 5.4, "devices in one square can\nreplace each other", fs=16)
    caption(ax, 10.3, 3.9, "orange: one leader per square\nwhite: others", fs=16)
    caption(ax, 10.3, 2.4, "black: leaders form the\nrouting backbone", fs=16)
    caption(ax, 10.3, 0.9, "idea of GAF (Xu et al. 2001)", fs=13)
    save(fig, "sl-rw-gaf-grid.png")


def leach_panel(ax, pts, chs, bs, ox):
    for p in pts:
        if p in chs:
            continue
        c = min(chs, key=lambda q: math.dist(p, q))
        ax.plot([p[0], c[0]], [p[1], c[1]], color=LINE, lw=1.4, zorder=2)
    for c in chs:
        arrow(ax, c, (bs[0] - 0.2, bs[1] + 0.15), color=ACCENT, lw=1.8, ms=12, ls=(0, (5, 3)), zorder=3)
    for p in pts:
        if p in chs:
            dot(ax, p, r=0.2, fc=ACCENT, ec=INK)
        else:
            dot(ax, p, r=0.09)


def fig_rw_leach():
    fig, ax = new(16, 7.0)
    for k, (seed_ch, title) in enumerate([(0, "round 1"), (1, "round 2: cluster heads rotate")]):
        ox = 0.3 + k * 6.6
        pts = scatter(34, 6.0, 5.4, 7, x0=ox, y0=0.9)
        chs = [pts[3 + 5 * seed_ch]]
        while len(chs) < 4:
            chs.append(max(pts, key=lambda p: min(math.dist(p, c) for c in chs) + (0.6 if p[1] > 4.5 else 0)))
        bs = (ox + 6.0, 6.6)
        leach_panel(ax, pts, chs, bs, ox)
        sink(ax, bs, "BS")
        ax.text(ox + 3.0, 0.45, title, ha="center", fontsize=16)
    caption(ax, 13.3, 5.4, "orange: cluster head\nchosen at random,\nsends to the BS", fs=15)
    caption(ax, 13.3, 3.4, "grey: members join\nthe nearest head", fs=15)
    caption(ax, 13.3, 1.9, "idea of LEACH\n(Heinzelman et al. 2000)", fs=13)
    save(fig, "sl-rw-leach.png")


def fig_rw_channels():
    fig, ax = new(16, 6.8)
    cols = [STRUCT, RECOG, TRANS]
    pos = [(2.0, 4.6), (4.1, 5.1), (6.2, 4.5), (3.0, 2.6), (5.2, 2.9), (7.4, 2.4), (1.5, 1.5), (8.4, 4.9)]
    nb = {i: [j for j in range(len(pos)) if j != i and math.dist(pos[i], pos[j]) < 2.7] for i in range(len(pos))}
    col = {}
    for i in sorted(range(len(pos)), key=lambda i: -len(nb[i])):
        col[i] = min(c for c in range(4) if all(col.get(j) != c for j in nb[i]))
    cols.append(ACCENT)
    aps = [(x, y, col[i]) for i, (x, y) in enumerate(pos)]
    for x, y, c in aps:
        ax.add_patch(Circle((x, y), 1.35, fc=cols[c], ec=cols[c], alpha=0.12, lw=0))
        ax.add_patch(Circle((x, y), 1.35, fc="none", ec=cols[c], lw=1.6, alpha=0.8))
    for i in range(len(aps)):
        for j in range(i + 1, len(aps)):
            if math.dist(aps[i][:2], aps[j][:2]) < 2.7:
                ax.plot([aps[i][0], aps[j][0]], [aps[i][1], aps[j][1]], color=INK, lw=1.2, ls=(0, (2, 2)), zorder=2)
    for x, y, c in aps:
        ax.add_patch(Circle((x, y), 0.22, fc=cols[c], ec=INK, lw=1.4, zorder=4))
    caption(ax, 10.6, 6.0, "each radio picks a channel", fs=17, color=INK)
    caption(ax, 10.6, 5.0, "dashed line: ranges overlap,\nso they interfere", fs=16)
    caption(ax, 10.6, 3.5, "colour = channel: neighbours\nnever share a colour", fs=16)
    caption(ax, 10.6, 2.0, "graph colouring\n(frequency assignment)", fs=14)
    save(fig, "sl-rw-channels.png")


def fig_rw_facility():
    fig, ax = new(16, 7.0)
    import random
    rnd = random.Random(3)
    clusters = [(2.2, 4.6), (5.4, 5.3), (3.6, 2.0), (7.6, 2.6), (8.2, 5.4)]
    homes = []
    for cx, cy in clusters:
        for _ in range(7):
            homes.append((cx + rnd.uniform(-1.0, 1.0), cy + rnd.uniform(-0.8, 0.8)))
    fac = [(2.6, 4.4), (5.7, 4.9), (3.6, 2.2), (7.9, 3.8)]
    R = 1.7
    for f in fac:
        ax.add_patch(Circle(f, R, fc=RECOG, alpha=0.10, ec=RECOG, lw=1.6))
    for h in homes:
        cov = any(math.dist(h, f) <= R for f in fac)
        dot(ax, h, r=0.1, fc=BODY if cov else "#C0392B")
    for f in fac:
        star(ax, f, ms=26)
    caption(ax, 10.4, 6.3, "open the fewest facilities", fs=17, color=INK)
    caption(ax, 10.4, 5.3, "every client within the\nservice radius of one", fs=16)
    caption(ax, 10.4, 3.8, "star: facility, circle: radius\ndots: clients, red: not served", fs=15)
    caption(ax, 10.4, 2.2, "set cover / location set covering\n(e.g. fire stations, warehouses)", fs=14)
    save(fig, "sl-rw-facility.png")


def fig_rw_gap():
    fig, ax = new(16, 6.8)
    jobs = [(1.1, SOFT), (0.7, "#9FCBE0"), (1.4, "#C9B8E6"), (0.6, "#E8D28F"), (0.9, "#A9D3B5"), (1.2, "#F2B8C6")]
    bins = [(6.0, [0, 3, 4]), (8.2, [2, 1]), (10.4, [5])]
    cap = 3.0
    # hàng đợi việc bên trái
    y = 0.9
    for k, (h, c) in enumerate(jobs):
        box(ax, 0.6, y, 1.4, h - 0.06, f"job {k + 1}", fc=c, ec=BODY, lw=1.2, fs=13, r=0.05)
        y += h
    arrow(ax, (2.4, 3.6), (4.8, 3.6), lw=2.4)
    ax.text(1.3, 0.45, "jobs", ha="center", va="top", fontsize=14)
    for x, js in bins:
        ax.add_patch(Polygon([(x, 0.9), (x + 1.6, 0.9), (x + 1.6, 0.9 + cap + 0.6), (x, 0.9 + cap + 0.6)], fc="white",
                             ec=INK, lw=1.8))
        yy = 0.9
        for j in js:
            h, c = jobs[j]
            box(ax, x + 0.08, yy + 0.02, 1.44, h - 0.06, f"job {j + 1}", fc=c, ec=BODY, lw=1.0, fs=12, r=0.05)
            yy += h
        ax.plot([x - 0.15, x + 1.75], [0.9 + cap, 0.9 + cap], color=ACCENT, lw=2.4)
    ax.text(7.0, 0.45, "machines (capacity line in orange)", fontsize=14, ha="left", va="top")
    caption(ax, 12.6, 6.0, "each job to exactly\none allowed machine", fs=16, color=INK)
    caption(ax, 12.6, 4.4, "load of a machine\nstays under capacity", fs=16)
    caption(ax, 12.6, 2.8, "generalized assignment\nproblem (GAP)", fs=14)
    save(fig, "sl-rw-gap.png")


def fig_rw_surrogate():
    fig, ax = new(16, 6.0)
    box(ax, 0.3, 2.3, 2.6, 1.4, "candidate\nconfiguration", fc=BG2, ec=BODY, fs=16)
    box(ax, 4.2, 3.9, 3.4, 1.4, "detailed simulation\n(hours)", fc="white", ec=INK, fs=16)
    box(ax, 4.2, 0.7, 3.4, 1.4, "fast model\n(milliseconds)", fc=TYPE_FILL["recognition"], ec=RECOG, fs=16)
    arrow(ax, (2.95, 3.3), (4.15, 4.5))
    arrow(ax, (2.95, 2.7), (4.15, 1.5))
    arrow(ax, (5.9, 3.85), (5.9, 2.15), color=BODY, lw=1.6, ls=(0, (4, 3)))
    ax.text(6.05, 3.0, "fit on a few runs", fontsize=13, color=BODY, va="center")
    # biểu đồ dự đoán so với đo
    x0, y0, s = 9.4, 0.8, 4.0
    ax.plot([x0, x0 + s], [y0, y0], color=INK, lw=1.4)
    ax.plot([x0, x0], [y0, y0 + s], color=INK, lw=1.4)
    ax.plot([x0, x0 + s], [y0, y0 + s], color=LINE, lw=1.6, ls=(0, (4, 3)))
    import random
    rnd = random.Random(8)
    for _ in range(26):
        t = rnd.uniform(0.1, 0.95)
        dot(ax, (x0 + s * t, y0 + s * min(0.98, max(0.02, t + rnd.gauss(0, 0.05)))), r=0.08, fc=RECOG)
    ax.text(x0 + s / 2, y0 - 0.35, "simulated cost", ha="center", va="top", fontsize=14)
    ax.text(x0 - 0.3, y0 + s / 2, "predicted", ha="right", va="center", fontsize=14)
    ax.text(x0 + s + 0.2, y0 + 0.3, "schematic", fontsize=12, color=BODY)
    save(fig, "sl-rw-surrogate.png")


def flood_panel(ax, pts, E, src, relays, ox, title):
    for i, j in E:
        ax.plot([pts[i][0], pts[j][0]], [pts[i][1], pts[j][1]], color=LINE, lw=1.2, zorder=1)
    for k, p in enumerate(pts):
        if k == src:
            dot(ax, p, r=0.2, fc=INK, ec=INK)
        elif k in relays:
            ax.add_patch(Circle(p, 0.42, fc=RECOG, alpha=0.15, ec="none", zorder=2))
            dot(ax, p, r=0.14, fc=RECOG, ec=INK)
        else:
            dot(ax, p, r=0.11, fc="white", ec=BODY)
    ax.text(ox + 3.0, 0.4, title, ha="center", fontsize=16)


def fig_rw_flooding():
    fig, ax = new(16, 7.0)
    base = scatter(26, 6.0, 5.4, 11, dmin=0.7)
    rng = 1.6
    E = [(i, j) for i in range(len(base)) for j in range(i + 1, len(base)) if math.dist(base[i], base[j]) <= rng]
    adj = {k: set() for k in range(len(base))}
    for i, j in E:
        adj[i].add(j)
        adj[j].add(i)
    src = min(range(len(base)), key=lambda k: base[k][0])
    # xương sống: chọn tham lam node phủ nhiều node chưa phủ nhất, giữ liền với phần đã có
    covered, relays = {src} | adj[src], [src]
    while len(covered) < len(base):
        cand = [k for k in covered if k not in relays]
        best = max(cand, key=lambda k: len(adj[k] - covered))
        if not adj[best] - covered:
            break
        relays.append(best)
        covered |= adj[best]
    for k, (ox, rel, title) in enumerate([(0.3, set(range(len(base))) - {src}, "blind flooding: every device repeats"),
                                         (6.9, set(relays) - {src}, "backbone: only a few repeat")]):
        pts = [(p[0] + ox, p[1] + 0.9) for p in base]
        flood_panel(ax, pts, E, src, rel, ox, title)
    caption(ax, 13.4, 6.0, "black: source", fs=15, color=INK)
    caption(ax, 13.4, 5.2, "blue: device that\nrebroadcasts", fs=15, color=RECOG)
    caption(ax, 13.4, 3.7, "fewer repeats =\nfewer frames, same\ncoverage", fs=15)
    caption(ax, 13.4, 1.7, "broadcast storm (Ni et al. 1999);\nconnected dominating set", fs=12)
    save(fig, "sl-rw-flooding.png")


def fig_rw_coverage():
    fig, ax = new(16, 6.8)
    pts = scatter(70, 10.0, 6.0, 5, dmin=0.5, x0=0.0, y0=0.4)
    import matplotlib.colors as mc
    cmap = mc.LinearSegmentedColormap.from_list("b", ["#FFFFFF", "#9FCBE0", "#1F5F78"])
    def py(x):
        return 3.4 + 1.1 * math.sin(x / 1.8)
    import numpy as np
    xs = np.linspace(0.2, 9.8, 120)
    ax.fill_between(xs, [py(x) - 1.3 for x in xs], [py(x) + 1.3 for x in xs], color=RECOG, alpha=0.07, lw=0)
    for p in pts:
        d = abs(p[1] - py(p[0]))
        v = math.exp(-(d / 1.1) ** 2)
        dot(ax, p, r=0.13, fc=cmap(0.15 + 0.85 * v), ec=BODY)
    ax.plot(xs, [py(x) for x in xs], color=INK, lw=3)
    arrow(ax, (9.5, py(9.5)), (9.9, py(9.9)), lw=3, ms=22)
    caption(ax, 10.8, 6.0, "UAV flies over the field", fs=17, color=INK)
    caption(ax, 10.8, 5.0, "each device: chance of\nhearing the UAV", fs=16)
    caption(ax, 10.8, 3.5, "darker = more likely;\nfalls with distance and\nobstacles (foliage)", fs=15)
    caption(ax, 10.8, 1.6, "air-to-ground coverage\n(Al-Hourani et al. 2014)", fs=13)
    save(fig, "sl-rw-coverage.png")


def fig_rw_transport():
    fig, ax = new(16, 6.9)
    src = [(1.6, 5.3, "40"), (1.6, 3.5, "25"), (1.6, 1.7, "35")]
    dst = [(8.2, 4.8, "50"), (8.2, 2.4, "50")]
    flows = [(0, 0, 0.5), (0, 1, 0.4), (1, 0, 0.2), (1, 1, 0.3), (2, 1, 0.5)]
    for i, j, f in flows:
        ax.plot([src[i][0] + 0.45, dst[j][0] - 0.5], [src[i][1], dst[j][1]], color=ACCENT, lw=2 + 10 * f, alpha=0.7,
                solid_capstyle="round")
    for x, y, v in src:
        box(ax, x - 0.45, y - 0.4, 0.9, 0.8, v, fc="#BFDCEB", ec=RECOG, lw=1.8, fs=14, r=0.06)
    for x, y, v in dst:
        ax.add_patch(Circle((x, y), 0.45, fc="#F5EBD5", ec=TRANS, lw=1.8, zorder=3))
        ax.text(x, y, v, ha="center", va="center", fontsize=14, zorder=4)
    ax.text(1.6, 6.2, "supply", ha="center", fontsize=15, color=RECOG)
    ax.text(8.2, 6.2, "demand", ha="center", fontsize=15, color=TRANS)
    caption(ax, 10.2, 5.3, "who ships how much\nto whom", fs=17, color=INK)
    caption(ax, 10.2, 3.8, "meet every demand;\nhere: the busiest sender\nfinishes earliest", fs=16)
    caption(ax, 10.2, 1.7, "transportation problem\n(Hitchcock 1941)", fs=14)
    save(fig, "sl-rw-transport.png")


def fig_rw_replan():
    fig, ax = new(16, 6.6)
    pts = scatter(60, 9.4, 5.6, 9, dmin=0.55, x0=0.2, y0=0.5)
    import numpy as np
    xs = np.linspace(0.2, 9.6, 100)
    plan = [3.6 for _ in xs]
    real = [3.6 - (1.3 * math.sin((x - 4.0) / 1.7) if 4.0 < x < 9.4 else 0) for x in xs]
    miss = min(pts, key=lambda p: math.dist(p, (7.0, 4.3)))
    helper = min(pts, key=lambda p: math.dist(p, (6.6, 3.0)))
    for p in pts:
        if p is miss:
            dot(ax, p, r=0.2, fc="#E57368", ec=INK)
        elif p is helper:
            dot(ax, p, r=0.2, fc="#6FB386", ec=INK)
        else:
            dot(ax, p, r=0.09)
    ax.plot(xs, plan, color=INK, lw=2.2, ls=(0, (5, 4)))
    ax.plot(xs, real, color=INK, lw=3)
    arrow(ax, (helper[0] + 0.1, helper[1] + 0.15), (miss[0] - 0.05, miss[1] - 0.2), color=ACCENT, lw=2.6, ms=16)
    caption(ax, 10.4, 6.0, "dashed: planned path", fs=16)
    caption(ax, 10.4, 5.2, "solid: path actually flown", fs=16)
    caption(ax, 10.4, 4.3, "red: device that misses\nits planned data", fs=16, color="#B0453A")
    caption(ax, 10.4, 2.8, "green: neighbour that\nrelays it (orange)", fs=16, color="#3C7A52")
    caption(ax, 10.4, 1.3, "online re-planning", fs=14)
    save(fig, "sl-rw-replan.png")


def fig_rw_moving():
    fig, ax = new(16, 5.8)
    import numpy as np
    import matplotlib.colors as mc
    cmap = mc.LinearSegmentedColormap.from_list("p", ["#FFFFFF", "#F0A46E", "#A84A17"])
    for k, (sig, lab) in enumerate([(0.35, "last sighting"), (0.8, "20 min later"), (1.3, "40 min later")]):
        ox = 0.4 + k * 5.2
        gx, gy = np.meshgrid(np.linspace(-2, 2, 120), np.linspace(-2, 2, 120))
        z = np.exp(-(gx ** 2 + gy ** 2) / (2 * sig ** 2))
        ax.imshow(z, extent=(ox, ox + 4.2, 1.0, 5.2), cmap=cmap, origin="lower", zorder=1, vmin=0, vmax=1)
        ax.add_patch(Polygon([(ox, 1.0), (ox + 4.2, 1.0), (ox + 4.2, 5.2), (ox, 5.2)], fc="none", ec=LINE, lw=1.2))
        ax.plot(ox + 2.1, 3.1, marker="x", ms=12, mew=2.5, color=INK, zorder=3)
        ax.text(ox + 2.1, 0.5, lab, ha="center", fontsize=16)
        if k:
            arrow(ax, (ox - 0.85, 3.1), (ox - 0.15, 3.1), lw=2)
    ax.text(8.0, 5.45, "where the person may be: probability spreads as time passes (x: last sighting)",
            ha="center", fontsize=15)
    ax.set_ylim(0, 5.8)
    save(fig, "sl-rw-moving.png")


RW = [fig_rw_gaf, fig_rw_leach, fig_rw_channels, fig_rw_facility, fig_rw_gap, fig_rw_surrogate, fig_rw_flooding,
      fig_rw_coverage, fig_rw_transport, fig_rw_replan, fig_rw_moving]


# =====================================================================
# Bộ slide theo dàn ý mục 503: ba layer mỗi pha, bốn phần mới
# =====================================================================
def phase_layers(name, title, layers, problems):
    """layers: list of (tên layer, mô tả, nhãn phương pháp hay None); problems: các bài toán điển hình (chuỗi, đánh * nếu NP-hard)."""
    fig, ax = new(16, 7.4)
    box(ax, 3.5, 6.35, 9.0, 0.85, title, fc=INK, ec=INK, color="white", fs=20, weight="bold")
    w, gap = 4.6, 0.6
    x0 = (16 - 3 * w - 2 * gap) / 2
    for i, (lay, desc, tag) in enumerate(layers):
        x = x0 + i * (w + gap)
        box(ax, x, 4.35, w, 1.55, "", fc="white", ec=STRUCT, lw=2.6)
        ax.text(x + w / 2, 5.55, lay, ha="center", va="center", fontsize=19, weight="bold", color=STRUCT)
        ax.text(x + w / 2, 4.85, desc, ha="center", va="center", fontsize=14, color=BODY, linespacing=1.2)
        if tag:
            box(ax, x + 0.5, 3.55, w - 1.0, 0.55, tag, fc=ACCENT, ec=ACCENT, color="white", fs=14, r=0.25)
        if i < 2:
            arrow(ax, (x + w + 0.05, 5.12), (x + w + gap - 0.05, 5.12), color=INK, lw=2.4)
    ax.plot([0.6, 15.4], [2.95, 2.95], color=LINE, lw=1.5)
    ax.text(0.6, 2.55, "typical problems", fontsize=15, color=BODY, va="center", style="italic")
    n = len(problems)
    pw = (14.8 - (n - 1) * 0.3) / n
    for j, t in enumerate(problems):
        hard = t.endswith("*")
        t = t.rstrip("*")
        x = 0.6 + j * (pw + 0.3)
        box(ax, x, 0.55, pw, 1.55, t, fc=BG2 if not hard else "#F6DCC8", ec=ACCENT if hard else BODY,
            lw=2.2 if hard else 1.4, fs=15)
        if hard:
            ax.text(x + pw - 0.12, 2.0, "NP-hard", ha="right", va="top", fontsize=12, color=ACCENT, weight="bold")
    save(fig, name)


def fig_phase0_layers():
    phase_layers("sl-phase0-layers.png", "Phase 0: deploy and operate the network", [
        ("Deployment", "build the cell grid:\ncells, cell leaders, gateway pairs", None),
        ("Clustering", "choose CHs and split clusters\nshaped for the phase-1 flight", "Algorithm 1"),
        ("Routing", "route and schedule traffic,\nassign legacy nodes to AI nodes", "Algorithms 2, 3 + energy"),
    ], ["network routing\nand scheduling", "clustering", "assign each node to a\nprocessing point within\nhop and memory limits*"])


def fig_phase1_layers():
    phase_layers("sl-phase1-layers.png", "Phase 1: screen for suspect locations", [
        ("Recognition", "prepare the query:\n12 images, about 400 KB", None),
        ("Query delivery", "fly the UAV that carries\nthe query over the network", "CHORD, LM-Tour"),
        ("Ground cooperation", "ground nodes relay the query\nto the AI nodes", "River, takeover"),
    ], ["which area receives\nwhich part along a path\n(path choice*)", "cooperative ground\nrouting",
        "vehicle routing with\nmotion constraints*", "online repair of\nflight-path errors"])


def fig_phase2_layers():
    phase_layers("sl-phase2-layers.png", "Phase 2: verify", [
        ("Verification", "time the UAV needs\nto verify one suspect point", None),
        ("Visit priority", "screening still running:\nwhich point first?", None),
        ("Verification flight", "fly under motion limits to points\nwhose weights keep changing", "trial controller"),
    ], ["infer which location to verify\nfirst from incomplete information*",
        "decide when to\ntake off or stop"])


def fig_new_algs():
    fig, ax = new(16, 6.6)
    items = [(0.4, "Algorithm 1", "axis-based clustering", "clusters for daily traffic\nand cluster shapes for the UAV"),
             (4.35, "Algorithm 2", "AI cells as landmarks", "just enough AI cells:\ncover every cell, light background flow"),
             (8.3, "Algorithm 3", "assign cells to AI cells", "each ordinary cell sends\nits records to one AI cell"),
             (12.25, "Energy survey", "per-node energy", "yearly energy of every node\nand busy share of every channel")]
    w = 3.35
    for x, t, sub, desc in items:
        box(ax, x, 3.0, w, 2.4, "", fc="white", ec=ACCENT, lw=2.6)
        ax.text(x + w / 2, 4.95, t, ha="center", va="center", fontsize=19, weight="bold", color=ACCENT)
        ax.text(x + w / 2, 4.35, sub, ha="center", va="center", fontsize=15, weight="bold", color=INK)
        ax.text(x + w / 2, 3.55, desc, ha="center", va="center", fontsize=12.5, color=BODY, linespacing=1.2)
    for x in (0.4, 4.35):
        arrow(ax, (x + w + 0.03, 4.2), (x + w + 0.57, 4.2), color=INK, lw=2.4)
    # khảo sát năng lượng chấm điểm cho 2 và 3
    arrow(ax, (12.25 + w / 2 - 0.4, 3.0), (8.3 + w / 2, 3.0), color=ACCENT, lw=2, ls=(0, (5, 3)), rad=-0.45)
    arrow(ax, (12.25 + w / 2 + 0.3, 3.0), (4.35 + w / 2, 3.0), color=ACCENT, lw=2, ls=(0, (5, 3)), rad=-0.35)
    ax.text(9.6, 1.15, "energy scores the candidate solutions", ha="center", fontsize=14, color=ACCENT)
    # đầu vào và đầu ra
    ax.text(0.4, 6.05, "input: forest map, deployed devices, measured links", fontsize=15, color=BODY)
    ax.text(15.6, 6.05, "output to phase 1: clusters, CHs, landmarks", fontsize=15, color=BODY, ha="right")
    ax.plot([0.4, 15.6], [5.75, 5.75], color=LINE, lw=1.5)
    save(fig, "sl-new-algs.png")


def fig_p0_pipeline_503():
    """Luồng pha 0 theo ba layer của mục 503 (thay sl-p0-pipeline trong slide)."""
    fig, ax = new(16, 4.8)
    items = [("map and\ndeployment", BG2, BODY), ("cell grid", TYPE_FILL["structure"], STRUCT),
             ("Alg. 1\naxis clusters\nand CHs", "white", ACCENT), ("Alg. 2\nAI cells as\nlandmarks", "white", ACCENT),
             ("Alg. 3\nassign\ncells", "white", ACCENT), ("energy\nsurvey", "white", ACCENT),
             ("hand-off\nto phase 1", INK, INK)]
    w, gap = 1.85, 0.36
    for i, (t, fc, ec) in enumerate(items):
        x = 0.2 + i * (w + gap)
        box(ax, x, 1.4, w, 1.8, t, fc=fc, ec=ec, lw=2.2, fs=15, color="white" if fc == INK else INK,
            weight="bold" if fc == INK else "normal")
        if i:
            arrow(ax, (x - gap + 0.03, 2.3), (x - 0.03, 2.3), lw=2)
    def bar(i0, i1, txt):
        ax.plot([0.2 + i0 * (w + gap), 0.2 + i1 * (w + gap) + w], [3.55, 3.55], color=STRUCT, lw=3)
        ax.text(0.2 + (i0 + i1) / 2 * (w + gap) + w / 2, 3.75, txt, ha="center", fontsize=14, color=STRUCT)
    bar(1, 1, "deployment")
    bar(2, 2, "clustering")
    bar(3, 5, "routing")
    ax.text(8.0, 0.55, "run once, one way, before any incident; orange = new in this work", ha="center", fontsize=15,
            color=BODY)
    save(fig, "sl-p0-pipeline-503.png")


def fig_root_pillars_503():
    """Bài toán chung và ba pha với tên theo mục 503 (thay sl-root-pillars trong slide)."""
    fig, ax = new(16, 6.0)
    box(ax, 3.2, 4.2, 9.6, 1.4, "Find and confirm a missing person, fastest\nUAV + low-power ground network, no infrastructure",
        fc=INK, ec=INK, color="white", fs=18, weight="bold")
    items = [("Phase 0\ndeploy and operate\nthe network", "before the incident"),
             ("Phase 1\nscreen for\nsuspect locations", "one UAV pass"),
             ("Phase 2\nverify", "can start during phase 1")]
    for i, (t, sub) in enumerate(items):
        x = 0.5 + i * 5.2
        box(ax, x, 1.0, 4.8, 2.1, t, fc="white", ec=STRUCT, lw=3, fs=19, weight="bold")
        ax.text(x + 2.4, 0.5, sub, ha="center", fontsize=16, color=BODY)
        arrow(ax, (8.0, 4.2), (x + 2.4, 3.1), color=BODY, lw=2)
    save(fig, "sl-root-pillars-503.png")


def fig_problem_tree_504():
    """Cây vấn đề theo layer mới (mục 503, 504): mỗi pha một cột, layer xếp dọc, vấn đề con dưới mỗi layer.
    Ô tô đặc là đã có phương pháp (kể cả bản thử), viền đứt là còn mở, viền cam là NP-khó."""
    phases = [
        ("Phase 0: deploy and operate", [
            ("Deployment", [("mission area, node placement", 1, 0), ("cell structure", 1, 0), ("radio channels", 1, 0)]),
            ("Clustering", [("axis clustering, CH (Alg. 1)", 1, 1), ("distributed CH choice", 1, 0)]),
            ("Routing", [("background routing", 0, 0), ("transmission schedule", 1, 0),
                         ("AI cells as landmarks (Alg. 2)", 1, 1), ("assign cells to AI cells (Alg. 3)", 1, 1),
                         ("energy survey", 1, 0), ("setup cost", 0, 0)]),
        ]),
        ("Phase 1: screen", [
            ("Recognition", [("query content, size", 0, 0), ("matching at AI node", 1, 0), ("LoRa report", 1, 0)]),
            ("Query delivery", [("reception map", 1, 0), ("path choice, motion limits", 1, 1)]),
            ("Ground cooperation", [("source-to-target assignment", 1, 0), ("relay schedule, energy", 1, 1),
                                    ("online repair", 1, 0)]),
        ]),
        ("Phase 2: verify", [
            ("Verification", [("time to verify a point", 0, 0), ("update after a miss", 0, 0)]),
            ("Visit priority", [("current location", 0, 0), ("visit order", 1, 1)]),
            ("Verification flight", [("take off or wait", 1, 0), ("fly to changing weights", 1, 0)]),
        ]),
    ]
    W, H = 16, 12.2
    fig, ax = new(W, H)
    box(ax, 4.0, H - 1.0, 8.0, 0.8, "Find and confirm a missing person, fastest", fc=INK, ec=INK, color="white", fs=18,
        weight="bold")
    cw = 5.1
    for i, (ph, layers) in enumerate(phases):
        x = 0.25 + i * (cw + 0.12)
        box(ax, x, H - 2.25, cw, 0.75, ph, fc=BG2, ec=INK, lw=2.2, fs=17, weight="bold")
        arrow(ax, (W / 2, H - 1.0), (x + cw / 2, H - 1.5), color=BODY, lw=1.6, ms=14)
        y = H - 2.55
        for lay, subs in layers:
            y -= 0.7
            box(ax, x, y, cw, 0.62, lay, fc=TYPE_FILL["structure"], ec=STRUCT, lw=2.2, fs=16, weight="bold")
            for t, has, hard in subs:
                y -= 0.58
                ec = ACCENT if hard else STRUCT
                if has:
                    box(ax, x + 0.4, y, cw - 0.4, 0.48, t, fc=STRUCT, ec=ec, lw=2.4 if hard else 1.2, color="white",
                        fs=13.5, r=0.2)
                else:
                    box(ax, x + 0.4, y, cw - 0.4, 0.48, t, fc="white", ec=ec, lw=1.4, color=INK, fs=13.5, r=0.2,
                        ls=(0, (4, 3)))
            y -= 0.12
    # chú giải
    box(ax, 0.4, 0.15, 0.6, 0.38, "", fc=STRUCT, ec=STRUCT, r=0.15)
    ax.text(1.15, 0.34, "has a method (incl. trial)", va="center", fontsize=13, color=BODY)
    box(ax, 5.0, 0.15, 0.6, 0.38, "", fc="white", ec=STRUCT, r=0.15, ls=(0, (4, 3)))
    ax.text(5.75, 0.34, "open", va="center", fontsize=13, color=BODY)
    box(ax, 7.6, 0.15, 0.6, 0.38, "", fc="white", ec=ACCENT, lw=2.4, r=0.15)
    ax.text(8.35, 0.34, "NP-hard", va="center", fontsize=13, color=BODY)
    save(fig, "problem-tree-504.png")


def bfs_hops(cells, src):
    """Số chặng trên lưới cell (bỏ ô không thuộc cells, ví dụ hồ)."""
    dist, frontier = {src: 0}, [src]
    while frontier:
        nxt = []
        for c in frontier:
            for dq, dr in NB:
                d = (c[0] + dq, c[1] + dr)
                if d in cells and d not in dist:
                    dist[d] = dist[c] + 1
                    nxt.append(d)
        frontier = nxt
    return dist


def hex_edge(ax, c, d, s, ox, oy, **kw):
    """Cạnh chung của hai ô lục giác kề nhau c, d (đỉnh nhọn lên trên)."""
    (x0, y0), (x1, y1) = hxy(*c, s), hxy(*d, s)
    th = math.atan2(y1 - y0, x1 - x0)
    pts = [(x0 + ox + s * 0.98 * math.cos(th + k * math.pi / 6), y0 + oy + s * 0.98 * math.sin(th + k * math.pi / 6))
           for k in (-1, 1)]
    ax.plot([pts[0][0], pts[1][0]], [pts[0][1], pts[1][1]], **kw)


def fig_model_aicell_505():
    """Hình mô tả bài chọn và gán AI cell (mục 505, 508): trái cấp cell, phải cấp node trong một AI cell."""
    fig, ax = new(16, 8.0)
    s, ox, oy, H = 0.5, 0.75, 1.05, 3
    grid = {(q, r) for r in range(9) for q in range(-(r // 2), -(r // 2) + 11)}
    lake = {(3, 3), (4, 3), (2, 4), (3, 4), (4, 4), (2, 5), (3, 5), (1, 6)}
    cells = grid - lake
    ais = [(0, 1), (6, 2), (1, 7)]
    dist = [bfs_hops(cells, a) for a in ais]
    asg = {c: min(range(len(ais)), key=lambda i: (dist[i].get(c, 99), i)) for c in cells}
    for c in sorted(grid):
        hexagon(ax, *c, s, fc="#CFE3EE" if c in lake else REGION[asg[c]], ec="white", lw=1.5, ox=ox, oy=oy)
    # cây gán: mỗi cell trỏ tới cell kề gần AI cell hơn một chặng, cùng vùng; nét dày theo số cell phía sau
    pred = {}
    for c in cells:
        i, d = asg[c], dist[asg[c]][c]
        if d == 0:
            continue
        pred[c] = min(e for e in [(c[0] + dq, c[1] + dr) for dq, dr in NB]
                      if e in cells and asg[e] == i and dist[i].get(e, 99) == d - 1)
    load = {c: 1 for c in cells}
    for c in sorted(pred, key=lambda c: -dist[asg[c]][c]):
        load[pred[c]] += load[c]
    for c, e in pred.items():
        p, q = at(c, s, ox, oy), at(e, s, ox, oy)
        arrow(ax, p, (p[0] + (q[0] - p[0]) * 0.8, p[1] + (q[1] - p[1]) * 0.8), color=INK, lw=0.8 + 0.45 * load[c],
              ms=8 + 0.8 * load[c], zorder=4)
    # tầm H chặng của một AI cell, nét đứt cam
    rng = {c for c, d in dist[1].items() if d <= H}
    for c in rng:
        for dq, dr in NB:
            e = (c[0] + dq, c[1] + dr)
            if e not in rng:
                hex_edge(ax, c, e, s, ox, oy, color=ACCENT, lw=2.6, ls=(0, (4, 2.5)), zorder=5)
    for a in ais:
        star(ax, at(a, s, ox, oy), ms=26)
    # một cell c và đường của nó về AI cell a
    c0 = (8, 5)
    hexagon(ax, *c0, s, fc=REGION[asg[c0]], ec=INK, lw=2.8, ox=ox, oy=oy)
    # nhãn cấp cell
    ax.text(0.4, 7.55, "Cell level: choose AI cells, assign every cell", fontsize=18, weight="bold")
    pa = at(ais[0], s, ox, oy)
    ax.text(0.35, 0.25, "AI cell, $y_a=1$  (3: keeps itself)", fontsize=14.5, color=BODY)
    arrow(ax, (1.25, 0.6), (pa[0] - 0.12, pa[1] - 0.25), color=BODY, lw=1.4, ms=12)
    pc = at(c0, s, ox, oy)
    ax.text(pc[0] + 0.55, pc[1] + 0.95, "cell $c$ with $x_{ca}=1$\n(1: one AI cell each)", fontsize=14.5, color=BODY,
            ha="left")
    arrow(ax, (pc[0] + 0.6, pc[1] + 0.85), (pc[0] + 0.25, pc[1] + 0.3), color=BODY, lw=1.4, ms=12)
    pl = at((3, 4), s, ox, oy)
    ax.text(pl[0] - 0.55, pl[1] - 0.12, "lake:\nno cells", fontsize=13.5, color="#3B6E8A", ha="center", va="center")
    pr = at((9, 0), s, ox, oy)
    ax.text(pr[0] + 0.2, pr[1] - 0.85, "(2) within $H$ hops ($H=3$ here)", fontsize=14.5, color=ACCENT, ha="center")
    pt = at((5, 7), s, ox, oy)
    ax.text(pt[0] + 0.3, pt[1] + 0.85, "(4) path stays in its region;\nwidth = records carried", fontsize=14.5,
            color=BODY, ha="center")
    arrow(ax, (pt[0] + 0.2, pt[1] + 0.6), (pt[0] - 0.05, pt[1] + 0.12), color=BODY, lw=1.4, ms=12)

    # ô phải: phóng to AI cell giữa
    cx, cy, S = 12.95, 3.75, 2.35
    ax.add_patch(RegularPolygon((cx, cy), 6, radius=S, orientation=0, fc=REGION[1], ec=INK, lw=1.8))
    pz = at(ais[1], s, ox, oy)
    ax.plot([pz[0] + 0.35, cx - S * 0.86], [pz[1] + 0.2, cy + S * 0.5], color=LINE, lw=1.4, ls="--")
    ax.plot([pz[0] + 0.35, cx - S * 0.86], [pz[1] - 0.2, cy - S * 0.5], color=LINE, lw=1.4, ls="--")
    ax.text(10.3, 7.55, "Node level in one AI cell: energy", fontsize=18, weight="bold")
    ai = (cx + 0.15, cy - 0.05)
    # ba CGW ở ba cạnh, luồng từ cell kề đi qua CGW, qua node cửa vào, tới AI node
    gates = [(-150, 7.0), (90, 4.0), (-30, 2.5)]
    hot = None
    for ang, f in gates:
        t = math.radians(ang)
        gx, gy = cx + S * 0.80 * math.cos(t), cy + S * 0.80 * math.sin(t)
        ex, ey = cx + S * 1.18 * math.cos(t), cy + S * 1.18 * math.sin(t)
        mx, my = (gx * 0.45 + ai[0] * 0.55), (gy * 0.45 + ai[1] * 0.55) + 0.12
        arrow(ax, (ex, ey), (gx, gy), color=INK, lw=1.0 + 0.9 * f, ms=10 + f)
        ax.plot([gx, mx, ai[0]], [gy, my, ai[1]], color=INK, lw=1.0 + 0.9 * f, solid_capstyle="round", zorder=3)
        ax.plot(gx, gy, marker="s", ms=11, color=INK, zorder=5)
        if hot is None or f > hot[0]:
            hot = (f, mx, my)
        else:
            ax.plot(mx, my, "o", ms=8, color="#8A948F", zorder=5)
    import random
    rnd = random.Random(3)
    for _ in range(14):
        while True:
            x, y = cx + rnd.uniform(-S, S), cy + rnd.uniform(-S, S)
            if abs(y - cy) < S * 0.8 and abs(x - cx) < S * 0.8 - 0.3 * abs(y - cy) / S and math.hypot(x - ai[0], y - ai[1]) > 0.5:
                break
        ax.plot([x, ai[0]], [y, ai[1]], color=INK, lw=0.6, alpha=0.45, zorder=2)
        ax.plot(x, y, "o", ms=7, color="#8A948F", zorder=4)
    ax.plot(hot[1], hot[2], "o", ms=17, color="#C0392B", mec=INK, mew=1.2, zorder=6)
    star(ax, ai, ms=30)
    ax.text(ai[0] + 0.3, ai[1] - 0.75, "AI node (CL)", fontsize=14.5, color=BODY, zorder=7,
            bbox=dict(fc=REGION[1], ec="none", pad=1.5))
    ax.text(10.2, 1.0, "CGW pair: records\nfrom the neighbour cell", fontsize=13.5, color=BODY)
    t = math.radians(-150)
    arrow(ax, (11.2, 1.65), (cx + S * 0.80 * math.cos(t) - 0.05, cy + S * 0.80 * math.sin(t) - 0.18), color=BODY,
          lw=1.4, ms=12)
    ax.text(15.95, 7.0, "most loaded node\n(5) $\\max_v E_v \\leq E_{\\max}$", fontsize=14.5, color="#C0392B",
            ha="right", va="top")
    arrow(ax, (14.6, 6.15), (hot[1] + 0.12, hot[2] + 0.2), color="#C0392B", lw=1.4, ms=12)
    ax.text(12.95, 0.3, "$E_v = Y\\,(e^{tx}N^{tx}_v + e^{rx}N^{rx}_v + e^{\\times}N^{\\times}_v)$", fontsize=15,
            color=INK, ha="center")
    save(fig, "sl-model-aicell.png")


def fig_model_decomp_509():
    """Ba tầng lồng nhau của bài chọn và gán AI cell (mục 505, 509): ngoài thuật toán 2, giữa thuật toán 3, trong khảo sát
    năng lượng; mũi tên trả năng lượng node tốn nhất từ trong ra ngoài."""
    fig, ax = new(16, 6.6)
    box(ax, 0.25, 0.25, 15.5, 6.1, fc="#FBF1EA", ec=ACCENT, lw=2.6, r=0.25)
    box(ax, 5.9, 1.05, 9.55, 4.3, fc="#EEEAF6", ec=STRUCT, lw=2.4, r=0.22)
    box(ax, 10.85, 1.35, 4.3, 2.9, fc="#DCEEF4", ec=RECOG, lw=2.4, r=0.2)
    ax.text(0.6, 5.85, "Outer: how many AI cells, and where  (Alg. 2)", fontsize=19, weight="bold", color=ACCENT,
            va="top")
    for k, t in enumerate(["start from a minimum cover", "(set cover, NP-hard)", "", "same number: swap the",
                           "hot AI cell", "", "budget not met: add one", "AI cell on the hot branch"]):
        ax.text(0.6, 4.75 - 0.42 * k, t, fontsize=15.5, color=BODY, va="top")
    ax.text(6.2, 4.95, "Middle: assign cells to the chosen AI cells  (Alg. 3)", fontsize=17, weight="bold",
            color=STRUCT, va="top")
    for k, t in enumerate(["MILP on (1)-(4):", "min max devices per AI cell,", "then fewest hops", "",
                           "energy-weighted rounds", "bring max energy back"]):
        ax.text(6.2, 4.15 - 0.42 * k, t, fontsize=15.5, color=BODY, va="top")
    ax.text(11.1, 3.95, "Inner: energy of every node", fontsize=16, weight="bold", color=RECOG, va="top")
    ax.text(11.1, 3.5, "(energy survey)", fontsize=15, color=RECOG, va="top")
    for k, t in enumerate(["cell tree in each region", "node paths, ETX", "joules per year"]):
        ax.text(11.1, 2.85 - 0.42 * k, t, fontsize=15.5, color=BODY, va="top")
    arrow(ax, (4.4, 3.2), (5.85, 3.2), color=INK, lw=2.4, ms=20)
    ax.text(5.1, 3.38, "AI cells", fontsize=14, ha="center", color=INK)
    arrow(ax, (9.6, 2.2), (10.8, 2.2), color=INK, lw=2.4, ms=20)
    ax.text(10.2, 2.38, "assignment", fontsize=14, ha="center", color=INK)
    red = "#C0392B"
    ax.plot([13.0, 13.0, 2.4], [1.3, 0.62, 0.62], color=red, lw=2.4)
    arrow(ax, (2.4, 0.62), (2.4, 1.3), color=red, lw=2.4, ms=20)
    ax.text(7.7, 0.74, "max node energy, hot node, hot branch", fontsize=14.5, ha="center", color=red)
    save(fig, "sl-model-decomp.png")


def fig_model_formula_509():
    """Khối công thức của bài chọn và gán AI cell (mục 505, 509): dữ kiện, biến, mục tiêu, ràng buộc (1)-(5), năng lượng
    một node; cột phải là tên ngắn của từng ràng buộc."""
    with plt.rc_context({"mathtext.fontset": "cm"}):
        fig, ax = new(10.6, 6.6)
        box(ax, 0.1, 0.1, 10.4, 6.4, fc=PAPER, ec=LINE, lw=1.6, r=0.2)
        fs = 21
        rows = [
            (6.0, "Given", r"$G=(\mathcal{C},\mathcal{E}),\ d(c,a),\ n_c,\ H=5,\ E_{\max}$", ""),
            (5.35, "Variables", r"$y_a\in\{0,1\},\ \ x_{ca}\in\{0,1\}$", ""),
            (4.7, "Objective", r"$\min\ \sum_a y_a\ ,\ \ \mathrm{then}\ \ \min\ \max_v\ E_v(x)$", ""),
            (3.95, "(1)", r"$\sum_a x_{ca}=1\quad \forall c$", "one AI cell per cell"),
            (3.35, "(2)", r"$x_{ca}\leq y_a,\ \ x_{ca}=0\ \ \mathrm{if}\ \ d(c,a)>H$", "open, within H hops"),
            (2.75, "(3)", r"$x_{aa}=y_a$", "keeps itself"),
            (2.15, "(4)", r"$x_{ca}\leq \sum_{c'\in P_a(c)} x_{c'a},\ \ c\neq a$", "contiguous region"),
            (1.55, "(5)", r"$\max_v\ E_v(x)\leq E_{\max}$", "energy budget"),
        ]
        for y, lab, f, note in rows:
            ax.text(0.45, y, lab, fontsize=17, color=ACCENT, weight="bold", va="center")
            ax.text(2.0, y, f, fontsize=fs, color=INK, va="center")
            if note:
                ax.text(10.1, y, note, fontsize=15.5, color=BODY, va="center", ha="right")
        ax.plot([0.45, 10.1], [4.3, 4.3], color=LINE, lw=1.4)
        ax.plot([0.45, 10.1], [1.15, 1.15], color=LINE, lw=1.4)
        ax.text(0.45, 0.6, r"$E_v(x)=Y\,\left(e^{\mathrm{tx}}N^{\mathrm{tx}}_v+e^{\mathrm{rx}}N^{\mathrm{rx}}_v"
                r"+e^{\times}N^{\times}_v\right)$", fontsize=fs, color=INK, va="center")
        save(fig, "sl-model-formula.png")


NEW503 = [fig_model_formula_509, fig_model_decomp_509,fig_model_aicell_505, fig_problem_tree_504, fig_root_pillars_503, fig_p0_pipeline_503, fig_phase0_layers, fig_phase1_layers, fig_phase2_layers, fig_new_algs]


ALL = [fig_system, fig_phases, fig_root_pillars, fig_handoff, fig_trees, fig_layer_types, fig_p0_l1, fig_p0_l2,
       fig_p0_l3, fig_p1_l1, fig_p1_l3, fig_p2_l1, fig_l1_overview, fig_l2_overview, fig_alg1_flow, fig_contiguity,
       fig_p0_pipeline, fig_crops, fig_spacing, fig_canopy] + SP + RW + NEW503

if __name__ == "__main__":
    only = sys.argv[2:] if len(sys.argv) > 2 else None
    for f in ALL:
        if only is None or f.__name__ in only:
            f()
