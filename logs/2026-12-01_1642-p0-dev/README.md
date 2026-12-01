---
status: history
updated: 2026-12-01
---
# Pha 0 không dùng đường bay: chọn AI cell và deploy (chatlog mục 450)

Mục đích: trả lời vì sao tour đứng trước khâu chọn AI cell, tách pha 0 khỏi đường bay, rồi làm tiếp chọn AI node và deploy. Báo cáo từng
bước: [P0-DEV](../../paper/j1/P0-DEV-vi.md).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `ai-<khu>.md` | `p0_ai.py WORK OUT` trên `forest/p0b-<khu>` (ba khu song song), H = 3, 4, 5, 6, 8, 10 | 17–36 s mỗi khu | số AI cell nhỏ nhất (MILP, đều tối ưu) gán cả vùng và theo cụm, tải môi trường bận nhất |
| `phase0.md` | `phase0.sh`: `mission.py --phase0` mới trên Kẻ Gỗ, so với lượt 07:38 | khoảng 40 s | 187 tệp giống từng byte; không còn `tour.json`, `domain-cl.csv`, `plan-opts.json` |
| `deploy-<khu>.md` | `p0_deploy.py WORK OUT` trên `forest/p0b-<khu>` | dưới 2 s mỗi khu | CL theo ETX, CH tâm cụm, cặp gateway qua biên cụm, so với vai của `deploy-bin` |
| `figs.md` | `fig_p0dev_1201.py SCRATCHPAD` (chạy hai lần khi chỉnh nhãn) | vài giây | 6 hình, mỗi hình hai bản, `paper/j1/figures/p0d-*.png` (12 tệp, 1,9 MB) |

Mã mới hoặc sửa: `uav-l2/tools/mission.py` (`--phase0` dừng sau deploy; cách cũ là `--k9select`), `paper/j1/analysis/p0_ai.py`,
`paper/j1/analysis/p0_deploy.py`, `paper/j1/analysis/fig_p0dev_1201.py`.

Kết quả chính:
- AI cell ở H = 3 / 4 / 5 / 6 / 8 / 10, gán cả vùng: Kẻ Gỗ 38 / 26 / 19 / 14 / 9 / 7, Algonquin 37 / 23 / 17 / 13 / 8 / 6, Bàu Sấu
  33 / 22 / 15 / 11 / 7 / 5; gán theo cụm (tối ưu): 53 / 35 / 30 / 22 / 14 / 13, 54 / 40 / 27 / 22 / 15 / 13, 49 / 37 / 25 / 16 / 13 / 13.
- Môi trường bận nhất ở ρ = 1, gán cả vùng H = 5: 0,62 / 0,61 / 0,76 % thời gian kênh; H = 6: 0,87 / 0,89 / 1,00 %.
- Deploy: CL đổi ở 95 % cell, ETX gom trung bình 1,10 xuống 1,04; độ lệch tâm của CH trung bình 8,4 / 8,9 / 7,8 xuống 6,9 / 7,2 / 6,2
  chặng; thêm 239 / 302 / 301 cặp gateway qua biên cụm.

Dữ liệu (không commit): `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0ai/`,
`.../forest/p0dep/`, `.../forest/p0c-kego/` (lượt `--phase0` mới).

Còn dở: vai mới chưa ghi vào tệp của `deploy-bin` nên pha 1 chưa dùng được; mô hình năng lượng để chọn giữa H = 5 và 6; tiền đề "kế hoạch
pha 1 tính sẵn từ pha 0" chờ người dùng quyết.
