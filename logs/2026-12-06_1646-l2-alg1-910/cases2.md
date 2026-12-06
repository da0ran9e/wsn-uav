# Kiểm bước 2 (hai bản) trên bộ trường hợp của P0-DEV 9.5

- Bắt đầu: 2026-12-06 16:48:06, chạy 900 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-06_1646-l2-alg1-910/cases2.py /tmp/claude-0/s/300327426531/scratchpad/forest logs/2026-12-06_1646-l2-alg1-910/cases2.json
```

**Kết quả**

```text
FAILED {'map': 'pl-bausau-816-disc', 'kind': 'H', 'case': 'H = 3', 'cells': 886, 'H': 3, 'pieces': 1, 'heuristic': 37, 'exact': 32, 'disjoint_bound': 21, 'solver': 32, 'ok': False, 'fails': ['solver: a second run differs'], 'seconds': 633.6}
{'unit': '9/9 pass', 'H': '35/36 pass', 'cut': '108/108 pass'}
heuristic above exact: 40 of 153
slowest: (633.6, 'pl-bausau-816-disc', 'H = 3')
one cell exact 1 heuristic 1 solver 1 disjoint 1
line of 40 exact 4 heuristic 4 solver 4 disjoint 3
disc of 127, H = 20 exact 1 heuristic 1 solver 1 disjoint 1
disc of 127 exact 3 heuristic 3 solver 3 disjoint 3
ring around a lake exact 5 heuristic 5 solver 5 disjoint 4
star of six arms of 11 exact 7 heuristic 7 solver 7 disjoint 7
two pieces exact 2 heuristic 2 solver 2 disjoint 2
disc cut by a wall with one gap exact 3 heuristic 3 solver 3 disjoint 3
disc of 127, H = 1 exact 22 heuristic 23 solver 22 disjoint 13
```
