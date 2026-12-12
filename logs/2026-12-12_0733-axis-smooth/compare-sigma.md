# Đường trên biên làm mịn, dung sai 1 chỉ cho cell ngoài biên mịn, làn thành vòng kẹp tóc; làm mịn 1, 1,5, 2 khoảng cách cell

- Bắt đầu: 2026-12-12 07:38:36, chạy 62 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-12_0733-axis-smooth/compare_smooth.py logs/2026-12-12_0733-axis-smooth/compare-sigma.json s1.0=--route,smooth,--smooth,1.0 s1.5=--route,smooth,--smooth,1.5 s2.0=--route,smooth,--smooth,2.0
```

**Kết quả**

```text
pl-kego-100-disc       s1.0       total  23.4 km (flight  13.9, transit   1.1, U 1) sharp  32 turn   82.6 deg/km t90  6.5 off 1.32/4 beyond  1 K 11 cv 0.19 viol 5 hull 0.64 entries 2 0.2s
pl-kego-100-disc       s1.5       total  18.8 km (flight  12.8, transit   2.2, U 1) sharp  19 turn   81.0 deg/km t90  5.3 off 1.34/4 beyond  2 K 11 cv 0.06 viol 6 hull 0.56 entries 1 0.2s
pl-kego-100-disc       s2.0       total  25.9 km (flight  22.5, transit   4.4, U 2) sharp  45 turn   83.9 deg/km t90  7.4 off 1.12/4 beyond  1 K 12 cv 0.22 viol 2 hull 0.66 entries 2 0.2s
pl-kego-200-disc       s1.0       total  41.2 km (flight  34.4, transit   5.9, U 2) sharp  32 turn   98.7 deg/km t90 11.8 off 0.84/4 beyond  2 K 13 cv 0.21 viol 1 hull 0.65 entries 1 0.7s
pl-kego-200-disc       s1.5       total  30.4 km (flight  28.3, transit   6.1, U 2) sharp  21 turn   75.9 deg/km t90  7.3 off 0.99/3 beyond  0 K 13 cv 0.15 viol 0 hull 0.65 entries 1 0.5s
pl-kego-200-disc       s2.0       total  29.6 km (flight  26.1, transit   5.2, U 2) sharp  19 turn   80.5 deg/km t90  8.0 off 0.96/3 beyond  0 K 15 cv 0.32 viol 1 hull 0.69 entries 1 0.9s
pl-kego-400-disc       s1.0       total  29.9 km (flight  26.6, transit   2.1, U 1) sharp  12 turn   85.5 deg/km t90  9.1 off 1.12/4 beyond  1 K 13 cv 0.15 viol 1 hull 0.72 entries 1 1.3s
pl-kego-400-disc       s1.5       total  34.7 km (flight  31.0, transit   4.5, U 2) sharp  12 turn   83.0 deg/km t90 10.4 off 1.10/4 beyond  3 K 12 cv 0.14 viol 2 hull 0.67 entries 1 1.6s
pl-kego-400-disc       s2.0       total  38.9 km (flight  35.0, transit   7.1, U 4) sharp  14 turn   97.4 deg/km t90 11.4 off 1.14/4 beyond  5 K 12 cv 0.14 viol 3 hull 0.68 entries 1 2.0s
pl-kego-816-disc       s1.0       total  34.1 km (flight  30.8, transit   4.0, U 3) sharp  12 turn   92.5 deg/km t90 10.2 off 1.44/5 beyond  3 K 11 cv 0.14 viol 3 hull 0.71 entries 2 3.8s
pl-kego-816-disc       s1.5       total  40.3 km (flight  36.9, transit   5.7, U 4) sharp  15 turn   98.5 deg/km t90 12.2 off 1.34/5 beyond  3 K 13 cv 0.21 viol 3 hull 0.67 entries 3 4.1s
pl-kego-816-disc       s2.0       total  42.5 km (flight  39.0, transit   6.9, U 5) sharp  18 turn   99.7 deg/km t90 12.7 off 1.39/5 beyond  5 K 13 cv 0.18 viol 3 hull 0.73 entries 1 4.2s
pl-algonquin-100-disc  s1.0       total  21.8 km (flight  14.6, transit   1.9, U 2) sharp  15 turn   89.8 deg/km t90  5.3 off 1.26/4 beyond  1 K 12 cv 0.20 viol 3 hull 0.67 entries 2 0.2s
pl-algonquin-100-disc  s1.5       total  24.1 km (flight  16.8, transit   1.9, U 1) sharp  22 turn   67.6 deg/km t90  6.1 off 1.12/3 beyond  0 K 12 cv 0.16 viol 1 hull 0.70 entries 2 0.2s
pl-algonquin-100-disc  s2.0       total  22.5 km (flight  15.8, transit   1.3, U 1) sharp  30 turn   72.2 deg/km t90  6.0 off 1.24/4 beyond  2 K 10 cv 0.22 viol 1 hull 0.70 entries 2 0.2s
pl-algonquin-200-disc  s1.0       total  33.6 km (flight  26.1, transit   5.9, U 2) sharp  16 turn   81.0 deg/km t90  9.0 off 1.06/3 beyond  0 K 12 cv 0.10 viol 0 hull 0.69 entries 1 0.4s
pl-algonquin-200-disc  s1.5       total  26.8 km (flight  20.5, transit   3.9, U 2) sharp  11 turn   82.1 deg/km t90  7.1 off 1.37/4 beyond  4 K 11 cv 0.16 viol 3 hull 0.71 entries 2 0.4s
pl-algonquin-200-disc  s2.0       total  34.0 km (flight  29.3, transit   5.9, U 5) sharp  28 turn   93.6 deg/km t90  8.9 off 1.23/4 beyond  9 K 12 cv 0.25 viol 6 hull 0.54 entries 4 0.6s
pl-algonquin-400-disc  s1.0       total  39.6 km (flight  35.0, transit   6.6, U 5) sharp  23 turn  110.1 deg/km t90  9.9 off 1.17/4 beyond  5 K 14 cv 0.28 viol 5 hull 0.54 entries 3 1.8s
pl-algonquin-400-disc  s1.5       total  42.9 km (flight  37.6, transit   6.5, U 2) sharp  19 turn   88.6 deg/km t90 12.9 off 0.99/4 beyond  5 K 13 cv 0.17 viol 2 hull 0.65 entries 2 2.0s
pl-algonquin-400-disc  s2.0       total  43.5 km (flight  38.2, transit   5.8, U 2) sharp  17 turn   86.8 deg/km t90 12.1 off 0.91/4 beyond  2 K 12 cv 0.30 viol 2 hull 0.65 entries 4 2.2s
pl-algonquin-816-disc  s1.0       total  39.2 km (flight  34.1, transit   6.0, U 4) sharp  15 turn   99.8 deg/km t90 11.1 off 1.53/5 beyond  4 K 13 cv 0.11 viol 4 hull 0.65 entries 2 4.0s
pl-algonquin-816-disc  s1.5       total  46.5 km (flight  37.2, transit   6.5, U 6) sharp  21 turn  105.2 deg/km t90 12.8 off 1.59/5 beyond 11 K 15 cv 0.42 viol 8 hull 0.65 entries 3 4.9s
pl-algonquin-816-disc  s2.0       total  43.5 km (flight  37.1, transit   6.3, U 2) sharp  28 turn   92.8 deg/km t90 13.3 off 1.41/5 beyond 11 K 13 cv 0.16 viol 5 hull 0.66 entries 3 5.1s
pl-bausau-100-disc     s1.0       total  16.3 km (flight  11.6, transit   0.5, U 0) sharp   8 turn   65.4 deg/km t90  4.6 off 1.09/4 beyond  1 K 11 cv 0.10 viol 2 hull 0.67 entries 2 0.1s
pl-bausau-100-disc     s1.5       total  16.2 km (flight  11.7, transit   0.2, U 0) sharp   3 turn   50.4 deg/km t90  4.5 off 1.09/4 beyond  1 K 12 cv 0.13 viol 2 hull 0.68 entries 1 0.1s
pl-bausau-100-disc     s2.0       total  15.9 km (flight  11.3, transit   0.0, U 0) sharp   6 turn   49.0 deg/km t90  4.3 off 1.18/4 beyond  1 K 12 cv 0.14 viol 3 hull 0.67 entries 1 0.1s
pl-bausau-200-disc     s1.0       total  22.8 km (flight  18.7, transit   2.0, U 2) sharp  17 turn   82.1 deg/km t90  5.7 off 1.22/4 beyond  2 K 12 cv 0.10 viol 2 hull 0.66 entries 1 0.4s
pl-bausau-200-disc     s1.5       total  21.3 km (flight  16.2, transit   1.2, U 1) sharp  12 turn   68.4 deg/km t90  4.7 off 1.36/4 beyond  5 K 12 cv 0.10 viol 4 hull 0.72 entries 1 0.4s
pl-bausau-200-disc     s2.0       total  26.1 km (flight  21.6, transit   3.1, U 3) sharp  12 turn   76.3 deg/km t90  6.8 off 1.31/4 beyond  7 K 13 cv 0.23 viol 4 hull 0.68 entries 1 0.5s
pl-bausau-400-disc     s1.0       total  34.5 km (flight  29.2, transit   0.7, U 0) sharp   8 turn   72.7 deg/km t90 10.7 off 0.93/4 beyond  3 K 12 cv 0.14 viol 2 hull 0.66 entries 1 1.7s
pl-bausau-400-disc     s1.5       total  34.2 km (flight  28.9, transit   1.1, U 0) sharp   9 turn   66.1 deg/km t90 10.6 off 0.92/4 beyond  1 K 12 cv 0.15 viol 1 hull 0.67 entries 1 1.9s
pl-bausau-400-disc     s2.0       total  31.1 km (flight  25.9, transit   0.6, U 0) sharp   8 turn   54.3 deg/km t90  8.9 off 1.03/4 beyond  1 K 13 cv 0.17 viol 1 hull 0.66 entries 1 1.6s
pl-bausau-816-disc     s1.0       total  33.3 km (flight  28.8, transit   2.0, U 1) sharp  19 turn   86.8 deg/km t90 10.1 off 1.36/5 beyond  5 K 13 cv 0.18 viol 3 hull 0.70 entries 1 3.8s
pl-bausau-816-disc     s1.5       total  34.6 km (flight  30.2, transit   3.2, U 1) sharp  14 turn   76.7 deg/km t90 10.7 off 1.40/5 beyond  7 K 13 cv 0.18 viol 4 hull 0.66 entries 1 4.6s
pl-bausau-816-disc     s2.0       total  34.7 km (flight  29.3, transit   2.2, U 1) sharp  11 turn   67.1 deg/km t90 10.1 off 1.40/5 beyond  4 K 13 cv 0.15 viol 2 hull 0.68 entries 1 4.3s
```
