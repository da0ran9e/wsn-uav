#!/usr/bin/env python3
"""Problem tree of J1 v2 (paper/j1/PROBLEM-TREE-vi.md) as a diagrams.net file.

Usage: python3 paper/j1/analysis/drawio_problem_tree.py OUT.drawio
Prints a viewer.diagrams.net link that embeds the diagram (#R, compressed) for sharing.
Levels: root, three pillars, intermediate problems, sub-problems. Fill colour of a sub-problem marks the cross-cutting
technique (prediction, routing of a mobile agent, scheduling on shared media); border marks status (green: result in the
repo, orange: still to write or missing).
"""
import base64, sys, urllib.parse, zlib
from xml.sax.saxutils import escape

OUT = sys.argv[1]
W, H, GAP = 170, 78, 18
PRED, ROUTE, SCHED, PLAIN = "#dae8fc", "#d5e8d4", "#fff2cc", "#ffffff"
OK, TODO = "#2e7d32", "#e65100"

ROOT = ("Tìm và xác nhận người mất tích", "mạng mặt đất là cảm biến, UAV chở truy vấn; mục tiêu: phân vị 90 % của T*")
PILLARS = [  # id, title, anchor, intermediate ids
    ("V1", "V1 Bố trí điểm xử lý", "(P0), trước sự cố · SSCFLP", ["M1", "M2"]),
    ("V2", "V2 Phân phối dữ liệu từ nguồn di động", "(P1), trung tâm · Định lý 1 (NP-khó), Định lý 2 (chặn phủ)", ["M3", "M4", "M5"]),
    ("V3", "V3 Tìm kiếm theo thông tin đến dần", "(P2), sau báo cáo · Trummel–Weisinger 1986", ["M6", "M7"]),
]
MIDS = {
    "M1": ("Thiết kế cấu trúc phục vụ", ["1a", "1b", "1c"]),
    "M2": ("Đánh giá cấu trúc", ["1d"]),
    "M3": ("Dự báo tiếp xúc", ["2a"]),
    "M4": ("Lập kế hoạch ngoại tuyến", ["2b", "2c", "2d"]),
    "M5": ("Thích nghi trực tuyến", ["2e"]),
    "M6": ("Suy luận vị trí", ["3a", "3d"]),
    "M7": ("Ra quyết định", ["3b", "3c"]),
}
LEAVES = {  # title, anchor, fill, status
    "1a": ("1a Mở điểm xử lý", "phủ tập, p-center", PLAIN, TODO),
    "1b": ("1b Gán nút có sức chứa", "GAP (Shmoys–Tardos)", PLAIN, TODO),
    "1c": ("1c Định tuyến luồng nền", "luồng nhiều hàng, nghẽn nhỏ nhất", SCHED, TODO),
    "1d": ("1d Ước lượng chi phí về sau", "surrogate River (K9)", PRED, OK),
    "2a": ("2a Bản đồ nhận", "Rician, P_c khớp ns-3", PRED, OK),
    "2b": ("2b Đường bay", "Dubins TSP-N; CHORD, LM-Tour", ROUTE, OK),
    "2c": ("2c Gán nguồn cho đích", "LP tải lớn nhất", PLAIN, OK),
    "2d": ("2d Lịch chuyển tiếp", "MLBS; Mệnh đề 2 (chặn một radio)", SCHED, OK),
    "2e": ("2e Sửa trực tuyến", "takeover; Mệnh đề 3", PLAIN, OK),
    "3a": ("3a Suy ra vị trí hiện tại", "lọc Bayes; Stone, Brown", PRED, TODO),
    "3d": ("3d Kiểm tra không thấy", "cập nhật khi phát hiện sót", PRED, TODO),
    "3b": ("3b Xuất phát hay chờ", "dừng tối ưu", PLAIN, TODO),
    "3c": ("3c Thứ tự kiểm tra", "độ trễ nhỏ nhất có trọng số (Sitters)", ROUTE, OK),
}

cells, edges, pos = [], [], {}


def box(cid, x, y, w, h, title, sub, fill, stroke, bold=True, size=12):
    val = f"<b>{escape(title)}</b>" if bold else escape(title)
    if sub:
        val += f"<br><font style=\"font-size:{size - 2}px\">{escape(sub)}</font>"
    style = (f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=2;fontSize={size};"
             "arcSize=12;")
    cells.append(f'<mxCell id="{cid}" value="{escape(val, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    pos[cid] = (x, y, w, h)


def edge(a, b):
    eid = f"e{a}-{b}"
    edges.append(f'<mxCell id="{eid}" style="edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=none;strokeColor=#666666;" '
                 f'edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>')


# leaves left to right, in pillar order
order = [l for _, _, _, mids in PILLARS for m in mids for l in MIDS[m][1]]
Y = {"root": 20, "pillar": 150, "mid": 300, "leaf": 430}
for i, l in enumerate(order):
    t, sub, fill, st = LEAVES[l]
    box(l, 20 + i * (W + GAP), Y["leaf"], W, H, t, sub, fill, st, size=12)
centre = lambda ids: (min(pos[i][0] for i in ids) + max(pos[i][0] + pos[i][2] for i in ids)) / 2
for m, (t, ls) in MIDS.items():
    w = max(W, len(ls) * (W + GAP) - GAP - 40)
    box(m, centre(ls) - w / 2, Y["mid"], w, 50, t, "", "#f5f5f5", "#666666", size=12)
    for l in ls: edge(m, l)
for pid, t, sub, mids in PILLARS:
    ls = [l for m in mids for l in MIDS[m][1]]
    w = len(ls) * (W + GAP) - GAP - 60
    box(pid, centre(ls) - w / 2, Y["pillar"], w, 80, t, sub, "#e1d5e7", "#9673a6", size=14)
    for m in mids: edge(pid, m)
right = 20 + len(order) * (W + GAP) - GAP
box("root", (20 + right) / 2 - 330, Y["root"], 660, 80, ROOT[0], ROOT[1], "#f8cecc", "#b85450", size=16)
for pid, *_ in PILLARS: edge("root", pid)

# legend
ly = Y["leaf"] + H + 50
legend = [("Màu nền: dự báo kết quả của một quyết định", PRED, "#666666"), ("Màu nền: định tuyến tác tử di động theo độ trễ", ROUTE, "#666666"),
          ("Màu nền: lập lịch truyền trên kênh dùng chung", SCHED, "#666666"), ("Viền xanh: đã có kết quả trong repo", PLAIN, OK),
          ("Viền cam: còn phải viết hoặc chưa có", PLAIN, TODO)]
for i, (t, f, s) in enumerate(legend):
    box(f"lg{i}", 20 + i * 330, ly, 310, 40, t, "", f, s, bold=False, size=12)

xml = ('<mxGraphModel dx="1400" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
       f'pageScale="1" pageWidth="{right + 40}" pageHeight="{ly + 80}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
       + "".join(edges) + "".join(cells) + "</root></mxGraphModel>")
doc = f'<mxfile host="app.diagrams.net"><diagram id="j1-tree" name="J1 cây vấn đề">{xml}</diagram></mxfile>'
open(OUT, "w").write(doc)
# viewer link with the diagram embedded: #R + base64(deflateRaw(encodeURIComponent(xml)))
z = zlib.compressobj(9, zlib.DEFLATED, -15)
raw = z.compress(urllib.parse.quote(xml, safe="~()*!.'-_").encode()) + z.flush()
print("cells", len(cells), "edges", len(edges), "width", right + 40)
print("https://viewer.diagrams.net/?highlight=0000ff&nav=1&title=J1-problem-tree#R" + urllib.parse.quote(base64.b64encode(raw).decode(), safe=""))
