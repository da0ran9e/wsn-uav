"""Chatlog 513: tables for REVIEW mục 4.13 from compare-final.json (decimal comma)."""
import json

NAME = {"kego": "Kẻ Gỗ", "algonquin": "Algonquin", "bausau": "Bàu Sấu"}
res = json.load(open("compare-final.json"))
f = lambda x, n=1: f"{x:.{n}f}".replace(".", ",")  # noqa: E731
maps = [f"pl-{s}-{d}-disc" for s in NAME for d in (100, 200, 400, 816)]
lab = lambda m: f"{NAME[m.split('-')[1]]} {m.split('-')[2]}"  # noqa: E731
V = ["old", "passes", "smooth", "smooth-tol1", "smooth-s1.5"]
print("| Bản đồ | Quãng bay, km: cũ / men biên / làm mịn / dung sai 1 | Chỗ cua gắt: cũ / men biên / làm mịn / dung sai 1 | Phủ 90 % cell, phút: men biên / làm mịn | Cell vượt khoảng lệch (dung sai 1) |")
print("|---|---|---|---|---|")
for m in maps:
    r = res[m]
    print(f"| {lab(m)} | {' / '.join(f(r[v]['total_km']) for v in V[:4])} | {' / '.join(str(r[v]['sharp']) for v in V[:4])} | "
          f"{f(r['passes']['t90_min'])} / {f(r['smooth']['t90_min'])} | {r['smooth-tol1']['beyond']} |")
print()
for v in V:
    tot = sum(res[m][v]["total_km"] for m in maps)
    sharp = sum(res[m][v]["sharp"] for m in maps)
    rev = sum(res[m][v]["turnarounds"] for m in maps)
    beyond = sum(res[m][v]["beyond"] for m in maps)
    viol = sum(res[m][v]["viol_left"] for m in maps)
    t90 = max(res[m][v]["t90_min"] for m in maps)
    turn = sum(res[m][v]["turn_deg_per_km"] for m in maps) / len(maps)
    ent = sum(res[m][v]["entries_max"] > 1 for m in maps)
    cv = max(res[m][v]["size_cv"] for m in maps)
    hull = min(res[m][v]["hull_min"] for m in maps)
    print(f"{v:12s} total {tot:6.1f} km sharp {sharp:4d} turnarounds {rev:3d} turn/km(mean) {turn:5.1f} beyond {beyond:3d} viol {viol:3d} "
          f"t90max {t90:4.1f} maps-with-cluster-entered-twice {ent} cvmax {cv:.2f} hullmin {hull:.2f}")
print()
print("| Bản đồ | Cụm: men biên / làm mịn | CV | Vi phạm còn lại | Tỉ lệ bao lồi nhỏ nhất | Làn | Dải rộng (vòng) |")
print("|---|---|---|---|---|---|---|")
for m in maps:
    p, s = res[m]["passes"], res[m]["smooth"]
    s4 = s["step4"]
    print(f"| {lab(m)} | {p['clusters']} / {s['clusters']} | {f(p['size_cv'], 2)} / {f(s['size_cv'], 2)} | {p['viol_left']} / {s['viol_left']} | "
          f"{f(p['hull_min'], 2)} / {f(s['hull_min'], 2)} | {s4['lanes']} | {len(s4['wide_pieces'])} ({sum(len(w['rings']) for w in s4['wide_pieces'])}) |")
print()
for m in maps:
    s = res[m]["smooth"]
    print(lab(m), "left", s["left"], "entries", s["entries_max"], "beyond_before", s["step4"]["beyond_before"], "outside", s["step4"]["outside_smoothed"],
          "secs", s["secs"], "U", s["turnarounds"], "transit", s["transit_km"])
