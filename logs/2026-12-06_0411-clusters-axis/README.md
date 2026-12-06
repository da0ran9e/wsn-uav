---
status: current
updated: 2026-12-06
---
# Cài thử chia cụm tập trung theo trục của mạng (REVIEW mục 4.9, chatlog mục 480)

Mục đích: cài thử thuật toán chia cụm và chọn CH tập trung của [REVIEW](../../paper/j1/REVIEW-vi.md) mục 4.9 (10 bước), mỗi bước một hình,
báo cáo tiến độ trong lúc làm. Ghi kết quả ở REVIEW mục 4.10: xong cả 10 bước và phần so với `p0_ch.py`.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `s1-3-maps.md` | `p0_axis.py` bước 1–3 trên 12 bản đồ, seed 1 | vài giây mỗi bản đồ | mọi node LoRa về BS trong 3–4 chặng; trục liền một mảnh, 2–8 đầu mút, 0–8 chỗ rẽ nhánh |
| `s1-3-fig.md` | `fig_axis_1206.py --steps=1,2,3` trên Kẻ Gỗ 200/km² | vài giây | `paper/j1/figures/axis-s1-lora-graph-kego200.png`, `axis-s2-depth-kego200.png`, `axis-s3-middle-axis-kego200.png` và bản `-labelled` |
| `s1-6-maps.md` | `p0_axis.py` bước 1–6 trên 12 bản đồ, seed 1 | vài giây mỗi bản đồ | 0–8 làn, mọi cell trong khoảng lệch tối đa; tour 12–57 km, quãng chuyển 0–21 km |
| `s4-6-fig.md` | `fig_axis_1206.py --steps=4,5,6` trên Kẻ Gỗ 200/km² | vài giây | `axis-s4-trunk-kego200.png`, `axis-s5-tour-kego200.png`, `axis-s6-projection-kego200.png` và bản `-labelled` |
| `s1-10-maps.md` | `p0_axis.py` cả 10 bước trên 12 bản đồ, seed 1, tham số mặc định | 0,1–5 s mỗi bản đồ | 11–14 cụm, mọi bản đồ có lời giải, chuỗi LoRa 3–5 chặng, còn vi phạm hình dạng nhẹ ở 7 bản đồ |
| `compare.py`, `compare.md`, `compare.json` | so với `p0_ch.py` (mục 467) trên cùng cell và node | khoảng 30 s | trục: mọi CH có chuỗi LoRa, tour đi vào mỗi cụm một lần; phân tán: 0–16 CH không có chuỗi, tour đi vào một cụm tới 4 lần; cỡ cụm phân tán đều hơn |
| `s7-10-fig.md` | `fig_axis_1206.py` bước 7, 9, 10 trên Kẻ Gỗ 200, bước 8, 10 trên Algonquin 816 | vài giây | `axis-s7-dp-cut-kego200.png`, `axis-s8-repair-algonquin816.png`, `axis-s9-final-ch-kego200.png`, `axis-s10-shape-kego200.png`, `axis-s10-shape-algonquin816.png` và bản `-labelled` |

Các thử trong lúc phát triển, chạy trong phiên, số ghi ở REVIEW mục 4.10: làm mảnh riêng tập cell cực đại (ra chấm rời); làm mảnh cả vùng
nhưng chưa bóc góc và chưa có luật cắt thứ ba (Kẻ Gỗ 200: 20 đầu mút); bỏ luật cắt thứ ba trên 12 bản đồ (8–34 đầu mút); thưởng điểm cắt 0,3 (Kẻ Gỗ 200: 16 cụm nhỏ); cân lại không giữ khoảng lệch
(Bàu Sấu 816: 18 cell lệch tới 7 chặng); chưa có chi phí chặng LoRa (chuỗi 5 chặng dù CH nghe thẳng được BS).

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/`: bản đồ `pl-<miền>-<mật độ>-disc/` (map.json, domain-cells.csv)
và `c467ch-s1/` (cell, CGW, node, cụm của mục 467). Đầu ra: `/tmp/claude-0/s/300327426531/scratchpad/axis480/<map>-axis.json` (tóm tắt từng bước), `<map>-axis-clusters.csv` và
`<map>-axis-ch.csv` (cụm, CH, chuỗi LoRa).

Còn dang dở: các vấn đề mở ở REVIEW mục 4.10 (độ nhạy theo tầm và tỉ lệ node đặt cao, quãng chuyển, cân bằng cỡ cụm, cụm ôm hồ, quét trọng
số, so với k-medoids và nhiều seed).
