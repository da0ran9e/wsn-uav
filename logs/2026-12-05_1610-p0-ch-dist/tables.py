"""Chatlog 467 part 2: tables of compare.json and ch/*.json for paper/j1/P0-DEV-vi.md section 8.11. Usage: python3 tables.py > compare_table.md"""
import collections, glob, json, os

import numpy as np

L = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(f"{L}/compare.json"))
rho = lambda m: int(m.split("-")[2])  # noqa: E731


def key(r):
    return f"dist it{r['iters']} sm{r['small']}" if r["algo"] == "dist" else f"central K={r['k_from']}"


g = collections.defaultdict(list)
for r in rows:
    g[(key(r), rho(r["map"]))].append(r)
print("# Chọn CH phân tán và tập trung, 12 bản đồ x 5 seed kênh (trung bình 3 miền x 5 seed mỗi mật độ)\n")
print("| Cách | Mật độ | K | Cụm nhỏ nhất / lớn nhất | CV kích thước | Chặng trung bình tới CH | Chặng xa nhất | Cụm liền | Cell bỏ sót | Bản tin mỗi cell | Khung mỗi node |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for (k, d), v in sorted(g.items(), key=lambda x: (x[0][0], -x[0][1])):
    f = lambda x: np.mean([r[x] for r in v])  # noqa: E731
    print(f"| {k} | {d} | {f('clusters'):.1f} | {f('size_min'):.1f} / {f('size_max'):.1f} | {f('size_cv'):.3f} | {f('hops_mean'):.2f} | "
          f"{max(r['radius_max'] for r in v)} | {sum(r['connected'] for r in v)}/{len(v)} | {sum(r['unassigned'] for r in v)} | " +
          (f"{f('msgs_per_cell'):.1f} | {f('frames_per_node'):.2f} |" if "msgs_per_cell" in v[0] else "- | - |"))
idx = {(r["seed"], r["map"], key(r)): r for r in rows}
print("\n| Mật độ | Chặng tới CH, phân tán / tập trung cùng K: trung bình (nhỏ nhất, lớn nhất) | CV phân tán / tập trung | Chặng xa nhất, chênh trung bình |")
print("|---|---|---|---|")
for d in (816, 400, 200, 100):
    a = np.array([(r["hops_mean"] / c["hops_mean"], r["size_cv"], c["size_cv"], r["radius_max"] - c["radius_max"])
                  for (s, m, k), r in idx.items() if k == "dist it0 sm0.5" and rho(m) == d for c in [idx[(s, m, "central K=dist")]]])
    print(f"| {d} | {a[:, 0].mean():.3f} ({a[:, 0].min():.3f}, {a[:, 0].max():.3f}) | {a[:, 1].mean():.3f} / {a[:, 2].mean():.3f} | {a[:, 3].mean():+.2f} |")
K = ("seed_msgs", "wave_msgs", "gather_msgs", "advert_msgs", "dissolve_msgs", "balance_msgs", "centre_msgs")
R_ = ("seed_rounds", "wave_rounds", "dissolve_rounds", "balance_rounds")
v = collections.defaultdict(list)
for f in glob.glob(f"{L}/ch/*.json"):
    j = json.load(open(f))
    fr = j["frames_per_cell_hop"] / j["nodes"]
    v[rho(j["map"])].append([j["cost"].get(k, 0) * fr for k in K] + [j["cost"].get(k, 0) for k in R_]
                            + [j["cost"]["seeds"], j["cost"].get("dissolved", 0), j["cost"].get("moved_cells", 0) / j["cells"], j["ch_is_cl"] / j["clusters"]])
print("\n| Mật độ | Bầu seed | Sóng lan | Gom mục | Báo kích thước | Cụm nhỏ | Cân bằng | Dời tâm | Tổng khung mỗi node | Vòng: seed, sóng, cụm nhỏ, cân bằng | Seed / cụm nhỏ giải tán | Cell đổi cụm khi cân bằng | CH trùng CL |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for d in (816, 400, 200, 100):
    a = np.mean(v[d], axis=0)
    print(f"| {d} | " + " | ".join(f"{x:.2f}" for x in a[:7]) + f" | {a[:7].sum():.2f} | {a[7]:.1f}, {a[8]:.1f}, {a[9]:.1f}, {a[10]:.1f} | "
          f"{a[11]:.1f} / {a[12]:.1f} | {a[13] * 100:.0f} % | {a[14] * 100:.0f} % |")
