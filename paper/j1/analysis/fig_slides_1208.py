"""Sơ đồ và hình cắt cho bộ slide J1 (chatlog mục 492, 494).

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


def arrow(ax, p, q, color=INK, lw=2.2, style="-|>", ms=18, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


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


ALL = [fig_system, fig_phases, fig_root_pillars, fig_handoff, fig_trees, fig_layer_types, fig_p0_l1, fig_p0_l2,
       fig_p0_l3, fig_p1_l1, fig_p1_l3, fig_p2_l1, fig_l1_overview, fig_l2_overview, fig_alg1_flow, fig_contiguity,
       fig_p0_pipeline, fig_crops]

if __name__ == "__main__":
    only = sys.argv[2:] if len(sys.argv) > 2 else None
    for f in ALL:
        if only is None or f.__name__ in only:
            f()
