# Trọn chuỗi với số beacon của Python và kênh lý tưởng khi dựng cell, mã cuối của mục 502 (gói tin mang cell, xác nhận đầu cuối ở bước chọn CH và trên lưới, lọc bản trùng, trace); so mọi tệp với Python

- Bắt đầu: 2026-12-09 02:46:44, chạy 1422 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/e3full --replay=/tmp/claude-0/s/300327426531/scratchpad/n2py/counts.csv --ideal --stages=cells,ch,up --trace=/tmp/claude-0/s/300327426531/scratchpad/e3full/trace.csv.gz 2>/dev/null | tail -1 && for f in nodes cells cgw routes; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/e3full/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/n2py/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done; for f in clusters ch; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/e3full/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/steps493/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done; python3 logs/2026-12-08_1010-ns3-port/compare_bs.py /tmp/claude-0/s/300327426531/scratchpad/e3full /tmp/claude-0/s/300327426531/scratchpad/ai487 /tmp/claude-0/s/300327426531/scratchpad/steps493 /tmp/claude-0/s/300327426531/scratchpad/axis480 pl-kego-200-disc; python3 -c "import json; u=json.load(open('/tmp/claude-0/s/300327426531/scratchpad/e3full/pl-kego-200-disc-up.json')); print('done', u['done'], 'tables_at_bs', u['tables_at_bs'], 'cells_reached', u['cells_reached'], 'mesh', u['mesh_all'])"
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "seed": 1, "replay": true, "ideal": true, "max_loss_db": 122, "mean_neighbours": 1254.6, "deliveries": 140205849, "frames": {"advert": 42531, "repair": 7706, "report": 9942, "report_repair": 95, "report_request": 188, "request": 2880}, "frames_total": 63342, "frames_per_node": 12.7, "bytes": {"advert": 2969688, "repair": 542617, "report": 683604, "report_repair": 6443, "report_request": 1134, "request": 66597}, "channel_access_failures": 7510, "frames_received": 48165962, "reports_missing_before_repair": 201, "reports_missing_after_repair": 0, "nodes_missing_adverts": 0, "cells_cl_differs": 0, "cgw_pairs_differ": 0, "split_cells": 0, "cgw_pairs": 638, "cgw_differ_detail": [], "simulated_s": 583, "ch": {"clusters": 18, "msgs_sent": 4620, "msgs_delivered": 4620, "msgs_late": 0, "frags_sent": 4639, "frags_dropped": 0, "dropped_no_route": 0, "rerouted": 4, "mac_failures": 11315, "false_acks": 1, "unmatched_confirms": 0, "e2e": true, "e2e_acks_sent": 4614, "e2e_acked": 4604, "e2e_retx": 16, "e2e_gave_up": 0, "dup_frags": 248, "dup_dropped": 1316, "max_delay_s": 3.58, "failed": "", "undelivered": [], "frames": {"data": 60586, "resend": 11315}, "msgs_by_type": {"accept": 10, "centre": 18, "entry": 230, "handover": 21, "nbrupdate": 217, "newcluster": 46, "offer": 1276, "parent": 46, "propose": 18, "seed": 1379, "size": 1238, "updateup": 121}, "end_s": 3554}, "wall_s": 1421.6}
nodes: giống từng byte
cells: giống từng byte
cgw: giống từng byte
routes: giống từng byte
clusters: giống từng byte
ch: giống từng byte
aicells3-solver.csv: giống từng byte
aicells3-solver.json: giống (trừ thời gian chạy)
aiassign.csv: giống từng byte
aiassign.json: giống (trừ thời gian chạy)
aicost.csv: giống từng byte
aicost.json: giống từng byte
axis.json: giống từng byte
axis-clusters.csv: giống từng byte
axis-ch.csv: giống từng byte
done True tables_at_bs 253 cells_reached 253 mesh {'msgs_sent': 741, 'msgs_delivered': 741, 'frags': 4064, 'frames': 21353, 'resent': 3367, 'bytes': 1937663, 'dropped_no_route': 0, 'dropped_retries': 0, 'false_acks': 0, 'unmatched_confirms': 0, 'at_cl_not_target': 0, 'dup_dropped': 378, 'e2e_acks_sent': 679, 'e2e_acked': 673, 'e2e_retx': 0, 'e2e_gave_up': 0, 'max_delay_s': 6.26}
```
