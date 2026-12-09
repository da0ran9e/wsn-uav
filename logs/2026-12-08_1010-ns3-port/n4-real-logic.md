# Kênh thật: phần tính của dựng cell (C++) trên số beacon đo trong n4-real, coi mọi báo cáo và quảng bá đều tới, so với kết quả giao thức trong ns-3

- Bắt đầu: 2026-12-09 01:27:34, chạy 2 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-cells-check-optimized /tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/n4real/pl-kego-200-disc-counts.csv /tmp/claude-0/s/300327426531/scratchpad/n4realchk && python3 logs/2026-12-08_1010-ns3-port/compare_cells.py /tmp/claude-0/s/300327426531/scratchpad/n4real /tmp/claude-0/s/300327426531/scratchpad/n4realchk pl-kego-200-disc
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "pairs": 357760, "usable": 64973, "split_cells": 0}
cells: 253 and 253; CL differs in 0, CH candidate differs in 0
CGW pairs: 636 and 642; same cell pair with other nodes 9, only in the first 0, only in the second 6
routing rows: 27603 and 27646; other next hop 34, other ETX 34, only in the first 204, only in the second 247
```
