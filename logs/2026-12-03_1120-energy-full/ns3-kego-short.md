# ns-3 mức 1, Kẻ Gỗ, chạy ngắn 240 s để đo tốc độ

- Bắt đầu: 2026-12-03 11:25:40, chạy 7 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-energy/examples/ns3.46-wsn-energy-bg-optimized $(cat /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-args.txt) --devices=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-devices.csv --cells=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/p0b-kego-cells.csv --seconds=240 --warmup=60 --seed=1 --out=/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/short-kego && cat /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/tsch/short-kego-summary.txt
```

**Kết quả**

```text
devices 20587, cells 100416, records 431 generated / 12 delivered, delay p50 105.4 s p95 146.9 s, energy 685.5 J (battery 685.5 J), wall 6.4 s
devices 20587
cells 100416
conflicts 0
seconds 240
warmup 60
rho 1.000
falseRate 2.000
records_generated 431
records_delivered 12
frames_dropped_queue 0
delay_mean_s 96.417
delay_p50_s 105.362
delay_p95_s 146.892
delay_max_s 163.188
energy_models_J 685.533
battery_used_J 685.533
signal_copies 221937
wall_s 6.4
```
