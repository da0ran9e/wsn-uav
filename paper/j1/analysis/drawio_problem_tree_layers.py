#!/usr/bin/env python3
"""Problem tree of J1 v2 by phase and layer (chatlog 454, 468) as a diagrams.net file.

Usage: python3 paper/j1/analysis/drawio_problem_tree_layers.py OUT.drawio
Prints a viewer.diagrams.net link with the diagram embedded (#R, compressed).
Levels: root, three phases, layers, sub-problems stacked under their layer. Fill colour marks the layer type, shared across
phases (structure, recognition, transport). Border marks status: green has a result in the repo, blue is being worked on or
has a first version, orange is still to write or missing. Dashed arrows between phases carry what one phase hands the next.
"""
import base64, sys, urllib.parse, zlib
from xml.sax.saxutils import escape

OUT = sys.argv[1]
STRUCT, RECOG, TRANS = ("#e1d5e7", "#f3edf6"), ("#dae8fc", "#eef4fd"), ("#fff2cc", "#fffaeb")
OK, WIP, TODO = "#2e7d32", "#1565c0", "#e65100"

ROOT = ("Tìm và xác nhận người mất tích", "mạng mặt đất là cảm biến, UAV chở truy vấn · mục tiêu: phân vị 90 % của T*")
PHASES = [  # id, title, subtitle, layers
    ("P0", "Pha 0 · chuẩn bị mạng, trước sự cố", "(P0) · không dựa vào đường bay (mục 451)", ["L01", "L02", "L03"]),
    ("P1", "Pha 1 · đưa truy vấn xuống mạng", "(P1), trung tâm · Định lý 1, Định lý 2", ["L11", "L12", "L13"]),
    ("P2", "Pha 2 · xác minh vị trí", "(P2) · để sau (mục 444)", ["L21", "L22"]),
]
LAYERS = {  # id: (title, type, leaves)
    "L01": ("Tổ chức mạng", STRUCT, ["0.1a", "0.1b", "0.1c", "0.1d"]),
    "L02": ("Bố trí nhận dạng", RECOG, ["0.2a", "0.2b", "0.2c"]),
    "L03": ("Vận hành nền", TRANS, ["0.3a", "0.3b", "0.3c", "0.3d"]),
    "L11": ("Nhận dạng", RECOG, ["1.1a", "1.1b", "1.1c"]),
    "L12": ("Đường bay", STRUCT, ["1.2a", "1.2b"]),
    "L13": ("Hợp tác mặt đất", TRANS, ["1.3a", "1.3b", "1.3c"]),
    "L21": ("Suy luận vị trí", RECOG, ["2.1a", "2.1b"]),
    "L22": ("Đường bay xác minh", STRUCT, ["2.2a", "2.2b"]),
}
LEAVES = {  # id: (title, anchor, status)
    "0.1a": ("Miền nhiệm vụ, rải node", "lưu vực con ~25 km²; hai lớp năng lực", OK),
    "0.1b": ("Dựng cấu trúc cell", "phân tán: CL, cặp CGW, bảng định tuyến", WIP),
    "0.1c": ("Chọn CH, chia cụm", "phân tán, cân theo số cell", WIP),
    "0.1d": ("Kênh radio", "tô màu 7 kênh, giãn cách cặp CGW", OK),
    "0.2a": ("Mở AI cell", "phủ tối thiểu (MILP), H chặng cell", WIP),
    "0.2b": ("Gán cell có sức chứa", "GAP; bộ nhớ, tải theo ETX từng cell", WIP),
    "0.2c": ("Ước lượng chi phí về sau", "surrogate; chưa có cho rừng", TODO),
    "0.3a": ("Định tuyến luồng nền", "luồng nhiều hàng, nghẽn nhỏ nhất", TODO),
    "0.3b": ("Lịch truyền", "MAC theo lịch kiểu TSCH", WIP),
    "0.3c": ("Năng lượng, tuổi thọ pin", "máy trạng thái theo bộ phận; wsn-energy", WIP),
    "0.3d": ("Chi phí dựng pha 0", "beacon, báo liên kết, phát vai", TODO),
    "1.1a": ("Truy vấn: thành phần, cỡ, mã", "ảnh hay vector (mở); fountain code", TODO),
    "1.1b": ("Đối sánh tại AI node", "re-ID mở; mô hình điểm binormal", OK),
    "1.1c": ("Báo cáo về trạm", "LoRa, giới hạn chu kỳ phát", OK),
    "1.2a": ("Bản đồ nhận", "Rician, P_c khớp ns-3", OK),
    "1.2b": ("Thứ tự cụm, hình học đường bay", "Dubins TSP-N; CHORD, LM-Tour", OK),
    "1.3a": ("Gán nguồn cho đích", "LP tải lớn nhất", OK),
    "1.3b": ("Lịch chuyển tiếp, năng lượng", "MLBS; Mệnh đề 2; River", OK),
    "1.3c": ("Sửa trực tuyến", "takeover, Mệnh đề 3; vá còn thiếu", OK),
    "2.1a": ("Vị trí hiện tại", "lọc Bayes; tìm mục tiêu di động", TODO),
    "2.1b": ("Kiểm tra không thấy", "cập nhật khi phát hiện sót", TODO),
    "2.2a": ("Xuất phát hay chờ", "dừng tối ưu", TODO),
    "2.2b": ("Thứ tự kiểm tra", "độ trễ nhỏ nhất có trọng số", OK),
}
HANDOFF = [("P0", "P1", "AI cell, CL, CH,<br>cặp CGW, w_a"), ("P1", "P2", "điểm số,<br>lúc báo cáo")]

cells, edges = [], []


def box(cid, x, y, w, h, title, sub, fill, stroke, size=12, bold=True, sw=2):
    val = f"<b>{escape(title)}</b>" if bold else escape(title)
    if sub:
        val += f"<br><font style=\"font-size:{size - 2}px\">{escape(sub)}</font>"
    style = (f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};fontSize={size};arcSize=10;"
             "align=center;verticalAlign=middle;")
    cells.append(f'<mxCell id="{cid}" value="{escape(val, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def edge(a, b, style="", label=""):
    st = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=none;strokeColor=#666666;" + style
    edges.append(f'<mxCell id="e{a}-{b}" value="{escape(label)}" style="{st}" edge="1" parent="1" source="{a}" target="{b}">'
                 '<mxGeometry relative="1" as="geometry"/></mxCell>')


COL, LW, LH, GAP, X0, PG = 250, 230, 62, 14, 20, 130
YR, YP, YL, YF = 20, 150, 290, 380
col, shift = 0, 0
for pid, title, sub, lids in PHASES:
    x_first = X0 + col * COL + shift
    for lid in lids:
        lt, (strong, light), leaves = LAYERS[lid]
        x = X0 + col * COL + shift
        box(lid, x, YL, LW, 50, lt, "", strong, "#666666", size=13)
        edge(pid, lid)
        for i, leaf in enumerate(leaves):
            t, anc, st = LEAVES[leaf]
            box(leaf, x + 20, YF + i * (LH + GAP), LW - 20, LH, f"{leaf} {t}", anc, light, st, size=12)
            edge(lid, leaf, "exitX=0.06;exitY=1;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
        col += 1
    x_last = X0 + (col - 1) * COL + LW + shift
    box(pid, x_first, YP, x_last - x_first, 80, title, sub, "#f5f5f5", "#666666", size=15)
    shift += PG
right = X0 + col * COL - (COL - LW) + shift - PG
box("root", (X0 + right) / 2 - 360, YR, 720, 80, ROOT[0], ROOT[1], "#f8cecc", "#b85450", size=16)
for pid, *_ in PHASES:
    edge("root", pid)
for a, b, lab in HANDOFF:
    edge(a, b, "dashed=1;endArrow=block;endFill=1;strokeColor=#333333;fontSize=11;labelBackgroundColor=#ffffff;"
               "exitX=1;exitY=0.5;entryX=0;entryY=0.5;", lab)

ly = YF + 4 * (LH + GAP) + 30
legend = [("Nền tím: layer cấu trúc", STRUCT[0], "#666666"), ("Nền xanh: layer nhận dạng", RECOG[0], "#666666"),
          ("Nền vàng: layer truyền tải", TRANS[0], "#666666"), ("Viền xanh lá: đã có kết quả", "#ffffff", OK),
          ("Viền xanh dương: đang làm, có bản đầu", "#ffffff", WIP), ("Viền cam: còn phải viết, chưa có", "#ffffff", TODO)]
for i, (t, f, s) in enumerate(legend):
    box(f"lg{i}", X0 + i * 330, ly, 310, 36, t, "", f, s, bold=False, size=12)

xml = ('<mxGraphModel dx="1400" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" '
       f'pageScale="1" pageWidth="{max(right, X0 + 6 * 330) + 40}" pageHeight="{ly + 70}" math="0" shadow="0"><root><mxCell id="0"/>'
       '<mxCell id="1" parent="0"/>' + "".join(edges) + "".join(cells) + "</root></mxGraphModel>")
open(OUT, "w").write(f'<mxfile host="app.diagrams.net"><diagram id="j1-tree-layers" name="J1 cây vấn đề theo layer">{xml}</diagram></mxfile>')
z = zlib.compressobj(9, zlib.DEFLATED, -15)
raw = z.compress(urllib.parse.quote(xml, safe="~()*!.'-_").encode()) + z.flush()
print("boxes", len(cells), "edges", len(edges), "width", right + 40, "height", ly + 70)
print("https://viewer.diagrams.net/?highlight=0000ff&nav=1&title=J1-problem-tree-layers#R" + urllib.parse.quote(base64.b64encode(raw).decode(), safe=""))
