---
status: history
updated: 2026-12-12
---
# Đường bay trên ranh giới đất liền đã làm mịn (chatlog mục 513, thay bởi mục 514)

Mục đích: đường men biên của mục 512 còn nhiều chỗ gấp khúc; bạn đề nghị làm mịn ranh giới đất liền của miền trước khi giả định đường bay.
Cài thử `paper/j1/analysis/p0_smooth.py` (`p0_axis.py --route smooth`): ảnh vùng có mạng trên lưới điểm ảnh, làm mịn bằng lọc Gauss, vòng
quanh dải rộng, đường xương ở chỗ hẹp, làn cho chỗ còn sót. Kết quả ở [REVIEW](../../paper/j1/REVIEW-vi.md) mục 4.13. Bạn xem và thấy trục
vẫn rẽ nhánh theo đường xương (mục 514), nên thiết kế được làm lại ở mục 4.14; log này giữ làm ghi chép.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `compare-first.md`, `compare-first.json` | `compare_smooth.py`: cũ, men biên, bản đầu của đường làm mịn với dung sai 1 cho mọi cell và 0 | khoảng 3 phút | số chỗ cua gắt giảm mạnh; dung sai 1 cho mọi cell làm nhiều cụm có cell lệch quá mức; Kẻ Gỗ 200 phủ chặt cần 8 làn |
| `compare-sigma.md`, `compare-sigma.json` | dung sai chỉ cho cell ngoài ranh giới làm mịn, làn thành vòng kẹp tóc, làm mịn 1; 1,5; 2 khoảng cách cell | khoảng 2 phút | vòng kẹp tóc dài hơn và gắt hơn làn thẳng, bỏ; mức làm mịn 1 không kém mức lớn hơn |
| `compare-final.md`, `compare-final.json` | `compare_smooth.py`: cũ, men biên, làm mịn phủ chặt (mặc định), dung sai 1, làm mịn 1,5 | khoảng 3 phút | cộng 12 bản đồ: quãng bay 610 / 412 / 392 / 350 km, chỗ cua gắt 997 / 839 / 215 / 170, cell vượt khoảng lệch 0 / 0 / 0 / 29 |
| `tables.md`, `tables.py` | bảng cho REVIEW mục 4.13 | tức thì | ba bảng |
| `fig.md` | `fig_axis_1212.py` trên Bàu Sấu 816, Kẻ Gỗ 200, Algonquin 816, 12 bản đồ (phủ chặt và dung sai 1) | khoảng 2 phút | `paper/j1/figures/axis513-*.png` và bản `-labelled` |

Kiểm thêm trong phiên: bản cũ (`--route trunk`, mặc định) vẫn ra 36 tệp giống từng byte bản đã commit; việc cụm bị tour đi vào hai lần sinh ra
ở bước 8 và 10, sau bước 7 không có.

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/` như log 2026-12-11_1300-axis-parallel.

Còn dang dở: thay bởi mục 514 (một trục chính không nhánh, trục phụ song song).
