# Giới hạn của cách chọn AI node hiện tại, H = 5, seed 1

- Bắt đầu: 2026-12-06 01:44:02, chạy 43 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-06_0138-p0-l2-ai/limits.py /tmp/claude-0/s/300327426531/scratchpad/forest logs/2026-12-06_0138-p0-l2-ai/limits.json
```

**Kết quả**

```text
{'map': 'pl-kego-816-disc', 'cells': 895, 'devices': 20299, 'ai': 19, 'mean_load': 1068.4, 'max_near': 1412, 'ratio_near': 1.322, 'max_lp': 1234.2, 'max_ip': 1235.0, 'ratio_ip': 1.156, 'at_H': 85, 'worst_cgw_loss': 1, 'worst_ai_loss': 43, 'deg_cells': 5.36, 'deg_ai': 6.0, 'split_regions': 0}
{'map': 'pl-algonquin-816-disc', 'cells': 904, 'devices': 20376, 'ai': 18, 'mean_load': 1132.0, 'max_near': 1500, 'ratio_near': 1.325, 'max_lp': 1247.8, 'max_ip': 1249.0, 'ratio_ip': 1.103, 'at_H': 93, 'worst_cgw_loss': 9, 'worst_ai_loss': 51, 'deg_cells': 5.4, 'deg_ai': 5.78, 'split_regions': 0}
{'map': 'pl-bausau-816-disc', 'cells': 886, 'devices': 20711, 'ai': 15, 'mean_load': 1380.7, 'max_near': 1807, 'ratio_near': 1.309, 'max_lp': 1491.0, 'max_ip': 1491.0, 'ratio_ip': 1.08, 'at_H': 145, 'worst_cgw_loss': 2, 'worst_ai_loss': 64, 'deg_cells': 5.64, 'deg_ai': 6.0, 'split_regions': 0}
{'map': 'pl-kego-400-disc', 'cells': 500, 'devices': 9798, 'ai': 12, 'mean_load': 816.5, 'max_near': 1026, 'ratio_near': 1.257, 'max_lp': 905.2, 'max_ip': 906.0, 'ratio_ip': 1.11, 'at_H': 34, 'worst_cgw_loss': 1, 'worst_ai_loss': 40, 'deg_cells': 5.23, 'deg_ai': 5.83, 'split_regions': 0}
{'map': 'pl-algonquin-400-disc', 'cells': 510, 'devices': 9920, 'ai': 10, 'mean_load': 992.0, 'max_near': 1288, 'ratio_near': 1.298, 'max_lp': 1132.8, 'max_ip': 1134.0, 'ratio_ip': 1.143, 'at_H': 64, 'worst_cgw_loss': 11, 'worst_ai_loss': 54, 'deg_cells': 5.27, 'deg_ai': 5.4, 'split_regions': 0}
{'map': 'pl-bausau-400-disc', 'cells': 500, 'devices': 10180, 'ai': 9, 'mean_load': 1131.1, 'max_near': 1437, 'ratio_near': 1.27, 'max_lp': 1172.0, 'max_ip': 1172.0, 'ratio_ip': 1.036, 'at_H': 65, 'worst_cgw_loss': 1, 'worst_ai_loss': 52, 'deg_cells': 5.52, 'deg_ai': 6.0, 'split_regions': 0}
{'map': 'pl-kego-200-disc', 'cells': 253, 'devices': 4971, 'ai': 6, 'mean_load': 828.5, 'max_near': 1198, 'ratio_near': 1.446, 'max_lp': 965.0, 'max_ip': 965.0, 'ratio_ip': 1.165, 'at_H': 17, 'worst_cgw_loss': 2, 'worst_ai_loss': 50, 'deg_cells': 5.04, 'deg_ai': 5.83, 'split_regions': 0}
{'map': 'pl-algonquin-200-disc', 'cells': 254, 'devices': 4982, 'ai': 7, 'mean_load': 711.7, 'max_near': 845, 'ratio_near': 1.187, 'max_lp': 756.7, 'max_ip': 758.0, 'ratio_ip': 1.065, 'at_H': 22, 'worst_cgw_loss': 7, 'worst_ai_loss': 29, 'deg_cells': 5.06, 'deg_ai': 5.57, 'split_regions': 0}
{'map': 'pl-bausau-200-disc', 'cells': 244, 'devices': 5061, 'ai': 5, 'mean_load': 1012.2, 'max_near': 1078, 'ratio_near': 1.065, 'max_lp': 1012.2, 'max_ip': 1013.0, 'ratio_ip': 1.001, 'at_H': 20, 'worst_cgw_loss': 1, 'worst_ai_loss': 40, 'deg_cells': 5.37, 'deg_ai': 6.0, 'split_regions': 0}
{'map': 'pl-kego-100-disc', 'cells': 128, 'devices': 2796, 'ai': 3, 'mean_load': 932.0, 'max_near': 989, 'ratio_near': 1.061, 'max_lp': 950.5, 'max_ip': 951.0, 'ratio_ip': 1.02, 'at_H': 12, 'worst_cgw_loss': 3, 'worst_ai_loss': 39, 'deg_cells': 4.77, 'deg_ai': 6.0, 'split_regions': 0}
{'map': 'pl-algonquin-100-disc', 'cells': 125, 'devices': 2711, 'ai': 4, 'mean_load': 677.8, 'max_near': 845, 'ratio_near': 1.247, 'max_lp': 808.0, 'max_ip': 810.0, 'ratio_ip': 1.195, 'at_H': 12, 'worst_cgw_loss': 3, 'worst_ai_loss': 34, 'deg_cells': 4.7, 'deg_ai': 5.25, 'split_regions': 0}
{'map': 'pl-bausau-100-disc', 'cells': 119, 'devices': 2786, 'ai': 3, 'mean_load': 928.7, 'max_near': 1037, 'ratio_near': 1.117, 'max_lp': 928.7, 'max_ip': 929.0, 'ratio_ip': 1.0, 'at_H': 13, 'worst_cgw_loss': 2, 'worst_ai_loss': 33, 'deg_cells': 5.16, 'deg_ai': 5.33, 'split_regions': 0}
```
