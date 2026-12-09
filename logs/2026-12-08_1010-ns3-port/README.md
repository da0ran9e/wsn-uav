---
status: current
updated: 2026-12-09
---
# Đưa pha 0 vào ns-3, bước N0–N6 (chatlog mục 496–497)

Mục đích: chạy đúng từng bước logic và từng gói tin của pha 0 trong ns-3 thay cho bản Python, theo các bước N0–N6 của
[SIM-PLAN mục 10](../../paper/j1/SIM-PLAN-vi.md) và quyết định ở mục 497 (LoRa theo module `lorawan`, thuật toán tập trung viết lại
bằng C++, MAC CSMA/CA của lr-wpan). Kết quả, khái niệm mới và chỗ còn hở ở SIM-PLAN mục 10.6.

Mã mới nằm trong module `wsn-p0/` (symlink vào `ns3-dev/src`): giao thức dựng cell và chọn CH trên từng node, lưới chuyển tiếp nhiều
chặng (`p0-mesh`), LoRa (`p0-lora`, dùng PHY, kênh và mô hình nhiễu của `lorawan`), bảng cell gửi về BS và kết quả gửi xuống
(`p0-table`, `p0-up`), bốn thuật toán tập trung bằng C++ (`p0-axis-logic`, `p0-ai-logic`, MILP bằng HiGHS 1.12.0), chương trình
`p0-run` và các chương trình kiểm `p0-*-check`. Thêm `paper/j1/analysis/p0_tsch2.py` (lịch TSCH trên phép gán mới, cho `energy-bg`) và
`fig_ns3_1208.py` (hình). Trong thư mục này: `compare_bs.py` so các tệp BS tính trong ns-3 với tệp của bản Python, `compare_cells.py`
đếm chỗ khác giữa hai bộ tệp cell.

Mọi lần chạy dùng Kẻ Gỗ 200 (`pl-kego-200-disc`, 4971 node, 253 cell), seed kênh 1, trừ `n5-axis-check.md` chạy 12 bản đồ.

| Bước | Việc | Máy | Kết quả |
|---|---|---|---|
| `n0-setup.md` | `tools/ns3-setup.sh`: ns-3.46, vá lr-wpan, `wsn-energy` | 216 s | dựng xong |
| `n0-highs.md` | HiGHS 1.12.0 (tag `755a8e0`, cùng mã bộ giải với bản scipy dùng) vào `/home/user/highs` | 171 s | `libhighs.so.1.12.0` |
| `n0-lorawan.md` | thêm module `lorawan` của signetlabdei | 26 s | dựng xong |
| `n1-build.md` | dựng `wsn-p0` | 10 s | dựng xong |
| `n2-logic-check.md` | phần tính của dựng cell bằng C++ trên số beacon của `p0_cells.py` | 0 s | node, cell, CGW, bảng định tuyến giống từng byte |
| `n2-ns3-replay-ideal.md` | dựng cell trong ns-3, số beacon của Python, kênh lý tưởng; bản trước khi có vá báo cáo | 766 s | bốn tệp giống từng byte; một cặp CGW khác giữa hai đầu vì mất báo cáo |
| `n3-logic-check.md` | phần tính của chọn CH bằng C++ | 0 s | cụm và CH giống từng byte |
| `n3-ch-only-r10.md`, `n3-ch-only-r30.md` | chọn CH trong ns-3 trước khi sửa (kênh lý tưởng cả khi chọn CH, định tuyến lúc gửi) | 308 s | hỏng ở vòng 5 của bước giải tán cụm; thay bởi các lần sau |
| `n3-ch-only.md` | chọn CH trong ns-3 trên cell của Python | 190 s | 4620 tin, 4619 tới; cụm và CH giống từng byte |
| `n3-ns3-replay-ideal.md` | dựng cell (có vá báo cáo) rồi chọn CH, cả hai trong ns-3 | 647 s | 62 608 khung dựng cell, 192 báo cáo thiếu trước vá, 0 sau vá; sáu tệp giống từng byte |
| `n5-aicost-check.md` | chi phí hợp tác bằng C++ trên đầu vào của mục 493 | 0 s | giống từng byte |
| `n5-aiassign-check.md` | gán cell phụ thuộc bằng C++ | 23 s | giống từng byte, trừ thời gian chạy |
| `n5-aicells-check.md` | chọn AI cell bản bộ giải bằng C++ và HiGHS | 481 s | 9 AI cell; giống từng byte, trừ thời gian chạy và tên bộ giải |
| `n5-axis-check.md` | chia cụm theo trục bằng C++, 12 bản đồ | 3 s | ba tệp mỗi bản đồ giống từng byte |
| `n4-up-cellsfrom.md` | bảng lên BS, BS tính, kết quả xuống; cell từ tệp Python; bản LoRa còn bỏ khung sau 12 lần gửi lại | 603 s | đủ 253 bảng và 253 cell, chín tệp BS giống từng byte; 19 khung LoRa bị bỏ nhưng nơi nhận đã có (ACK bị bỏ vì hết ngân sách) |
| `n4-build-fix.md` | dựng lại sau khi sửa LoRa (khung không bị bỏ, CH chưa có đường lên thì giữ bảng) và giới hạn 32 khung chờ MAC mỗi node ở bước chọn CH | 6 s | dựng xong |
| `n4-build-fix2.md` | dựng lại sau khi thêm phép đếm ACK nhầm, danh sách tin chưa tới, bỏ ghi tệp cell rỗng khi cell lấy từ tệp | 10 s | dựng xong |
| `n3-ch-only-fix.md` | chọn CH trên cell của Python, bản cuối | 202 s | cụm và CH giống từng byte; tin mất duy nhất (cỡ cụm, vòng 187) do một ACK nhầm |
| `n4-full-replay-ideal.md` | trọn chuỗi N2–N5 trong ns-3, số beacon của Python, kênh lý tưởng khi dựng cell, bản cuối | 1206 s | 15 tệp giống bản Python từng byte; BS đủ bảng sau 5,2 giờ mô phỏng; 253 cell nhận kết quả |
| `n4-real.md` | trọn chuỗi trên kênh rừng thật, beacon thật, bản cuối | 661 s | đủ 253 bảng sau 6,2 giờ mô phỏng, 253 cell nhận kết quả; 10 AI cell |
| `n4-real-logic.md` | phần tính của dựng cell trên số beacon đo trong `n4-real`, coi mọi báo cáo đều tới | 2 s | CL giống ở 253 cell; 15 trong 642 cặp CGW và khoảng 1,7 % dòng định tuyến khác giao thức trong ns-3 |
| `n6-plan.md` | `p0_tsch2.py`: lịch TSCH trên phép gán của tệp Python (mục 493), cây của thuật toán 3, ρ = 1 | 1 s | 27 018 ô lịch, sâu nhất 16 chặng |
| `n6-plan-full.md` | như trên, trên phép gán BS tính trong `n4-full-replay-ideal` | 1 s | năm tệp lịch giống từng byte với `n6-plan.md` |
| `n6-energy-bg.md` | `wsn-energy-bg` trên lịch đó, một giờ sau 10 phút làm nóng | 9 s | 1529 bản ghi sinh, 1301 tới trong giờ đo, trễ phân vị 50 là 495 s, 0 xung đột |
| `n6-year.md` | `energy_year.py`: năng lượng năm từng thiết bị, kỳ vọng trên lịch so với ns-3 | 0 s | tổng ns-3 cao hơn kỳ vọng 0,9 %, radio cao hơn 3,5 % |
| `n6-plan-real.md` | lịch TSCH trên mạng và phép gán dựng trong `n4-real` | 1 s | 10 AI node, 26 748 ô lịch |
| `n6-energy-bg-real.md` | `wsn-energy-bg` trên lịch đó | 13 s | 1260 trong 1529 bản ghi tới, trễ phân vị 50 là 513 s, 0 xung đột |
| `n6-year-real.md` | năng lượng năm trên mạng của `n4-real` | 0 s | tổng ns-3 cao hơn kỳ vọng 1,0 %, radio cao hơn 4,1 %; AI node không camera sống 7,7 năm |
| `fig.md` | `fig_ns3_1208.py` trên `n4-real` và `n6-*-real` | 3 s | `paper/j1/figures/ns3-p0-s1` tới `s4`, mỗi hình hai bản |

Ngoài log: so số beacon từng cặp giữa `n4-real` và `p0_cells.py` (lệnh Python ngắn chạy tay, kết quả ghi ở SIM-PLAN mục 10.6): trên
72 996 cặp chung, ns-3 nghe trung bình 11,8 trong 16 beacon, bản Python 10,7.

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/`: `forest/pl-kego-200-disc/` (bản đồ), `n2py/` (đầu ra
`p0_cells.py` kèm `counts.csv` số beacon), `steps493/` (đầu ra pha 0 của mục 493), `ai487/` (chọn AI cell bản bộ giải, mục 487),
`axis480/` (chia cụm theo trục, 12 bản đồ), `forest/c467ch-s1/` (cell mà `ai487` và `axis480` dùng). Đầu ra: `n4full/`, `n4real/`
(trong đó `pl-kego-200-disc-counts.csv` 25 MB), `n4realchk/`, `n3ch3/`, `n6py/`, `n6full/`, `n6real/`.

Còn dang dở: N7 (pha 2) chờ pha 1 trên bản đồ rừng; giao thức chọn CH chưa có xác nhận đầu cuối (ACK nhầm); mô hình kênh của Python chưa
khớp PHY lr-wpan; các hướng giảm thời gian gom bảng qua LoRa; xem SIM-PLAN mục 10.6.
