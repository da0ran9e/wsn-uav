# repro

- Bắt đầu: 2026-12-02 14:33:18, chạy 13 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash logs/2026-12-02_1430-lrwpan-report/repro.sh
```

**Kết quả**

```text
compiled
== ns-3.49 with the patch
192 us  receiver PHY: TRX_OFF -> RX_ON
1000128 us  receiver PHY: RX_ON -> BUSY_RX
1001000 us  receiver MAC: PLME-SET-TRX-STATE.request(TX_ON)
1001100 us  receiver MAC: PLME-SET-TRX-STATE.request(RX_ON)
1003392 us  receiver PHY: BUSY_RX -> RX_ON
1010128 us  receiver PHY: RX_ON -> BUSY_RX
1013392 us  receiver PHY: BUSY_RX -> RX_ON
1013392 us  receiver: frame of 100 B received
frames received after the cancelled one: 1 (expected 1)
0 us  receiver PHY: RX_ON -> TRX_OFF
exit 0
== ns-3.49 without the patch (release code)
[2/2] Linking CXX shared library /home/user/ns3-349/build/lib/libns3.49-lr-wpan-optimized.so
192 us  receiver PHY: TRX_OFF -> RX_ON
1000128 us  receiver PHY: RX_ON -> BUSY_RX
1001000 us  receiver MAC: PLME-SET-TRX-STATE.request(TX_ON)
1001100 us  receiver MAC: PLME-SET-TRX-STATE.request(RX_ON)
frames received after the cancelled one: 0 (expected 1)
0 us  receiver PHY: BUSY_RX -> TRX_OFF
exit 1
== patch applied again
[2/2] Linking CXX shared library /home/user/ns3-349/build/lib/libns3.49-lr-wpan-optimized.so
tree patched again
192 us  receiver PHY: TRX_OFF -> RX_ON
1000128 us  receiver PHY: RX_ON -> BUSY_RX
1001000 us  receiver MAC: PLME-SET-TRX-STATE.request(TX_ON)
1001100 us  receiver MAC: PLME-SET-TRX-STATE.request(RX_ON)
1003392 us  receiver PHY: BUSY_RX -> RX_ON
1010128 us  receiver PHY: RX_ON -> BUSY_RX
1013392 us  receiver PHY: BUSY_RX -> RX_ON
1013392 us  receiver: frame of 100 B received
frames received after the cancelled one: 1 (expected 1)
0 us  receiver PHY: RX_ON -> TRX_OFF
exit 0
```
