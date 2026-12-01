---
status: history
updated: 2026-12-01
---
# Ghi chú bài Ding và cộng sự 2016 (chatlog mục 450)

Mục đích: ghi chú bài đo liên kết 802.15.4 trong rừng mà báo cáo 01/12 đề nghị (nguồn chính của suy hao lắp đặt ΔL), theo
`research_notes/literature/METHOD-vi.md`.

PDF: bản mở của MDPI (CC BY 4.0), tải từ `mdpi-res.com` về scratchpad `dl-ding/` (4,1 MB, không commit); trang MDPI và PMC trả 403 hoặc
captcha. Lệnh `extract.md` chạy `tools/papers/pdf_extract.py` (với `python3 -I`) ghi thẳng vào clone của repo riêng `sigdrop-fulltext`
(22 trang, 16 510 từ, 20 hình, DOI 10.3390/s16070987 khớp Crossref); `index.md` chạy `tools/papers/paper_index.py`.

Đầu ra: ghi chú `research_notes/literature/papers/ding2016-forestlink.md`, ba hình (Fig. 4, 10, 12) trong `papers/figures/`, dòng 58 của
WORKLIST, nguồn của đoạn ΔL trong `paper/j1/SIM-G2G-RADIO-vi.md` đổi từ [web] sang [repo]; toàn văn `ding2016-forestlink/` trong
`sigdrop-fulltext` (commit 3313983 trên main).

Kết quả chính: khớp ở 0 dBm, d ≤ 28 m: RSSI = −50,8 − 22,8 log10 d dBm (bỏ hai ăng-ten 3 dBi thì PL ≈ 56,8 + 22,8 log10 d dB); PRR từ
gần 0 lên trên 90 % trong dải RSSI −92 tới −87 dBm; liên kết bất đối xứng, biến động theo phút; rừng rậm (Jiufeng) chỉ 14 % liên kết tốt
dù dưới 9 m.

Còn dở: không.
