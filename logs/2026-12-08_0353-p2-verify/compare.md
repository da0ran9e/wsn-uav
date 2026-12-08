# Pha 2: so sánh từng cặp chính sách trên cùng nhiệm vụ

- Bắt đầu: 2026-12-08 04:17:16, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav/paper/j1/analysis`

**Lệnh**

```bash
python3 p2_compare.py /tmp/claude-0/s/300327426531/scratchpad/p2/pl-kego-200-disc-p2.csv
```

**Kết quả**

```text
missions 1000, target cell recorded 0.719
bound            recorded P50   13.6 P90   16.0 | not recorded P50   13.6 P90   16.2 found 1.000 | found at the first verification 1.000 | battery change 0.000
oracle           recorded P50   19.4 P90   25.4 | not recorded P50   19.0 P90   25.0 found 1.000 | found at the first verification 1.000 | battery change 0.000
weight           recorded P50   22.1 P90   41.6 | not recorded P50   47.4 P90  122.7 found 0.929 | found at the first verification 0.067 | battery change 0.225
greedy           recorded P50   20.6 P90   31.4 | not recorded P50   30.5 P90   96.8 found 0.964 | found at the first verification 0.067 | battery change 0.190
plan             recorded P50   18.8 P90   32.5 | not recorded P50   27.7 P90   91.1 found 0.968 | found at the first verification 0.387 | battery change 0.164
plan-nowait      recorded P50   19.4 P90   29.8 | not recorded P50   28.7 P90   90.3 found 0.968 | found at the first verification 0.130 | battery change 0.174
plan-noredirect  recorded P50   18.8 P90   34.9 | not recorded P50   27.7 P90   88.8 found 0.968 | found at the first verification 0.372 | battery change 0.166
plan-only        recorded P50   21.1 P90   32.4 | not recorded P50   30.3 P90   94.9 found 0.964 | found at the first verification 0.057 | battery change 0.191
plan-ground      recorded P50   22.1 P90   34.3 | not recorded P50   31.3 P90   94.8 found 0.964 | found at the first verification 0.466 | battery change 0.129
plan: found without a battery change up to 34.2 min; with one from 42.6 min
plan vs bound            faster 0.000 slower 0.950 equal 0.050; P50 +6.59 [+6.20, +6.90]; P90 +39.82 [+36.53, +44.85]
plan vs oracle           faster 0.492 slower 0.462 equal 0.046; P50 +0.82 [+0.19, +1.43]; P90 +30.60 [+27.31, +35.59]
plan vs weight           faster 0.781 slower 0.149 equal 0.070; P50 -3.47 [-3.83, -3.05]; P90 -9.86 [-25.76, -5.48]
plan vs greedy           faster 0.718 slower 0.206 equal 0.076; P50 -2.29 [-2.70, -1.77]; P90 -2.92 [-5.76, -0.62]
plan vs plan-nowait      faster 0.615 slower 0.274 equal 0.111; P50 -0.92 [-1.19, -0.59]; P90 +1.21 [-1.88, +2.83]
plan vs plan-noredirect  faster 0.038 slower 0.010 equal 0.952; P50 -0.02 [-0.14, +0.01]; P90 -0.01 [-1.03, +0.75]
plan vs plan-only        faster 0.720 slower 0.181 equal 0.099; P50 -2.51 [-2.86, -2.18]; P90 -0.88 [-3.45, +0.92]
plan vs plan-ground      faster 0.762 slower 0.118 equal 0.120; P50 -3.71 [-4.19, -3.38]; P90 -3.32 [-5.50, +0.68]
```
