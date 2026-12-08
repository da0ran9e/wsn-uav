# Pha 2: hình từng bước trên nhiệm vụ 693 và phân bố T*

- Bắt đầu: 2026-12-08 04:17:17, chạy 5 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav/paper/j1/analysis`

**Lệnh**

```bash
python3 fig_p2_1208.py /tmp/claude-0/s/300327426531/scratchpad/steps493 /tmp/claude-0/s/300327426531/scratchpad/forest /tmp/claude-0/s/300327426531/scratchpad/p2/pl-kego-200-disc-p2.csv ../figures --mission 693
```

**Kết quả**

```text
1 mission {'trail': 7, 'records': 4, 'target_recorded': False, 'strong_false': 2}
2 reports {'first': np.float64(6.9), 'last': np.float64(17.1), 'target_region': 12.9}
3 weights [{'t': 6.9, 'top': 0.006, 'target': 0.005, 'due': 0.119, 'reported': 1}, {'t': 12.9, 'top': 0.369, 'target': 0.046, 'due': 0.02, 'reported': 4}, {'t': np.float64(18.0), 'top': 0.188, 'target': 0.119, 'due': 0.0, 'reported': 9}]
4 plan {'t': 12.9, 'cells': 12, 'ratio_sum_min': 5.35, 'oropt_sum_min': 5.29, 'changed': True, 'first_ratio': (14, -16), 'first_oropt': (14, -16)}
5 timeline {'plan': np.float64(19.7), 'greedy': np.float64(28.1)}
6 flight {'plan': 4, 'greedy': 11}
7 cdf {'oracle': {'p50': 19.4, 'p90': 25.3}, 'weight': {'p50': 23.6, 'p90': 65.8}, 'greedy': {'p50': 22.5, 'p90': 58.8}, 'plan': {'p50': 20.2, 'p90': 55.9}}
decisions 9 picks [0, 3, 8] plan shown 3 go decisions [3, 4, 5, 6, 7, 8]
```
