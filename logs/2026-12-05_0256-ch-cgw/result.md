# Chọn CH trên đồ thị cặp CGW: cụm đứt trước và sau, cell đổi cụm, chọn AI cell ở H = 5

- Bắt đầu: 2026-12-05 03:06:09, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-05_0256-ch-cgw/result.py /tmp/claude-0/s/300327426531/scratchpad/forest
```

**Kết quả**

```text
map            pairs_noCGW  split_before -> after  cells_moved rounds  sizes(cap)   CH: strong/in_cluster/was_cl  | AI H5 global base->new  cluster base->new  AI∩CH  busy%rho5 new
kego-816          0         0 ->  0          0       5   [68, 69] (69)   13/13 True  8            |  19 ->  19            29 ->  29        0    2.1
algo-816          0         0 ->  0          0      10   [69, 70] (70)   13/13 True  8            |  18 ->  18            28 ->  28        1    2.2
baus-816          0         0 ->  0          0       4   [68, 69] (69)   13/13 True  4            |  15 ->  15            22 ->  22        0    2.8
kego-400          0         0 ->  0          0       5   [38, 39] (39)   13/13 True  6            |  12 ->  12            17 ->  17        0    1.7
algo-400          0         0 ->  0          0       5   [39, 40] (40)   13/13 True  2            |  10 ->  10            19 ->  19        0    2.2
baus-400          0         0 ->  0          0       6   [38, 39] (39)   13/13 True  5            |   9 ->   9            16 ->  16        0    2.3
kego-200          4         0 ->  0         59       6   [19, 20] (20)   13/13 True  1            |   6 ->   6            13 ->  13        0    2.6
algo-200          1         0 ->  0         12       6   [19, 20] (20)   13/13 True  1            |   7 ->   7            13 ->  13        1    1.8
baus-200          0         0 ->  0          0       6   [18, 19] (19)   13/13 True  5            |   5 ->   5            13 ->  13        0    2.3
kego-100         13         2 ->  0         94       8   [8, 9] (9)   15/15 True  4            |   4 ->   4            17 ->  15        0    1.5
algo-100          3         0 ->  0         76       4   [8, 9] (9)   14/14 True  4            |   4 ->   4            14 ->  14        1    2.1
baus-100          0         0 ->  0          0       3   [8, 9] (9)   14/14 True  5            |   3 ->   3            14 ->  14        0    3.1
```
