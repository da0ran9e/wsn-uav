# Hình mục 514-517: ba khung (trục chính; dải khoảng cách ưu tiên, lượt chính, các lượt quay về; đường bay) trên bốn bản đồ, và lưới 12 bản đồ

- Bắt đầu: 2026-12-12 08:31:09, chạy 43 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
for m in pl-kego-200-disc pl-bausau-816-disc pl-algonquin-816-disc pl-kego-816-disc; do python3 paper/j1/analysis/fig_axis_1212.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest $m paper/j1/figures --what=parallel; done; python3 paper/j1/analysis/fig_axis_1212.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest all paper/j1/figures --what=parallel
```

**Kết quả**

```text
parallel kego200
parallel bausau816
parallel algonquin816
parallel kego816
grid
```
