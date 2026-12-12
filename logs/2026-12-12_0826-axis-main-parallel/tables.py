"""Tables of REVIEW mục 4.14 from compare-final.json: totals over the 12 maps per variant, and per map for the new route."""
import json, sys

L = "logs/2026-12-12_0826-axis-main-parallel"
r = json.load(open(f"{L}/compare-final.json"))
NAMES = {"kego": "Kẻ Gỗ", "algonquin": "Algonquin", "bausau": "Bàu Sấu"}
V = [("old", "bản cũ"), ("passes", "men biên (512)"), ("smooth", "biên làm mịn (513)"), ("parallel", "trục chính và dải (514-517)"),
     ("nobend", "như trên, không uốn"), ("flat", "khoảng cách không giảm")]
f = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")  # noqa: E731
out = ["| Phương án | Quãng bay, km | Chuyển, km | Quay đầu | Cua gắt | Cell vượt số chặng | Vi phạm còn lại | T90 lớn nhất, phút | "
       "Chặng: 1/4 đầu / 1/4 cuối |", "|---|---|---|---|---|---|---|---|---|"]
for v, name in V:
    s = lambda k: sum(r[m][v][k] for m in r)  # noqa: E731
    a = lambda k: s(k) / len(r)  # noqa: E731
    out.append(f"| {name} | {f(s('total_km'), 0)} | {f(s('transit_km'), 0)} | {s('turnarounds')} | {s('sharp')} | {s('beyond')} | "
               f"{s('viol_left')} | {f(max(r[m][v]['t90_min'] for m in r))} | {f(a('hops_first'), 2)} / {f(a('hops_last'), 2)} |")
out += ["", "| Bản đồ | Quãng bay, km (513 / mới) | Cua gắt | T90, phút | Lượt quay về | Chỗ uốn | Cell vượt số chặng (không uốn) | "
        "Chặng 1/4 cuối | Vi phạm còn lại |", "|---|---|---|---|---|---|---|---|---|"]
for m in r:
    site, d = m.split("-")[1], m.split("-")[2]
    o, n, nb = r[m]["smooth"], r[m]["parallel"], r[m]["nobend"]
    out.append(f"| {NAMES[site]} {d} | {f(o['total_km'])} / {f(n['total_km'])} | {o['sharp']} / {n['sharp']} | {f(o['t90_min'])} / "
               f"{f(n['t90_min'])} | {n['step4']['secondary']} | {n['step4']['bends']} | {n['beyond']} ({nb['beyond']}) | "
               f"{f(o['hops_last'], 2)} / {f(n['hops_last'], 2)} | {o['viol_left']} / {n['viol_left']} |")
open(f"{L}/tables.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
