# N4+N5: bảng cell lên BS (lưới rồi LoRa), BS chạy 4 thuật toán C++, kết quả xuống từng cell; cell và định tuyến từ p0_cells.py

- Bắt đầu: 2026-12-08 15:11:33, chạy 603 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/n4up --cellsFrom=/tmp/claude-0/s/300327426531/scratchpad/n2py --ideal --stages=cells,ch,up 2>/dev/null | tail -1 && python3 logs/2026-12-08_1010-ns3-port/compare_bs.py /tmp/claude-0/s/300327426531/scratchpad/n4up /tmp/claude-0/s/300327426531/scratchpad/ai487 /tmp/claude-0/s/300327426531/scratchpad/steps493 /tmp/claude-0/s/300327426531/scratchpad/axis480 pl-kego-200-disc
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "seed": 1, "replay": false, "ideal": true, "max_loss_db": 122, "mean_neighbours": 1254.6, "deliveries": 45617468, "frames": {}, "frames_total": 0, "frames_per_node": 0, "bytes": {}, "channel_access_failures": 0, "frames_received": 0, "reports_missing_before_repair": 0, "reports_missing_after_repair": 0, "nodes_missing_adverts": 0, "cells_cl_differs": 0, "cgw_pairs_differ": 0, "split_cells": 0, "cgw_pairs": 638, "cgw_differ_detail": [], "simulated_s": 0, "ch": {"clusters": 18, "msgs_sent": 4620, "msgs_delivered": 4619, "msgs_late": 0, "frags_sent": 4639, "frags_dropped": 0, "dropped_no_route": 0, "rerouted": 4, "mac_failures": 6942, "max_delay_s": 9.43, "failed": "", "frames": {"data": 34595, "resend": 6942}, "msgs_by_type": {"accept": 10, "centre": 18, "entry": 230, "handover": 21, "nbrupdate": 217, "newcluster": 46, "offer": 1276, "parent": 46, "propose": 18, "seed": 1379, "size": 1238, "updateup": 121}, "end_s": 2971}, "wall_s": 602.7}
aicells3-solver.csv: giống từng byte
aicells3-solver.json: giống (trừ thời gian chạy)
aiassign.csv: giống từng byte
aiassign.json: giống (trừ thời gian chạy)
aicost.csv: giống từng byte
aicost.json: giống từng byte
axis.json: giống từng byte
axis-clusters.csv: giống từng byte
axis-ch.csv: giống từng byte
```
