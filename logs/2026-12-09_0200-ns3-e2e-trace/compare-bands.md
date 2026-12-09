# So ba cách dùng dải LoRa trên kênh thật (mã cuối của mục 502)

- Bắt đầu: 2026-12-09 03:01:35, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-09_0200-ns3-e2e-trace/compare_bands.py pl-kego-200-disc g1=/tmp/claude-0/s/300327426531/scratchpad/e3real-g1 g3=/tmp/claude-0/s/300327426531/scratchpad/e3real-g3 g1ackg3=/tmp/claude-0/s/300327426531/scratchpad/e3real-g1ackg3
```

**Kết quả**

```text
| band | tables at BS (h) | results at every cell (h) | LoRa data | data resends | ACK | ACKs skipped | series | lost receptions | max CH air (s) | mean CH air (s) | BS air (s) | busiest CH |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g1 | 5.21 | 5.24 | 1882 | 598 | 2081 | 0 | 0 | 1013 | 187.30 | 46 | 37.90 | 1428 (187 s) |
| g3 | 0.50 | 0.52 | 1882 | 631 | 2084 | 0 | 0 | 1115 | 189.10 | 46.50 | 37.90 | 1428 (189 s) |
| g1ackg3 | 4.25 | 4.29 | 1882 | 465 | 1990 | 0 | 1 | 490 | 190 | 43.40 | 36.40 | 1428 (190 s) |
```
