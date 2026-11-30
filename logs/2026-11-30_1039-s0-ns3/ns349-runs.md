# ns349-runs

Chạy tay ngày 2026-11-30 (khoảng 11:45–11:55 UTC) sau `ns349.sh` (`ns349-build.md`). Bản ns-3.49 là bản phát hành mới nhất
(gitlab tag ns-3.49, 2026-10-06); `src/lr-wpan/model/lr-wpan-phy.cc` của ns-3.49 giống hệt nhánh master ngày 2026-11-30. Đoạn
`EndRx` và nhánh RX_ON lúc BUSY_RX của `PlmeSetTRXStateRequest` không đổi so với 3.46, nên lỗi A2 vẫn còn.

**1. Dịch trên ns-3.49:** `coop-pass.cc` không dịch được (dòng 308: callback `PdDataIndication` của PHY có thêm tham số RSSI kiểu
int8_t từ ns-3.47, commit 1b680519c2 "lr-wpan: Adds PHY preamble and RSSI support"). `river-bin` dịch được không cần sửa.

**2. Cụm 10 của A2 bằng `river-bin` ns-3.49, chưa vá** (cùng đầu vào, cùng `RIVER_ARGS` như `a2-debug.md`)

```text
exit 0
run 31600110 river-full: D 4593, 1/8 critical done, sim 900.0 s, wall 224 s, 101195 hops, 398263 MAC give-ups
```

**3. Cùng lệnh, ns-3.49 có áp `tools/ns3-patches/lr-wpan-phy-rx-cancel.patch`** (áp được, lệch 14 dòng)

```text
exit 0
run 31600110 river-full: D 4593, 8/8 critical done, sim 57.7 s, wall 112 s, 216683 hops, 7629 MAC give-ups
```

So sánh: ns-3.46 có vá cho 8/8 lúc 57,9 s, 7 693 lần MAC bỏ cuộc. Ở ns-3.49 lỗi không làm tiến trình chết (nhánh va chạm của
`StartRx` đã đổi) mà để radio kẹt im lặng: cụm chỉ xong 1/8 critical cell. Bản vá sửa được ở cả hai phiên bản, và hai phiên bản có
vá cho kết quả gần nhau ở cụm này.
