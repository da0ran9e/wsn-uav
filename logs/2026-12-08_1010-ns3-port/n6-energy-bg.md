# N6: energy-bg (wsn-energy, MAC theo lịch, kênh rừng) trên lịch của phép gán mới, một giờ sau 10 phút, ρ = 1

- Bắt đầu: 2026-12-08 15:11:50, chạy 9 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized $(cat /tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-args.txt) --devices=/tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-devices.csv --cells=/tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-cells.csv --seconds=3600 --warmup=600 --seed=1 --out=/tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-rho1 && cat /tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-rho1-summary.txt
```

**Kết quả**

```text
devices 4971, cells 27018, records 1529 generated / 1301 delivered, delay p50 495.5 s p95 940.8 s, energy 2555.5 J (battery 2555.5 J), wall 9.2 s
devices 4971
cells 27018
conflicts 0
seconds 3600
warmup 600
rho 1.000
falseRate 2.000
records_generated 1529
records_delivered 1301
frames_dropped_queue 0
delay_mean_s 527.432
delay_p50_s 495.480
delay_p95_s 940.822
delay_max_s 1606.692
energy_models_J 2555.464
battery_used_J 2555.464
signal_copies 874810
wall_s 9.2
```
