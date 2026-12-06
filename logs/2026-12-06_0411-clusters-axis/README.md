---
status: current
updated: 2026-12-06
---
# Cài thử chia cụm tập trung theo trục của mạng (REVIEW mục 4.9, chatlog mục 480)

Mục đích: cài thử thuật toán chia cụm và chọn CH tập trung của [REVIEW](../../paper/j1/REVIEW-vi.md) mục 4.9 (10 bước), mỗi bước một hình,
báo cáo tiến độ trong lúc làm. Ghi kết quả ở REVIEW mục 4.10. Đang làm: xong bước 1–6.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `s1-3-maps.md` | `p0_axis.py` bước 1–3 trên 12 bản đồ, seed 1 | vài giây mỗi bản đồ | mọi node LoRa về BS trong 3–4 chặng; trục liền một mảnh, 2–8 đầu mút, 0–8 chỗ rẽ nhánh |
| `s1-3-fig.md` | `fig_axis_1206.py --steps=1,2,3` trên Kẻ Gỗ 200/km² | vài giây | `paper/j1/figures/axis-s1-lora-graph-kego200.png`, `axis-s2-depth-kego200.png`, `axis-s3-middle-axis-kego200.png` và bản `-labelled` |
| `s1-6-maps.md` | `p0_axis.py` bước 1–6 trên 12 bản đồ, seed 1 | vài giây mỗi bản đồ | 0–8 làn, mọi cell trong khoảng lệch tối đa; tour 12–57 km, quãng chuyển 0–21 km |
| `s4-6-fig.md` | `fig_axis_1206.py --steps=4,5,6` trên Kẻ Gỗ 200/km² | vài giây | `axis-s4-trunk-kego200.png`, `axis-s5-tour-kego200.png`, `axis-s6-projection-kego200.png` và bản `-labelled` |

Các thử trong lúc phát triển, chạy trong phiên, số ghi ở REVIEW mục 4.10: làm mảnh riêng tập cell cực đại (ra chấm rời); làm mảnh cả vùng
nhưng chưa bóc góc và chưa có luật cắt thứ ba (Kẻ Gỗ 200: 20 đầu mút); bỏ luật cắt thứ ba trên 12 bản đồ (8–34 đầu mút).

Đầu vào, không commit, trong `/tmp/claude-0/s/300327426531/scratchpad/forest/`: bản đồ `pl-<miền>-<mật độ>-disc/` (map.json, domain-cells.csv)
và `c467ch-s1/` (cell, CGW, node, cụm của mục 467). Đầu ra tóm tắt từng bước: `/tmp/claude-0/s/300327426531/scratchpad/axis480/<map>-axis.json`.
