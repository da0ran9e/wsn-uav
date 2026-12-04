# Phân tích tạm trước khi đổi quy tắc chọn miền (chạy tay, không qua runlog)

Ba script trong `scratch/`, chạy trong scratchpad (`.../scratchpad/dom/`) trên `forest_domain.py` bản đầu (nước nào cũng chặn đất, chọn
theo bờ hồ rõ rệt dài nhất). Kết quả chép lại từ màn hình.

**Lệnh**

```bash
cd SCRATCHPAD/dom && python3 cand_detour.py kego-w20 algonquin-w20 bausau   # 18 s
python3 tip.py      # đất hai bờ nhánh hồ chứa Kẻ Gỗ có liền nhau ở lưới 25 m không
python3 boxdet.py   # độ vòng đo trên ô vuông của phần đất trong hộp cũ, và các ứng viên có lưu vực nằm trong hộp cũ
```

**Kết quả** (rút gọn: 6 dòng đầu mỗi khu)

```text
kego-w20 178 candidates
 seed  km2  clear_km share ponds det_med det_p90 conv hull_water
  225  26.7   45.4  1.00    2   1.00   1.09  0.80  0.56
  230  25.1   46.2  1.00    1   1.00   1.08  0.65  0.51
  132  25.8   41.8  1.00    0   1.00   1.07  0.77  0.48
  222  25.8   47.2  0.99    3   1.00   1.07  0.78  0.55
  146  25.4   28.8  1.00    0   1.00   1.06  0.77  0.34
 current pick 222 1.0 1.07 0.55
algonquin-w20 103 candidates
  141  25.6   45.6  0.72   32   1.00   1.60  0.69  0.50
  138  25.8   35.7  0.67   33   1.00   1.50  0.65  0.66
  130  25.0   47.4  0.80   23   1.03   1.42  0.61  0.58
  135  27.4   64.4  0.82   26   1.04   1.35  0.62  0.69
 with clear_share >= 0.8: 1 ; best detour among them: [(135, 1.35, 64.4, 0.69)]
bausau 72 candidates
    8  25.7    9.0  0.86    1   1.00   1.14  0.78  0.17
    5  25.5    6.9  1.00    0   1.00   1.12  0.77  0.10
 current pick 43 1.0 1.0 0.03

tip.py:
land components 8 largest km2 219.758125 second 0.571875 third 0.05625
components in the old box: [(1, 26.12), (2, 0.0)]
with narrow water passable, components in the old box: [(1, 27.01)]

boxdet.py:
old box land km2 16.914375 detour (med, p90) at blocks 7: (1.0, 1.0) blocks 4: (1.0, 1.0)
units touching the old box domain 20
units mostly in the old box: 12 of them seeds of candidates: 9
```

Đọc kết quả: ở Kẻ Gỗ không ứng viên nào vòng (p90 tối đa 1,09). Trong hộp cũ, đất ở lưới 25 m chỉ liền thành một mảnh khi đi vòng ra ngoài
hộp; xét riêng trong hộp, mảnh lớn nhất chỉ 16,9 km² và nằm một bờ. Lưới cell 105 m nối hai bờ qua chỗ nước hẹp ở đầu nhánh hồ, nên hộp cũ
có độ vòng 2,44. Từ đó thêm quy tắc nước hẹp dưới 100 m không chặn (`forest_domain.py` bước 4) và chọn theo độ vòng trong số miền có bờ
chủ yếu trên hồ rõ rệt (bước 5).
