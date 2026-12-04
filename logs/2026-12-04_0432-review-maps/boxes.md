# Độ vòng của cả cửa sổ 10 km và của mọi vị trí hộp, so với hộp đã chọn

- Bắt đầu: 2026-12-04 04:33:20, chạy 17 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
cd uav-l2/tools && for s in kego algonquin bausau; do python3 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/boxes.py $s 0; done; python3 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/boxes.py kego 6; python3 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/boxes.py algonquin 6; python3 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/boxes.py bausau 5.3
```

**Kết quả**

```text
{"site": "kego", "box": 0, "land": 2160, "lake": 602, "pieces_left": 6, "cells_left": 14, "p90": 2.255, "med": 1.081}
{"site": "algonquin", "box": 0, "land": 2340, "lake": 966, "pieces_left": 9, "cells_left": 127, "p90": 1.4, "med": 1.03}
{"site": "bausau", "box": 0, "land": 3347, "lake": 44, "pieces_left": 0, "cells_left": 0, "p90": 1.0, "med": 1.0}
{"site": "kego", "box": 6.0, "positions": 81, "chosen": {"cx": 1000.0, "cy": -1500.0, "land": 919, "lake": 304, "share": 0.249, "edges": 360, "p90": 2.435, "left": 6}, "max_detour": {"cx": 500.0, "cy": -1500.0, "land": 901, "lake": 333, "share": 0.27, "edges": 357, "p90": 2.652, "left": 14}, "p90_quantiles": [1.0, 1.095, 1.375]}
{"site": "algonquin", "box": 6.0, "positions": 81, "chosen": {"cx": -500.0, "cy": -1500.0, "land": 907, "lake": 342, "share": 0.274, "edges": 341, "p90": 1.1, "left": 5}, "max_detour": {"cx": 0.0, "cy": 1500.0, "land": 641, "lake": 567, "share": 0.469, "edges": 458, "p90": 2.931, "left": 27}, "p90_quantiles": [1.043, 1.174, 1.963]}
{"site": "bausau", "box": 5.3, "positions": 100, "chosen": {"cx": -1850.0, "cy": 650.0, "land": 913, "lake": 44, "share": 0.046, "edges": 106, "p90": 1.091, "left": 0}, "max_detour": {"cx": -1850.0, "cy": 650.0, "land": 913, "lake": 44, "share": 0.046, "edges": 106, "p90": 1.091, "left": 0}, "p90_quantiles": [1.0, 1.0, 1.059]}
```
