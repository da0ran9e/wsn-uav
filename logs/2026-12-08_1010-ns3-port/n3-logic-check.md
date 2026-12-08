# N3: logic chọn CH phân tán bằng C++ (bản build ns-3, mọi bản tin tới kịp) so với p0_ch.py

- Bắt đầu: 2026-12-08 10:55:30, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-ch-check-optimized /tmp/claude-0/s/300327426531/scratchpad/n2py pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/n3cpp2 && for f in clusters ch; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n3cpp2/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/steps493/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done
```

**Kết quả**

```text
{"cells": 253, "size_target": 20, "clusters": 18, "msgs": {"accept": 10, "centre": 18, "entry": 230, "handover": 21, "nbrupdate": 217, "newcluster": 46, "offer": 1276, "parent": 46, "propose": 18, "seed": 1379, "size": 1238, "updateup": 121}, "active_rounds": {"balance": 27, "centre": 1, "dissolve": 9, "gather": 3, "seed": 5, "sizes": 1, "wave": 4}}
clusters: giống từng byte
ch: giống từng byte
```
