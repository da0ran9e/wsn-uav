# So 12 bản đồ, bản cuối: thêm bước uốn lượt bay về phía cell vượt quá số chặng (parallel), bản không uốn (nobend) và bản khoảng cách không giảm (flat)

- Bắt đầu: 2026-12-12 08:31:02, chạy 112 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-12_0826-axis-main-parallel/compare_parallel.py logs/2026-12-12_0826-axis-main-parallel/compare-final.json old= passes=--route,passes smooth=--route,smooth parallel=--route,parallel nobend=--route,parallel,--bend,0 flat=--route,parallel,--edge-min,10
```

**Kết quả**

```text
pl-kego-100-disc       old        total  21.8 km (flight  11.8, transit   0.0, U 0) sharp  19 turn   42.7 deg/km t90  5.1 off 1.26/3 first/last 1.16/1.38 beyond  0 K 12 cv 0.14 viol 1 hull 0.67 entries 1 0.2s
pl-kego-100-disc       passes     total  20.2 km (flight  10.3, transit   0.0, U 0) sharp  19 turn   42.9 deg/km t90  4.8 off 1.34/3 first/last 1.34/1.53 beyond  0 K 12 cv 0.14 viol 3 hull 0.67 entries 1 0.2s
pl-kego-100-disc       smooth     total  24.5 km (flight  14.3, transit   2.2, U 1) sharp  18 turn   64.7 deg/km t90  5.8 off 1.21/3 first/last 1.34/1.09 beyond  0 K 12 cv 0.14 viol 2 hull 0.60 entries 1 0.2s
pl-kego-100-disc       parallel   total  21.1 km (flight  14.8, transit   2.3, U 1) sharp   3 turn   37.8 deg/km t90  5.6 off 1.14/3 first/last 1.19/0.81 beyond  0 K 13 cv 0.15 viol 2 hull 0.66 entries 1 0.3s
pl-kego-100-disc       nobend     total  20.1 km (flight  14.2, transit   2.2, U 1) sharp   3 turn   39.3 deg/km t90  5.3 off 1.24/4 first/last 1.56/0.81 beyond  1 K 12 cv 0.14 viol 3 hull 0.66 entries 1 0.2s
pl-kego-100-disc       flat       total  19.3 km (flight  12.8, transit   2.4, U 1) sharp   2 turn   42.1 deg/km t90  5.0 off 1.38/4 first/last 1.56/1.22 beyond  1 K 11 cv 0.08 viol 4 hull 0.66 entries 2 0.2s
pl-kego-200-disc       old        total  45.0 km (flight  36.0, transit  10.4, U 4) sharp 100 turn  104.0 deg/km t90 11.8 off 1.01/3 first/last 1.00/0.89 beyond  0 K 12 cv 0.09 viol 0 hull 0.66 entries 1 0.6s
pl-kego-200-disc       passes     total  32.9 km (flight  28.9, transit   7.6, U 1) sharp  91 turn   98.2 deg/km t90  8.9 off 1.11/3 first/last 1.35/0.98 beyond  0 K 13 cv 0.11 viol 0 hull 0.66 entries 1 0.4s
pl-kego-200-disc       smooth     total  39.0 km (flight  34.2, transit   9.9, U 4) sharp  30 turn   93.4 deg/km t90 10.4 off 0.87/3 first/last 0.76/1.02 beyond  0 K 14 cv 0.23 viol 1 hull 0.65 entries 2 0.7s
pl-kego-200-disc       parallel   total  26.6 km (flight  19.9, transit   2.6, U 0) sharp   6 turn   41.6 deg/km t90  7.0 off 1.14/3 first/last 1.30/0.97 beyond  0 K 12 cv 0.09 viol 0 hull 0.70 entries 1 0.4s
pl-kego-200-disc       nobend     total  26.6 km (flight  19.9, transit   2.6, U 0) sharp   6 turn   41.6 deg/km t90  7.0 off 1.14/3 first/last 1.30/0.97 beyond  0 K 12 cv 0.09 viol 0 hull 0.70 entries 1 0.4s
pl-kego-200-disc       flat       total  26.5 km (flight  19.3, transit   1.8, U 0) sharp   7 turn   47.2 deg/km t90  7.5 off 1.24/5 first/last 1.30/1.41 beyond  4 K 13 cv 0.14 viol 1 hull 0.67 entries 2 0.5s
pl-kego-400-disc       old        total  65.7 km (flight  56.2, transit  17.9, U 8) sharp 117 turn  114.6 deg/km t90 17.5 off 0.97/3 first/last 1.05/0.97 beyond  0 K 12 cv 0.14 viol 2 hull 0.53 entries 1 2.5s
pl-kego-400-disc       passes     total  38.8 km (flight  35.5, transit   7.0, U 1) sharp  78 turn  101.1 deg/km t90 11.2 off 1.08/3 first/last 1.00/1.02 beyond  0 K 12 cv 0.17 viol 0 hull 0.71 entries 1 1.3s
pl-kego-400-disc       smooth     total  32.0 km (flight  28.8, transit   3.0, U 2) sharp  16 turn   89.6 deg/km t90  9.7 off 1.09/3 first/last 1.10/0.96 beyond  0 K 13 cv 0.15 viol 0 hull 0.72 entries 1 1.4s
pl-kego-400-disc       parallel   total  37.0 km (flight  29.6, transit   6.8, U 0) sharp   6 turn   59.9 deg/km t90  8.7 off 1.16/3 first/last 1.22/0.90 beyond  0 K 14 cv 0.21 viol 0 hull 0.67 entries 1 1.4s
pl-kego-400-disc       nobend     total  36.4 km (flight  28.7, transit   6.7, U 0) sharp   7 turn   55.8 deg/km t90  8.6 off 1.26/5 first/last 1.22/1.05 beyond  7 K 13 cv 0.20 viol 3 hull 0.67 entries 1 1.3s
pl-kego-400-disc       flat       total  32.1 km (flight  22.8, transit   3.0, U 0) sharp   5 turn   57.5 deg/km t90  8.4 off 1.35/6 first/last 1.22/1.31 beyond 10 K 12 cv 0.17 viol 4 hull 0.67 entries 1 1.5s
pl-kego-816-disc       old        total  60.9 km (flight  51.5, transit  15.8, U 5) sharp 120 turn  114.2 deg/km t90 16.5 off 1.28/4 first/last 1.33/1.22 beyond  0 K 13 cv 0.12 viol 0 hull 0.68 entries 1 6.0s
pl-kego-816-disc       passes     total  42.6 km (flight  38.0, transit   9.1, U 3) sharp  85 turn  103.5 deg/km t90 11.1 off 1.46/4 first/last 1.52/1.36 beyond  0 K 13 cv 0.20 viol 0 hull 0.66 entries 1 3.3s
pl-kego-816-disc       smooth     total  39.4 km (flight  35.2, transit   5.7, U 5) sharp  15 turn  106.5 deg/km t90 11.2 off 1.38/4 first/last 1.30/1.26 beyond  0 K 12 cv 0.14 viol 0 hull 0.68 entries 1 3.9s
pl-kego-816-disc       parallel   total  40.4 km (flight  33.9, transit  10.1, U 1) sharp   9 turn   63.5 deg/km t90 10.9 off 1.54/4 first/last 1.58/1.14 beyond  0 K 16 cv 0.33 viol 0 hull 0.68 entries 1 3.8s
pl-kego-816-disc       nobend     total  39.3 km (flight  32.8, transit   9.8, U 1) sharp   6 turn   61.3 deg/km t90 10.5 off 1.61/6 first/last 1.55/1.32 beyond 10 K 16 cv 0.34 viol 4 hull 0.67 entries 1 3.5s
pl-kego-816-disc       flat       total  33.5 km (flight  24.2, transit   4.6, U 0) sharp   8 turn   60.4 deg/km t90  9.0 off 1.96/9 first/last 1.68/2.07 beyond 41 K 14 cv 0.32 viol 8 hull 0.68 entries 1 3.3s
pl-algonquin-100-disc  old        total  41.6 km (flight  31.6, transit   9.9, U 2) sharp  70 turn   86.0 deg/km t90 10.4 off 0.77/3 first/last 0.74/0.55 beyond  0 K 13 cv 0.17 viol 1 hull 0.65 entries 1 0.2s
pl-algonquin-100-disc  passes     total  35.5 km (flight  28.8, transit  12.8, U 3) sharp  55 turn   78.5 deg/km t90  8.3 off 1.12/3 first/last 1.39/0.77 beyond  0 K 11 cv 0.12 viol 4 hull 0.67 entries 2 0.1s
pl-algonquin-100-disc  smooth     total  24.1 km (flight  16.9, transit   2.8, U 3) sharp  20 turn   97.9 deg/km t90  6.0 off 1.16/3 first/last 1.26/0.94 beyond  0 K 12 cv 0.20 viol 2 hull 0.67 entries 2 0.1s
pl-algonquin-100-disc  parallel   total  28.1 km (flight  20.4, transit   6.6, U 1) sharp  34 turn   58.6 deg/km t90  6.9 off 1.11/3 first/last 1.26/0.81 beyond  0 K 12 cv 0.21 viol 2 hull 0.67 entries 2 0.2s
pl-algonquin-100-disc  nobend     total  27.0 km (flight  19.2, transit   6.4, U 1) sharp  35 turn   60.5 deg/km t90  6.5 off 1.19/4 first/last 1.48/0.87 beyond  2 K 12 cv 0.20 viol 3 hull 0.65 entries 2 0.2s
pl-algonquin-100-disc  flat       total  18.9 km (flight  12.2, transit   0.7, U 1) sharp  14 turn   63.0 deg/km t90  4.2 off 1.74/8 first/last 2.65/1.13 beyond 14 K 12 cv 0.28 viol 7 hull 0.71 entries 1 0.1s
pl-algonquin-200-disc  old        total  46.7 km (flight  35.0, transit   8.0, U 5) sharp  68 turn   94.6 deg/km t90 11.3 off 0.98/3 first/last 1.03/0.75 beyond  0 K 13 cv 0.11 viol 0 hull 0.66 entries 1 0.4s
pl-algonquin-200-disc  passes     total  34.9 km (flight  30.2, transit   7.6, U 2) sharp  79 turn   95.5 deg/km t90  9.1 off 1.08/3 first/last 1.08/0.86 beyond  0 K 13 cv 0.16 viol 0 hull 0.66 entries 1 0.3s
pl-algonquin-200-disc  smooth     total  30.6 km (flight  25.3, transit   6.5, U 2) sharp  14 turn   74.8 deg/km t90  8.1 off 1.09/3 first/last 1.02/1.00 beyond  0 K 13 cv 0.19 viol 0 hull 0.71 entries 1 0.4s
pl-algonquin-200-disc  parallel   total  31.9 km (flight  23.4, transit   5.5, U 1) sharp  13 turn   61.8 deg/km t90  7.8 off 1.17/4 first/last 1.08/1.03 beyond  1 K 12 cv 0.15 viol 1 hull 0.66 entries 1 0.4s
pl-algonquin-200-disc  nobend     total  31.6 km (flight  22.9, transit   5.5, U 1) sharp  14 turn   60.4 deg/km t90  7.6 off 1.20/4 first/last 1.08/1.03 beyond  2 K 13 cv 0.15 viol 2 hull 0.66 entries 1 0.4s
pl-algonquin-200-disc  flat       total  27.4 km (flight  17.1, transit   1.9, U 0) sharp  11 turn   67.9 deg/km t90  7.3 off 1.36/5 first/last 1.46/1.38 beyond  7 K 11 cv 0.08 viol 2 hull 0.66 entries 2 0.4s
pl-algonquin-400-disc  old        total  58.9 km (flight  46.3, transit  12.1, U 5) sharp  95 turn   94.9 deg/km t90 15.6 off 1.07/3 first/last 1.16/0.98 beyond  0 K 12 cv 0.17 viol 1 hull 0.54 entries 2 1.7s
pl-algonquin-400-disc  passes     total  43.5 km (flight  38.5, transit  12.4, U 1) sharp  78 turn  104.7 deg/km t90 11.9 off 1.26/3 first/last 1.15/1.02 beyond  0 K 13 cv 0.25 viol 0 hull 0.66 entries 1 1.1s
pl-algonquin-400-disc  smooth     total  43.0 km (flight  37.9, transit   8.8, U 5) sharp  26 turn  108.3 deg/km t90 12.4 off 1.07/3 first/last 0.89/0.98 beyond  0 K 11 cv 0.11 viol 0 hull 0.66 entries 2 1.7s
pl-algonquin-400-disc  parallel   total  42.0 km (flight  33.5, transit   6.0, U 1) sharp  10 turn   75.7 deg/km t90 11.6 off 1.05/4 first/last 1.28/1.06 beyond  4 K 12 cv 0.10 viol 2 hull 0.61 entries 1 1.6s
pl-algonquin-400-disc  nobend     total  42.4 km (flight  33.9, transit   6.2, U 2) sharp   8 turn   75.4 deg/km t90 11.5 off 1.08/4 first/last 1.33/1.14 beyond  7 K 12 cv 0.10 viol 4 hull 0.64 entries 1 1.7s
pl-algonquin-400-disc  flat       total  35.4 km (flight  24.6, transit   1.4, U 2) sharp   6 turn   71.8 deg/km t90  9.0 off 1.35/5 first/last 1.45/1.18 beyond 17 K 12 cv 0.15 viol 4 hull 0.62 entries 2 1.4s
pl-algonquin-816-disc  old        total  69.2 km (flight  57.0, transit  17.3, U 8) sharp 127 turn  118.3 deg/km t90 18.7 off 1.24/4 first/last 1.38/1.09 beyond  0 K 12 cv 0.18 viol 1 hull 0.56 entries 1 4.8s
pl-algonquin-816-disc  passes     total  45.3 km (flight  40.4, transit   9.3, U 3) sharp  91 turn  101.9 deg/km t90 12.2 off 1.46/4 first/last 1.46/1.28 beyond  0 K 13 cv 0.15 viol 1 hull 0.63 entries 1 3.4s
pl-algonquin-816-disc  smooth     total  43.8 km (flight  37.2, transit   6.8, U 5) sharp  21 turn  103.6 deg/km t90 12.5 off 1.45/4 first/last 1.43/1.16 beyond  0 K 13 cv 0.14 viol 0 hull 0.65 entries 2 3.9s
pl-algonquin-816-disc  parallel   total  40.2 km (flight  30.1, transit   7.5, U 0) sharp   9 turn   76.1 deg/km t90 11.5 off 1.54/4 first/last 1.60/1.26 beyond  0 K 13 cv 0.24 viol 0 hull 0.66 entries 1 3.6s
pl-algonquin-816-disc  nobend     total  39.1 km (flight  29.0, transit   7.3, U 0) sharp  11 turn   75.0 deg/km t90 11.1 off 1.60/6 first/last 1.65/1.30 beyond 10 K 13 cv 0.23 viol 6 hull 0.66 entries 1 4.4s
pl-algonquin-816-disc  flat       total  31.1 km (flight  21.4, transit   1.9, U 0) sharp   7 turn   68.3 deg/km t90  9.2 off 2.03/9 first/last 1.61/2.82 beyond 63 K 12 cv 0.11 viol 8 hull 0.65 entries 1 3.4s
pl-bausau-100-disc     old        total  31.2 km (flight  22.1, transit   7.9, U 1) sharp  35 turn   61.8 deg/km t90  8.1 off 1.17/3 first/last 1.14/1.34 beyond  0 K 11 cv 0.09 viol 1 hull 0.66 entries 1 0.1s
pl-bausau-100-disc     passes     total  17.5 km (flight  12.9, transit   0.0, U 0) sharp  26 turn   56.0 deg/km t90  4.7 off 1.13/3 first/last 1.34/1.03 beyond  0 K 11 cv 0.16 viol 0 hull 0.67 entries 1 0.1s
pl-bausau-100-disc     smooth     total  18.5 km (flight  12.9, transit   0.2, U 0) sharp   5 turn   49.3 deg/km t90  4.8 off 0.98/3 first/last 1.31/0.69 beyond  0 K 11 cv 0.08 viol 0 hull 0.71 entries 1 0.2s
pl-bausau-100-disc     parallel   total  16.7 km (flight   9.4, transit   1.4, U 0) sharp   8 turn   42.6 deg/km t90  3.7 off 1.41/3 first/last 1.45/1.38 beyond  0 K 10 cv 0.03 viol 6 hull 0.64 entries 1 0.1s
pl-bausau-100-disc     nobend     total  15.9 km (flight   8.7, transit   1.5, U 0) sharp  10 turn   43.4 deg/km t90  3.5 off 1.50/4 first/last 1.69/1.28 beyond  3 K 10 cv 0.03 viol 6 hull 0.60 entries 1 0.1s
pl-bausau-100-disc     flat       total  15.3 km (flight   8.2, transit   1.6, U 0) sharp   8 turn   41.5 deg/km t90  3.3 off 1.59/4 first/last 1.72/1.69 beyond  4 K 10 cv 0.09 viol 6 hull 0.66 entries 1 0.1s
pl-bausau-200-disc     old        total  45.8 km (flight  37.7, transit  13.5, U 4) sharp  78 turn   94.9 deg/km t90 11.2 off 0.98/3 first/last 1.15/0.89 beyond  0 K 13 cv 0.24 viol 1 hull 0.63 entries 1 0.4s
pl-bausau-200-disc     passes     total  30.6 km (flight  24.9, transit   4.5, U 3) sharp  69 turn  109.3 deg/km t90  8.2 off 1.23/3 first/last 1.18/1.16 beyond  0 K 12 cv 0.13 viol 0 hull 0.65 entries 1 0.3s
pl-bausau-200-disc     smooth     total  25.6 km (flight  20.4, transit   3.2, U 3) sharp  12 turn   84.3 deg/km t90  7.0 off 1.13/3 first/last 1.20/1.07 beyond  0 K 11 cv 0.06 viol 0 hull 0.65 entries 1 0.4s
pl-bausau-200-disc     parallel   total  24.2 km (flight  16.7, transit   1.7, U 0) sharp   7 turn   49.5 deg/km t90  6.1 off 1.11/3 first/last 1.13/0.80 beyond  0 K 12 cv 0.08 viol 0 hull 0.68 entries 1 0.4s
pl-bausau-200-disc     nobend     total  23.1 km (flight  15.6, transit   1.7, U 0) sharp   5 turn   49.4 deg/km t90  5.8 off 1.21/4 first/last 1.20/0.80 beyond  2 K 11 cv 0.08 viol 2 hull 0.72 entries 1 0.4s
pl-bausau-200-disc     flat       total  18.8 km (flight  12.4, transit   1.1, U 0) sharp   3 turn   43.1 deg/km t90  4.9 off 1.45/4 first/last 1.38/1.43 beyond  3 K 12 cv 0.12 viol 3 hull 0.66 entries 1 0.3s
pl-bausau-400-disc     old        total  59.0 km (flight  48.3, transit  18.2, U 5) sharp  77 turn   92.8 deg/km t90 14.9 off 1.15/3 first/last 1.19/1.18 beyond  0 K 14 cv 0.22 viol 0 hull 0.65 entries 1 1.3s
pl-bausau-400-disc     passes     total  33.5 km (flight  29.3, transit   2.7, U 0) sharp  79 turn   96.6 deg/km t90 10.1 off 1.06/3 first/last 1.11/0.97 beyond  0 K 13 cv 0.16 viol 0 hull 0.73 entries 1 1.2s
pl-bausau-400-disc     smooth     total  35.7 km (flight  30.4, transit   1.8, U 2) sharp  14 turn   81.5 deg/km t90 10.8 off 0.94/3 first/last 1.17/0.89 beyond  0 K 12 cv 0.07 viol 0 hull 0.67 entries 1 1.7s
pl-bausau-400-disc     parallel   total  35.6 km (flight  28.8, transit   3.9, U 1) sharp   7 turn   58.5 deg/km t90  9.4 off 1.04/3 first/last 1.06/0.93 beyond  0 K 12 cv 0.16 viol 0 hull 0.74 entries 1 1.4s
pl-bausau-400-disc     nobend     total  33.3 km (flight  26.4, transit   3.9, U 1) sharp   6 turn   58.7 deg/km t90  8.6 off 1.18/5 first/last 1.41/0.86 beyond  8 K 13 cv 0.12 viol 5 hull 0.75 entries 1 1.7s
pl-bausau-400-disc     flat       total  28.5 km (flight  22.0, transit   4.3, U 0) sharp   4 turn   53.3 deg/km t90  7.2 off 1.36/5 first/last 1.30/1.29 beyond  5 K 12 cv 0.08 viol 5 hull 0.74 entries 2 1.2s
pl-bausau-816-disc     old        total  64.0 km (flight  54.6, transit  21.5, U 4) sharp  91 turn   89.9 deg/km t90 16.0 off 1.38/4 first/last 1.36/1.30 beyond  0 K 12 cv 0.27 viol 1 hull 0.61 entries 1 5.2s
pl-bausau-816-disc     passes     total  36.3 km (flight  32.0, transit   4.4, U 1) sharp  89 turn  107.1 deg/km t90 10.8 off 1.38/4 first/last 1.41/1.38 beyond  0 K 13 cv 0.15 viol 0 hull 0.69 entries 1 4.8s
pl-bausau-816-disc     smooth     total  36.1 km (flight  31.9, transit   3.1, U 2) sharp  24 turn   92.9 deg/km t90 10.9 off 1.29/4 first/last 1.40/1.07 beyond  0 K 13 cv 0.14 viol 0 hull 0.65 entries 1 5.8s
pl-bausau-816-disc     parallel   total  38.0 km (flight  32.5, transit   7.1, U 1) sharp  10 turn   66.8 deg/km t90 10.2 off 1.35/4 first/last 1.47/1.20 beyond  0 K 15 cv 0.23 viol 0 hull 0.71 entries 1 3.7s
pl-bausau-816-disc     nobend     total  37.1 km (flight  31.6, transit   7.0, U 1) sharp  11 turn   65.3 deg/km t90  9.9 off 1.41/6 first/last 1.47/1.18 beyond  5 K 15 cv 0.23 viol 3 hull 0.70 entries 1 3.8s
pl-bausau-816-disc     flat       total  27.5 km (flight  19.1, transit   2.2, U 0) sharp   5 turn   63.7 deg/km t90  7.1 off 1.92/7 first/last 1.95/1.72 beyond 19 K 13 cv 0.07 viol 6 hull 0.73 entries 1 2.8s
```
