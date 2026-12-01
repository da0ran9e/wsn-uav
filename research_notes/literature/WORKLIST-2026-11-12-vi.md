---
status: current
updated: 2026-11-12
---
# Danh sách ghi chú 50 PDF trong Drive (phạm vi C, chạy tuần tự)

Theo chat log mục 312–313: ghi chú mọi bài trong thư mục Drive theo `METHOD-vi.md`, làm tuần tự trong một phiên. Thứ tự:
★★★ (đọc toàn văn) → ★★ (đọc một phần) → ★ (`read: abstract`: abstract, mở đầu, kết luận, 1–2 hình). Khoá dưới đây là
đề xuất. Sau khi đọc trang đầu, sửa khoá theo họ tác giả đầu thật (quy tắc khoá ở METHOD §2) và ghi lại ở cột "Khoá dùng".

- **Nguồn PDF:** thư mục Drive `https://drive.google.com/drive/folders/1t7LkA-jF7JAL6tFUrS5RakqcmkwQOEi2`.
  - Tải: `python3 tools/papers/drive_fetch.py "<link>" <scratchpad>/pdf`.
  - Trích: `python3 -I tools/papers/pdf_extract.py <pdf> <key> <scratchpad>/papers`.
  - Cần `python3 -m pip install pymupdf`; dùng `python3 -m pip` vì `pip` có thể trỏ tới bản Python khác.
- **DOI:** metadata Crossref tự lấy bị sai ở `shkel2001` (ra một bài về cây việt quất) và `gudmundson1991`. Luôn đối chiếu DOI với trang đầu bài.
- **Đã có, bỏ qua:**
  - `leny2012-dtsp`, `zeng2018-multicast`, `isaacs2011-dtspn`;
  - `1708.06478v1` là bản arXiv của Zeng 2018: chỉ thêm một dòng vào mục Hạn chế của `zeng2018-multicast.md`, không cần file riêng;
  - `leny2012 (1).pdf` trùng từng byte với `leny2012.pdf`.

| # | File PDF | Khoá đề xuất | Mức | Đọc | Chủ đề gợi ý | Khoá dùng | Xong |
|---|---|---|---|---|---|---|---|
| 1 | hui2004.pdf | hui2004-deluge | ★★★ | full | dissemination, control-overhead | `hui2004-deluge` | ✓ |
| 2 | gallager1976.pdf | gallager1976-protocol | ★★★ | full | control-overhead | `gallager1976-protocol` | ✓ |
| 3 | minsky2003.pdf | minsky2003-setrecon | ★★★ | full | control-overhead | `minsky2003-setrecon` | ✓ |
| 4 | du2017.pdf | du2017-pando | ★★★ | full | dissemination, coding | `du2017-pando` | ✓ |
| 5 | IEEE_WTran08_Stojanovic_Wu_Sharif_Starobinski_rev4.pdf | stojanovic2009-nccoop | ★★★ | full | coding, ground-coop | `stojanovic2009-nccoop` | ✓ |
| 6 | savla2008.pdf | savla2008-dtsp | ★★★ | full | dtsp, approx-bound | `savla2008-dtsp` | ✓ |
| 7 | babel2017.pdf | babel2017-obstacles | ★★★ | full | dtsp, dtspn, np-hard | `babel2017-obstacles` | ✓ |
| 8 | al-hourani2014.pdf | alhourani2014-lap | ★★★ | full | a2g-channel, uav-coverage | `alhourani2014-lap` | ✓ |
| 9 | matolak2017.pdf | matolak2017-a2g | ★★★ | full | a2g-channel | `matolak2017-a2g` | ✓ |
| 10 | nekrasov2019.pdf | nekrasov2019-aerial154 | ★★★ | full | uav-collection, a2g-channel, testbed | `nekrasov2019-aerial154` | ✓ |
| 11 | techy2009.pdf | techy2009-wind | ★★★ | full | trajectory-error, dtsp | `techy2009-wind` | ✓ |
| 12 | 02_kulkarnis_mnp.pdf | kulkarni2005-mnp | ★★ | partial | dissemination | `kulkarni2005-mnp` | ✓ |
| 13 | FZMT2012.pdf | ferrari2012-lwb | ★★ | partial | dissemination, testbed | `ferrari2012-lwb` | ✓ |
| 14 | infocom-reliability.pdf | (theo tác giả) 2008-ncrel | ★★ | partial | coding | `ghaderi2008-ncrel` | ✓ |
| 15 | nsdi13-final22.pdf | (theo tác giả) 2011-chandiv | ★★ | partial | a2g-channel, testbed | `doddavenkatappa2013-splash` | ✓ |
| 16 | main.pdf | (theo tác giả) 2021-lqe | ★★ | partial | uav-collection, a2g-channel | `dargie2021-lqe` | ✓ |
| 17 | gudmundson1991.pdf | gudmundson1991-shadow | ★★ | partial | a2g-channel | `gudmundson1991-shadow` | ✓ |
| 18 | nelson2007.pdf | nelson2007-vfield | ★★ | partial | trajectory-error | `nelson2007-vfield` | ✓ |
| 19 | park2007.pdf | park2007-guidance | ★★ | partial | trajectory-error | `park2007-guidance` | ✓ |
| 20 | dubins1957.pdf | dubins1957-curves | ★★ | partial | dtsp | `dubins1957-curves` | ✓ |
| 21 | leny2007.pdf | leny2007-highdensity | ★★ | partial | dtsp, np-hard | `leny2007-highdensity` | ✓ |
| 22 | rathinam2007.pdf | rathinam2007-multivehicle | ★★ | partial | dtsp, multi-uav, approx-bound | `rathinam2007-multivehicle` | ✓ |
| 23 | s10732-020-09440-2.pdf | (theo tác giả) 2020-dtspheur | ★★ | partial | dtsp, tsp-solver | `babel2020-dtspheur` | ✓ |
| 24 | noon1993.pdf | noon1993-gtsp | ★★ | partial | tsp-solver | `noon1993-gtsp` | ✓ |
| 25 | helsgaun2000.pdf | helsgaun2000-lkh | ★★ | partial | tsp-solver | `helsgaun2000-lkh` | ✓ |
| 26 | obermeyer2009.pdf | obermeyer2009-recon | ★★ | partial | dtspn | `obermeyer2009-recon` | ✓ |
| 27 | penicka2017.pdf | penicka2017-dopn | ★★ | partial | orienteering, dtspn | `penicka2017-dopn` | ✓ |
| 28 | 10.1007@s10514-019-09844-5.pdf | (theo tác giả) 2019-datacoll | ★★ | partial | orienteering, uav-collection | `penicka2019-datacoll` | ✓ |
| 29 | Joint_Rate_and_Coverage_Design_for_UAV-Enabled_Wireless_Networks_with_Underlaid_D2D_Communications.pdf | (theo tác giả) 2020-d2d | ★★ | partial | uav-coverage, ground-coop | `miao2020-d2d` | ✓ |
| 30 | Fixed-Wing-UAV-Coverage-Path-Planning-Based-on-Turning-Span-Selection.pdf | (theo tác giả) 2025-turnspan | ★ | abstract | uav-coverage | `li2025-turnspan` | ✓ |
| 31 | 978-3-540-77690-1_17.pdf → ewsn2008typhoon.pdf (bản đủ, 2026-11-13) | liang2008-typhoon | ★★ | full | dissemination | `liang2008-typhoon` | ✓ |
| 32 | shkel2001.pdf | shkel2001-dubinsset | ★ | abstract | dtsp | `shkel2001-dubinsset` | ✓ |
| 33 | ma2006.pdf | ma2006-receding | ★ | abstract | dtsp | `ma2006-receding` | ✓ |
| 34 | faigl2017.pdf | faigl2017-ceop | ★ | abstract | orienteering | `faigl2017-ceop` | ✓ |
| 35 | vana2017.pdf | vana2017-budget | ★ | abstract | orienteering, uav-collection | `vana2017-budget` | ✓ |
| 36 | sensors-23-06432.pdf | (theo tác giả) 2023-minmax | ★ | abstract | dtsp, multi-uav | `nayak2023-minmax` | ✓ |
| 37 | sensors-23-02560-v2.pdf | (theo tác giả) 2023-coverage | ★ | abstract | uav-coverage, multi-uav | `li2023-coverage` | ✓ |
| 38 | 1-s2.0-S2214914725000170-main.pdf | (theo tác giả) 2025-fwcoverage | ★ | abstract | uav-coverage, multi-uav | `wang2025-fwcoverage` | ✓ |
| 39 | Deep_Reinforcement_Learning_for_AoI_Minimization_in_UAV-Aided_Data_Collection_for_WSN_and_IoT_Applications_A_Survey.pdf | (theo tác giả) 2024-aoi | ★ | abstract | uav-collection | `amodu2024-aoi` | ✓ |
| 40 | An_Optimized_LTE-Based_Technique_for_Drone_Base_Station_Dynamic_3D_Placement_and_Resource_Allocation_in_Delay-Sensitive_M2M_Networks.pdf | (theo tác giả) 2023-lte | ★ | abstract | uav-coverage | `fahim2023-lte` | ✓ |
| 41 | Coverage_Maximization_for_Heterogeneous_Aerial_Networks.pdf | (theo tác giả) 2022-hetcov | ★ | abstract | uav-coverage | `zhai2022-hetcov` | ✓ |
| 42 | Coverage_Optimization_for_Reliable_UAV-Assisted_5G_6G_Communication_Systems.pdf | (theo tác giả) 2025-covopt | ★ | abstract | uav-coverage | `bensaoud2025-covopt` | ✓ |
| 43 | Energy_and_Service-Priority_aware_Trajectory_Design_for_UAV-BSs_using_Double_Q-Learning.pdf | (theo tác giả) 2021-dql | ★ | abstract | uav-coverage | `hoseini2021-dql` | ✓ |
| 44 | Multi-UAV_Assisted_Network_Coverage_Optimization_for_Rescue_Operations_using_Reinforcement_Learning.pdf | (theo tác giả) 2023-rescue | ★ | abstract | uav-coverage, multi-uav, sar | `oubbati2023-rescue` | ✓ |
| 45 | UAV-Assisted_Cellular_Communication_Joint_Trajectory_and_Coverage_Optimization.pdf | (theo tác giả) 2021-cellular | ★ | abstract | uav-coverage | `li2021-cellular` | ✓ |
| 46 | tan2003.pdf | tan2003-pegasis | ★ | abstract | wsn-gathering | `tan2003-pedap` | ✓ |

## Bổ sung ngoài Drive

Người dùng gửi PDF qua chat (mục 330–331, 2026-11-17), không nằm trong thư mục Drive.

| # | File PDF | Khoá dùng | Mức | Đọc | Chủ đề | Xong |
|---|---|---|---|---|---|---|
| 47 | DoesWirelessSensorNetworkScale_AMeasurementStudyonGreenOrbs.pdf | `liu2013-greenorbs` | ★★ | full | deployment, wsn-gathering, testbed | ✓ |
| 48 | Development_of_a_cost-efficient_automated_wildlife_camera_network_in_a_European_Natura_2000_site.pdf | `kissling2024-wildcam` | ★★ | full | deployment, testbed | ✓ |
| 49 | ExScal.pdf (mục 331) | `arora2005-exscal` | ★★ | full | deployment, wsn-gathering, testbed | ✓ |
| 50 | COMNET-D-12-497R1-final-submitted.pdf (mục 331) | `sanchez2014-smartsantander` | ★ | partial | deployment, testbed | ✓ |
| 51 | liu2013.pdf (mục 331; CitySee, khác bài GreenOrbs) | `liu2013-citysee` | ★ | full | deployment, wsn-gathering, testbed | ✓ |
| 55 | The_Lost_Alzheimers_and_Related_Disorders_Search_.pdf (mục 382; số 52–54 để cho ba bài của session ghi chú song song, mục 381) | `koester1998-adrd` | ★★ | full | sar | ✓ |
| 56 | response.pdf (mục 382) | `koester1992-alzprofiles` | ★★ | full | sar | ✓ |
| 57 | azevedo2011.pdf (mục 445–446) | `azevedo2011-forest` | ★★★ | full | g2g-channel, testbed | ✓ |
| 58 | sensors-16-00987.pdf (mục 450, bản mở MDPI) | `ding2016-forestlink` | ★★★ | full | g2g-channel, testbed, deployment | ✓ |

Mức sao là đề xuất. Nếu đọc xong thấy khác thì sửa `relevance` trong ghi chú, giữ thứ tự làm như bảng.

## Quy tắc chạy

1. **Mỗi bài:**
   - viết `papers/<key>.md` theo khuôn METHOD §4;
   - chép hình đã chọn vào `papers/figures/`;
   - điền "Khoá dùng" và "Xong" ở bảng này;
   - commit và push ngay (nhánh `claude/document-review-xslwgg`). Nhờ vậy việc bị ngắt giữa chừng vẫn giữ được phần đã xong.
2. **Mỗi 5 bài, và ở cuối:** chạy `python3 tools/papers/paper_index.py && python3 tools/build_index.py && python3 tools/check.py`.
3. **Chủ đề mới ngoài bảng METHOD §6** (ví dụ cho path-following): thêm vào bảng §6 trước khi dùng.
4. **Cuối việc:**
   - cập nhật `NOTES-DRIVE-PDF-vi.md` §1, các ý mới quan trọng nhất cho J1;
   - viết `logs/<ngày-giờ>-paper-notes/README.md` và thêm dòng vào `logs/INDEX.md`;
   - báo số bài xong và bài nào còn thiếu hoặc hỏng.
5. **Ngân sách:** khoảng 0,7–0,8 triệu token. Bài ★ chỉ đọc mức abstract, bài ★★ bỏ phụ lục và chứng minh dài.
