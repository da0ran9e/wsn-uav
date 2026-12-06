"""Chatlog 473: tables of compare.json for paper/j1/P0-DEV-vi.md section 9. Usage: python3 tables.py > compare_table.md"""
import collections, json, os

import numpy as np

L = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(f"{L}/compare.json"))
rho = lambda m: int(m.split("-")[2])  # noqa: E731
g = collections.defaultdict(list)
for r in rows:
    g[(r["set"], r["assign"], r["routes"], rho(r["map"]))].append(r)
order = [("old", "nearest", "straight"), ("old", "nearest", "even"), ("old", "balanced", "even"), ("old", "cost", "even"),
         ("new", "nearest", "even"), ("new", "balanced", "even"), ("new", "cost", "even")]
print("# Layer 2: bộ AI cell cũ (p0_ai.py) và mới (p0_aicells.py), ba cách gán, 12 bản đồ x 5 seed, H = 5, rho = 5\n")
print("| Bộ AI cell | Gán | Đường | Mật độ | Tải lớn nhất / trung bình | Chặng trung bình | Cell cách đúng H | Vùng đứt | Lần truyền mỗi khung | Bận kênh lớn nhất (%) | Node chuyển tiếp nóng nhất (kJ/năm) | AI node nặng nhất (kJ/năm) | Node nặng nhất (kJ/năm) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for k3 in order:
    for d in (816, 400, 200, 100):
        v = g[k3 + (d,)]
        f = lambda x: np.mean([r[x] for r in v])  # noqa: E731
        print(f"| {k3[0]} | {k3[1]} | {k3[2]} | {d} | {f('ratio'):.3f} (max {max(r['ratio'] for r in v):.3f}) | {f('hops_mean'):.2f} | "
              f"{f('at_H'):.0f} | {sum(r['split'] for r in v)} | {f('attempts_per_frame'):.2f} | {100 * f('busy_max'):.2f} | "
              f"{f('relay_max_J') / 1000:.1f} (max {max(r['relay_max_J'] for r in v) / 1000:.1f}) | {f('ai_max_J') / 1000:.1f} (max {max(r['ai_max_J'] for r in v) / 1000:.1f}) | "
              f"{f('peak_J') / 1000:.1f} (max {max(r['peak_J'] for r in v) / 1000:.1f}) |")
print("\n| Bộ AI cell | Mật độ | AI cell | Cận cân tải / trung bình | Mất cặp CGW tệ nhất: cell ra ngoài H | Mất AI node tệ nhất: cell ra ngoài H | AI cell trùng cell tâm | Thời gian chọn (s) |")
print("|---|---|---|---|---|---|---|---|")
for s in ("old", "new"):
    for d in (816, 400, 200, 100):
        v = g[(s, "nearest", "even", d)]
        print(f"| {s} | {d} | {np.mean([r['ai'] for r in v]):.1f} | {np.mean([r['bound'] / r['mean_load'] for r in v]):.3f} | "
              f"{np.mean([r['worst_cgw_loss'] for r in v]):.1f} (max {max(r['worst_cgw_loss'] for r in v)}) | "
              f"{np.mean([r['worst_ai_loss'] for r in v]):.1f} (max {max(r['worst_ai_loss'] for r in v)}) | {sum(r['ai_on_ch'] for r in v)} | " +
              (f"{np.mean([r['choose_s'] for r in v]):.1f} (max {max(r['choose_s'] for r in v):.1f})" if s == "new" else "-") + " |")
idx = {(r["seed"], r["map"], r["set"], r["assign"], r["routes"]): r for r in rows}
print("\n| Mật độ | Mới (cân theo chi phí) / cũ (p0_ai.py): tải lớn nhất | Node chuyển tiếp nóng nhất | AI node nặng nhất | Node nặng nhất | Chặng trung bình | Lần truyền mỗi khung | Thời gian gán (s) |")
print("|---|---|---|---|---|---|---|---|")
for d in (816, 400, 200, 100):
    a, t = [], []
    for (sd, m, s, asg, rt), r in idx.items():
        if (s, asg, rt) == ("new", "cost", "even") and rho(m) == d:
            o = idx[(sd, m, "old", "nearest", "straight")]
            a.append([r[k] / o[k] for k in ("max_load", "relay_max_J", "ai_max_J", "peak_J", "hops_mean", "attempts_per_frame")])
            t.append(r["assign_s"])
    a = np.array(a)
    print(f"| {d} | " + " | ".join(f"{a[:, k].mean():.3f} ({a[:, k].min():.3f}–{a[:, k].max():.3f})" for k in range(6)) + f" | {np.mean(t):.1f} (max {max(t):.1f}) |")
kept = collections.Counter(r["kept_round"] for r in rows if r["assign"] == "cost" and r["set"] == "new")
print("\nVòng được giữ ở bước 4 (bộ mới):", dict(sorted(kept.items())))
