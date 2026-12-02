---
status: history
updated: 2026-12-02
---
# Báo cáo kỹ thuật lỗi lr-wpan, chương trình tái hiện tối giản (chatlog mục 451)

Mục đích: quy tắc mục 451 chỉ cho sửa mã ns-3 gốc khi đã xác định là bug và có báo cáo kỹ thuật đủ để tạo issue. Bản vá
`tools/ns3-patches/lr-wpan-phy-rx-cancel.patch` (S0, 30/11) có từ trước nên cần báo cáo đó:
[`lr-wpan-phy-rx-cancel-REPORT.md`](../../tools/ns3-patches/lr-wpan-phy-rx-cancel-REPORT.md) (tiếng Anh, dán được vào issue của ns-3).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `repro.md` | `repro.sh`: dịch `tools/ns3-patches/lr-wpan-rx-cancel-repro.cc` ngoài cây ns-3.49 (thư mục `scratch/` của cây đó sẽ dịch cả module `uav-sar` của repo, module này không dịch được trên 3.49), chạy với bản vá, gỡ bản vá và dựng lại thư viện lr-wpan, chạy lại, áp bản vá và dựng lại | 114 s mỗi lần (chạy hai lần, lần hai chỉ đổi cách in thời gian) | có vá: PHY về RX_ON khi khung A hết, nhận khung B (thoát 0); bản phát hành 3.49: PHY kẹt ở BUSY_RX, mất khung B (thoát 1); cây được áp lại bản vá |

Ghi chú: lần thử đầu đặt chương trình vào `scratch/` của cây 3.49 và chạy `cmake cmake-cache` để cấu hình lại; bước dựng dừng ở module
`uav-sar` (lỗi "Do not include ns3 module aggregator headers from other modules" trên 3.49). Chương trình đã gỡ khỏi `scratch/`, cây 3.49
vẫn mang bản vá, thư viện lr-wpan dựng lại ở bản có vá.

Còn dở: chưa chạy bộ test lr-wpan của ns-3 với bản vá; chưa gửi issue (cần người dùng đồng ý).
