# regress-run-patched

- Bắt đầu: 2026-11-30 11:10:19, chạy 620 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 uav-l2/tools/mission.py --clusters 8 --seed 1 --bin /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/NEWBIN-S0P --windowKB 400 --windowAt crit --critRing domain --axeNear --kinPass --mapRuns --env r100 --riverRepair 20 --schemes rf --jobs 4 --runSeed 1 --work /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/S0REG/r100-k8-s1
```

**Kết quả**

```text
bearings: C1 60 deg (1865 m inside), C2 20 deg (1955 m inside), C3 126 deg (2000 m inside), C4 160 deg (2115 m inside), C5 172 deg (2040 m inside), C6 170 deg (1750 m inside), C7 138 deg (2090 m inside), C8 136 deg (2025 m inside)
  run 800104 river-full: D 4216, 4/4 critical done, sim 86.1 s, wall 191 s, 296899 hops, 13925 MAC give-ups, 0/175 gateway pairs with q < 0.5
  run 800101 river-full: D 4040, 5/5 critical done, sim 89.9 s, wall 291 s, 375909 hops, 16774 MAC give-ups, 0/171 gateway pairs with q < 0.5
  run 800103 river-full: D 4085, 7/7 critical done, sim 111.0 s, wall 311 s, 497072 hops, 21887 MAC give-ups, 0/142 gateway pairs with q < 0.5
  run 800105 river-full: D 4041, 4/4 critical done, sim 89.9 s, wall 161 s, 292792 hops, 8589 MAC give-ups, 0/123 gateway pairs with q < 0.5
  run 800107 river-full: D 4195, 5/5 critical done, sim 121.0 s, wall 165 s, 354461 hops, 16809 MAC give-ups, 0/134 gateway pairs with q < 0.5
  run 800102 river-full: D 4057, 9/9 critical done, sim 188.2 s, wall 480 s, 694424 hops, 35371 MAC give-ups, 0/149 gateway pairs with q < 0.5
  run 800106 river-full: D 4076, 6/6 critical done, sim 71.1 s, wall 279 s, 355826 hops, 19009 MAC give-ups, 0/189 gateway pairs with q < 0.5
  run 800108 river-full: D 4181, 5/5 critical done, sim 248.5 s, wall 267 s, 587704 hops, 21573 MAC give-ups, 0/116 gateway pairs with q < 0.5
```
