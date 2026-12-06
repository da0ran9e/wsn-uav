# Bước 1–3 (đồ thị LoRa, độ sâu, trục giữa) trên 12 bản đồ, seed 1; chỗ rẽ nhánh đếm theo nhóm cell kề nhau

- Bắt đầu: 2026-12-06 04:23:02, chạy 9 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash -c 'for s in kego algonquin bausau; do for d in 100 200 400 816; do python3 paper/j1/analysis/p0_axis.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest /tmp/claude-0/s/300327426531/scratchpad/axis480 --map pl-$s-$d-disc; done; done'
```

**Kết quả**

```text
{"1": {"lora": 159, "high": 28, "reachable": 159, "dropped": 0, "links": 2375, "hops": {"2": 119, "1": 28, "3": 12}}, "2": {"networked": 128, "filled": 0, "holes": 0, "hole_sizes": [], "max_depth": 3, "depth": {"1": 64, "2": 47, "3": 17}}, "3": {"anchors": 69, "thinned": 72, "pruned": 29, "axis": 26, "pieces": 1, "ends": 2, "junctions": 0}}
{"1": {"lora": 235, "high": 42, "reachable": 235, "dropped": 0, "links": 5532, "hops": {"2": 173, "1": 33, "3": 29}}, "2": {"networked": 253, "filled": 3, "holes": 2, "hole_sizes": [1, 2], "max_depth": 4, "depth": {"1": 105, "2": 87, "3": 54, "4": 10}}, "3": {"anchors": 139, "thinned": 140, "pruned": 56, "axis": 46, "pieces": 1, "ends": 4, "junctions": 2}}
{"1": {"lora": 472, "high": 96, "reachable": 472, "dropped": 0, "links": 23367, "hops": {"2": 350, "1": 68, "3": 54}}, "2": {"networked": 500, "filled": 4, "holes": 3, "hole_sizes": [1, 1, 2], "max_depth": 5, "depth": {"1": 178, "2": 145, "3": 101, "4": 61, "5": 19}}, "3": {"anchors": 242, "thinned": 260, "pruned": 108, "axis": 87, "pieces": 1, "ends": 5, "junctions": 3}}
{"1": {"lora": 977, "high": 185, "reachable": 977, "dropped": 0, "links": 97719, "hops": {"2": 745, "1": 118, "3": 114}}, "2": {"networked": 895, "filled": 1, "holes": 2, "hole_sizes": [1, 4], "max_depth": 7, "depth": {"1": 276, "2": 222, "3": 180, "4": 109, "5": 63, "6": 34, "7": 12}}, "3": {"anchors": 407, "thinned": 417, "pruned": 167, "axis": 150, "pieces": 1, "ends": 8, "junctions": 8}}
{"1": {"lora": 126, "high": 22, "reachable": 126, "dropped": 0, "links": 1537, "hops": {"3": 25, "2": 90, "1": 11}}, "2": {"networked": 125, "filled": 2, "holes": 1, "hole_sizes": [2], "max_depth": 3, "depth": {"1": 70, "2": 45, "3": 12}}, "3": {"anchors": 79, "thinned": 79, "pruned": 25, "axis": 32, "pieces": 1, "ends": 5, "junctions": 2}}
{"1": {"lora": 257, "high": 49, "reachable": 257, "dropped": 0, "links": 6959, "hops": {"2": 175, "3": 57, "1": 25}}, "2": {"networked": 254, "filled": 0, "holes": 1, "hole_sizes": [3], "max_depth": 5, "depth": {"1": 112, "2": 80, "3": 44, "4": 16, "5": 2}}, "3": {"anchors": 129, "thinned": 137, "pruned": 44, "axis": 59, "pieces": 1, "ends": 4, "junctions": 3}}
{"1": {"lora": 514, "high": 105, "reachable": 514, "dropped": 0, "links": 27855, "hops": {"3": 105, "2": 361, "1": 48}}, "2": {"networked": 510, "filled": 2, "holes": 2, "hole_sizes": [2, 8], "max_depth": 7, "depth": {"1": 176, "2": 139, "3": 93, "4": 63, "5": 31, "6": 9, "7": 1}}, "3": {"anchors": 239, "thinned": 249, "pruned": 93, "axis": 97, "pieces": 1, "ends": 5, "junctions": 3}}
{"1": {"lora": 1038, "high": 192, "reachable": 1038, "dropped": 0, "links": 107560, "hops": {"2": 773, "3": 201, "1": 64}}, "2": {"networked": 904, "filled": 4, "holes": 4, "hole_sizes": [2, 2, 4, 14], "max_depth": 8, "depth": {"1": 256, "2": 209, "3": 158, "4": 119, "5": 88, "6": 51, "7": 22, "8": 5}}, "3": {"anchors": 365, "thinned": 385, "pruned": 165, "axis": 144, "pieces": 1, "ends": 4, "junctions": 6}}
{"1": {"lora": 135, "high": 23, "reachable": 135, "dropped": 0, "links": 1955, "hops": {"2": 93, "1": 14, "3": 27, "4": 1}}, "2": {"networked": 119, "filled": 0, "holes": 0, "hole_sizes": [], "max_depth": 5, "depth": {"1": 46, "2": 33, "3": 22, "4": 15, "5": 3}}, "3": {"anchors": 60, "thinned": 62, "pruned": 30, "axis": 15, "pieces": 1, "ends": 2, "junctions": 0}}
{"1": {"lora": 238, "high": 42, "reachable": 238, "dropped": 0, "links": 6589, "hops": {"2": 194, "1": 23, "3": 21}}, "2": {"networked": 244, "filled": 0, "holes": 0, "hole_sizes": [], "max_depth": 6, "depth": {"1": 74, "2": 57, "3": 45, "4": 33, "5": 23, "6": 12}}, "3": {"anchors": 112, "thinned": 116, "pruned": 54, "axis": 34, "pieces": 1, "ends": 4, "junctions": 2}}
{"1": {"lora": 491, "high": 100, "reachable": 491, "dropped": 0, "links": 28147, "hops": {"3": 75, "2": 354, "1": 62}}, "2": {"networked": 500, "filled": 0, "holes": 0, "hole_sizes": [], "max_depth": 9, "depth": {"1": 113, "2": 92, "3": 75, "4": 65, "5": 53, "6": 42, "7": 32, "8": 22, "9": 6}}, "3": {"anchors": 188, "thinned": 202, "pruned": 79, "axis": 81, "pieces": 1, "ends": 6, "junctions": 4}}
{"1": {"lora": 1022, "high": 189, "reachable": 1022, "dropped": 0, "links": 121598, "hops": {"2": 788, "1": 119, "3": 115}}, "2": {"networked": 886, "filled": 0, "holes": 0, "hole_sizes": [], "max_depth": 12, "depth": {"1": 156, "2": 130, "3": 113, "4": 99, "5": 87, "6": 77, "7": 65, "8": 55, "9": 47, "10": 33, "11": 21, "12": 3}}, "3": {"anchors": 297, "thinned": 312, "pruned": 149, "axis": 100, "pieces": 1, "ends": 6, "junctions": 4}}
```
