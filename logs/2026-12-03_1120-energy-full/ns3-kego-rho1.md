# ns-3 mức 1, Kẻ Gỗ, H = 5, rho = 1, một giờ sau 10 phút làm nóng

- Bắt đầu: 2026-12-03 11:25:59, chạy 74 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized $(cat /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-args.txt) --devices=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-devices.csv --cells=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-cells.csv --seconds=3600 --warmup=600 --seed=1 --out=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/kego-rho1 && cat /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/kego-rho1-summary.txt
```

**Kết quả**

```text
devices 20587, cells 100416, records 6151 generated / 4704 delivered, delay p50 450.6 s p95 1016.9 s, energy 10278.7 J (battery 10278.7 J), wall 74.0 s
devices 20587
cells 100416
conflicts 0
seconds 3600
warmup 600
rho 1.000
falseRate 2.000
records_generated 6151
records_delivered 4704
frames_dropped_queue 98
delay_mean_s 517.613
delay_p50_s 450.596
delay_p95_s 1016.882
delay_max_s 3485.096
energy_models_J 10278.718
battery_used_J 10278.718
signal_copies 3519123
wall_s 74.0
```
