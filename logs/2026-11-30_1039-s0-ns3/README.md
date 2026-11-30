---
status: history
updated: 2026-11-30
---
# S0: dựng lại ns-3.46, ghi nguồn gốc binary, kiểm hồi quy, tìm lỗi segfault (chatlog mục 443–444)

Mục đích: bước S0 của [SIM-PLAN](../../paper/j1/SIM-PLAN-vi.md), tức các hạng mục A1–A3 của phần kiểm định bộ ns-3.

## Lệnh và kết quả

| Bước | Lệnh / log | Kết quả |
|---|---|---|
| Dựng ns-3.46 | `setup.sh` → `build.md` (96 s); nguồn gốc ở `provenance.md` | ns-3.46 từ bản phát hành trên GitLab, gcc 13.3, cmake 3.28, mã repo ở commit a339d6af; ba binary chép vào `scratchpad/k9/NEWBIN-S0` cùng thư viện |
| A1, kiểm hồi quy | `regress-run.md` (659 s): chạy lại từ đầu nhiệm vụ k8-s1, kênh r100, runSeed 1 (bản đồ, deploy, tour, pass, kế hoạch River, River) bằng NEWBIN-S0; `compare.sh`, `compare-runs.sh` → `regress-compare*.md` | so với cùng cấu hình chạy bằng CAMP-BIN5 (thư mục B4 r100 alg3 của K9): 110 tệp giống từng byte (bản đồ, cell, node, định tuyến, cặp gateway, đường bay, tour, kế hoạch River, bitmap pass, thời điểm xong của từng critical cell); 8 tệp `r*-rf-runs.csv` chỉ khác một cột mới `advert` (luôn 0 với River) và cột thời gian thực |
| A2, tái hiện lỗi | `a2.sh` → `a2-run.md` (720 s): kế hoạch LM-Tour trên hình học CHORD seed 1 của k16, rồi nhiệm vụ r500, runSeed 4 | `river-bin` segfault (-11) ở cụm 10 như C4; 14 cụm còn lại xong |
| A2, tìm nguyên nhân | `a2-debug.md` (chạy tay, gdb, bản chặn tạm) | lỗi nằm trong `LrWpanPhy` của ns-3.46, xem dưới |
| A2, vá | `tools/ns3-patches/lr-wpan-phy-rx-cancel.patch`; cụm 10 chạy lại: 8/8 critical cell xong lúc 57,9 s | |
| Kiểm lại sau vá | `regress-run-patched.md` (620 s, chỉ chạy lại River) → `regress-compare-patched.md` | vẫn 110 tệp giống từng byte và runs.csv giống ở mọi cột chung: bản vá không đổi số của cấu hình này |
| A3 | đọc log, không chạy | xem dưới |

## Lỗi A2: radio kẹt ở trạng thái đang nhận

Trong `LrWpanPhy` của ns-3.46: radio đang nhận một khung (BUSY_RX) thì MAC đòi chuyển sang phát (TX_ON). PHY đánh dấu khung đang nhận là
huỷ, đặt cờ `m_isRxCanceled` và chờ hết thời gian chuyển mạch (192 µs) mới đổi trạng thái. Nếu trước lúc đó MAC lại đòi quay về nhận
(RX_ON), yêu cầu TX_ON bị huỷ và PHY vẫn ở BUSY_RX. Khi khung bị huỷ kết thúc, `EndRx` thấy cờ huỷ nên không đổi trạng thái, coi như việc
đó đã làm. Radio vì vậy kẹt ở BUSY_RX mà không giữ gói nào. Khung tới tiếp theo đi vào nhánh "va chạm" và `CheckInterference` đọc con
trỏ rỗng, nên tiến trình chết. Ở cụm 10, bản chặn tạm cho thấy radio kẹt từ t = 4,3 s tới hết lượt, mọi khung tới đều bị bỏ.

Bản vá: trong `EndRx`, nếu khung bị huỷ mà PHY vẫn ở BUSY_RX thì đưa về RX_ON. Các trường hợp khác giữ nguyên hành vi cũ. Hệ quả cho số
liệu cũ: ở ns-3.46, radio đã kẹt thì khung đầu tiên tới sau đó làm tiến trình chết, nên một lượt chỉ có radio kẹt lâu mà không chết khi
không có khung nào tới nó trước khi nó tự phát lại. Các lượt C4 không chết vì vậy gần như chắc không dính lỗi; cấu hình k8 r100 seed 1
kiểm lại sau vá giống từng byte. Mọi lượt mới dùng NEWBIN-S0P.

ns-3 mới hơn (`ns349-build.md`, `ns349-runs.md`): lỗi vẫn còn ở ns-3.49 (bản phát hành mới nhất) và nhánh master ngày 2026-11-30. Ở
3.49 nó không làm chết mà để radio kẹt im lặng: cụm 10 chỉ xong 1/8 critical cell, 398 nghìn lần MAC bỏ cuộc. Có bản vá thì 3.49 cho
8/8 lúc 57,7 s, gần bản 3.46 có vá (57,9 s). `coop-pass.cc` cần sửa một callback (thêm tham số RSSI) mới dịch được trên 3.47 trở đi.

## A3: cụm 2 lệch giữa dữ liệu khớp surrogate và B4

Không phải do binary. Surrogate River khớp trên các thư mục FIX, chạy bằng CAMP-BIN4 với cờ `--chordTour 0.6,0.8` (CHORD-T,
`logs/2026-10-25_0800-chord-win/fix-*.md`), còn C4 và B4 chạy CHORD thường, không có cờ đó (`logs/2026-10-27_1714-campaign4/task.sh`).
Đường bay của một số cụm khác nhau nên thời gian River khác; cụm 8 trùng vì đường bay trùng. Hệ quả: surrogate dùng ở K9 khớp trên hình
học CHORD-T nhưng được áp cho hình học CHORD.

## Đầu ra và chỗ còn dở

- Binary: `scratchpad/k9/NEWBIN-S0` (chưa vá), `scratchpad/k9/NEWBIN-S0P` (đã vá, dùng tiếp). Scratchpad bị xoá khi container dừng;
  dựng lại bằng `bash tools/ns3-setup.sh OUT_BIN`.
- Thư mục chạy (khoảng 100 MB, không commit): `scratchpad/k9/S0REG`, `scratchpad/k9/A2`.
- Còn dở: báo lỗi lr-wpan cho ns-3 (cần người dùng đồng ý); chạy lại ô C4 bị thiếu; khớp lại surrogate trên đúng hình học CHORD nếu còn
  dùng surrogate cho bản rừng.
