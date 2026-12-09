# N2+N3: dựng cell (có vá báo cáo) rồi chọn CH trong ns-3, số beacon của Python, kênh lý tưởng khi dựng cell, kênh rừng sau đó

- Bắt đầu: 2026-12-08 14:58:23, chạy 647 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/n3full --replay=/tmp/claude-0/s/300327426531/scratchpad/n2py/counts.csv --ideal --stages=cells,ch 2>/dev/null && for f in nodes cells cgw routes; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n3full/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/n2py/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done; for f in clusters ch; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n3full/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/steps493/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "seed": 1, "replay": true, "ideal": true, "max_loss_db": 122, "mean_neighbours": 1254.6, "deliveries": 101207203, "frames": {"advert": 42106, "repair": 7479, "report": 9942, "report_repair": 94, "report_request": 184, "request": 2803}, "frames_total": 62608, "frames_per_node": 12.6, "bytes": {"advert": 2938840, "repair": 525903, "report": 663720, "report_repair": 6194, "report_request": 1108, "request": 37300}, "channel_access_failures": 7199, "frames_received": 48080147, "reports_missing_before_repair": 192, "reports_missing_after_repair": 0, "nodes_missing_adverts": 0, "cells_cl_differs": 0, "cgw_pairs_differ": 0, "split_cells": 0, "cgw_pairs": 638, "cgw_differ_detail": [], "simulated_s": 583, "ch": {"clusters": 18, "msgs_sent": 4620, "msgs_delivered": 4619, "msgs_late": 0, "frags_sent": 4639, "frags_dropped": 0, "dropped_no_route": 0, "rerouted": 4, "mac_failures": 7179, "max_delay_s": 5.49, "failed": "", "frames": {"data": 34368, "resend": 7179}, "msgs_by_type": {"accept": 10, "centre": 18, "entry": 230, "handover": 21, "nbrupdate": 217, "newcluster": 46, "offer": 1276, "parent": 46, "propose": 18, "seed": 1379, "size": 1238, "updateup": 121}, "end_s": 3554}, "wall_s": 646.6}
nodes: giống từng byte
cells: giống từng byte
cgw: giống từng byte
routes: giống từng byte
clusters: giống từng byte
ch: giống từng byte
```
