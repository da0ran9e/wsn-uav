# N3: chỉ bước chọn CH trong ns-3, trên cell và bảng định tuyến của p0_cells.py, kênh lý tưởng, vòng 10 s

- Bắt đầu: 2026-12-08 14:32:00, chạy 308 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/n3r10 --cellsFrom=/tmp/claude-0/s/300327426531/scratchpad/n2py --ideal --stages=cells,ch --chRound=10 && for f in clusters ch; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n3r10/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/steps493/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "seed": 1, "replay": false, "ideal": true, "max_loss_db": 122, "mean_neighbours": 1254.6, "deliveries": 50843001, "frames": {}, "frames_total": 0, "frames_per_node": 0, "bytes": {}, "channel_access_failures": 0, "frames_received": 0, "reports_missing_before_repair": 0, "reports_missing_after_repair": 0, "nodes_missing_adverts": 0, "cells_cl_differs": 0, "cgw_pairs_differ": 0, "split_cells": 0, "cgw_pairs": 638, "cgw_differ_detail": [], "simulated_s": 0, "ch": {"clusters": 0, "msgs_sent": 3291, "msgs_delivered": 2876, "msgs_late": 0, "frags_sent": 3315, "frags_dropped": 469, "max_delay_s": 1.8, "failed": "dissolve round 5 (schedule round 87): map::at", "frames": {"data": 12894, "resend": 10237}, "msgs_by_type": {"entry": 229, "handover": 14, "nbrupdate": 116, "newcluster": 42, "offer": 1276, "seed": 1420, "size": 144, "updateup": 50}, "end_s": 871}, "wall_s": 306.6}
clusters: KHÁC
ch: KHÁC
```
