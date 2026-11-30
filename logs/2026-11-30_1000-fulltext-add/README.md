---
status: history
updated: 2026-11-30
---
# Thêm toàn văn các bài còn thiếu vào repo riêng sigdrop-fulltext (chatlog mục 442)

- Mục đích: repo riêng tư `da0ran9e/sigdrop-fulltext` giữ toàn văn và hình của các bài có ghi chú ở
  `research_notes/literature/papers/`; bổ sung các bài có ghi chú nhưng chưa có toàn văn.
- So danh sách ghi chú với thư mục của repo đó: thiếu 8 bài (arora2005-exscal, kissling2024-wildcam, liu2013-greenorbs,
  liu2013-citysee, sanchez2014-smartsantander, vana2017-budget, koester1992-alzprofiles, koester1998-adrd). Thêm 3 bài người dùng gửi
  ngày 2026-11-21 mà session ghi chú song song xử lý: jain2019-rexcam, ge2024-sarprob (ghi chú ở nhánh claude/paper-notes-rexcam-sar),
  grontved2025-sarenv (chưa có ghi chú).
- Lệnh: `python3 tools/papers/pdf_extract.py <pdf> <khoá> /home/user/sigdrop-fulltext` cho từng bài; PDF lấy từ thư mục upload
  của phiên và scratchpad (vana2017 từ lượt tải Drive trước). Sáu meta.txt sửa tay vì Crossref trả bài khác hoặc bản đăng sau.
- Đầu ra: nhánh `claude/add-missing-fulltext` của sigdrop-fulltext (commit 2caea5e), 11 thư mục, 11 dòng ở INDEX.md, đoạn mới trong
  README. Không có toàn văn nào trong repo này (public).
- Còn dở: nhánh chưa gộp vào main của sigdrop-fulltext (chờ người dùng); grontved2025-sarenv chưa có ghi chú.
