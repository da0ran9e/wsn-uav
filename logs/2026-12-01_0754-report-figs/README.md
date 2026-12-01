---
status: history
updated: 2026-12-01
---
# Hình cho báo cáo 30/11–01/12 (chatlog mục 449)

Mục đích: vẽ mỗi bước của các việc từ mục 441 tới 449 một hình cho [báo cáo](../../paper/j1/REPORT-2026-12-01-vi.md).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `figs.md` | `python3 paper/j1/analysis/fig_report_1201.py SCRATCHPAD` (chạy bốn lần khi chỉnh bố cục, file giữ lần cuối) | dưới 10 s mỗi lần | 17 hình, mỗi hình hai bản, `paper/j1/figures/rp1201-*.png` (34 tệp, 3,6 MB) |

Đầu vào: bảng trong các log đã commit (`2026-11-30_1235-p0-mech/probe.md`, `wake.md`, `aisites.md`; `2026-11-30_1530-forest-maps/flags.md`
chép số vào script), `paper/j1/maps-forest/<khu>/stats.json` và `mask.npz`, công thức của `uav-l2/tools/g2g_forest.py`, và dữ liệu chạy
trong scratchpad `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/` (`k9/S0REG/r100-k8-s1` cho M4,
`forest/p0b-<khu>` và `forest/ccb-<khu>-h<H>` cho bản đồ rừng và AI cell). Hình 2 (lỗi lr-wpan) là dòng thời gian minh hoạ, không phải
số đo.

Số in ra khi chạy: M4 có 2 200 node gateway, trung vị 0,176, p90 0,415, lớn nhất 0,795 (khớp `extra.md`); mức phủ tối đa khi mọi cell
trời thoáng có AI node, sau khi sửa quy tắc trời thoáng: Kẻ Gỗ 156 cell, 3 cụm không có ứng viên, H = 5 theo cụm / toàn vùng 71,3 % / 77,6 %,
toàn vùng H = 8 / 10 88,7 % / 93,1 %; Algonquin 60 cell, 2 cụm, 75,9 % / 90,2 %, 99,9 % / 100 %; Bàu Sấu 170 cell, 6 cụm, 49,9 % / 58,3 %,
71,1 % / 78,4 %.

Khi soát số để viết báo cáo, sửa hai chỗ tài liệu: bảng mục 4 của `paper/j1/P0-MODEL-vi.md` còn số Algonquin trước khi sửa quy tắc trời
thoáng; câu năng lượng của AI node ở P0-MODEL mục 5 và README của `2026-12-01_0738-p0b-forest` không nói 5 kJ và 25 kJ là riêng phần thu.

Còn dở: không.
