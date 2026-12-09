# N6: lịch TSCH trên phép gán do BS tính trong ns-3 (n4-full), so với lịch dựng trên tệp của Python (n6-plan)

- Bắt đầu: 2026-12-09 01:30:10, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/p0_tsch2.py /tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/n4full /tmp/claude-0/s/300327426531/scratchpad/n4full /tmp/claude-0/s/300327426531/scratchpad/n6full --rho 1 --seed 1 && for f in devices.csv cells.csv plan.csv plan.json args.txt; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n6full/pl-kego-200-disc-$f /tmp/claude-0/s/300327426531/scratchpad/n6py/pl-kego-200-disc-$f && echo "$f: giống từng byte với lịch dựng trên tệp của Python" || echo "$f: KHÁC"; done
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "rho": 1.0, "seed": 1, "devices": 4971, "cameras": 1507, "sinks": 9, "cells": 27018, "link_cells": 7020, "max_depth": 16, "max_load_fps": 0.13333333333333333, "max_cells_tx": 21, "max_cells_rx": 66, "max_cells_device": 68, "median_J": 485.5566174544326, "max_J": 16566.443865600002}
devices.csv: giống từng byte với lịch dựng trên tệp của Python
cells.csv: giống từng byte với lịch dựng trên tệp của Python
plan.csv: giống từng byte với lịch dựng trên tệp của Python
plan.json: giống từng byte với lịch dựng trên tệp của Python
args.txt: giống từng byte với lịch dựng trên tệp của Python
```
