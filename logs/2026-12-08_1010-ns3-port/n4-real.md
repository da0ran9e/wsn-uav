# Pha 0 trên kênh rừng thật trong ns-3: beacon thật, dựng cell, chọn CH, bảng cell lên BS (lưới, LoRa), BS tính, kết quả xuống

- Bắt đầu: 2026-12-08 15:29:34, chạy 661 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/n4real --stages=cells,ch,up 2>/dev/null | tail -1
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "seed": 1, "replay": false, "ideal": false, "max_loss_db": 122, "mean_neighbours": 1254.6, "deliveries": 77579616, "frames": {"advert": 45491, "beacon": 39768, "repair": 6362, "report": 9944, "report_repair": 5776, "report_request": 8103, "request": 1498}, "frames_total": 116942, "frames_per_node": 23.5, "bytes": {"advert": 3187573, "beacon": 755592, "repair": 451630, "report": 699544, "report_repair": 408461, "report_request": 68484, "request": 12121}, "channel_access_failures": 21, "frames_received": 5904878, "reports_missing_before_repair": 11503, "reports_missing_after_repair": 5164, "nodes_missing_adverts": 0, "cells_cl_differs": 0, "cgw_pairs_differ": 0, "split_cells": 0, "cgw_pairs": 636, "cgw_differ_detail": [], "simulated_s": 664, "ch": {"clusters": 18, "msgs_sent": 4648, "msgs_delivered": 4648, "msgs_late": 0, "frags_sent": 4666, "frags_dropped": 0, "dropped_no_route": 0, "rerouted": 6, "mac_failures": 7916, "false_acks": 0, "max_delay_s": 9.66, "failed": "", "undelivered": [], "frames": {"data": 32968, "resend": 7916}, "msgs_by_type": {"accept": 12, "centre": 18, "entry": 230, "handover": 23, "nbrupdate": 221, "newcluster": 47, "offer": 1272, "parent": 47, "propose": 22, "seed": 1391, "size": 1238, "updateup": 127}, "end_s": 3635}, "wall_s": 660.1}
```
