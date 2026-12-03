---
status: history
updated: 2026-12-03
---
# Mô hình năng lượng đầy đủ (chatlog mục 452)

Mục đích: dựng mô hình năng lượng đầy đủ của mạng mặt đất, mức 1 trong ns-3 (module mới `wsn-energy`) bên cạnh mức 0 bằng Python, chạy
trên ba bản đồ rừng và so hai mức. Báo cáo: [ENERGY-MODEL](../../paper/j1/ENERGY-MODEL-vi.md).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `build-configure.md` | `./ns3 configure` thêm module `wsn-energy` (symlink `ns3-dev/src/wsn-energy`) | vài giây | thêm module `energy` của ns-3 và `wsn-energy` vào bản build ns-3.46 |
| `build-1.md` … `build-3.md` | `cmake --build ... --target wsn-energy-bg` | 1–2 phút lần đầu | lần 1 lỗi biên dịch (lên lịch `std::function` có tham số), sửa bằng lambda; lần 3 thêm `--chanSeed` |
| `plan-kego.md` | `p0_tsch.py` trên suy hao trung bình (như `p0_deploy.py`) | 8 s | 20 587 thiết bị, 6 237 camera, 19 AI node, 27 847 ô liên kết |
| `ns3-kego-short.md` | `wsn-energy-bg` 240 s sau 60 s làm nóng | 6,4 s | đo tốc độ |
| `ns3-kego-rho1.md` | một giờ sau 10 phút, lịch trên suy hao trung bình | 74 s | 98 khung bị bỏ vì hàng đợi đầy ở 4 gateway; gateway 4553 phát 414 lần, 0 ACK (cặp gateway hỏng vì shadowing); trễ bản ghi 95 % 17 phút |
| `plan-kego-static.md`, `plan-algonquin.md`, `plan-bausau.md` | `p0_tsch.py --plan-on static`: lập lịch trên liên kết đo được, chọn lại cặp gateway | khoảng 10 s mỗi bản đồ | 27 944–29 968 ô liên kết |
| `ns3-kego-rho1-static.md`, `ns3-algonquin-rho1.md`, `ns3-bausau-rho1.md` | một giờ sau 10 phút | 72–81 s | 0 khung bị bỏ vì hàng đợi; Kẻ Gỗ: 6,8 % lần phát không ACK, 7,4 % beacon lỡ, 5 khung bỏ sau 7 lần phát lại trên 258 000; trễ 7,3 phút (trung vị), 13 phút (95 %) |
| `plan-kego-rho5.md`, `ns3-kego-rho5.md` | như trên ở ρ = 5 | 123 s | 67 488 ô liên kết; trễ 3,5 và 7,3 phút |
| `year-*.md` | `energy_year.py`: cộng năm, hai mức, so sánh | vài giây | radio ns-3 / mức 0 = 1,022–1,023 tổng; MCU, nền, LoRa khớp |
| `figs.md` | `fig_energy_1203.py SCRATCHPAD` (chạy hai lần khi sửa trục và tiêu đề) | vài giây | `paper/j1/figures/e1`–`e4`, mỗi hình hai bản |

Mã mới: `wsn-energy/` (module ns-3), `paper/j1/analysis/{energy_params.yaml, p0_tsch.py, energy_year.py, fig_energy_1203.py}`;
`tools/ns3-setup.sh` dựng thêm `energy-bg`. Kiểm trước khi chạy bản đồ: kịch bản ba thiết bị viết tay (thời gian từng trạng thái radio khớp
khuôn khe tới micro giây; năng lượng pin của ns-3 bằng tổng các mô hình).

Tệp nhỏ trong `results/`: tóm tắt của ns-3 (`ns3-*-summary.txt`), tổng của lịch (`plan-*.json`), năng lượng năm theo vai và hai mức
(`year-*-roles.csv`), so mức 1 với mức 0 theo bộ phận (`year-*-compare.csv`). Dữ liệu lớn (không commit):
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/` (39 MB, ρ = 1) và `.../forest/tsch5/`
(14 MB, ρ = 5): tệp thiết bị và ô của lịch, đầu ra từng thiết bị của ns-3, năng lượng năm từng thiết bị. Tệp `kego-rho1-*` trong đó là lượt
lập trên liên kết đo được (lượt trên suy hao trung bình bị ghi đè; số của nó ở dòng `ns3-kego-rho1.md` trên).

Kết quả chính (ρ = 1, H = 5): thiết bị không camera khoảng 358 J/năm, sống khoảng 46 năm; thiết bị có camera 13,6 kJ/năm, 97 % là phần
nhìn (thông số ước lượng), sống 2,2 năm; AI node không camera 5,8–5,9 kJ/năm, 4,8–4,9 năm; ở ρ = 5 AI node 1,2 năm.

Còn dở: số đo phần nhìn của camera; chọn cặp gateway theo liên kết đo được trong `p0_deploy.py`; nhiệm vụ pha 1 trên bản đồ rừng; dựng pha 0
trong ns-3; mô hình pin có đường xả (ENERGY-MODEL mục 7).
