# N6: energy-bg (wsn-energy, MAC theo lịch, kênh rừng) trên lịch của mạng dựng hoàn toàn trong ns-3 trên kênh thật, một giờ sau 10 phút, ρ = 1

- Bắt đầu: 2026-12-09 01:30:11, chạy 13 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized $(cat /tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-args.txt) --devices=/tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-devices.csv --cells=/tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-cells.csv --seconds=3600 --warmup=600 --seed=1 --out=/tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-rho1 && cat /tmp/claude-0/s/300327426531/scratchpad/n6real/pl-kego-200-disc-rho1-summary.txt
```

**Kết quả**

```text
devices 4971, cells 26748, records 1529 generated / 1260 delivered, delay p50 512.8 s p95 1017.1 s, energy 2552.9 J (battery 2552.9 J), wall 13.1 s
devices 4971
cells 26748
conflicts 0
seconds 3600
warmup 600
rho 1.000
falseRate 2.000
records_generated 1529
records_delivered 1260
frames_dropped_queue 0
delay_mean_s 546.232
delay_p50_s 512.831
delay_p95_s 1017.119
delay_max_s 2001.150
energy_models_J 2552.933
battery_used_J 2552.933
signal_copies 861644
wall_s 13.1
```
