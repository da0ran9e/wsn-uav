---
status: current
updated: 2026-12-04
---
# Cải tiến nhẹ thuật toán dựng cell và chọn CH (chatlog mục 463)

Mục đích: cải tiến nhẹ hai thuật toán của bước rải mạng (ước lượng liên kết có tiên nghiệm từ mô hình kênh, phát lại bản tin theo vùng phủ,
tính bản tin hàng xóm vào chi phí chào, gộp CH với CL ở cell tâm, nâng cụm nhỏ), kiểm và đo lại trên 12 bản đồ gần đều. Báo cáo:
[P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.6 (mô tả hiện hành) và 8.7 (thay đổi, bảng đánh giá, hình 15–16).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `same_p0.sh`, `same_p0.md` | `p0_cells.py` mới với `--prior 0 --flood all` trên bản đồ của mục 462, so với đầu ra cũ | 35 s | cặp CGW trùng từng byte; CL và bảng định tuyến trùng ở mọi cell không phải cell tâm; CL đổi ở 5–13 trên 13–15 cell tâm (gộp CH với CL) |
| `regress.md` | `regress.sh` của [log 1105](../2026-12-04_1105-deploy-new/README.md): chế độ cũ của `forest_map.py` và `partition.py` | 11 s | ba bản đồ hộp và ba bản đồ miền giống từng byte |
| `before.md5`, `levels.sh`, `levels.md` | dựng lại 24 bản đồ có ứng viên CH (thêm bước nâng cụm), rồi `p0_place.py` | 56 s | 20 trên 24 tệp `clusters.csv`, `ch.csv` của 12 bản đồ gần đều đổi; `levels.json` giống từng byte bản của mục 462 (kiểm mesh không phụ thuộc cụm) |
| `ch_check.py`, `ch_check.md` | chạy lại chọn CH trên 12 bản đồ gần đều | 2 s | mọi cụm có ⌊n/K⌋ hoặc ⌈n/K⌉ cell; dừng sau 3–10 vòng; khớp tệp |
| `cells.sh`, `cells.md` | `p0_cells.py` với tiên nghiệm cố định 0, 4, 8 beacon, phát lại theo vùng phủ | 105 s | tóm tắt ở `cells/prior{0,4,8}-*.json` |
| `cells_auto.sh`, `cells_auto.md` | `p0_cells.py --prior auto` (mặc định) | 36 s | tóm tắt ở `cells/priorauto-*.json` |
| `compare.py`, `compare.md` | bảng so sánh bốn cách đặt tiên nghiệm trên 12 bản đồ | tức thì | tiên nghiệm theo shadowing tốt nhất hoặc gần tốt nhất ở cả bốn mật độ; trọng số 8 cố định làm hỏng ở 100/km² |
| `table.py`, `table.md` | các dòng bảng của P0-DEV mục 8.7 và các phép kiểm | tức thì | CH luôn trong cụm, cụm liền, bản tin tới đủ mọi node, không node nào mất đường tới CL hay CGW |
| `figs.md` | `fig_improve_1204.py`: hình n9 (chọn CH sau bước nâng cụm), n10 (tiên nghiệm, phát lại theo vùng phủ) | 1 s | `paper/j1/figures/n9-ch-lift*.png`, `n10-prior-flood*.png` |

Kết quả chính (khoảng qua ba miền):

- Sai số tương đối p90 của ETX ước lượng: 0,28 → 0,17 ở 816/km², 0,38–0,39 → 0,26 ở 400, 0,49 → 0,37–0,38 ở 200, 0,54–0,56 → 0,48 ở 100.
- Chi phí gom thật của CL so với node tốt nhất (tỉ số trung vị) gần như không đổi, 1,04–1,09, vì dung sai 10 % lớn hơn sai số ước lượng.
- Ở cell tâm, CH kiêm CL có chi phí gom cao hơn node tốt nhất 7–27 % ở trung vị (p90 tới 54 %).
- Số khung mỗi node khi dựng cell: 36–38 → 19–20 ở 816/km², 30 → 22–23 ở 400, 29–30 → 27–28 ở 200, 31–33 → 30–32 ở 100.
- Kích thước cụm: ví dụ Bàu Sấu 816/km² 62–69 → 68–69 cell, Kẻ Gỗ 100/km² 6–9 → 8–9.

Trục trặc đã gặp: lần thử đầu của phát lại theo vùng phủ cho node chỉ dựa vào bản tin hàng xóm của bên gửi, thiếu node ở cả 12 bản đồ (bản
tin đó chỉ cho một chiều của liên kết); đã sửa để node dùng thêm bản tin của chính láng giềng. Lần chạy đó bị `cells.md` của lần sau ghi đè.

Mã sửa: `paper/j1/analysis/p0_cells.py`, `uav-l2/tools/partition.py`; mã mới: `paper/j1/analysis/fig_improve_1204.py`. Dữ liệu không commit
(trong `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/`): bản đồ `pl-*`, đầu ra dựng cell
`cells-prior{0,4,8,auto}/` (mỗi thư mục khoảng 30 MB; `cells-priorauto/` là bản mặc định), `cells-same/` của bước đầu. Thư mục `cells/` ở đó
vẫn là đầu ra của mục 462 trên bản đồ cũ, không dùng chung với bản đồ đã dựng lại.

Còn dang dở: chọn AI node, lịch và năng lượng chưa chuyển sang vai mới; LoRa từ CH về trạm gốc vẫn chờ bạn chọn.
