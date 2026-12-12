# Hình mục 518: --route parallel với làm mịn 1,5 và bỏ lượt quay về ngắn hơn quãng bay của một cụm, bốn bản đồ và lưới 12 bản đồ

- Bắt đầu: 2026-12-12 08:44:34, chạy 39 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
for m in pl-kego-200-disc pl-kego-816-disc pl-bausau-816-disc pl-algonquin-816-disc; do python3 paper/j1/analysis/fig_axis_1212.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest $m paper/j1/figures --what=parallel --smooth=1.5 --min-pass=1; done; python3 paper/j1/analysis/fig_axis_1212.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest all paper/j1/figures --what=parallel --smooth=1.5 --min-pass=1
```

**Kết quả**

```text
parallel kego200
parallel kego816
parallel bausau816
parallel algonquin816
grid
```
