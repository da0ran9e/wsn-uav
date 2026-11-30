---
status: history
updated: 2026-11-30
---
# Thử nhanh cơ chế pha 0 (chatlog mục 445)

Mục đích: kiểm vài giả định pha 0 của bài ICC và thử năm cơ chế đơn giản, bằng Python trên dữ liệu sẵn có, không chạy ns-3. Script
`paper/j1/analysis/p0_mech.py`; bàn luận ở [P0-INSIGHTS](../../paper/j1/P0-INSIGHTS-vi.md).

Đầu vào: nhiệm vụ k8 (kênh A2G r100, seed 1) dựng lại ở S0 ([log S0](../2026-11-30_1039-s0-ns3/README.md)), thư mục
`/tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/k9/S0REG/r100-k8-s1` (35 MB, không commit; dựng lại
được bằng `mission.py` như ở S0); 15 cửa sổ rừng của [khảo sát hồ, đầm](../2026-11-30_1225-forest-wet-scan/README.md).

| Bước | Lệnh | Máy | Kết quả chính |
|---|---|---|---|
| `reuse.md` | `p0_mech.py reuse` | dưới 1 s | R tối thiểu để cell cùng kênh không nghe thấy nhau với 7 màu: 41 m (phố), 133 m (rừng VD = 3), 394 m (VD = 1) |
| `wake.md` | `p0_mech.py wake DIR` | 1 s | năng lượng mỗi node: 18,9 J thức suốt, 4,9 J cửa sổ theo cụm, 2,0 J cửa sổ theo vai |
| `probe.md` | `p0_mech.py probe DIR --reps 2` | 24 s | kênh phố: chọn theo khoảng cách làm 32 % node có ETX ≥ 1,5 lần tối ưu; 3 beacon mỗi node còn 1,4 %, 10 beacon còn 0,2 % |
| `extra.md` | `extra.py DIR` | 1 s | R = 100 m, 7 màu, rừng VD = 3: công suất tối đa +6,3 dBm, tầm 90 % ở đó 109 m; gateway bận trung vị 18 %, tối đa 80 % thời gian River |
| `aisites.md` | `p0_mech.py aisites <15 khu>` | 7 s | ứng viên AI node ở chỗ trống hoặc bờ nước: rừng kín chỉ 18–41 % cell đất trong 5 chặng, rừng có hồ 82–99 % |

Còn dở: M4 (gateway một radio) mới kiểm tải, chưa thử trong ns-3; các số năng lượng dùng dòng điện điều kiện BLE của CC2652P, chưa đối
chiếu bảng 802.15.4 trong datasheet.
