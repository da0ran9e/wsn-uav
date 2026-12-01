---
status: history
updated: 2026-12-01
---
# Pha 0 với AI node loại b và chọn H (chatlog mục 449)

Mục đích: theo mục 449, AI node là loại b (chạy pin, chip AI tiết kiệm bậc MCU, đặt được ở mọi cell); H là tham số tự chỉnh. Chạy lại
pha 0 trên ba bản đồ rừng sau khi sửa quy tắc trời thoáng của `forest_map.py` (đầm lầy OSM dưới tán cây không còn tính là trời thoáng,
khớp quy tắc lỗ).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `kego.md`, `algonquin.md`, `bausau.md` | `run.sh SITE BOX`: `mission.py --forest ... --phase0`, rồi `cc_select.py` mọi cell với H = 3, 4, 5, 6, 8, 10 (ρ = 1, φ = 0,1), và bản chỉ cell trời thoáng (H = 5) | 294–303 s mỗi khu, chạy song song | xem bảng |
| `load.md` | `load.py`: tải môi trường bận nhất và năng lượng một năm của node gánh nó | 1 s | xem bảng |

Số AI cell theo H (mọi cell đều đặt được AI node, phủ 100 %):

| Khu | H = 3 | 4 | 5 | 6 | 8 | 10 |
|---|---|---|---|---|---|---|
| Kẻ Gỗ | 57 | 39 | 32 | 22 | 14 | 13 |
| Algonquin | 63 | 47 | 30 | 22 | 15 | 13 |
| Bàu Sấu | 54 | 39 | 26 | 16 | 13 | 13 |

Môi trường bận nhất ở ρ = 1 người/giờ mỗi camera chiếm 0,25–0,39 % thời gian kênh với H = 3–4 và 0,70–0,76 % từ H = 5 (đạt trần vì mỗi
cụm còn 1–2 AI cell, mọi bản ghi của cụm dồn về đó). Chọn H = 6: ít hơn H = 5 khoảng 30–40 % AI cell mà tải đỉnh gần như không đổi;
H = 8 chỉ còn một AI cell mỗi cụm, không còn dự phòng. Riêng phần thu, AI node nhận toàn bộ luồng của môi trường bận nhất tốn tối đa khoảng
5 kJ một năm ở ρ = 1 và 25 kJ ở ρ = 5 (cả thời gian bận ở dòng thu 6,9 mA); cột cuối của `load.md` là node chuyển tiếp vừa thu vừa phát
cả luồng đó, khoảng 10 kJ và 52 kJ (một bộ 2 pin AA lithium khoảng 30–38 kJ), nên H cần xem lại khi có mô hình năng lượng và số ρ cho
rừng. (Câu này sửa ngày 01/12 khi viết báo cáo: bản đầu ghi 5 kJ và 25 kJ mà không nói là riêng phần thu, lệch với cột cuối của bảng.)

Bản chỉ cell trời thoáng sau khi sửa quy tắc: phủ chặng theo cụm 69 % (Kẻ Gỗ), 73 % (Algonquin, trước khi sửa 92 %: phần lớn đầm lầy OSM
ở đây có cây theo WorldCover), 49 % (Bàu Sấu).

Dữ liệu (không commit): `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0b-<khu>/`,
`.../forest/ccb-<khu>-h<H>/`, `.../forest/ccb-<khu>-sun/`.

Còn dở: thời gian T1 của bảng cc dùng surrogate River khớp trên bản đồ phố; mô hình năng lượng pha 0; gán toàn vùng trong `cc_select.py`
(không cần với loại b vì mọi cụm đều có ứng viên).

Ghi chú sau (mục 450): từ 01/12 chiều, `mission.py --phase0` không lập tour; lệnh trong `run.sh` ở đây ứng với `--k9select`. Câu "không cần
gán toàn vùng với loại b" ở trên sai: gán toàn vùng cần ít hơn khoảng một phần ba AI cell (`paper/j1/P0-DEV-vi.md` bước 3).
