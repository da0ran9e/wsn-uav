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
