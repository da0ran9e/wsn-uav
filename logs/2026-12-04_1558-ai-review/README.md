---
status: current
updated: 2026-12-04
---
# Kiểm phần chọn AI node trên cấu trúc cell mới (chatlog mục 463)

Mục đích: chạy `p0_ai.py` (chatlog mục 450) nguyên trạng trên 12 bản đồ gần đều của mục 459–463 và đo các giả định của nó so với cấu trúc
cell mới: đồ thị cell, hằng số tải, vai trong AI cell. Báo cáo: [REVIEW](../../paper/j1/REVIEW-vi.md) mục 3.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `ai.sh`, `ai.md` | `p0_ai.py` trên 12 bản đồ, H = 3, 4, 5, 6, 8, 10, ba bản đồ chạy song song | 41 s | mọi bài MILP tối ưu; H = 5 gán cả vùng: 15–19 AI cell ở 816/km², 9–12 ở 400, 5–7 ở 200, 3–4 ở 100 |
| `ai_check.py`, `ai_check.md` | so với đầu ra `p0_cells.py --prior auto` (cặp CGW, bảng định tuyến, CH) | 19 s | cặp cell kề thiếu CGW: 0 ở 816 và 400/km², 0–4 ở 200, 0–13 ở 100; trên đồ thị CGW có thật, H = 5 phủ hụt 1 cell ở Kẻ Gỗ 100 và 7 cell ở Algonquin 100; ETX trong cell 1,2–1,4 ở 816/km², 2,0–2,6 ở 100/km² so với hằng số 1,5 và 1,7; AI cell trùng cell tâm 0–2 (cả vùng), 2–12 (theo cụm) |
| `figs.md` | `fig_ai_review_1204.py` | 2 s | `paper/j1/figures/a1-ai-check.png` và bản `-labelled` |

Đầu vào: bản đồ `pl-*-disc` và đầu ra `cells-priorauto/` của [log 1538](../2026-12-04_1538-algo-improve/README.md), trong
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/`. Đầu ra không commit: `forest/ai463/`
(bảng `p0ai-<map>.csv`, danh sách AI cell `ai-<map>-<cách>-H<H>.csv`).

Còn dang dở: năm điểm ở REVIEW mục 3.3 chờ bạn quyết (chọn AI cell lúc nào và trên đồ thị nào, vai khi AI cell trùng cell tâm, hằng số tải,
nghĩa của H, vị trí AI node trong cell). `p0_ai.py` chưa sửa.
