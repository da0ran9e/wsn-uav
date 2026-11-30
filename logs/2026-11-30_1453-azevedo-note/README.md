---
status: history
updated: 2026-11-30
---
# Ghi chú bài Azevedo và Santos 2011 (chatlog mục 445–446)

Mục đích: ghi chú bài người dùng gửi qua chat (kênh suy hao trong rừng ở tầm thân cây), theo `research_notes/literature/METHOD-vi.md`.

Lệnh: `extract.md` chạy `tools/papers/pdf_extract.py` trên PDF ở thư mục upload của session, ghi thẳng vào clone của repo riêng
`sigdrop-fulltext` (11 trang, 6 399 từ, 15 hình, DOI 10.1109/TAP.2011.2143664 khớp Crossref). Công thức và bảng là ảnh trong PDF nên đọc
bằng cách vẽ trang ra ảnh (scratchpad, không commit).

Đầu ra: ghi chú `research_notes/literature/papers/azevedo2011-forest.md`, ba hình (Fig. 5, 12, 13) trong `papers/figures/`, mã chủ đề mới
`g2g-channel` trong METHOD-vi.md, dòng 57 của WORKLIST; toàn văn `azevedo2011-forest/` trong `sigdrop-fulltext` (commit cc2c6cd trên main).

Kết quả chính: n và PL(1 m) tuyến tính theo VD; σ = 4,4 dB ở 2,4 GHz; rừng tự nhiên trong bảng của bài có VD 0,7–2,8, còn VD = 3 là rừng
trồng dày; ăng-ten đo cao 3 m, nên node gắn thấp cần thêm suy hao lắp đặt (GreenOrbs và Ding 2016 cho 4–11 dB).
