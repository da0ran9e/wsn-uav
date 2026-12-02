---
status: history
updated: 2026-12-02
---
# Mô hình năng lượng pha 0 (chatlog mục 451)

Mục đích: năng lượng một năm của từng thiết bị và tuổi thọ pin theo vai trên ba bản đồ rừng, để chọn MAC cho luồng nền, chọn giữa H = 5
và H = 6, và tìm ρ còn chịu được. Báo cáo: [P0-DEV](../../paper/j1/P0-DEV-vi.md) mục 6.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `energy-<khu>.md` | `p0_energy.py WORK P0DEP P0AI OUT --H 5,6 --rho 0.2,0.5,1,2,5,10` trên `forest/p0b-<khu>`, vai của `forest/p0dep`, AI cell của `forest/p0ai` (ba khu song song) | khoảng 10 s mỗi khu | `forest/p0energy/energy-p0b-<khu>.csv` (theo H, ρ, MAC, vai) và `devices-p0b-<khu>-H<H>-rho<ρ>.csv` (từng thiết bị, MAC theo lịch) |
| `figs.md` | `fig_p0energy_1202.py SCRATCHPAD` (chạy bốn lần khi chỉnh nhãn) | vài giây | 4 hình, mỗi hình hai bản, `paper/j1/figures/p0e-*.png` |

Mã mới: `paper/j1/analysis/p0_energy.py`, `paper/j1/analysis/fig_p0energy_1202.py`. Kiểm chéo: môi trường bận nhất tính lại từ đường đi
từng thiết bị khớp `p0_ai.py` (Kẻ Gỗ H = 5: 0,62 %; H = 6: 0,87 %).

Kết quả chính (H = 5, ρ = 1, 30 kJ):
- MAC theo lịch kiểu TSCH: thiết bị thường 202 J/năm; thiết bị nóng nhất 6,1 / 6,2 / 7,1 kJ/năm (Kẻ Gỗ / Algonquin / Bàu Sấu), là AI node;
  gateway nóng nhất 4,5 / 4,8 / 5,7 kJ/năm.
- Cửa sổ chung mỗi giờ: mọi thiết bị 8,1–10,1 kJ/năm; nghe định kỳ (LPL 8 Hz): thiết bị thường 3,3 kJ/năm, gateway nóng nhất 29–40 kJ/năm.
- ρ tối đa để thiết bị nóng nhất sống 2 năm: 2,8 / 2,8 / 2,3 (H = 5), 2,0 / 1,9 / 1,7 (H = 6); 5 năm: 1,0 / 1,0 / 0,8 và 0,7 / 0,7 / 0,6.

Dữ liệu (không commit): `/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0energy/` (khoảng 40 MB,
chủ yếu tệp từng thiết bị).

Còn dở: kiểm trong ns-3 (mô hình năng lượng viết trong module của repo, không sửa ns-3 gốc); năng lượng xử lý và bộ nhớ của AI node.
