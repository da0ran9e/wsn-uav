# S0: nguồn gốc bộ binary mới (NEWBIN-S0)

- Ngày build: 2026-11-30 10:41 UTC
- ns-3: bản phát hành ns-3.46 (gitlab.com/nsnam/ns-3-dev, archive ns-3.46), cấu hình `./ns3 configure -d optimized --enable-examples --disable-tests --enable-modules="uav-sar;uav-coop;uav-coop2"`
- Trình biên dịch: gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0; cmake version 3.28.3
- Mã nguồn wsn-uav: commit a339d6af08c39eece39b39d7834a445ae75a446c (nhánh claude/document-review-xslwgg); thay đổi chưa commit trong uav-coop, uav-coop2: 0 tệp
- Commit cuối chạm uav-coop, uav-coop2: a3aa4b5f 2026-11-18 K9 B2: critical cells from a mission folder's crit.csv (plan, reports, tour bend); byte-equal regres

| binary | sha256 (16 ký tự đầu) | CAMP-BIN5 |
|---|---|---|
| deploy-bin | b0084b0345cf2469 | 508c170d8d7af589 |
| pass-bin | d474cba269fd7b81 | 4bb3832ed668ac76 |
| river-bin | 854df981eb311489 | 60a32c1245fd473c |

Thư viện ns-3 đi kèm (lib/): libns3.46-antenna-optimized.so libns3.46-buildings-optimized.so libns3.46-core-optimized.so libns3.46-lr-wpan-optimized.so libns3.46-mobility-optimized.so libns3.46-network-optimized.so libns3.46-propagation-optimized.so libns3.46-spectrum-optimized.so libns3.46-stats-optimized.so libns3.46-uav-coop-optimized.so libns3.46-uav-coop2-optimized.so 

## Bản vá ns-3 (NEWBIN-S0P)

Sau khi tìm ra lỗi A2, ns-3.46 được vá bằng `tools/ns3-patches/lr-wpan-phy-rx-cancel.patch` (chỉ `src/lr-wpan/model/lr-wpan-phy.cc`,
hàm `LrWpanPhy::EndRx`). Ba binary không đổi; chỉ thư viện lr-wpan đổi:

| tệp | NEWBIN-S0 (chưa vá) | NEWBIN-S0P (đã vá) |
|---|---|---|
| lib/libns3.46-lr-wpan-optimized.so | 66870b6cf0fc30ec | 1c4d18905d75c6ff |

Bộ dùng tiếp từ nay là NEWBIN-S0P; dựng lại ở container mới bằng `bash tools/ns3-setup.sh OUT_BIN` (tự áp bản vá).
