# ns-3 mức 1, Kẻ Gỗ, H = 5, rho = 1, lịch lập trên liên kết đo được

- Bắt đầu: 2026-12-03 11:29:22, chạy 81 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized $(cat /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-args.txt) --devices=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-devices.csv --cells=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-cells.csv --seconds=3600 --warmup=600 --seed=1 --out=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/kego-rho1 && cat /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/kego-rho1-summary.txt
```

**Kết quả**

```text
devices 20587, cells 102616, records 6151 generated / 5291 delivered, delay p50 438.8 s p95 787.6 s, energy 10293.6 J (battery 10293.6 J), wall 81.1 s
devices 20587
cells 102616
conflicts 0
seconds 3600
warmup 600
rho 1.000
falseRate 2.000
records_generated 6151
records_delivered 5291
frames_dropped_queue 0
delay_mean_s 467.227
delay_p50_s 438.795
delay_p95_s 787.649
delay_max_s 2872.192
energy_models_J 10293.632
battery_used_J 10293.631
signal_copies 3614553
wall_s 81.1
```
