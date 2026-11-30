# a2-run

- Bắt đầu: 2026-11-30 10:54:06, chạy 720 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash logs/2026-11-30_1039-s0-ns3/a2.sh
```

**Kết quả**

```text
round 1 C11: 0 insertions, pass 51 -> 51 s, transits 37 -> 37 s, mean ready 87 -> 87 s (River 36 -> 36 s, own decode 0 -> 0 of 5), N_after 80.8351688924041
round 1 C12: 0 insertions, pass 52 -> 52 s, transits 42 -> 42 s, mean ready 95 -> 95 s (River 43 -> 43 s, own decode 0 -> 0 of 4), N_after 12.294808258894374
round 1 C13: 0 insertions, pass 52 -> 52 s, transits 46 -> 46 s, mean ready 116 -> 116 s (River 64 -> 64 s, own decode 0 -> 0 of 7), N_after 58.89779025934129
round 1 C14: 2 insertions, pass 55 -> 56 s, transits 36 -> 36 s, mean ready 78 -> 75 s (River 26 -> 24 s, own decode 1 -> 2 of 6), N_after 6.41228845507079
round 1 C15: 1 insertions, pass 52 -> 53 s, transits 34 -> 33 s, mean ready 79 -> 77 s (River 27 -> 24 s, own decode 0 -> 0 of 6), N_after 39.977011096929544

real	2m24.500s
user	2m17.095s
sys	0m0.563s
bearings: C1 0 deg (1900 m inside), C2 30 deg (2260 m inside), C3 132 deg (1835 m inside), C4 32 deg (1820 m inside), C5 86 deg (2400 m inside), C6 162 deg (1835 m inside), C7 80 deg (2300 m inside), C8 174 deg (1995 m inside), C9 140 deg (2055 m inside), C10 130 deg (2375 m inside), C11 130 deg (1905 m inside), C12 22 deg (2525 m inside), C13 42 deg (2390 m inside), C14 0 deg (2020 m inside), C15 36 deg (1800 m inside)
tour: 47.6 km, 953 s, order [(5, 0), (8, 0), (6, 0), (12, 0), (14, 1), (7, 1), (3, 1), (13, 0), (10, 0), (15, 1), (4, 0), (9, 1), (1, 1), (11, 1), (2, 1)]
  run 31600103 river-full: D 5169, 5/5 critical done, sim 45.4 s, wall 73 s, 153166 hops, 5933 MAC give-ups, 0/137 gateway pairs with q < 0.5
  run 31600101 river-full: D 4849, 5/5 critical done, sim 76.7 s, wall 142 s, 203533 hops, 9576 MAC give-ups, 0/194 gateway pairs with q < 0.5
  run 31600104 river-full: D 4763, 6/6 critical done, sim 85.5 s, wall 172 s, 277883 hops, 10447 MAC give-ups, 0/163 gateway pairs with q < 0.5
  run 31600105 river-full: D 5200, 6/6 critical done, sim 67.4 s, wall 109 s, 197087 hops, 7782 MAC give-ups, 0/161 gateway pairs with q < 0.5
  run 31600102 river-full: D 5146, 8/8 critical done, sim 103.1 s, wall 189 s, 311531 hops, 10255 MAC give-ups, 0/133 gateway pairs with q < 0.5
  run 31600107 river-full: D 5953, 7/7 critical done, sim 74.8 s, wall 80 s, 181608 hops, 6952 MAC give-ups, 0/133 gateway pairs with q < 0.5
  run 31600111 river-full: D 4937, 5/5 critical done, sim 29.3 s, wall 67 s, 97805 hops, 4360 MAC give-ups, 0/161 gateway pairs with q < 0.5
  run 31600106 river-full: D 5299, 6/6 critical done, sim 117.6 s, wall 199 s, 338163 hops, 15244 MAC give-ups, 0/140 gateway pairs with q < 0.5
  run 31600109 river-full: D 4144, 6/6 critical done, sim 123.1 s, wall 163 s, 305544 hops, 16727 MAC give-ups, 0/124 gateway pairs with q < 0.5
  run 31600112 river-full: D 4162, 4/4 critical done, sim 78.3 s, wall 36 s, 100643 hops, 2474 MAC give-ups, 0/135 gateway pairs with q < 0.5
  run 31600108 river-full: D 4387, 7/7 critical done, sim 76.1 s, wall 193 s, 269449 hops, 11025 MAC give-ups, 0/184 gateway pairs with q < 0.5
  run 31600114 river-full: D 5334, 6/6 critical done, sim 76.3 s, wall 27 s, 82601 hops, 2017 MAC give-ups, 0/103 gateway pairs with q < 0.5
  run 31600115 river-full: D 4926, 6/6 critical done, sim 26.1 s, wall 32 s, 62104 hops, 1992 MAC give-ups, 0/129 gateway pairs with q < 0.5
  run 31600113 river-full: D 4845, 7/7 critical done, sim 73.4 s, wall 146 s, 299922 hops, 8603 MAC give-ups, 0/141 gateway pairs with q < 0.5
failed (-11): /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/NEWBIN-S0/river-bin --nodes=c10-nodes-s35.csv --routes=c10-routes-s35.csv --gateways=c10-gateways-s35.csv --plan=plan10.txt --bits=pass10-bits --firstRun=31600110 --runs=1 --limit=900 --gwSelect=quality --colours=7 --scheme=river --prep=full --out=r10-rf --repair=20; see r10-rf.log

real	9m35.814s
user	32m18.879s
sys	0m1.847s
```
