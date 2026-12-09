# N3: chọn CH trong ns-3 trên cell của Python, có phép đếm ACK nhầm và danh sách tin chưa tới (sau khi giới hạn 32 khung chờ MAC mỗi node)

- Bắt đầu: 2026-12-08 15:29:14, chạy 202 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/n3ch3 --cellsFrom=/tmp/claude-0/s/300327426531/scratchpad/n2py --ideal --stages=cells,ch 2>/dev/null | sed 's/.*"ch"/"ch"/' && for f in clusters ch; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n3ch3/pl-kego-200-disc-$f.csv /tmp/claude-0/s/300327426531/scratchpad/steps493/pl-kego-200-disc-$f.csv && echo "$f: giống từng byte" || echo "$f: KHÁC"; done
```

**Kết quả**

```text
"ch": {"clusters": 18, "msgs_sent": 4620, "msgs_delivered": 4619, "msgs_late": 0, "frags_sent": 4639, "frags_dropped": 0, "dropped_no_route": 0, "rerouted": 4, "mac_failures": 6942, "false_acks": 1, "max_delay_s": 9.43, "failed": "", "undelivered": ["4 round 187 13,-13 to 13,-17"], "frames": {"data": 34595, "resend": 6942}, "msgs_by_type": {"accept": 10, "centre": 18, "entry": 230, "handover": 21, "nbrupdate": 217, "newcluster": 46, "offer": 1276, "parent": 46, "propose": 18, "seed": 1379, "size": 1238, "updateup": 121}, "end_s": 2971}, "wall_s": 201.9}
clusters: giống từng byte
ch: giống từng byte
```
