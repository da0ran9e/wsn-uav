---
status: current
updated: 2026-12-08
---
# Pha 2: cài đặt bộ điều khiển đường bay xác minh (chatlog mục 495)

Mục đích: cài thuật toán điều khiển đường bay xác minh của đội 2 (UAV cánh quay) theo các ô có trọng số đến dần, so với các cách chọn ô
đơn giản, vẽ hình từng bước. Kết quả và thuật toán ghi ở [P2-DEV](../../paper/j1/P2-DEV-vi.md).

Mã mới trong `paper/j1/analysis/`: `p2_verify.py` (thế giới từ đầu ra pha 0, bộ sinh kịch bản, suy luận vị trí tạm bằng bộ lọc tiến, bộ
điều khiển, tám chính sách và chặn dưới), `p2_compare.py` (so từng cặp, bootstrap), `fig_p2_1208.py` (hình).

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `run.md` | `p2_verify.py` mặc định, Kẻ Gỗ 200, 1000 nhiệm vụ, seed 1 | 21 s | đề xuất: tìm thấy trong 3 giờ 98,2 %, phân vị 50 là 20,2 phút, phân vị 90 là 55,9; tham lam 22,5 và 58,8; mốc tham chiếu 19,4 và 25,3; chặn dưới 13,6 và 16,1 |
| `beta.md` | chỉ đề xuất, hệ số ngưỡng chờ 0; 0,25; 0,5; 2; 4 | 34 s | phân vị 50 từ 20,05 tới 20,25 phút khi hệ số từ 0,25 tới 4; hệ số 0 giống không chờ (21,1) |
| `compare.md` | `p2_compare.py` trên kết quả của `run.md` | 1 s | đề xuất nhanh hơn tham lam ở 71,8 % nhiệm vụ, phân vị 50 giảm 2,3 phút [1,8; 2,7], phân vị 90 giảm 2,9 [0,6; 5,8] |
| `fig.md` | `fig_p2_1208.py`, nhiệm vụ 693 | 5 s | `paper/j1/figures/p2-s1-mission-kego200.png` tới `p2-s7-cdf-kego200.png` và bản `-labelled` |

`beta.md` chạy trước khi thêm hai chính sách `plan-ground` và `bound`; hai thay đổi này không chạm nhánh của `plan` (kết quả `plan` ở
`run.md` trước và sau giống nhau).

Chạy thử chưa ghi bằng `runlog.py` (script tạm trong scratchpad, không commit): hai bản suy luận đầu bị thay. Bản 1 lấy ô đã báo
cáo có điểm cao làm mục tiêu, tìm vòng quanh bản ghi muộn nhất; tìm thấy trong 3 giờ khoảng 70 % trên 50 nhiệm vụ, mọi ca trượt có ô người
dừng ngoài danh sách mục tiêu. Bản 2 dùng xác suất giữ bản ghi thật muộn nhất rồi loang ra ô lân cận; khoảng 85 % trên 40 nhiệm vụ. Một thử
nghiệm tạm khác cho kết quả của `plan-ground` trước khi đưa vào mã (giống `run.md`).

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/`: `steps493/` (đầu ra pha 0 của Kẻ Gỗ 200 seed kênh 1 ở mục 493:
cell, CGW, node, `pl-kego-200-disc-aicells.csv` của `p0_aicells3.py` bản bộ giải, `pl-kego-200-disc-aiassign.csv`), `forest/pl-kego-200-disc/`
(bản đồ). Đầu ra trong `p2/`: `pl-kego-200-disc-p2.csv` (9000 dòng, mỗi nhiệm vụ và chính sách một dòng, 0,4 MB), `-p2.json`, `beta-*/`.

Còn dang dở: suy luận vị trí là bản tạm khớp với bộ sinh; người đứng yên trong pha 2; một bản đồ; trễ báo cáo đều thay cho lịch từ pha 1.
