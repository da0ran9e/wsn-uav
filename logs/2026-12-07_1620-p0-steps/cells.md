# Thuật toán dựng cell (p0_cells.py, mặc định) chạy lại trên Kẻ Gỗ 200/km², seed kênh 1, lưu kết quả từng bước để vẽ hình

- Bắt đầu: 2026-12-07 16:20:13, chạy 9 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/p0_cells.py /tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/steps493 --seed 1 --dump /tmp/claude-0/s/300327426531/scratchpad/steps493/pl-kego-200-disc-cells-dump.npz
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "R": 200.0, "nodes": 4971, "cells": 253, "hello": 8, "usable": 0.25, "near": 0.1, "near_strong": 0.3, "report_best": 2, "prior": "auto", "flood": "cover", "cells_match_coordinates": true, "split_cells": 0, "links": {"tried": 74719, "usable": 42545, "inner_usable": 38382, "etx_error": {"median": 0.0944, "p90": 0.3762, "max": 1.7825}, "prior_weight": {"median": 3.4387, "p90": 8.0, "max": 8.0}}, "cl": {"strong_share": 0.53, "to_centroid_m": {"median": 89.0, "p90": 151.5}, "true_ratio": {"median": 1.1134, "p90": 1.2768, "max": 1.4551}, "central_true_ratio": {"median": 1.0201, "p90": 1.0566, "max": 1.1355}, "cells_with_strong": 165}, "hops_to_cl": {"max": 2, "share_direct": 0.7734, "unreached": 0}, "hops_to_cgw": {"max": 3, "share_direct": 0.5957, "unreached": 0}, "cgw": {"adjacent_pairs": 642, "with_cgw": 638, "quality_median": 0.979, "quality_p10": 0.942, "metres_median": 62.2, "per_cell_max": 6, "graph_pieces": 1}, "frames": {"hello": 44739, "link_state": 89387, "link_state_all": 99887, "link_state_cover": 89387, "cover_reaches_all": true, "per_node": 27.0, "per_node_all": 29.1, "report_frames": 4971, "advert_bytes_median": 59.0, "table_entries": 30176}, "resilience": {"cells": 253, "cells_up_to_3_nodes": 0, "nodes_per_cell_min": 8, "cl_cut_vertex_cells": 0, "cgw_pairs": 638, "cgw_pairs_with_backup": 631}}
```
