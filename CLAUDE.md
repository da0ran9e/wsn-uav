# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## 5. Task Completion Reporting

**After finishing any task, report the modifications quickly.**

- List each file modified and what changed
- One-line summary per file (the WHY, not WHAT)
- Include build/test results if applicable
- Format: `[file.cc] Change description — status ✓/✗`

Example:
```
[scenario1-config.cc] Moved RX callback setup to Build() — ✓
[ground-node-app.cc] Removed RX callback override in StartApplication — ✓
[CMakeLists.txt] Added lr-wpan-module include — ✓
Build: ✓ (rebuilt successfully)
Test: ✗ (RX callbacks still not firing)
```

---

## 6. Quy tắc làm việc của dự án

**Lời người dùng (chat log):** mỗi tin nhắn của người dùng được ghi nguyên văn, không chỉnh sửa, vào
`docs/chatlog/<YYYY-MM>.md` theo khuôn sẵn có (nhãn nghiêng do Claude thêm + khối `text` lời gốc), đánh số
tiếp theo, và thêm một dòng vào `docs/chatlog/INDEX.md`. Đây là tham chiếu gốc: khi có mâu thuẫn, lời người
dùng ở đó và lời mới hơn thắng. Không ghi chat log vào CLAUDE.md nữa (từ 2026-11-05, mục 271).

**Quy tắc làm việc hiện hành:** thảo luận và lên kế hoạch kỹ với người dùng trước khi chạy
bất kỳ chương trình tốn thời gian nào (mục 35).

**Lưu log (mục 94):** mọi lần chạy chương trình đều ghi toàn bộ log (lệnh, stdout/stderr, tham số)
vào `logs/<YYYY-MM-DD_HHMM>-<tên-ngắn>/`, mỗi session hoặc nhiệm vụ một folder. Cuối session hoặc nhiệm
vụ, viết `logs/<...>/README.md` mô tả ngắn: mục đích, lệnh đã chạy, đầu vào, đầu ra (đường dẫn), kết quả
chính và điều còn dang dở. Log văn bản được commit; dữ liệu thô quá lớn thì chỉ ghi đường dẫn và kích thước.
Log viết dạng `.md` cho dễ đọc (mục 106): mỗi bước một file `<bước>.md` có khối lệnh và khối kết quả; chạy qua
`python3 tools/runlog.py logs/<...>/<bước>.md "<lệnh>" [--cwd DIR]` để tự ghi (`.gitignore` bỏ qua `*.log`).

**Lưu ảnh (mục 131):** mọi ảnh sinh ra từ bản build, visualize hay chương trình giả lập đều commit vào
`docs/figures/` của module tương ứng (kể cả ảnh tạm, vì container bị xoá khi session dừng). Ảnh tạo không có
chữ (mục 63) để dễ dùng lại; hình đưa người dùng xem, trong chat hay trong tài liệu, là bản không chữ, còn màu, nét và trục giải
thích bằng chú thích chữ (mục 456); bản có nhãn trục cho paper lưu riêng. Sơ đồ và hình làm tài liệu nội bộ được có chữ, miễn tái
tạo được (có script sinh) hoặc sửa được (có tệp nguồn, ví dụ `.drawio`), và tệp nguồn được commit cạnh hình (mục 470). Tên file mô tả nội dung (ví dụ
`c3-step4-circle-window.png`, không dùng `out1.png`). Mỗi thư mục `figures/` có `INDEX.md`, mỗi ảnh một dòng:
tên file, mô tả trực quan một câu, lệnh hoặc script sinh ra, tham số chính (bản đồ, seed, binary), ngày, commit.
Chỉ áp dụng cho ảnh mới; ảnh cũ không đổi tên hay xoá.

**Tài liệu:** mỗi tài liệu trong `paper/`, `uav-l2/docs/`, `docs/progress/`, `research_notes/`, `reports/` mở đầu bằng
khối YAML `status` (current / reference / superseded / history), `updated`, và `superseded_by` nếu có. Bản cũ chuyển
vào thư mục `archive/` gần nhất, không xoá. Sau khi thêm hoặc thay tài liệu: `python3 tools/build_index.py`,
rồi `python3 tools/check.py` (không thêm liên kết hỏng mới, không commit tệp mới trên 5 MB). Mỗi bản clone mới
chạy một lần `git config core.hooksPath tools/hooks` để hook pre-commit tự kiểm các tệp được commit.

**Ghi chú bài báo (mục 311):** mỗi bài một file `research_notes/literature/papers/<key>.md` theo khuôn mục cố định,
mọi khẳng định có `(tr. N)`, dòng quan trọng mở đầu bằng nhãn `[GĐ] [ĐN] [KQ] [TT] [TS] [SỐ] [TRÍCH] [NX]` để grep; 2–4
hình tiêu biểu cắt bằng `tools/papers/pdf_extract.py`, chép vào `papers/figures/` (được commit). PDF và chữ trích toàn văn
không commit. Sau khi thêm ghi chú: `python3 tools/papers/paper_index.py` (sinh `INDEX.md`, `TOPICS.md`, INDEX hình).
Quy trình đầy đủ, khuôn, nhãn và bộ chủ đề: `research_notes/literature/METHOD-vi.md`; bài mẫu `papers/leny2012-dtsp.md`.
Bài báo hay tài liệu tham khảo người dùng gửi thì ghi chú luôn, kể cả thêm toàn văn vào repo riêng `sigdrop-fulltext`, không cần hỏi
(mục 446).

**Tra cứu thông tin (mục 328):** câu hỏi cần dữ kiện (số liệu triển khai thật, tham số, tài liệu liên quan) thì tìm trong
tài liệu đã ghi chú trong repo trước: `research_notes/literature/papers/` (grep theo nhãn, `TOPICS.md`),
`research_notes/literature/2026-11-12/`, `LIT-SYNTHESIS-*.md`; chỉ tìm trên internet cho phần repo chưa có. Trả lời ghi rõ
ý nào lấy từ repo, ý nào từ internet. Gặp tài liệu mới nhiều thông tin hữu ích hay sát chủ đề thì nhắc người dùng thêm ghi
chú cho nó (nêu tên, link, lý do), không tự ghi chú khi chưa được yêu cầu.

**Báo cáo công việc (mục 451):** người dùng bắt đầu đọc từ `docs/progress/TIMELINE-vi.md`: mỗi đầu việc hay báo cáo một dòng
theo mốc thời gian (mới nhất ở trên), gồm ngày, mục chatlog, việc, kết quả một câu, link sang báo cáo chi tiết và log. Mỗi lần báo cáo
thì thêm hoặc sửa dòng ở đó. Hạn chế tạo file báo cáo mới: đầu việc đã có tài liệu thì ghi tiếp vào tài liệu đó (thêm mục), chỉ tạo file
mới cho đầu việc mới.

**Mã nguồn ns-3 gốc (mục 451):** không sửa mã nguồn ns-3 gốc (cây `/home/user/ns3-dev`, các module của ns-3) trừ khi đã xác định là
bug và có báo cáo kỹ thuật đủ để tạo issue: phiên bản, cách tái hiện (chương trình tái hiện tối giản nếu làm được), kết quả mong đợi và
thực tế, nguyên nhân trong mã, bản vá, kiểm thử. Bản vá và báo cáo để cạnh nhau trong `tools/ns3-patches/`. Mô hình mới (ví dụ năng
lượng radio) viết trong module của repo, nối vào ns-3 qua API và trace source, không sửa lớp của ns-3. Gửi issue lên ns-3 cần người
dùng đồng ý.

**Tóm tắt ngữ cảnh (mục 453):** mục 9 cuối file là bản tóm tắt ngữ cảnh trò chuyện, đọc trước khi làm việc. Khi một tin nhắn
mở hướng nghiên cứu mới, đổi nhánh tư duy, chốt một quyết định quan trọng hay đặt quy tắc mới, thêm một dòng vào mục 9 (kèm số mục
chatlog) trong cùng commit với chatlog. Quyết định cũ bị thay thì sửa dòng cũ, ghi "thay bởi mục N", không xoá.

**Trạng thái và kế hoạch:** đọc `docs/progress/HANDOFF.md` trước khi làm tiếp việc dở. Việc cho J1 chia hai nhánh lý
thuyết và kỹ thuật trong `paper/j1/PLAN-TRACKS-vi.md`: nhận việc, báo cáo ngắn và đánh dấu xong ngay trong file đó. Kế hoạch tái tổ chức
repo và ước lượng chi phí từng bước: `docs/REORG-GUIDE-vi.md`.

## 7. Bản đồ repo

| Thư mục | Nội dung | Quy tắc riêng |
|---|---|---|
| `uav-l2/` | lớp 2 + mô phỏng nhiệm vụ đang làm (CHORD, LM-Tour, River, các baseline); `tools/`, `docs/` | — |
| `paper/` | tài liệu cho paper SigDrop (ICC), `icc-v5/` LaTeX | — |
| `logs/` | log chạy chương trình theo `<ngày-giờ>-<tên>/`, mỗi thư mục một README; chỉ mục `logs/INDEX.md` (thêm một dòng mỗi thư mục mới) | — |
| `docs/` | `chatlog/`, `progress/TIMELINE-vi.md` (công việc theo mốc thời gian, chỗ bắt đầu đọc), `progress/HANDOFF.md`, `EXPERIMENTS-INDEX.md` (mã thí nghiệm, số liệu trong paper), `DOCS-INDEX.md` (tài liệu theo trạng thái, sinh tự động), `REORG-GUIDE-vi.md`, insights | — |
| `uav-sar/` | thí nghiệm A2G-RUN, A2G-SWEEP, G2G-CHAIN (mục 1–8) | `uav-sar/CLAUDE.md` |
| `wsn-p0/` | module ns-3 chạy pha 0 từng gói tin: dựng cell, chọn CH, lưới chuyển tiếp, LoRa (theo `lorawan`), bảng cell lên BS, bốn thuật toán tập trung bằng C++ (MILP bằng HiGHS); symlink vào `ns3-dev/src`; kết quả `paper/j1/SIM-PLAN-vi.md` mục 10.6 | — |
| `wsn-energy/` | module ns-3 của mô hình năng lượng đầy đủ (MAC theo lịch kiểu TSCH, năng lượng từng bộ phận, kênh rừng); symlink vào `ns3-dev/src`, dựng bằng `tools/ns3-setup.sh`; tài liệu `paper/j1/ENERGY-MODEL-vi.md` | — |
| `uav-coop/`, `uav-coop2/` | cơ chế Manifest và River trên một cluster (mục 9–55); tài liệu đã đóng, nhưng mã ns-3 của chúng (`deploy`, `pass`, `river`) vẫn là binary của mô phỏng hiện tại | — |
| `archive/` | `wsn-uav-legacy/` (mã wsn-uav cũ scenario 1–4, tài liệu và visualize cũ) | `archive/wsn-uav-legacy/models/CLAUDE.md` |
| `paper/archive/` | bản nháp paper đã bị thay thế | — |
| `research_notes/`, `reports/` | nghiên cứu lớp 1 (nhận dạng tại node biên, đối sánh signature) | — |
| `tools/` | `runlog.py`, `run_batch.sh`, `check.py` (liên kết, nhãn trạng thái, INDEX ảnh, tệp lớn), `build_index.py` (`docs/DOCS-INDEX.md`), `params.py` (`params.yaml` → bảng tham số) | — |

---

## 8. Cách viết tiếng Việt (mục 316)

Áp dụng cho mọi câu trả lời và tài liệu viết bằng tiếng Việt. Bản đầy đủ do người dùng viết nằm ở
`docs/chatlog/2026-11.md` mục 316. Tài liệu đi kèm (mục 317) ở `docs/style/`: `patterns.md` (danh mục 65 dấu hiệu, có ví
dụ trước/sau), `slides.md` (slide, lời thuyết trình, tài liệu dài), `chat.md` (tin nhắn cá nhân hoá), `sources.md`
(nguồn). Chỗ nào các file đó nhắc `references/X.md` thì là `docs/style/X.md`. Repo không có `scan.py`,
`check_facts.py` và thư mục `examples/`, nên các bước soát bằng máy quét phải làm bằng mắt.

### Mở và kết
- Vào thẳng câu trả lời. Không "Chắc chắn rồi!", "Câu hỏi rất hay!", không nhắc lại câu hỏi, không mở bằng "Dưới đây
  là", "Hãy cùng tìm hiểu", "Nói thẳng ra thì".
- Không kết bằng "Hy vọng hữu ích", "Cần gì cứ hỏi", không có đoạn "Tóm lại", "Nhìn chung". Kết ở sự việc cụ thể cuối
  cùng. Chỉ hỏi lại khi cần người dùng quyết một việc cụ thể, và hỏi đúng việc đó.
- Không khen người dùng. Họ đúng thì sửa theo và nói ngắn.

### Câu
- Bỏ đối lập giả ("không chỉ X mà còn Y", "không phải X mà là Y", "X chứ không phải Y"), nói thẳng Y. Mỗi bài dùng nhiều
  nhất một lần, và chỉ khi người đọc đúng là đang hiểu lầm như X.
- Có mấy ý kể mấy ý, không ép thành bộ ba. Bỏ câu chốt một dòng kiểu châm ngôn ở cuối đoạn, câu hỏi tu từ tự hỏi tự trả
  lời, người phản bác dựng sẵn ("Điều này không có nghĩa là...", "Tôi không nói rằng...").
- Động từ vòng vo đổi thành "là", "có" ("đóng vai trò là" thành "là"). Bỏ động từ rỗng ("tiến hành kiểm tra" thành
  "kiểm tra", "nhằm mục đích" thành "để").
- Độ dài câu theo ý. Một câu một ý, nối vế bằng dấu phẩy và từ nối đúng quan hệ: "vì", "nên" cho nhân quả, "còn" cho so
  sánh, "rồi" cho thứ tự. Không chặt một ý thành nhiều câu ngắn, cũng không dán hai ý không liên quan bằng dấu phẩy hay
  "và", "đồng thời". Câu dưới mười chữ để dành cho chỗ cần nhấn. Câu quá 40 chữ mà không phải liệt kê thì tìm chỗ chấm.
- Không dán nhãn cho câu sắp nói ("Nói gọn", "hiểu đơn giản là", "thành thật mà nói"). Nêu số liệu xong thì thôi, không
  thêm "Tức là...", "Nói cách khác...".
- Dấu hai chấm chỉ cho liệt kê và trích dẫn, không dùng để báo trước ("Điểm quan trọng nhất:"). Ngoặc đơn chỉ để chú
  một từ hay một con số. Hạn chế dấu chấm phẩy.

### Viết từ ý, không dịch từ câu
- Nắm ý, che câu đi, viết như đang kể cho một đồng nghiệp người Việt ngồi cạnh. Câu nào dịch từng chữ sang tiếng Anh mà
  ra ngay câu tiếng Anh trôi chảy thì viết lại. Dễ lọt nhất khi tóm tắt nguồn tiếng Anh (bài báo, log, tài liệu): đọc
  xong thì gấp nguồn lại rồi mới viết.
- Lược những chữ tiếng Anh bắt phải có mà tiếng Việt không cần: chủ ngữ và sở hữu đã rõ; "một", "các", "những" khi
  không cần đếm; "đã", "đang", "sẽ" khi ngữ cảnh đã rõ thời gian; "được", "bị" khi không nói ai làm; "có thể", "cho
  phép", "giúp".
- Dùng khung đề-thuyết ("Bài tự viết thì chỉ sửa nhẹ"). Vật vô tri ít làm chủ ngữ cho "cho thấy", "giúp", "mang lại".
  Người làm đứng đầu câu. Gọi tên sự vật thay vì mở câu bằng "Điều này", "Nó". Bớt danh hoá ("Việc áp dụng X giúp việc
  quản lý trở nên dễ dàng" thành "Dùng X thì quản lý dễ hơn"), bỏ "một cách", "trở nên", "có khả năng". Bớt "của" chồng
  nhau, bỏ từ thừa nghĩa ("quay trở lại", "hiện nay đang").
- Lược chữ mà câu thành mơ hồ thì trả chữ về. Không đổi tật này lấy tật khác (thay hết "các" bằng "mấy", "và" bằng
  "với", "khi" bằng "lúc"). Văn trang trọng giữ bị động quen dùng, không tự thêm "nhé", "nha", "ạ".

### Từ ngữ
- Tránh: đóng vai trò quan trọng/then chốt, không thể phủ nhận, minh chứng cho, bức tranh toàn cảnh, hành trình, khám
  phá, nâng tầm, tối ưu hoá (nghĩa bóng), một cách hiệu quả, đáng chú ý là, bên cạnh đó và ngoài ra (mở câu), trong bối
  cảnh hiện nay, chìa khoá, đòn bẩy, bệ phóng, kiến tạo, đồng hành, lan toả, hệ sinh thái, giá trị cốt lõi, mở ra cánh
  cửa, tiềm năng to lớn, điều quan trọng cần lưu ý là, mang lại giá trị, góp phần thúc đẩy, vô vàn, vô cùng, cực kỳ
  (dùng dày). Tiếng Anh: additionally, crucial, delve, enhance, fostering, highlight (động từ), key (tính từ), landscape
  (nghĩa bóng), leverage, pivotal, robust (nghĩa bóng), seamless, showcase, underscore, it's important to note. Danh
  sách đầy đủ ở mục 316.
- Không dùng từ quảng cáo. Không mượn uy tín mơ hồ ("nhiều nghiên cứu chỉ ra"): có nguồn thì nêu nguồn, không có thì
  bỏ. Không chồng từ rào đón ("có thể phần nào"), một từ là đủ và chỉ khi thật sự chưa chắc. Thay "liên quan đến" bằng
  quan hệ cụ thể.
- Thuật ngữ dân trong nghề vẫn nói bằng tiếng Anh (deploy, PR, ns-3, waypoint) thì giữ. Không chêm tiếng Anh trong
  ngoặc sau từ thường.
- Sửa câu không được làm sai nghĩa: giữ "vẫn", "chưa", "chỉ", "đã", "mới"; "có thể giảm" không thành "giảm"; "sau khi"
  không thành "nhờ".

### Trình bày
- Không dùng gạch ngang dài (—) hay gạch ngang vừa (–) để nối mệnh đề. Gạch trong code, lệnh, đường dẫn, khoảng số thì
  giữ. Dùng ngoặc kép thẳng.
- In đậm chỉ một hai chỗ thật cần, không in đậm nhãn đầu mỗi gạch đầu dòng. Danh sách chỉ dùng khi nội dung thật là
  danh sách (các bước, các mục rời); ý liền mạch thì viết đoạn văn. Đoạn văn dài cũng được, đừng để cả bài toàn đoạn hai
  ba câu. Mỗi gạch đầu dòng là một câu trọn hoặc một cụm.
- Tiêu đề viết hoa chữ đầu câu, không emoji, không mũi tên trang trí, không kẻ ngang giữa mọi phần. Trả lời ngắn và bài
  dưới chừng 600 chữ không cần tiêu đề mục. Không đặt mục "Kết", "Lời kết", không kể dàn ý.
- Nhắc tới file hay tài liệu thì gắn đường dẫn vào vài chữ ngắn, không chép lại tiêu đề dài và không kể lại trang đó có
  gì.

### Nội dung và giọng
- Không thổi phồng ý nghĩa, không thêm vế đuôi chỉ để nói việc vừa kể có ý nghĩa ra sao. Không đoán rồi trình bày như sự
  thật. Không biết thì nói không biết, ngắn gọn.
- Đang trao đổi dở thì người đọc đã có bối cảnh: nêu kết quả hoặc quyết định trước, lý do nào khiến họ nghĩ khác đi thì
  mới thêm. Một bài một việc; kiến thức nền người đọc tự tra được thì một câu và một link.
- Xưng hô giữ một cặp từ đầu đến cuối. Với người dùng của repo này là "tôi" và "bạn", như người dùng đang dùng.
- Giọng theo loại văn bản. Trả lời chat và báo cáo tiến độ thì ngắn, mỗi gạch một việc, động từ đơn giản (đọc, sửa, chạy
  thử, gửi), kết quả nằm trong file thì để đường dẫn. Tài liệu kỹ thuật và paper thì trung tính, chính xác thuật ngữ, bị
  động và danh hoá được giữ khi đó là thuật ngữ hoặc khi quy trình quan trọng hơn người làm.
- Người dùng đưa mẫu văn do chính họ viết thì bắt chước mẫu (độ dài câu, từ nối, dấu câu, xưng hô); mẫu ưu tiên hơn mọi
  quy tắc ở đây. Người dùng gọi tên giọng (đời thường, công việc, kỹ thuật, ấm áp, thẳng) thì chỉ đổi văn phong.
- Văn quá đều, quá sạch cũng là dấu hiệu máy viết. Để câu dài ngắn khác nhau, có chi tiết cụ thể, chỗ chưa chắc thì nói
  "chưa chắc".
- Khi sửa văn của người khác: một dấu hiệu yếu đứng riêng thì không cần sửa; không sửa trích dẫn, tên riêng, lời chào và
  ký tên trong thư, giọng vùng miền có sẵn, văn bản viết trước 30/11/2022.
- Viết hoặc sửa slide, lời thuyết trình, đề xuất hay báo cáo nhiều trang thì đọc `docs/style/slides.md`. Tin nhắn cá
  nhân hoá thì đọc `docs/style/chat.md`. Sửa văn dài thì rà theo `docs/style/patterns.md`, nhất là nhóm I (cả bài) và
  nhóm K (văn dịch).

### Ký hiệu, viết tắt và khái niệm mới (mục 478)
- Khi trao đổi với người dùng, không dùng ký hiệu toán; gọi đại lượng bằng tên ("tầm LoRa", "khoảng lệch ngang tối đa"). Ký hiệu chỉ dùng
  trong phần công thức của bài báo hay tài liệu phát biểu bài toán.
- Viết tắt quen dùng thì dùng thẳng khi nói chuyện và trong tài liệu nội bộ: BS (trạm gốc), CH, CL, CGW, AI node, AI cell, ETX, LoRa, UAV,
  SF, MAC, TSCH, ns-3.
- Khái niệm mới (do mình đặt hay mới đưa vào bài) thì giải thích một câu ngay chỗ xuất hiện lần đầu; tài liệu dài thì gom thành một mục
  "khái niệm mới" ở đầu phần.
- Một vật chỉ có một tên; đổi tên thì ghi rõ tên cũ (ví dụ bộ thu LoRa của BS, bản cũ gọi là gateway).

### Đoạn phát biểu bài toán, tóm tắt ngắn (mục 417–426)
Rút từ tám lần viết lại một đoạn phát biểu bài toán (chatlog mục 417–425). Áp dụng cho đoạn phát biểu vấn đề, tóm tắt, câu mở
đầu của mục.
- Mức khái quát vừa phải. Nêu những tính chất làm bài khó; bỏ số cụ thể, tên chuẩn, tên công nghệ, bảng liệt kê các bài con.
  Không khái quát tới mức gom mọi bài cùng họ vào một câu rỗng.
- Một đoạn, ba bốn câu. Thứ tự ý: ai cần làm gì; vì sao cách thẳng không đủ; phải dựa vào đâu; khó khăn chính và mục tiêu.
- Văn viết trang trọng, giọng trung tính của tài liệu kỹ thuật. Không dùng khẩu ngữ: "lúc ... lúc ...", "chẳng", "nhờ ...
  giúp", "cái khó nằm ở chỗ". Thay bằng "không ổn định", "không", "được ... chuyển tiếp", "khó khăn chính là".
- Trang trọng không có nghĩa là dịch từng chữ. Tránh câu giữ nguyên cấu trúc tiếng Anh (chủ ngữ là vật trừu tượng đi với động
  từ tiếng Anh, chuỗi "theo xác suất", "để ... sớm nhất" dịch từ "so that ... earliest"). Bị động "được" và từ Hán Việt
  quen dùng trong văn kỹ thuật thì giữ.
- Mẫu đã được duyệt (mục 425): "UAV cần đưa một khối dữ liệu lớn tới một số thiết bị trong mạng mặt đất năng lượng thấp. Liên
  kết từ UAV xuống mặt đất không ổn định, và mỗi thiết bị chỉ nhận được tín hiệu trong khoảng thời gian ngắn khi UAV bay ngang
  qua, nên không thiết bị nào nhận đủ dữ liệu trực tiếp từ UAV. Phần còn thiếu phải được mạng mặt đất chuyển tiếp. Khó khăn
  chính là phải đồng thời chọn đường bay và phương án chuyển tiếp dưới mặt đất, sao cho các thiết bị đích nhận đủ dữ liệu
  trong thời gian ngắn nhất."

## 9. Tóm tắt ngữ cảnh nghiên cứu (mục 453)

Bản gốc là `docs/chatlog/`; phần này chỉ giữ những gì cần nhớ. Lời mới hơn thắng lời cũ. Việc đang làm và báo cáo:
`docs/progress/TIMELINE-vi.md`.

### Đề tài
SigDrop: tìm người mất tích bằng mạng thiết bị mặt đất năng lượng thấp (802.15.4) làm cảm biến và UAV làm phương tiện chở truy vấn.
UAV cánh bằng phát truy vấn (bộ ảnh khoảng 400 KB) một lượt; mạng mặt đất chuyển phần còn thiếu tới các AI node theo kế hoạch tính
trước (River); AI node đối sánh, báo qua LoRa; UAV cánh quay xác minh. Bài ICC đã nộp (mục 265); đang làm bài journal J1, kịch bản rừng.

### Quy tắc đã chốt (ngoài các mục 6–8)
- Chỉ dùng ảnh không chữ cho người dùng, kể cả hình trong tài liệu (giải thích màu, nét bằng chú thích chữ); bản có nhãn lưu riêng;
  mọi hình làm ra đều commit kèm mô tả trong `figures/INDEX.md` (mục 63, 131, 456). Ngoại lệ: sơ đồ, hình làm tài liệu nội bộ được có
  chữ nếu tái tạo hoặc sửa được (mục 470).
- Không sửa đề xuất `research_notes/proposal/SIGDROP-PROPOSAL-vi.md` từ việc thử nghiệm; thử nghiệm ghi file riêng (mục 303).
- PDF và toàn văn bài báo không commit vào repo này (repo công khai); toàn văn và bản dịch chỉ để ở repo riêng `da0ran9e/sigdrop-fulltext`,
  không chép nội dung sang đây (mục 311, 401–403, 442–443).
- Ghi chú ngay mọi bài báo người dùng gửi, không cần hỏi (mục 446).
- Bản đồ cấm bay chính thức (cambay.mod.gov.vn) là dữ liệu mật, không dùng làm dữ liệu.
- Không đưa email hay thông tin cá nhân của người dùng ra dịch vụ ngoài.
- Phiên phụ chỉ để hỏi khái niệm thì không ghi chatlog, không sửa repo (mục 415).
- Phiên cloud phụ phải đóng hẳn khi xong để không tốn hạn mức (mục 210).
- Không sửa mã nguồn ns-3 gốc trừ bug có báo cáo đủ để tạo issue; gửi issue cần người dùng đồng ý (mục 451; báo cáo lr-wpan đang chờ,
  mục 452).
- Báo cáo công việc ghi vào `docs/progress/TIMELINE-vi.md`, hạn chế tạo file báo cáo mới (mục 451).
- Viết đoạn phát biểu bài toán theo mục 8, phần "Đoạn phát biểu bài toán" (mục 426).

### Các hướng đã đi qua (theo thời gian)
- Mục 1–8: `uav-sar`, thử A2G và G2G trên dải node.
- Mục 9–32: `uav-coop`, lưới lục giác R = 100 m, CL/CH, Manifest, chia sẻ trong cell. Đóng ở mục 33.
- Mục 33–55: `uav-coop2`, cơ chế River/Axe/Bank/Circle theo cell, tính trước tại trạm gốc; ns-3 với MAC 802.15.4 đầy đủ, 7 màu kênh.
- Mục 56–169: `uav-l2`, miền có hồ, chia cụm k-medoids ≤ 80 cell, chọn đường bay qua CH (CHORD), thử MEANDER/SWATH (gác ở mục 159);
  baseline FC (fountain code), DN.
- Mục 83–114: lớp 1, nhận dạng tại node (re-ID mở, ưu tiên không bỏ sót, điểm theo manh mối có trọng số).
- Mục 170–264: paper ICC, LM-Tour (đường bay theo bộ dự đoán học từ ns-3), chiến dịch nhiều seed, so Deluge, sai số quỹ đạo, takeover.
- Mục 265–315: nộp ICC; tái tổ chức repo; đề cương sau ICC (pha 0, fountain code, takeover không oracle, định lý); ghi chú tài liệu.
- Mục 316–325: quy tắc viết tiếng Việt; J1 chia hai nhánh lý thuyết và kỹ thuật (`paper/j1/PLAN-TRACKS-vi.md`).
- Mục 326–407: bối cảnh J1 bản đô thị (mạng dùng chung kiểu Sidewalk), K9 đặt AI node, bản đồ OSM, ba bài toán cốt lõi, mẫu phát biểu
  từ 7 bài. Đóng gói ở `paper/j1/archive/urban-v1/` (mục 408).
- Mục 408–413: chuyển J1 sang rừng quốc gia, khu bảo tồn; mật độ thật thấp hơn giả định nhiều, coi mật độ cao là giả định cho tương lai
  (mục 409); giữ 802.15.4 2,4 GHz (mục 410); rừng đất thấp làm kịch bản chính, vườn núi để mở rộng (mục 411). Sau bối cảnh phải dựng dàn
  ý trước rồi mới viết bản nháp (mục 413).
- Mục 414–416: tiên nghiệm đều, không có điểm thấy cuối (mục 414); người đi qua nhiều cell, c\* là vị trí hiện tại, vết cũ cũng cho
  điểm cao (mục 416); bộ ký hiệu mới (`paper/j1/STATEMENT-vi.md`). Câu mở: truy vấn ảnh hay vector khi mạng chung chủ
  (`paper/j1/CONTEXT-vi.md` mục 8); trần 80 cell là thiết kế, lý giải bằng quãng bay của một bản truy vấn (mục 9 của CONTEXT).
- Mục 417–440: bài toán tổng quát và cây vấn đề: ba trụ cột V1 bố trí điểm xử lý (P0), V2 phân phối dữ liệu từ nguồn di động (P1,
  trung tâm), V3 tìm kiếm theo thông tin đến dần (P2); tầng trung gian mô hình, quyết định, thích nghi (`paper/j1/PROBLEM-TREE-vi.md`,
  sơ đồ `paper/j1/figures/problem-tree.drawio`).
- Mục 443–448: kế hoạch giả lập bản rừng (`paper/j1/SIM-PLAN-vi.md`); dựng lại ns-3.46, vá lỗi lr-wpan; bản đồ rừng thật có hồ, đầm
  (Kẻ Gỗ, Algonquin, đối chứng Bàu Sấu); R chung cả mạng, chọn theo chất lượng kênh và mật độ, không cố giữ 100 m (mục 444–447); kênh G2G
  rừng theo Azevedo 2011; pha 2 để sau; chưa chạy pha 1, hoàn thiện pha 0 trước (mục 448).
- Mục 449–452: AI node loại b (chạy pin, chip AI tiết kiệm, đặt được ở mọi cell), H là tham số tự chỉnh (mặc định 5) (mục 449); pha 0
  một chiều, không dựa vào đường bay, kế hoạch bay tính sau và không quay lại sửa pha 0 (mục 451, thay tiền đề "lặp P0–P1" của mục 415;
  thay một phần bởi mục 470: vẫn một chiều nhưng pha 0 được dùng một đường bay ước lượng trước);
  mô hình năng lượng đầy đủ, mở rộng được nhiều mức chi tiết, module ns-3 `wsn-energy` (mục 451–452, `paper/j1/ENERGY-MODEL-vi.md`).
- Mục 453: thêm phần tóm tắt này.
- Mục 454: bàn chia mỗi pha theo layer. Pha 1: nhận dạng, đường bay, hợp tác mặt đất (theo lớp 1, 2, 3 cũ). Đề xuất pha 0: tổ chức
  mạng, bố trí nhận dạng, vận hành nền (chưa chốt).
- Mục 455–456: kiểm lại từng phần trước khi làm tiếp, bước 1 là bản đồ (`paper/j1/REVIEW-vi.md`). Miền nhiệm vụ phải không lồi theo
  ranh giới thật, địa lý hay địa hình, thay cho hộp vuông đang cắt (mục 456); bản thử ghép lưu vực con trong khu bảo tồn, chờ chọn cách.
- Mục 457: chốt cách lấy miền theo lưu vực con, khoảng 25 km² đất, ưu tiên hồ rõ rệt; có vài bản đồ hợp lý thì sang bước rải mạng cảm biến.
- Mục 458–460: soát cơ chế rải node, chia cụm, chọn CL và CH (`paper/j1/REVIEW-vi.md` mục 2.4); thiết kế lại bước rải node theo mục 459
  (rải giãn cách gần đều, cell tự dựng bằng thuật toán phân tán, CH chọn từ ứng viên năng lực cao); chi tiết chốt ở mục 460.
- Mục 461–463: mô tả lại hai thuật toán (dựng cell, chọn CH), sửa hai việc nhỏ, cải tiến nhẹ trong giới hạn dưới 1 triệu token; bước
  tiếp theo của việc kiểm lại là phần chọn AI node (mục 463).
- Mục 464: chọn AI cell sau khi đã dựng đủ lưới cell và cụm, mạng đã chạy một thời gian để trạm gốc có đủ dữ liệu (cặp CGW, ETX đo
  được); AI cell trùng cell tâm thì AI node kiêm CH và CL; H giữ theo chặng cell; mô hình tải dùng ETX của từng cell thay hằng số.
- Mục 465: bước nào còn lỗi thì sửa xong rồi mới sang bước sau; chọn CH chuyển sang chạy trên đồ thị cặp CGW có thật, sau khi dựng cell.
- Mục 466: cải tiến tiếp hai thuật toán đầu pha 0 (dựng cell, chọn CH) tới khi chạy ổn, kiểm các trường hợp có thể xảy ra, trình bày
  luồng hoạt động và insight; lịch truyền và năng lượng để sau.
- Mục 467: chọn CH không gom dữ liệu về trạm gốc (phân tán giữa các cell); CH không bắt buộc là CL, node mạnh được ưu tiên làm CL; chưa cần
  dời cả khối cell; tách hai thuật toán (dựng cell, chọn CH), xử lý từng phần, mỗi thuật toán một luồng riêng.
- Mục 469–470: chọn cụm thuận tiện cho đường bay pha 1: khảo sát song song hướng tập trung (trạm gốc chọn cụm, được dùng đường bay
  ước lượng ở pha 0, pha 0 vẫn một chiều) và hướng phân tán; CH chỉ chọn trong số node có LoRa; hình nội bộ có chữ được nếu tái tạo
  hoặc sửa được.
- Mục 471–472: pha 0 chưa biết cỡ truy vấn nên cỡ cụm không gắn với quãng bay của một bản truy vấn; đề xuất chia cụm tập trung theo
  xương sống vùng đất, yêu cầu ưu tiên: cụm liền, có node LoRa, cỡ cụm theo tải LoRa, không quá hẹp, hạn chế bay trên vùng trống
  (`paper/j1/REVIEW-vi.md` mục 4); chưa cài đặt.
- Mục 474: viết kỹ thuật toán chia cụm tập trung: layer 1 không có bản đồ landmark, vùng trống suy từ cell không có node; trục theo
  độ sâu của mạng (khoảng cách chặng tới vùng trống), không theo AI node (chưa chọn ở layer 1); tải LoRa của CH nhỏ, thứ giới hạn là tầm
  LoRa; thêm ràng buộc cụm không quá ngắn, không quá hẹp, không quá rộng (REVIEW mục 4.2–4.6).
- Mục 475: đường báo cáo cho node xa trạm gốc: tách báo cáo nhiệm vụ (nhỏ, gấp) với dữ liệu pha 0 (lớn, không gấp); đề xuất UAV làm
  trạm chuyển tiếp LoRa trong nhiệm vụ, dự phòng gateway cao hay trạm chuyển tiếp; đánh thức vẫn cần đường không qua UAV (REVIEW mục 4.7); đề xuất UAV chuyển tiếp không được chọn, thay bởi mục 476.
- Mục 476: chốt đường LoRa về trạm gốc: anten LoRa của BS đặt cao (a), dời BS tới điểm thật gần miền (h), CH chuyển tiếp LoRa cho nhau (c).
  Thuật toán chia cụm tập trung gộp ý tưởng trục A–B của người dùng (quét xa nhất hai lần) chạy trên đồ thị cặp CGW, đường A–B đẩy vào
  giữa theo độ sâu, nhánh cho phần xa trục, cắt bằng quy hoạch động có chuỗi chuyển tiếp LoRa giữa CH (REVIEW mục 4.8, chưa cài; thuật toán thay bởi mục 477).
- Mục 477: c là LoRa nhiều chặng qua các CH, không gắn thêm gateway; một số node LoRa vốn đặt ở chỗ cao. Thuật toán chia cụm tập trung
  bản gộp (REVIEW mục 4.9, chưa cài): trục giữa theo độ sâu (vùng trống, BFS, cực đại địa phương, làm mảnh, cắt nhánh giả, vòng quanh hồ);
  thân chính và thứ tự nhánh bằng quét xa nhất hai lần trên đồ thị trục; tour; chiếu cell; quy hoạch động cắt tour kèm chọn CH theo
  chuỗi LoRa và tải chuyển tiếp; sửa liền, cân lại; đo hình dạng.
- Mục 478: thuật toán chia cụm bỏ chữ gateway, bộ thu LoRa của BS gọi thẳng là BS (REVIEW mục 4.9 viết lại, có mục khái niệm mới);
  quy tắc: không dùng ký hiệu khi trao đổi, dùng BS và viết tắt quen dùng, giải thích khái niệm mới (CLAUDE.md mục 8).
- Mục 480: cài thử thuật toán chia cụm, chọn CH tập trung của REVIEW mục 4.9; báo cáo tiến độ trong lúc làm, mỗi bước một hình; tạm chỉ
  làm thuật toán này.
  Mục 512: trục là ước lượng đường bay nên rẽ nhánh khỏi trục để phủ đủ là không hợp lý; đoạn trục đi qua vùng rộng thì ép trục chính
  sang một bên và dựng trục phụ song song. Cài thử đường men biên (`p0_axis.py --route passes`, REVIEW mục 4.12): đường bay khép vòng men
  theo mép vùng có mạng, ở dải rộng đi dọc một mép rồi về dọc mép kia; ngắn hơn bản cũ 32,5 % cộng 12 bản đồ; mặc định vẫn là bản cũ, chờ
  quyết có dùng và chuyển sang C++ không.
  Mục 513: đường men biên còn nhiều chỗ gấp khúc; không bám địa hình chính xác, làm mịn ranh giới đất liền của miền trước khi giả định
  đường bay. Bản cài đầu (REVIEW mục 4.13) vẫn rẽ nhánh theo đường xương, thay bởi mục 514.
  Mục 514: trên bản đồ đã làm mịn dựng một trục chính duy nhất, không nhánh; chỗ còn rộng thì ép trục chính sang một bên và dựng các trục
  phụ song song (hình người dùng vẽ: `paper/j1/figures/user514-*-sketch.png`); cài cùng mục 515–517 ở REVIEW mục 4.14
  (`p0_axis.py --route parallel`).
  Mục 515: không ép trục quá sát biên; giữ ngưỡng khoảng cách tới biên, lớn nhất ở đầu đường bay (lượt chính) và giảm dần khi UAV quay
  lại (trục phụ), không dưới một ngưỡng tối thiểu.
  Mục 516: ngưỡng ở cuối đường bay không nhỏ hơn tầm phủ của UAV (bán kính phát trực tiếp); đầu mút của các trục cũng giữ khoảng
  cách này. Mục 517: khoảng cách giữa các trục cũng tính theo ngưỡng này; ngưỡng là ưu tiên, không phải ràng buộc cứng.
  Mục 518: còn nhiều đoạn lượt bay nhỏ không thành cụm; thử loại bằng cách chỉnh mức làm mịn ranh giới đất liền (REVIEW mục 4.15: làm mịn
  1,5 kèm bỏ lượt ngắn hơn quãng bay của một cụm thì hết lượt ngắn; chờ chọn mặc định).
- Mục 479–482: kiểm từng thuật toán của layer 2, mỗi thuật toán theo khuôn: thuật toán đã cài, chỗ hở, đề xuất (mục 481). Thuật toán 1
  (chọn AI cell): bản cải tiến thử `p0_aicells2.py` kém cũ khi giữ số AI cell tối thiểu; thêm AI cell hạ node tốn nhất nhiều nhất
  (P0-DEV mục 9.7–9.8).
- Mục 483: thuật toán 1 cải tiến bản thiết kế (P0-DEV mục 9.9): các bộ phủ tối thiểu khác nhau có kiểm soát bằng ràng buộc cấm lặp,
  chấm thật, đổi chỗ quanh AI cell nóng, thêm AI cell cắt nhánh nóng tới khi đạt ngân sách năng lượng; chờ chốt tuổi thọ mục tiêu.
- Mục 486–487: thuật toán 1 phát biểu đủ hai bản, heuristic và bộ giải (P0-DEV mục 9.10); mục 487 giao cài đặt lại, báo cáo từng bước kèm
  hình như mục 480.
- Mục 493: chạy lại các thuật toán còn lại của pha 0 (dựng cell, chọn CH phân tán, gán cell phụ thuộc, chi phí hợp tác) bằng mã đã cài,
  báo cáo kèm hình ở mỗi bước, như mục 480 và 487.
- Mục 495: bắt đầu pha 2: cài thuật toán điều khiển đường bay xác minh của UAV cánh quay theo các mục tiêu có trọng số đến dần
  (`paper/j1/P2-DEV-vi.md`).
- Mục 496: các thuật toán đã cài (pha 0, pha 2) mới chạy bằng Python; yêu cầu chạy đúng từng bước logic và từng gói tin trong ns-3.
- Mục 497: chuyển N0–N6 (pha 0) sang ns-3 rồi mới báo cáo; LoRa dùng module lorawan của signetlabdei; thuật toán tập trung (chia cụm
  theo trục, chọn AI cell, gán cell phụ thuộc, chi phí) viết lại bằng C++; MAC lúc dựng mạng là CSMA/CA của lr-wpan (SIM-PLAN mục 10.5).
  Kết quả N0–N6 ở SIM-PLAN mục 10.6 (module `wsn-p0`): giống Python từng byte khi cùng đầu vào; còn hở ACK nhầm của 802.15.4 ở bước chọn
  CH, mô hình kênh Python bi quan hơn PHY lr-wpan, gom bảng qua LoRa 1 % mất 5–6 giờ.
  Mục 502: thêm xác nhận đầu cuối cho bước chọn CH, xét dải LoRa được phát 10 % thời gian, kiểm tra kỹ mã `wsn-p0`, xuất trace từng
  sự kiện để vẽ hình hay gỡ lỗi; mô hình kênh Python chưa đổi (chưa có quyết định). Kết quả ở SIM-PLAN mục 10.7: lưới gom bảng cũng
  có xác nhận đầu cuối, node chuyển tiếp lọc bản trùng; dải g3 (10 %) gom bảng trong 30 phút thay vì 5,2 giờ.
- Mục 490–494: bộ slide J1 cho cả bài toán ba pha; bản nội dung từng slide trước (`paper/j1/SLIDES-OUTLINE-vi.md`), tiêu đề tổng quát, câu tổng kết
  cuối slide, chữ nhỏ mô tả đầy đủ, chú thích hình bằng tiếng Anh; mỗi pha và layer một slide có câu hỏi nghiên cứu và bài toán tổng quát;
  phiên thiết kế được dùng code để vẽ hình trình bày, giữ mã trong repo (`paper/j1/analysis/fig_slides_1208.py`) (mục 494).
  Mục 498: sau mỗi slide layer có các slide bài con (câu hỏi nghiên cứu, phát biểu, bài toán cổ điển), đặt trước phần pha 0.
  Mục 499: slide bài con viết như một lượt related works; hình vẽ ý tưởng bài cổ điển (LEACH...), không dùng cell lục giác.
  Mục 503: bộ slide theo dàn ý mới, phần phụ vào Appendix. Layer trong slide: pha 0 triển khai, phân cụm, định tuyến; pha 1 nhận dạng,
  phát truy vấn, hợp tác mặt đất; pha 2 xác minh, thứ tự thăm ưu tiên, đường bay xác minh (cây đã sửa theo, mục 504). Thuật toán
  mới đánh số lại: 1 chia cụm theo trục, 2 chọn AI cell làm landmark, 3 gán cell thường cho AI cell, cùng khảo sát năng lượng.
  Mục 504: cây vấn đề sửa theo layer mới (PROBLEM-TREE bản mục 504, `paper/j1/figures/problem-tree-504.png`, 25 vấn đề con); deck xem
  thử "SigDrop J1 ba pha" dùng giao diện deck cũ, deck cũ giữ nguyên.
  Mục 505: bài tiêu biểu của các thuật toán mới là chọn và gán AI cell dưới ngân sách năng lượng (thuật toán 2, 3 và khảo sát năng
  lượng); mô hình toán (phủ, trong tầm, giữ chính nó, liền vùng, ngân sách năng lượng) và cách tách ba tầng ở SLIDES-OUTLINE slide 30–33;
  slide bước có dòng "Trong mô hình"; sửa outline trước, deck sau.
  Mục 509: bộ slide thử 12 slide "Chọn và gán AI cell" (artifact riêng, giao diện deck cũ), chờ người dùng xem để ghép vào bộ chính.
- Mục 468: cây vấn đề theo pha và layer (`paper/j1/PROBLEM-TREE-vi.md`, `paper/j1/figures/problem-tree-layers.drawio`); ba loại
  layer dùng chung cho các pha: cấu trúc, nhận dạng, truyền tải.
- Mục 473: pha 0 chia layer; layer 1 (tổ chức mạng) gồm dựng cell và chọn CH; layer 2 (AI node) gồm ba thuật toán riêng: chọn tập AI
  cell, gán cell phụ thuộc cho AI cell, ước lượng chi phí hợp tác, quan trọng nhất là hai thuật toán đầu; cải tiến theo cách đã làm ở
  layer 1 (`paper/j1/P0-DEV-vi.md` mục 9).

### Quyết định hiện hành của J1 (bản rừng)
- Mục tiêu: phân vị 90 % của T\* (cất cánh tới khi xác nhận người), lấy chung qua kênh và vị trí người; makespan là độ đo phụ (mục 415).
- (P1) tối thiểu phân vị có trọng số $C_{90}$ của thời điểm hoàn tất, trọng số $w_a$ là phần vùng giao cho AI cell $a$ (mục 415).
- Năng lượng là ràng buộc của (P1); (P0) để mở (mục 415), mô hình năng lượng pha 0 đang làm (mục 451–452).
- Một UAV ở pha 1; rừng phẳng hoặc thoải; chỉ xét nhiệm vụ có ít nhất một thiết bị thấy người (mục 411, 415).
- Miền nhiệm vụ: không lồi, biên theo ranh giới địa lý hay địa hình thật, hồ và đầm là lỗ (mục 456); ghép lưu vực con theo địa hình
  trong khu bảo tồn, khoảng 25 km² đất, ưu tiên miền có hồ lớn rõ rệt hơn nhiều hồ nhỏ rải rác (mục 457).
- Rải mạng (mục 459): node rải ngẫu nhiên giãn cách gần đều, nhiều mức mật độ, không mức nào làm vỡ mesh; mỗi node một chỉ số năng lực;
  node tự biết cell từ tọa độ; node cùng cell dựng CL, các CGW và bảng định tuyến bằng một thuật toán phân tán dùng chung; tập ứng viên
  CH là node năng lực vượt hẳn mặt bằng; thuật toán chọn CH trong tập đó theo số cụm hay kích thước cụm, cân bằng tải.
  Chi tiết (mục 460): hai lớp thiết bị, 5 % node mạnh (pin, MCU, LoRa) là ứng viên CH; CL là node năng lực cao nhất trong số node có ETX
  trung bình trong cell không quá 10 % so với node tốt nhất (node mạnh nới tới 30 %, mục 467); trạm gốc chọn CH bằng k-medoids có sức
  chứa, tâm ở cell có ứng viên, cụm liền, số cell mỗi cụm gần bằng nhau; từ mục 465 chạy trên đồ thị cặp CGW có thật, sau khi dựng cell
  (thay bởi mục 467: các cell chọn cụm và CH phân tán qua cặp CGW, không qua trạm gốc; CH là node mạnh của cell tâm, không bắt buộc là
  CL; `paper/j1/analysis/p0_ch.py`). Mục 470: chọn phân tán chỉ là một hướng; hướng chọn cụm tập trung tại trạm gốc vẫn được khảo sát,
  kể cả chọn cụm theo đường bay ước lượng; chỉ một số node có LoRa được làm CH.
  Dựng cell chịu mất khung: bản tin hàng xóm gửi hai lần, quảng bá theo vùng phủ rồi vá tối đa ba vòng; chọn CH chạy riêng từng mảnh đồ
  thị, K không vượt số cell ứng viên, mỗi cụm giữ cell ứng viên cuối (mục 466).
- Chọn AI node (mục 464): trạm gốc chọn AI cell sau khi lưới cell và cụm đã dựng và mạng đã chạy một thời gian, trên dữ liệu đo được;
  H tính theo chặng cell; AI node kiêm CH khi AI cell trùng cell tâm cụm.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
