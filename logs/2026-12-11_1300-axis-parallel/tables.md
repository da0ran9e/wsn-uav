# Bảng cho REVIEW mục 4.12

- Bắt đầu: 2026-12-11 13:20:26, chạy 0 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav/logs/2026-12-11_1300-axis-parallel`

**Lệnh**

```bash
python3 tables.py
```

**Kết quả**

```text
| Bản đồ | Khoảng lệch tối đa | Độ sâu lớn nhất | Cell thân chính ở dải rộng | Cell vượt trước khi thêm làn | Làn | Nhánh |
|---|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 3 | 3 | 0 | 0 | 0 | 0 |
| Kẻ Gỗ 200 | 3 | 4 | 0 | 19 | 5 | 6 |
| Kẻ Gỗ 400 | 3 | 5 | 12 | 67 | 8 | 8 |
| Kẻ Gỗ 816 | 4 | 7 | 19 | 75 | 4 | 9 |
| Algonquin 100 | 3 | 3 | 0 | 11 | 3 | 3 |
| Algonquin 200 | 3 | 5 | 2 | 23 | 2 | 3 |
| Algonquin 400 | 3 | 7 | 14 | 58 | 6 | 5 |
| Algonquin 816 | 4 | 8 | 23 | 127 | 7 | 8 |
| Bàu Sấu 100 | 3 | 5 | 3 | 21 | 2 | 2 |
| Bàu Sấu 200 | 3 | 6 | 8 | 48 | 5 | 3 |
| Bàu Sấu 400 | 3 | 9 | 22 | 108 | 4 | 4 |
| Bàu Sấu 816 | 4 | 12 | 30 | 265 | 5 | 6 |

| Bản đồ | Bản cũ: bay, km (quãng chuyển; quay đầu) | Khép vòng, không có lượt song song | Men biên | Phủ 90 % cell, phút: cũ → mới |
|---|---|---|---|---|
| Kẻ Gỗ 100 | 21,8 (0,0; 0) | 20,2 (0,0; 0) | 20,2 (0,0; 0) | 5,1 → 4,8 |
| Kẻ Gỗ 200 | 45,0 (10,4; 4) | 32,9 (7,6; 1) | 32,9 (7,6; 1) | 11,8 → 8,9 |
| Kẻ Gỗ 400 | 65,7 (17,9; 8) | 57,0 (19,4; 4) | 38,8 (7,0; 1) | 17,5 → 11,2 |
| Kẻ Gỗ 816 | 60,9 (15,8; 5) | 55,6 (17,3; 7) | 42,6 (9,1; 3) | 16,5 → 11,1 |
| Algonquin 100 | 41,6 (9,9; 2) | 35,5 (12,8; 3) | 35,5 (12,8; 3) | 10,4 → 8,3 |
| Algonquin 200 | 46,7 (8,0; 5) | 40,9 (12,8; 4) | 34,9 (7,6; 2) | 11,3 → 9,1 |
| Algonquin 400 | 58,9 (12,1; 5) | 49,6 (15,5; 2) | 43,5 (12,4; 1) | 15,6 → 11,9 |
| Algonquin 816 | 69,2 (17,3; 8) | 62,9 (23,6; 5) | 45,3 (9,3; 3) | 18,7 → 12,2 |
| Bàu Sấu 100 | 31,2 (7,9; 1) | 24,5 (3,5; 0) | 17,5 (0,0; 0) | 8,1 → 4,7 |
| Bàu Sấu 200 | 45,8 (13,5; 4) | 40,9 (12,5; 5) | 30,6 (4,5; 3) | 11,2 → 8,2 |
| Bàu Sấu 400 | 59,0 (18,2; 5) | 52,7 (19,2; 8) | 33,5 (2,7; 0) | 14,9 → 10,1 |
| Bàu Sấu 816 | 64,0 (21,5; 4) | 52,7 (15,1; 6) | 36,3 (4,4; 1) | 16,0 → 10,8 |

tổng: {'old': 609.75, 'no-side': 525.4299999999998, 'passes-s2': 411.47}, giảm 32,5 %

| Bản đồ | Cụm: cũ / mới | Độ lệch cỡ cụm (CV) | Vi phạm còn lại | Tỉ lệ bao lồi nhỏ nhất | Khoảng lệch ngang trung bình, chặng |
|---|---|---|---|---|---|
| Kẻ Gỗ 100 | 12 / 12 | 0,14 / 0,14 | 1 / 3 | 0,67 / 0,67 | 1,26 / 1,34 |
| Kẻ Gỗ 200 | 12 / 13 | 0,09 / 0,11 | 0 / 0 | 0,66 / 0,66 | 1,01 / 1,11 |
| Kẻ Gỗ 400 | 12 / 12 | 0,14 / 0,17 | 2 / 0 | 0,53 / 0,71 | 0,97 / 1,08 |
| Kẻ Gỗ 816 | 13 / 13 | 0,12 / 0,20 | 0 / 0 | 0,68 / 0,66 | 1,28 / 1,46 |
| Algonquin 100 | 13 / 11 | 0,17 / 0,12 | 1 / 4 | 0,65 / 0,67 | 0,77 / 1,12 |
| Algonquin 200 | 13 / 13 | 0,11 / 0,16 | 0 / 0 | 0,66 / 0,66 | 0,98 / 1,08 |
| Algonquin 400 | 12 / 13 | 0,17 / 0,25 | 1 / 0 | 0,54 / 0,66 | 1,07 / 1,26 |
| Algonquin 816 | 12 / 13 | 0,18 / 0,15 | 1 / 1 | 0,56 / 0,63 | 1,24 / 1,46 |
| Bàu Sấu 100 | 11 / 11 | 0,09 / 0,16 | 1 / 0 | 0,66 / 0,67 | 1,17 / 1,13 |
| Bàu Sấu 200 | 13 / 12 | 0,24 / 0,13 | 1 / 0 | 0,63 / 0,65 | 0,98 / 1,23 |
| Bàu Sấu 400 | 14 / 13 | 0,22 / 0,16 | 0 / 0 | 0,65 / 0,73 | 1,15 / 1,06 |
| Bàu Sấu 816 | 12 / 13 | 0,27 / 0,15 | 1 / 0 | 0,61 / 0,69 | 1,38 / 1,38 |

Kẻ Gỗ 100 wide [] peeled 3 inner [] lanes 0 legs 0 old legs 0 left {'short': 2, 'narrow': 0, 'hollow': 0, 'far': 1} old left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 1} entries 1 1 secs 0.1 0.1
Kẻ Gỗ 200 wide [] peeled 7 inner [] lanes 5 legs 4 old legs 5 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} entries 1 1 secs 0.2 0.3
Kẻ Gỗ 400 wide [(5, [2]), (5, [2]), (5, [2])] peeled 9 inner [] lanes 1 legs 7 old legs 11 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 2, 'far': 0} entries 1 1 secs 0.8 1.2
Kẻ Gỗ 816 wide [(7, [3]), (6, [3])] peeled 19 inner [] lanes 1 legs 8 old legs 12 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} entries 1 1 secs 2.4 3.1
Algonquin 100 wide [] peeled 12 inner [] lanes 3 legs 6 old legs 5 left {'short': 3, 'narrow': 0, 'hollow': 0, 'far': 1} old left {'short': 1, 'narrow': 0, 'hollow': 0, 'far': 0} entries 2 1 secs 0.1 0.1
Algonquin 200 wide [(5, [2])] peeled 9 inner [] lanes 1 legs 4 old legs 7 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} entries 1 1 secs 0.2 0.3
Algonquin 400 wide [(7, [4])] peeled 10 inner [] lanes 3 legs 10 old legs 8 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 1, 'far': 0} entries 1 2 secs 0.8 1.2
Algonquin 816 wide [(8, [4])] peeled 14 inner [] lanes 4 legs 8 old legs 13 left {'short': 0, 'narrow': 0, 'hollow': 1, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 1, 'far': 0} entries 1 1 secs 2.2 3.2
Bàu Sấu 100 wide [(5, [2])] peeled 3 inner [] lanes 0 legs 0 old legs 3 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 1, 'narrow': 0, 'hollow': 0, 'far': 0} entries 1 1 secs 0.1 0.1
Bàu Sấu 200 wide [(6, [3])] peeled 6 inner [] lanes 3 legs 4 old legs 8 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 1, 'far': 0} entries 1 1 secs 0.2 0.3
Bàu Sấu 400 wide [(9, [2, 6])] peeled 16 inner [42] lanes 0 legs 3 old legs 11 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} entries 1 1 secs 0.7 0.9
Bàu Sấu 816 wide [(12, [3, 8])] peeled 18 inner [55] lanes 1 legs 6 old legs 10 left {'short': 0, 'narrow': 0, 'hollow': 0, 'far': 0} old left {'short': 0, 'narrow': 0, 'hollow': 1, 'far': 0} entries 1 1 secs 2.1 3.3
```
