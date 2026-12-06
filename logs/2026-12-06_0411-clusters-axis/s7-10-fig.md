# Hình bước 7, 9, 10 trên Kẻ Gỗ 200/km² và bước 8, 10 trên Algonquin 816/km², seed 1

- Bắt đầu: 2026-12-06 04:45:24, chạy 9 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
bash -c 'python3 paper/j1/analysis/fig_axis_1206.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest pl-kego-200-disc paper/j1/figures --steps=7,9,10 && python3 paper/j1/analysis/fig_axis_1206.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 /tmp/claude-0/s/300327426531/scratchpad/forest pl-algonquin-816-disc paper/j1/figures --steps=8,10'
```

**Kết quả**

```text
7 {'feasible': True, 'clusters': 12, 'target': 20, 'sizes': [19, 21, 20, 18, 21, 23, 19, 22, 25, 21, 21, 23], 'cost': 0.295, 'segments': 979, 'cut_kinds': {'neck': 2, 'turn': 5, 'plain': 3, 'transit': 1}, 'to_bs': 8, 'max_hops': 3, 'max_load': 67, 'cap': 652}
9 {'changed_clusters': 0, 'swaps': 0, 'high_ch': 8}
10 {'repair_moves': 2, 'violation_before': 0.112, 'violation_after': 0.0, 'left': {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0}, 'sizes': [19, 21, 20, 18, 22, 21, 19, 23, 25, 21, 21, 23], 'hull_min': 0.656, 'width_min': 667, 'length_min': 1039, 'offset_max': 3, 'max_load': 67, 'max_hops': 3, 'pieces': 0}
8 {'split_moved': 0, 'balance_moves': 23, 'limit': 91, 'sizes': [57, 63, 82, 91, 91, 85, 84, 83, 56, 86, 51, 75], 'moved': 23, 'pieces': 0, 'max_load': 351, 'cap': 652}
10 {'repair_moves': 4, 'violation_before': 0.253, 'violation_after': 0.142, 'left': {'short': 0, 'narrow': 0, 'hollow': 1, 'far': 0}, 'sizes': [57, 63, 85, 88, 91, 85, 84, 83, 57, 85, 51, 75], 'hull_min': 0.558, 'width_min': 496, 'length_min': 1819, 'offset_max': 4, 'max_load': 348, 'max_hops': 4, 'pieces': 0}
```
