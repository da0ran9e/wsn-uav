---
status: current
updated: 2026-12-05
---
# Chọn CH trên đồ thị cặp CGW, rồi chọn lại AI node (chatlog mục 465)

Mục đích: sửa lỗi chọn CH trước khi sang bước chọn AI node (mục 465). Lỗi cũ là thuật toán chọn CH chia cụm trên lưới cell, nên ở Kẻ Gỗ
100/km² hai cụm đứt trên đồ thị cặp CGW có thật. Sau khi sửa, chạy lại chọn AI node trên các cụm mới. Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md)
mục 8.8, [REVIEW](../../paper/j1/REVIEW-vi.md) mục 3.5.

Container mới (phiên trước đã hết): cài `scipy matplotlib pyyaml pillow` bằng `python3 -m pip` (pip mặc định của máy thuộc Python 3.13),
`git config core.hooksPath tools/hooks`. Thư mục tạm mới: `/tmp/claude-0/s/300327426531/scratchpad/forest/`.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `base.sh`, `base.md` | mã của commit 6f929dbe: chế độ cũ của `forest_map.py` (hộp, miền), 24 bản đồ có ứng viên CH, `p0_place.py`, `p0_cells.py --prior auto`, `p0_ai.py` không và có `--cells` | 211 s | `levels.json` giống từng byte log 1538, 12 tóm tắt `p0_cells.py` giống từng byte log 1538: môi trường mới cho đúng kết quả cũ |
| `check.sh`, `check.md` | sau khi sửa `partition.py`, `p0_cells.py`, `p0_ai.py`: dựng lại mọi bản đồ, chạy lại dựng cell và chọn AI node | 204 s | `forest_map.py` 970 tệp giống từng byte; ở 816 và 400/km² 24 tệp cell, CGW, CH, bảng định tuyến giống từng byte; `p0_ai.py` không `--cells` 156 tệp giống từng byte |
| `result.py`, `result.md` | bảng cụm trước và sau, CH, chọn AI cell ở H = 5 | tức thì | cụm đứt trên đồ thị CGW: 2 → 0 ở Kẻ Gỗ 100/km², 0 ở mọi bản đồ khác; mọi cụm có ⌊n/K⌋ hoặc ⌈n/K⌉ cell, mọi CH là node mạnh trong cụm; AI cell theo cụm ở Kẻ Gỗ 100/km² 17 → 15 |
| `figs.md` | `fig_ch_cgw_1205.py` | 1 s | `paper/j1/figures/n11-ch-cgw.png` và bản `-labelled` |
| `ai_cover.py`, `ai_cover.md` | phủ của AI cell trên đồ thị CGW với cụm mới, H = 3, 5, 8, hai cách gán | 1 s | không cell nào phủ hụt ở cả 12 bản đồ |

Đầu ra không commit (thư mục tạm ở trên): `base-box-*`, `base-dom-*`, `chk-*` (bản đồ dựng lại để so), `pl-*` (24 bản đồ), `cells-base/`
(dựng cell trước khi sửa), `cells-465/` (sau khi sửa, gồm `<map>-clusters.csv`), `ai-base*/`, `ai-465*/`.

Mã sửa: `uav-l2/tools/partition.py` (tham số `cut`), `paper/j1/analysis/p0_cells.py` (bước 6 chọn cụm và CH trên đồ thị cặp CGW, tệp
`<map>-clusters.csv`, kiểm liền cụm trên đồ thị đó), `paper/j1/analysis/p0_ai.py` (`--cells` đọc cụm mới); mã mới
`paper/j1/analysis/fig_ch_cgw_1205.py`. Còn chờ bạn: tầm LoRa từ CH và AI node về trạm gốc, cách đặt camera.
