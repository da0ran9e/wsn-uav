"""Chatlog 512: markdown tables for REVIEW mục 4.12 from why_branch.json and compare-final.json (decimal comma)."""
import json

NAME = {"kego": "Kẻ Gỗ", "algonquin": "Algonquin", "bausau": "Bàu Sấu"}
why = json.load(open("why_branch.json"))
res = json.load(open("compare-final.json"))
f = lambda x, n=1: f"{x:.{n}f}".replace(".", ",")  # noqa: E731
maps = [f"pl-{s}-{d}-disc" for s in NAME for d in (100, 200, 400, 816)]
lab = lambda m: f"{NAME[m.split('-')[1]]} {m.split('-')[2]}"  # noqa: E731
print("| Bản đồ | Khoảng lệch tối đa | Độ sâu lớn nhất | Cell thân chính ở dải rộng | Cell vượt trước khi thêm làn | Làn | Nhánh |")
print("|---|---|---|---|---|---|---|")
for m in maps:
    w = why[m]
    print(f"| {lab(m)} | {w['offmax']} | {w['max_depth']} | {w['wide_trunk']} | {w['beyond']} | {w['lanes']} | {len(w['branches'])} |")
print()
print("| Bản đồ | Bản cũ: bay, km (quãng chuyển; quay đầu) | Khép vòng, không có lượt song song | Men biên | Phủ 90 % cell, phút: cũ → mới |")
print("|---|---|---|---|---|")
for m in maps:
    o, n, a = res[m]["old"], res[m]["passes-s2"], res[m]["no-side"]
    cell = lambda r: f"{f(r['total_km'])} ({f(r['transit_km'])}; {r['turnarounds']})"  # noqa: E731
    print(f"| {lab(m)} | {cell(o)} | {cell(a)} | {cell(n)} | {f(o['t90_min'])} → {f(n['t90_min'])} |")
tot = {k: sum(res[m][k]["total_km"] for m in maps) for k in ("old", "no-side", "passes-s2")}
print(f"\ntổng: {tot}, giảm {f(100 * (1 - tot['passes-s2'] / tot['old']))} %")
print()
print("| Bản đồ | Cụm: cũ / mới | Độ lệch cỡ cụm (CV) | Vi phạm còn lại | Tỉ lệ bao lồi nhỏ nhất | Khoảng lệch ngang trung bình, chặng |")
print("|---|---|---|---|---|---|")
for m in maps:
    o, n = res[m]["old"], res[m]["passes-s2"]
    print(f"| {lab(m)} | {o['clusters']} / {n['clusters']} | {f(o['size_cv'], 2)} / {f(n['size_cv'], 2)} | {o['viol_left']} / {n['viol_left']} | "
          f"{f(o['hull_min'], 2)} / {f(n['hull_min'], 2)} | {f(o['offset_mean'], 2)} / {f(n['offset_mean'], 2)} |")
print()
for m in maps:
    n = res[m]["passes-s2"]
    s4 = n["step4"]
    print(lab(m), "wide", [(p["D"], p["rings"]) for p in s4["wide_pieces"]], "peeled", s4["peeled"], "inner", s4["inner_rings"],
          "lanes", s4["lanes"], "legs", n["transit_legs"], "old legs", res[m]["old"]["transit_legs"], "left", n["left"], "old left", res[m]["old"]["left"],
          "entries", n["entries_max"], res[m]["old"]["entries_max"], "secs", n["secs"], res[m]["old"]["secs"])
