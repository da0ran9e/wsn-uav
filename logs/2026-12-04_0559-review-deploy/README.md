---
status: current
updated: 2026-12-04
---
# Kiểm lại bước 2: rải mạng cảm biến trên ba bản đồ mới (chatlog mục 457)

Mục đích: bước 2 của việc kiểm lại từng phần: xem cách rải thiết bị, camera, AI node, CH và trạm gốc đang dùng có khớp thực tế không.
Báo cáo: [REVIEW](../../paper/j1/REVIEW-vi.md) mục 2.

| Bước | Lệnh | Máy | Kết quả |
|---|---|---|---|
| `review.md` | `review_deploy_1204.py` trên `forest/dom-<khu>` | vài giây | `deploy.json`; 6 % thiết bị có láng giềng trong 5 m, khe tới 80–105 m; 10,5 % đất trong 12 m của camera; CH cách trạm gốc 2–7,5 km |
| `review2.md` | chạy lại sau khi đổi ô phóng to của hình rv5 sang chỗ nhiều đất nhất | vài giây | số không đổi |

Mã mới: `paper/j1/analysis/review_deploy_1204.py`. Hình: `paper/j1/figures/rv5-deploy-zoom`, `rv6-lora-reach`, mỗi hình bản không chữ
và bản `-labelled`. Số từ internet (tầm LoRa trong rừng, hành vi người lạc) chỉ đọc qua tóm tắt và đoạn trích tìm kiếm; trang MDPI và
DOAJ của bài Ojo 2021 chặn tải tự động.

Còn dở: chờ bạn chọn cách rải thiết bị, cách đặt camera, đường LoRa từ CH về trạm gốc và vị trí trạm gốc (REVIEW mục 2.3), rồi mới chạy lại
deploy, AI node, lịch và năng lượng trên bản đồ mới.
