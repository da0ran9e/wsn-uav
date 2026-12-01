---
status: history
updated: 2026-11-30
---
# Pha 0 trên ba bản đồ rừng: AI cell khi AI node cần trời thoáng (chatlog mục 448)

Mục đích: bước 1 của [P0-MODEL](../../paper/j1/P0-MODEL-vi.md): chọn AI cell, tức bài (P0), trên bản đồ rừng với ứng viên là cell có
trời thoáng, chưa chạy pha 1.

Mã sửa: `forest_map.py` ghi `sky.csv` (tỉ lệ điểm ảnh trời thoáng của từng cell); `mission.py --phase0` (như `--geometry`, cộng
`domain-cl.csv`, `plan-opts.json`); `cc_select.py --cand FILE --sun X` (AI cell chỉ trong ứng viên, báo phủ chặng và số ứng viên mỗi cụm);
`p0_mech.py aiwork` (phủ chặng theo cụm và gán toàn vùng, phủ tham lam).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `run.md` | `run.sh`: `mission.py --forest ... --phase0` cho Kẻ Gỗ, Algonquin, Bàu Sấu, rồi `cc_select.py` hai lần (mọi cell; chỉ cell trời thoáng ≥ 25 %), ρ = 1, 5, φ = 0,1, H = 5 | 222 s | mọi cell: 32, 30, 26 AI cell, phủ 100 %; chỉ cell trời thoáng: phủ chặng 69 %, 92 %, 49 %; Kẻ Gỗ 3, Bàu Sấu 6 trong 13 cụm không có ứng viên |
| `aiwork.md` | `p0_mech.py aiwork` ba bản đồ | 1 s | gán theo cụm / toàn vùng: 71 / 78 %, 95 / 98 %, 50 / 58 % |
| `sens.md` | `sens.sh`: H = 5, 8, 10; ngưỡng 0,25 và 0,1 | 3 s | gán toàn vùng, H = 10: 93 %, 100 %, 78 % |

Dữ liệu (không commit): `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0-<khu>/` (bản đồ, deploy,
tour, sky.csv) và `.../forest/cc-<khu>-{all,sun}/` (tập AI cell, bảng cc).

Ghi chú: thời gian T1 trong bảng cc dùng surrogate River khớp trên bản đồ phố, chưa có nghĩa cho kênh rừng; chỉ số AI cell và độ phủ dùng
được. Thư mục ban đầu đặt tên 1610 nhầm giờ, đã đổi thành 1540.

Còn dở: (P0) gán toàn vùng trong `cc_select.py`; chọn loại AI node (chờ người dùng); mô hình năng lượng pha 0.

Ghi chú sau (mục 450): từ 01/12 chiều, `mission.py --phase0` không lập tour; lệnh `--phase0` ở đây ứng với `--k9select`.
