# Chạy lại: khoảng cách tới biên cụm đo như deploy-bin (hồ lọt trong cụm tính là trong)

- Bắt đầu: 2026-12-04 09:09:19, chạy 7 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
SIGDROP_R=105 python3 paper/j1/analysis/review_nodech_1204.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest logs/2026-12-04_0904-node-ch
```

**Kết quả**

```text
{"site": "kego", "A": {"land_km2": 24.866, "nodes": 20299, "per_km2_land": 816.3, "draws": 20337, "rejected": 38, "identical": true, "chi2_per_dof": 1.0, "per_cell_expected": {"min": 11.7, "median": 23.2}}, "B": {"cells": 895, "k": 13, "sizes": [51, 72], "iterations": 8, "medoid_moves": [13, 7, 4, 2, 1, 2, 1, 0], "walled_first": 33, "identical": true, "first_growth_unassigned": 33, "medoid_is_centre": 6, "ecc_medoid_mean": 7.38, "ecc_centre_mean": 6.69}, "C": {"usable_range_m": 345, "R_L_m": 106, "pairs_usable": 1.0, "paths_direct": 1.0, "cl_changed": 853, "cl_to_centroid_m": {"new_median": 16.2, "old_median": 62.6}, "cl_to_cell_centre_m": {"new_median": 19.8, "old_median": 66.6}, "etx_mean": {"new": 1.04, "old": 1.098}}, "D": {"ecc_new_mean": 6.69, "ecc_old_mean": 8.23, "edge_new_m": {"min": 81, "median": 391}, "edge_old_m": {"min": 315, "median": 341}, "edge_old_matches_file": true, "margins": [[300, 13]], "old_meets_margin": true, "moved_m": {"median": 313, "max": 560}, "bs_new_km": [1.95, 6.71], "bs_old_km": [2.01, 6.92], "new_in_centre_cell": 13, "new_is_cell_cl": 13}}
{"site": "algonquin", "A": {"land_km2": 24.96, "nodes": 20375, "per_km2_land": 816.3, "draws": 20415, "rejected": 40, "identical": true, "chi2_per_dof": 0.965, "per_cell_expected": {"min": 11.8, "median": 23.2}}, "B": {"cells": 904, "k": 13, "sizes": [51, 72], "iterations": 8, "medoid_moves": [13, 9, 6, 6, 4, 4, 2, 0], "walled_first": 98, "identical": true, "first_growth_unassigned": 98, "medoid_is_centre": 5, "ecc_medoid_mean": 7.15, "ecc_centre_mean": 6.54}, "C": {"usable_range_m": 345, "R_L_m": 106, "pairs_usable": 1.0, "paths_direct": 1.0, "cl_changed": 860, "cl_to_centroid_m": {"new_median": 16.8, "old_median": 63.9}, "cl_to_cell_centre_m": {"new_median": 21.1, "old_median": 68.5}, "etx_mean": {"new": 1.041, "old": 1.101}}, "D": {"ecc_new_mean": 6.54, "ecc_old_mean": 8.62, "edge_new_m": {"min": 77, "median": 374}, "edge_old_m": {"min": 301, "median": 391}, "edge_old_matches_file": true, "margins": [[300, 13]], "old_meets_margin": true, "moved_m": {"median": 431, "max": 590}, "bs_new_km": [2.65, 7.47], "bs_old_km": [2.81, 7.29], "new_in_centre_cell": 13, "new_is_cell_cl": 13}}
{"site": "bausau", "A": {"land_km2": 25.371, "nodes": 20711, "per_km2_land": 816.3, "draws": 20733, "rejected": 22, "identical": true, "chi2_per_dof": 1.013, "per_cell_expected": {"min": 17.1, "median": 23.3}}, "B": {"cells": 886, "k": 13, "sizes": [49, 72], "iterations": 5, "medoid_moves": [12, 7, 2, 2, 0], "walled_first": 18, "identical": true, "first_growth_unassigned": 18, "medoid_is_centre": 8, "ecc_medoid_mean": 6.54, "ecc_centre_mean": 6.15}, "C": {"usable_range_m": 345, "R_L_m": 106, "pairs_usable": 1.0, "paths_direct": 1.0, "cl_changed": 845, "cl_to_centroid_m": {"new_median": 16.6, "old_median": 63.1}, "cl_to_cell_centre_m": {"new_median": 19.7, "old_median": 66.1}, "etx_mean": {"new": 1.041, "old": 1.099}}, "D": {"ecc_new_mean": 6.15, "ecc_old_mean": 7.54, "edge_new_m": {"min": 349, "median": 457}, "edge_old_m": {"min": 319, "median": 355}, "edge_old_matches_file": true, "margins": [[300, 13]], "old_meets_margin": true, "moved_m": {"median": 362, "max": 525}, "bs_new_km": [2.31, 7.03], "bs_old_km": [2.15, 7.17], "new_in_centre_cell": 13, "new_is_cell_cl": 13}}
figures ok
```
