# N2: logic dựng cell bằng C++ (bản build ns-3) so với p0_cells.py, cùng số beacon

- Bắt đầu: 2026-12-08 10:30:54, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
for mode in '' '--computed'; do rm -f /tmp/claude-0/s/300327426531/scratchpad/n2cpp/*.csv; LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-cells-check-optimized /tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/n2py/counts.csv /tmp/claude-0/s/300327426531/scratchpad/n2cpp $mode; for f in nodes cells cgw routes; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n2cpp/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/n2py/pl-kego-200-disc-$f.csv && echo "$mode $f: giống từng byte" || echo "$mode $f: KHÁC"; done; done
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "pairs": 74719, "usable": 42545, "split_cells": 0}
 nodes: giống từng byte
 cells: giống từng byte
 cgw: giống từng byte
 routes: giống từng byte
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "pairs": 74719, "usable": 42545, "split_cells": 0}
--computed nodes: giống từng byte
--computed cells: giống từng byte
--computed cgw: giống từng byte
--computed routes: giống từng byte
```
