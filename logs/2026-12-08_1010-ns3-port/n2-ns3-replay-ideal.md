# N2: giao thức dựng cell trong ns-3, số beacon của Python, kênh lý tưởng

- Bắt đầu: 2026-12-08 10:35:22, chạy 766 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/n2ideal --replay=/tmp/claude-0/s/300327426531/scratchpad/n2py/counts.csv --ideal && for f in nodes cells cgw routes; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n2ideal/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/n2py/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "seed": 1, "replay": true, "ideal": true, "max_loss_db": 122, "mean_neighbours": 1254.6, "deliveries": 69813033, "frames": {"advert": 42045, "repair": 7498, "report": 9942, "request": 2897}, "frames_total": 62382, "frames_per_node": 12.5, "bytes": {"advert": 2932343, "repair": 524800, "report": 663720, "request": 37940}, "channel_access_failures": 7198, "frames_received": 47803355, "nodes_missing_adverts": 0, "cells_cl_differs": 0, "cgw_pairs_differ": 1, "split_cells": 0, "cgw_pairs": 638, "simulated_s": 542, "wall_s": 765.5}
nodes: giống từng byte
cells: giống từng byte
cgw: giống từng byte
routes: giống từng byte
```
