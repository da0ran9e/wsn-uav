# N5: chia cụm theo trục bằng C++ so với p0_axis.py trên 12 bản đồ (axis480, cell c467ch-s1, seed 1)

- Bắt đầu: 2026-12-08 14:32:29, chạy 3 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
for s in kego algonquin bausau; do for d in 100 200 400 816; do m=pl-$s-$d-disc; /tmp/claude-0/s/300327426531/scratchpad/bin/p0-axis-check /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest /tmp/claude-0/s/300327426531/scratchpad/n5/axis --map $m > /dev/null; r=''; for f in axis.json axis-clusters.csv axis-ch.csv; do cmp -s /tmp/claude-0/s/300327426531/scratchpad/n5/axis/$m-$f /tmp/claude-0/s/300327426531/scratchpad/axis480/$m-$f && r="$r $f giống" || r="$r $f KHÁC"; done; echo "$m:$r"; done; done
```

**Kết quả**

```text
pl-kego-100-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-kego-200-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-kego-400-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-kego-816-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-algonquin-100-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-algonquin-200-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-algonquin-400-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-algonquin-816-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-bausau-100-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-bausau-200-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-bausau-400-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
pl-bausau-816-disc: axis.json giống axis-clusters.csv giống axis-ch.csv giống
```
