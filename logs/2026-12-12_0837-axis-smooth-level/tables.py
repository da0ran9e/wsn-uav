"""Tables of REVIEW mục 4.15 from sweep.json and minpass.json: totals over the 12 maps per variant, and per map for the default and
for smoothing 1.5 with the short passes dropped."""
import collections, json

L = "logs/2026-12-12_0837-axis-smooth-level"
NAMES = {"kego": "Kẻ Gỗ", "algonquin": "Algonquin", "bausau": "Bàu Sấu"}
f = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")  # noqa: E731
HEAD = ("| {} | Bản đồ chạy được | Quãng bay, km | Chuyển, km | Cua gắt | Quay đầu | Cell vượt số chặng | Vi phạm cụm | Lượt ngắn / lượt quay về | "
        "Chỗ uốn | T90 lớn nhất, phút | Chặng 1/4 cuối |")


def totals(r, variants, first):
    out = [HEAD.format(first), "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for v, name in variants:
        ok = [m for m in r if "failed" not in r[m][v]]
        s = lambda k: sum(r[m][v][k] for m in ok)  # noqa: E731
        out.append(f"| {name} | {len(ok)} | {f(s('total_km'), 0)} | {f(s('transit_km'), 0)} | {s('sharp')} | {s('turnarounds')} | "
                   f"{s('beyond')} | {s('viol_left')} | {s('small')} / {s('passes')} | {sum(r[m][v]['step4']['bends'] for m in ok)} | "
                   f"{f(max(r[m][v]['t90_min'] for m in ok))} | {f(s('hops_last') / len(ok), 2)} |")
    return out


sw = json.load(open(f"{L}/sweep.json"))
mp = json.load(open(f"{L}/minpass.json"))
out = totals(sw, [("s1", "1 (mặc định)"), ("s15", "1,5"), ("s2", "2"), ("s25", "2,5"), ("s3", "3")], "Mức làm mịn")
out += [""] + totals(mp, [("s1", "làm mịn 1"), ("s15", "làm mịn 1,5"), ("s1mp", "làm mịn 1, bỏ lượt ngắn"),
                          ("s15mp", "làm mịn 1,5, bỏ lượt ngắn"), ("s2mp", "làm mịn 2, bỏ lượt ngắn")], "Phương án")
out += ["", "| Bản đồ | Quãng bay, km | Lượt ngắn / lượt quay về | Cell vượt số chặng | Vi phạm cụm | Chỗ uốn |", "|---|---|---|---|---|---|"]
for m in mp:
    site, d = m.split("-")[1], m.split("-")[2]
    a, b = mp[m]["s1"], mp[m]["s15mp"]
    out.append(f"| {NAMES[site]} {d} | {f(a['total_km'])} / {f(b['total_km'])} | {a['small']}/{a['passes']} → {b['small']}/{b['passes']} | "
               f"{a['beyond']} / {b['beyond']} | {a['viol_left']} / {b['viol_left']} | {a['step4']['bends']} / {b['step4']['bends']} |")
left = collections.Counter()
for m in mp:
    left.update(mp[m]["s15mp"]["left"])
out += ["", f"Vi phạm cụm của làm mịn 1,5, bỏ lượt ngắn, theo loại: {dict(left)}"]
open(f"{L}/tables.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
