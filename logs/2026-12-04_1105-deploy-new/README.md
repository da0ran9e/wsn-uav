---
status: current
updated: 2026-12-04
---
# Rải mạng và dựng cell theo mục 459–460

Mục đích: làm lại bước rải node theo thiết kế của bạn (mục 459) và ba lựa chọn (mục 460): rải giãn cách gần đều ở nhiều mức mật độ mà
mesh không vỡ, hai lớp năng lực, node tự biết cell, dựng CL, CGW và bảng định tuyến bằng thuật toán phân tán, trạm gốc chọn CH trong
tập node mạnh với số cell mỗi cụm gần bằng nhau. Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 8.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `regress.sh`, `regress.md` | dựng lại ba bản đồ hộp và ba bản đồ miền bằng chế độ cũ sau khi sửa `forest_map.py`, `partition.py` | 21 s | 31 tệp mỗi bản đồ giống từng byte |
| `levels.sh`, `levels.md` | bốn mức mật độ × hai cách rải × ba khu (`forest_map.py --place uniform/disc --strong 0.05`), rồi `p0_place.py` | 41 s | rải gần đều chưa có bước vá vẫn còn vài chỗ vỡ, phần lớn do nước hay khe hơi quá 106 m |
| `scratch-fail.py` | xem chỗ vỡ của rải gần đều (chạy tay trong scratchpad) | vài giây | khe 107–200 m; đồ thị cell qua cặp có liên kết vẫn liền |
| `levels2.md` | chạy lại sau khi thêm bước vá và sửa tiêu chí mesh nguyên (đồ thị cell liền thay cho mọi cặp kề có liên kết) | 59 s | gần đều: mesh nguyên ở cả 12 bản đồ; ngẫu nhiên đều: chỉ nguyên ở 816/km² với Kẻ Gỗ và Bàu Sấu; `levels.json` |
| `cells.sh`, `cells.md` | `p0_cells.py` trên 12 bản đồ gần đều | 34 s | không cell nào bị chia; CGW dài trung vị khoảng 117 m vì hoà được tách theo năng lực |
| `cells2.md` | chạy lại, CGW hoà thì lấy liên kết ngắn hơn | 35 s | CGW dài trung vị 29 m ở 816/km²; tóm tắt mỗi bản đồ ở `cells/` |
| `figs.md`, `figs2.md` | `fig_deploy_1204.py` (lần hai đổi màu cell không có ứng viên ở hình n8 để khỏi lẫn với hồ) | 2 s | hình n5–n8 |

Mã mới hoặc sửa: `uav-l2/tools/forest_map.py` (`--place disc`, `--kappa`, `--strong`, `--clusters`, bước vá), `uav-l2/tools/partition.py`
(tâm cụm chỉ ở cell có ứng viên), `paper/j1/analysis/p0_place.py`, `paper/j1/analysis/p0_cells.py`, `paper/j1/analysis/fig_deploy_1204.py`.

Dữ liệu không commit (dựng lại được từ mask, miền, seed): bản đồ `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/pl-<khu>-<mật độ>-<cách rải>/`,
đầu ra dựng cell (3,7 MB) `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/cells/`.

Kết quả chính: rải gần đều có vá giữ mesh nguyên ở 816, 400, 200 node/km² với 0–9 node chuyển tiếp, ở 100/km² phải thêm khoảng 11 %; dựng
cell phân tán cho mọi cell một CL, đủ CGW trừ cặp cách nước, đường tới CL tối đa 2 chặng (3 ở 100/km²), khoảng 28–35 khung mỗi node; trạm
gốc chọn 13 CH đều là node mạnh, số cell mỗi cụm 67–69 ở Kẻ Gỗ. Còn dở: ngưỡng "gần giữa" của CL khá rộng, CH chưa ép trùng CL, các bước
sau (AI node, lịch, năng lượng) chưa chuyển sang vai mới, LoRa từ CH về trạm gốc chờ bạn chọn.
