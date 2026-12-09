---
status: current
updated: 2026-12-09
---
# wsn-p0: kiểm mã, xác nhận đầu cuối ở bước chọn CH, dải LoRa 10 %, trace từng sự kiện (chatlog mục 502)

Mục đích: theo mục 502, đọc kỹ mã giao thức của module `wsn-p0` và sửa chỗ sai, thêm xác nhận đầu cuối cho bước chọn CH, xét dải LoRa
được phát 10 % thời gian, và xuất trace từng sự kiện để vẽ hình hay gỡ lỗi. Kết quả ở [SIM-PLAN mục 10.7](../../paper/j1/SIM-PLAN-vi.md).

Mã mới: `wsn-p0/model/p0-trace.{h,cc}` (trace CSV), các sửa trong `p0-cells-app`, `p0-ch-app`, `p0-mesh`, `p0-lora`, `p0-up`, `p0-table`,
`examples/p0-run.cc`; `paper/j1/analysis/trace_p0.py` (đọc và đếm trace), `fig_trace_1209.py` (hình từ trace).

Mọi lần chạy dùng Kẻ Gỗ 200 (`pl-kego-200-disc`, 4971 node, 253 cell), seed kênh 1.

| Bước | Việc | Máy | Kết quả |
|---|---|---|---|
| `ch-only-e2e.md` | chọn CH trên cell của Python, có xác nhận đầu cuối, trace; node chuyển tiếp chưa lọc bản trùng | 517 s | 4620 tin tới đủ (trước đó 4619), 0 tin trễ, 12 lần gửi lại cả tin, 1 ACK nhầm được gửi lại bù; 69 009 khung cộng 12 834 khung gửi lại; trace cho thấy 15,4 % lần nhận ở các chặng là bản trùng; cụm và CH giống từng byte |
| `ch-only-e2e-dedup.md` | như trên, node chuyển tiếp lọc bản trùng (bản cuối) | 477 s | 4620 tin tới đủ, 0 tin trễ, 17 lần gửi lại cả tin bù 5 ACK nhầm và khung mất; 60 582 khung cộng 11 178 khung gửi lại (ít hơn 12 %), node chuyển tiếp bỏ 1353 bản trùng, CL đích còn nhận 262 mảnh trùng; cụm và CH giống từng byte |
| `real-g1-meshnoack.md` | trọn chuỗi trên kênh rừng thật, dải LoRa g1 (1 %), trace, lưới chưa có xác nhận đầu cuối | 1091 s | bước chọn CH 4614/4614 tin, 31 lần gửi lại cả tin; bảng đủ ở BS sau 5,2 giờ mô phỏng, kết quả tới đủ 253 cell sau 5,23 giờ; 9 AI cell; trace 618 023 dòng, 5,6 MB nén |
| `real-g3-meshnoack.md` | như trên, dải g3 (869,525 MHz, 10 %) | 1092 s | dựng cell và chọn CH giống `real-g1`; bảng đủ ở BS sau 0,5 giờ, kết quả tới đủ cell sau 0,52 giờ |
| `real-g1ackg3-meshnoack.md` | như trên, dữ liệu ở g1, ACK ở g3 | 1089 s | bảng đủ ở BS sau 4,2 giờ, kết quả sau 4,29 giờ; 0 ACK bị bỏ, lần thu hỏng 549 (g1: 1260) |
| `full-replay-ideal-meshnoack.md` | trọn chuỗi với số beacon của Python, kênh lý tưởng khi dựng cell, có xác nhận đầu cuối ở bước chọn CH nhưng chưa có trên lưới | 1715 s | 15 tệp giống Python từng byte; nhưng một tin kết quả xuống cell mất vì ACK nhầm trên lưới (740/741 tin), chỉ 252/253 cell nhận kết quả, nên thêm xác nhận đầu cuối cho lưới |
| `trace-summary-g1.md` | `trace_p0.py` trên trace của `real-g1` (mã cuối) | 2 s | số sự kiện theo giai đoạn và sự kiện |
| `fig.md` | `fig_trace_1209.py` trên trace của ba lần chạy kênh thật cuối | 19 s | `paper/j1/figures/trace-t1` tới `t3`, mỗi hình hai bản |
| `real-g1.md` | trọn chuỗi trên kênh rừng thật, dải g1, mã cuối (xác nhận đầu cuối ở bước chọn CH và trên lưới, lọc bản trùng, trace) | 867 s | bước chọn CH 4614/4614 tin, 31 lần gửi lại cả tin; lưới 741/741 tin; bảng đủ ở BS sau 5,21 giờ, kết quả tới đủ 253 cell sau 5,24 giờ; 9 AI cell; trace 629 773 dòng, 5,7 MB nén |
| `real-g3.md` | như trên, dải g3 (869,525 MHz, 10 %) | 865 s | dựng cell và chọn CH giống `real-g1`; bảng đủ ở BS sau 0,50 giờ, kết quả sau 0,52 giờ |
| `real-g1ackg3.md` | như trên, dữ liệu ở g1, ACK ở g3 | 866 s | bảng đủ ở BS sau 4,25 giờ, kết quả sau 4,29 giờ; lần thu hỏng 490 (g1: 1013) |
| `compare-bands.md` | `compare_bands.py` trên ba lần chạy cuối | 0 s | bảng so ba dải ở SIM-PLAN mục 10.7 |
| `full-replay-ideal.md` | trọn chuỗi với số beacon của Python, kênh lý tưởng khi dựng cell, mã cuối | 1422 s | 15 tệp giống Python từng byte (node, cell, CGW, bảng định tuyến, cụm, CH, chín tệp BS); bước chọn CH 4620/4620 tin (1 ACK nhầm được gửi lại bù); lưới 741/741 tin; 253/253 bảng ở BS và 253/253 cell nhận kết quả |

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/`: `forest/pl-kego-200-disc/` (bản đồ), `n2py/` (đầu ra
`p0_cells.py` kèm số beacon), `steps493/`, `ai487/`, `axis480/` (đầu ra Python để so). Đầu ra: `e2ch/` (trace CSV 12,8 MB), `e3full/`,
`e3real-g1/`, `e3real-g3/`, `e3real-g1ackg3/` (mỗi thư mục có `trace.csv.gz` khoảng 5,7 MB); các lần trước khi lưới có xác nhận đầu cuối ở
`e2full/`, `e2real-*/`.

Còn dang dở: mô hình kênh của Python vẫn bi quan hơn PHY lr-wpan (chưa có quyết định đổi); dải g3 mới xét ở 14 dBm; thời gian BS giải
MILP chưa tính vào giờ mô phỏng; một bản đồ, một seed.
