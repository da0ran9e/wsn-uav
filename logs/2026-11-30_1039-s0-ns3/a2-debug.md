# a2-debug

Các lệnh chạy tay khi tìm nguyên nhân lỗi A2 (2026-11-30, khoảng 11:02–11:09 UTC), ghi lại theo CLAUDE.md mục 94. Thư mục làm việc:
`scratchpad/k9/A2/LMD/r500/R4/k16-s1` (dựng bằng `a2.sh`). `RIVER_ARGS` là đúng tham số mission.py dùng cho cụm 10:
`--nodes=c10-nodes-s35.csv --routes=c10-routes-s35.csv --gateways=c10-gateways-s35.csv --plan=plan10.txt --bits=pass10-bits
--firstRun=31600110 --runs=1 --limit=900 --gwSelect=quality --colours=7 --scheme=river --prep=full --repair=20`.

**1. Chạy thẳng `river-bin` của NEWBIN-S0 (chưa vá)**

```bash
LD_LIBRARY_PATH=NEWBIN-S0/lib NEWBIN-S0/river-bin $RIVER_ARGS --out=A2/r10-test
```

```text
Segmentation fault, exit 139 (sau dòng "run 31600110 t=0 s: 0 hops, 0 MAC give-ups, 0/8 critical done")
```

**2. Vết ngăn xếp bằng gdb**

```bash
LD_LIBRARY_PATH=NEWBIN-S0/lib gdb -batch -ex run -ex bt --args NEWBIN-S0/river-bin $RIVER_ARGS --out=A2/r10-gdb
```

```text
Program received signal SIGSEGV
#0 ns3::lrwpan::LrWpanPhy::CheckInterference()
#1 ns3::lrwpan::LrWpanPhy::StartRx(ns3::Ptr<ns3::SpectrumSignalParameters>)
#2 ns3::SingleModelSpectrumChannel::StartRx(...)
#4 ns3::DefaultSimulatorImpl::ProcessOneEvent()
#6 main ()
```

**3. Kiểm giả thuyết bằng bản chặn tạm** (thêm vào `LrWpanPhy::StartRx` một nhánh: ở BUSY_RX mà không có gói hiện tại thì bỏ gói
và in cảnh báo; bản này đã gỡ, không dùng cho số liệu)

```bash
cmake --build cmake-cache -j 4 --target uav-coop2-river     # trong /home/user/ns3-dev
LD_LIBRARY_PATH=build/lib build/.../ns3.46-uav-coop2-river-optimized $RIVER_ARGS --out=A2/r10-guard     # giới hạn 900 s
LD_LIBRARY_PATH=build/lib build/.../ns3.46-uav-coop2-river-optimized $RIVER_ARGS --limit=60 --out=A2/r10-guard60
```

```text
lr-wpan guard: BUSY_RX without a current packet at 4.29645 s   (lần đầu)
... lặp lại liên tục tới 900.004 s
run 31600110 river-full: D 4593, 7/8 critical done, sim 900.0 s, wall 140 s, 216502 hops, 48623 MAC give-ups
```

Một radio vào trạng thái BUSY_RX mà không giữ gói nào từ t = 4,3 s và kẹt ở đó tới hết lượt: mọi khung tới sau đều bị bỏ.

**4. Vá gốc** (`tools/ns3-patches/lr-wpan-phy-rx-cancel.patch`, `LrWpanPhy::EndRx`), dựng lại, chạy lại

```bash
cmake --build cmake-cache -j 4 --target uav-coop2-river uav-coop-pass uav-coop-deploy
LD_LIBRARY_PATH=build/lib build/.../ns3.46-uav-coop2-river-optimized $RIVER_ARGS --out=A2/r10-fixed
```

```text
run 31600110 river-full: D 4593, 8/8 critical done, sim 57.9 s, wall 120 s, 216614 hops, 7693 MAC give-ups, 0/143 gateway pairs with q < 0.5
exit 0
```
