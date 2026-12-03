# wsn-energy

Module ns-3 của mô hình năng lượng đầy đủ (chatlog mục 452). Mô tả, tham số và kết quả ở
[paper/j1/ENERGY-MODEL-vi.md](../paper/j1/ENERGY-MODEL-vi.md); tham số ở `paper/j1/analysis/energy_params.yaml`.

- `model/radio-energy-model.*`: năng lượng radio theo trạng thái PHY lr-wpan (trace source `TrxStateValue`), API energy của ns-3.
- `model/component-energy-model.*`: bộ phận có trạng thái đặt tên (MCU, nền, camera, LoRa, thẻ nhớ).
- `model/slot-mac.*`: MAC theo lịch kiểu TSCH rút gọn, điều khiển thẳng PHY lr-wpan.
- `model/forest-g2g-loss.*`: kênh mặt đất của bản đồ rừng; `model/on-list-spectrum-channel.*`: kênh phổ chỉ tới máy đang nghe.
- `examples/energy-bg.cc`: vận hành nền của một bản đồ, đầu vào từ `paper/j1/analysis/p0_tsch.py`.

Dựng: symlink thư mục này vào `ns3-dev/src/wsn-energy`, bật module khi `./ns3 configure` (`tools/ns3-setup.sh` làm cả hai).
Không sửa lớp nào của ns-3.
