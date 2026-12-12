# Mục 518: quét mức làm mịn ranh giới đất liền (1; 1,5; 2; 2,5; 3 khoảng cách cell) cho --route parallel trên 12 bản đồ, đếm lượt quay về ngắn hơn quãng bay của một cụm

- Bắt đầu: 2026-12-12 08:37:46, chạy 27 s, mã thoát 1
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-12_0837-axis-smooth-level/compare_level.py logs/2026-12-12_0837-axis-smooth-level/sweep.json s1=--route,parallel s15=--route,parallel,--smooth,1.5 s2=--route,parallel,--smooth,2 s25=--route,parallel,--smooth,2.5 s3=--route,parallel,--smooth,3
```

**Kết quả**

```text
pl-kego-100-disc       s1         total  21.1 km (flight  14.8, transit   2.3, U 1) sharp   3 turn   37.8 deg/km t90  5.6 off 1.14/3 first/last 1.19/0.81 beyond  0 K 13 cv 0.15 viol 2 hull 0.66 entries 1 small 0/1 (0.0 km, cluster 0.91 km) 0.3s
pl-kego-100-disc       s15        total  19.8 km (flight  13.1, transit   2.8, U 1) sharp   1 turn   39.5 deg/km t90  5.2 off 1.34/3 first/last 1.34/1.12 beyond  0 K 12 cv 0.14 viol 5 hull 0.66 entries 1 small 0/1 (0.0 km, cluster 0.79 km) 0.2s
pl-kego-100-disc       s2         total  20.4 km (flight  14.5, transit   2.5, U 0) sharp   9 turn   34.7 deg/km t90  5.8 off 1.26/4 first/last 1.19/0.94 beyond  1 K 11 cv 0.08 viol 3 hull 0.67 entries 1 small 0/1 (0.0 km, cluster 1.09 km) 0.1s
pl-kego-100-disc       s25        total  18.8 km (flight   9.1, transit   0.0, U 0) sharp   4 turn   30.3 deg/km t90  5.0 off 1.42/4 first/last 1.56/1.59 beyond  1 K 11 cv 0.10 viol 5 hull 0.58 entries 1 small 0/0 (0.0 km, cluster 0.82 km) 0.1s
pl-kego-100-disc       s3         total  18.0 km (flight  12.4, transit   0.8, U 0) sharp  10 turn   48.8 deg/km t90  4.9 off 1.38/4 first/last 1.19/1.78 beyond  4 K 12 cv 0.12 viol 7 hull 0.66 entries 1 small 0/1 (0.0 km, cluster 0.96 km) 0.2s
pl-kego-200-disc       s1         total  26.6 km (flight  19.9, transit   2.6, U 0) sharp   6 turn   41.6 deg/km t90  7.0 off 1.14/3 first/last 1.30/0.97 beyond  0 K 12 cv 0.09 viol 0 hull 0.70 entries 1 small 1/3 (0.87 km, cluster 1.44 km) 0.4s
pl-kego-200-disc       s15        total  27.1 km (flight  19.9, transit   3.4, U 0) sharp   2 turn   42.1 deg/km t90  7.2 off 1.10/3 first/last 0.87/0.86 beyond  0 K 13 cv 0.16 viol 0 hull 0.68 entries 1 small 1/3 (1.08 km, cluster 1.27 km) 0.4s
pl-kego-200-disc       s2         total  26.2 km (flight  18.2, transit   1.1, U 0) sharp   1 turn   38.7 deg/km t90  6.9 off 1.33/4 first/last 1.37/0.97 beyond  3 K 12 cv 0.13 viol 1 hull 0.66 entries 1 small 0/1 (0.0 km, cluster 1.42 km) 0.3s
pl-kego-200-disc       s25        total  29.2 km (flight  20.6, transit   1.9, U 0) sharp   3 turn   45.5 deg/km t90  7.5 off 1.16/3 first/last 1.33/0.76 beyond  0 K 12 cv 0.13 viol 0 hull 0.68 entries 1 small 0/2 (0.0 km, cluster 1.56 km) 0.4s
pl-kego-200-disc       s3         total  27.7 km (flight  19.2, transit   1.7, U 0) sharp   4 turn   44.9 deg/km t90  6.8 off 1.27/4 first/last 1.57/0.79 beyond  2 K 13 cv 0.18 viol 1 hull 0.68 entries 1 small 0/2 (0.0 km, cluster 1.34 km) 0.3s
pl-kego-400-disc       s1         total  37.0 km (flight  29.6, transit   6.8, U 0) sharp   6 turn   59.9 deg/km t90  8.7 off 1.16/3 first/last 1.22/0.90 beyond  0 K 14 cv 0.21 viol 0 hull 0.67 entries 1 small 1/3 (1.03 km, cluster 1.63 km) 1.3s
pl-kego-400-disc       s15        total  34.6 km (flight  27.2, transit   2.7, U 0) sharp   4 turn   54.3 deg/km t90  9.3 off 1.14/3 first/last 1.19/0.82 beyond  0 K 14 cv 0.25 viol 0 hull 0.73 entries 1 small 2/3 (1.18 km, cluster 1.75 km) 1.3s
pl-kego-400-disc       s2         total  37.1 km (flight  27.9, transit   3.9, U 0) sharp   3 turn   45.7 deg/km t90  9.3 off 1.18/3 first/last 1.33/0.82 beyond  0 K 14 cv 0.22 viol 0 hull 0.66 entries 1 small 3/4 (3.0 km, cluster 1.71 km) 1.3s
pl-kego-400-disc       s25        total  37.4 km (flight  27.7, transit   2.5, U 0) sharp   2 turn   49.2 deg/km t90  9.6 off 1.18/5 first/last 1.32/0.81 beyond  5 K 13 cv 0.20 viol 4 hull 0.64 entries 1 small 0/3 (0.0 km, cluster 1.94 km) 1.6s
pl-kego-400-disc       s3         total  37.7 km (flight  27.5, transit   1.4, U 0) sharp   2 turn   44.8 deg/km t90  9.9 off 1.11/5 first/last 1.32/0.82 beyond  7 K 14 cv 0.27 viol 3 hull 0.61 entries 1 small 0/2 (0.0 km, cluster 1.86 km) 1.7s
pl-kego-816-disc       s1         total  40.4 km (flight  33.9, transit  10.1, U 1) sharp   9 turn   63.5 deg/km t90 10.9 off 1.54/4 first/last 1.58/1.14 beyond  0 K 16 cv 0.33 viol 0 hull 0.68 entries 1 small 3/7 (2.84 km, cluster 1.43 km) 3.4s
pl-kego-816-disc       s15        total  32.9 km (flight  24.7, transit   1.4, U 0) sharp   4 turn   61.8 deg/km t90  9.0 off 1.59/4 first/last 1.58/1.31 beyond  0 K 11 cv 0.12 viol 0 hull 0.69 entries 1 small 2/3 (2.8 km, cluster 2.12 km) 2.9s
pl-kego-816-disc       s2         total  33.4 km (flight  26.4, transit   2.2, U 1) sharp   4 turn   64.0 deg/km t90  9.0 off 1.59/4 first/last 1.63/1.26 beyond  0 K 11 cv 0.12 viol 0 hull 0.72 entries 1 small 2/4 (0.93 km, cluster 2.12 km) 3.1s
pl-kego-816-disc       s25        total  32.7 km (flight  25.9, transit   2.0, U 1) sharp   5 turn   57.0 deg/km t90  8.8 off 1.69/6 first/last 1.69/1.37 beyond  4 K 11 cv 0.12 viol 2 hull 0.70 entries 1 small 1/2 (1.0 km, cluster 2.1 km) 3.0s
pl-kego-816-disc       s3         total  37.7 km (flight  28.7, transit   3.6, U 0) sharp   4 turn   59.3 deg/km t90  9.6 off 1.60/5 first/last 1.76/1.41 beyond  3 K 13 cv 0.34 viol 3 hull 0.66 entries 1 small 2/3 (2.41 km, cluster 1.93 km) 3.0s
pl-algonquin-100-disc  s1         total  28.1 km (flight  20.4, transit   6.6, U 1) sharp  34 turn   58.6 deg/km t90  6.9 off 1.11/3 first/last 1.26/0.81 beyond  0 K 12 cv 0.21 viol 2 hull 0.67 entries 2 small 0/3 (0.0 km, cluster 1.08 km) 0.2s
pl-algonquin-100-disc  s15        total  22.6 km (flight  14.7, transit   1.7, U 0) sharp  17 turn   45.1 deg/km t90  5.6 off 1.06/3 first/last 1.42/1.19 beyond  0 K 12 cv 0.15 viol 1 hull 0.66 entries 1 small 0/1 (0.0 km, cluster 1.09 km) 0.2s
pl-algonquin-100-disc  s2         total  22.4 km (flight  13.6, transit   2.2, U 0) sharp  14 turn   39.7 deg/km t90  5.6 off 1.54/5 first/last 1.68/2.13 beyond  7 K 11 cv 0.12 viol 9 hull 0.63 entries 1 small 0/1 (0.0 km, cluster 1.04 km) 0.2s
pl-algonquin-100-disc  s25        total  21.1 km (flight  12.2, transit   1.9, U 0) sharp   8 turn   35.6 deg/km t90  5.1 off 1.43/4 first/last 1.55/1.39 beyond  1 K 12 cv 0.19 viol 9 hull 0.58 entries 1 small 0/1 (0.0 km, cluster 0.86 km) 0.2s
Traceback (most recent call last):
  File "/home/user/wsn-uav/logs/2026-12-12_0837-axis-smooth-level/compare_level.py", line 87, in <module>
    main()
  File "/home/user/wsn-uav/logs/2026-12-12_0837-axis-smooth-level/compare_level.py", line 76, in main
    c = P.run(f"{S}/c467ch-s1", S, m, P.args([f"{S}/c467ch-s1", S, "/dev/null", "--map", m] + extra))
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/user/wsn-uav/paper/j1/analysis/p0_axis.py", line 1243, in run
    f(c)
  File "/home/user/wsn-uav/paper/j1/analysis/p0_axis.py", line 991, in step8
    own = dict(c.cluster_of)
               ^^^^^^^^^^^^
AttributeError: 'Ctx' object has no attribute 'cluster_of'. Did you mean: 'clusters'?
```
