# Các trường hợp của thuật toán chọn CH, mã hiện tại (commit 6513b460)

- Bắt đầu: 2026-12-05 03:14:35, chạy 358 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-05_0312-p0-cases/cases_ch.py /tmp/claude-0/s/300327426531/scratchpad/forest cells-465 logs/2026-12-05_0312-p0-cases/cases_ch_before.json
```

**Kết quả**

```text
pl-algonquin-100-disc: 33 runs, 13 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (IndexError: Cannot choose from an empty sequence); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside)
pl-algonquin-200-disc: 33 runs, 14 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 2 (medoid_inside); strong 0.02 draw 2 (sizes_floor_ceil)
pl-algonquin-400-disc: 33 runs, 12 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); cut 0.1 draw 1 (timeout); cut 0.1 draw 2 (KeyError: (-15, 9)); cut 0.1 draw 3 (KeyError: (-47, 21))
pl-algonquin-816-disc: 33 runs, 11 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (medoid_inside); strong 0.02 draw 3 (sizes_floor_ceil); cut 0.1 draw 2 (KeyError: (-37, 40)); cut 0.2 draw 1 (KeyError: (-37, 40))
pl-bausau-100-disc: 33 runs, 12 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (IndexError: Cannot choose from an empty sequence); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); cut 0.1 draw 1 (sizes_floor_ceil)
pl-bausau-200-disc: 33 runs, 7 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); cut 0.1 draw 1 (KeyError: (0, 2)); cut 0.3 draw 1 (KeyError: (3, 5)); cut 0.3 draw 2 (KeyError: (14, -2))
pl-bausau-400-disc: 33 runs, 7 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); cut 0.2 draw 1 (KeyError: (16, 7)); cut 0.2 draw 2 (timeout); cut 0.3 draw 1 (KeyError: (3, -17))
pl-bausau-816-disc: 33 runs, 9 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (medoid_inside); cut 0.1 draw 2 (KeyError: (21, 10)); cut 0.2 draw 2 (timeout); cut 0.2 draw 3 (KeyError: (21, 10))
pl-kego-100-disc: 33 runs, 12 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (IndexError: Cannot choose from an empty sequence); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.01 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside)
pl-kego-200-disc: 33 runs, 9 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); cut 0.1 draw 1 (timeout); cut 0.2 draw 1 (KeyError: (15, -6)); cut 0.2 draw 3 (KeyError: (4, -15))
pl-kego-400-disc: 33 runs, 9 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); cut 0.2 draw 1 (KeyError: (15, -17)); cut 0.2 draw 2 (KeyError: (15, -17)); cut 0.2 draw 3 (KeyError: (15, -17))
pl-kego-816-disc: 33 runs, 8 failed: strong 0.001 draw 1 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 2 (k_clusters,sizes_floor_ceil,medoid_inside); strong 0.001 draw 3 (k_clusters,sizes_floor_ceil,medoid_inside); cut 0.2 draw 1 (timeout); cut 0.2 draw 2 (KeyError: (10, -12)); cut 0.3 draw 1 (KeyError: (7, -19))
{'seed': '120/120 pass', 'K': '24/24 pass', 'strong': '96/144 pass', 'cut': '33/108 pass'}
```
