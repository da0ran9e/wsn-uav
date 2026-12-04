# Dựng lại ba bản đồ rừng từ mask, so với bản đang dùng ở pha 0

- Bắt đầu: 2026-12-04 04:32:55, chạy 6 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
export SIGDROP_R=105; cd uav-l2/tools; for x in 'kego 6' 'algonquin 6' 'bausau 5.3'; do set -- $x; python3 forest_map.py ../../paper/j1/maps-forest/$1 /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/rebuild-$1 --box $2 --seed 1 | tail -1; for f in map.json clusters.csv domain-cells.csv sky.csv; do cmp -s /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/rebuild-$1/$f /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0b-$1/$f && echo "  $f giống" || echo "  $f KHÁC"; done; n=0; for f in /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest/p0b-$1/c*-nodesin.csv; do cmp -s $f /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/review/rebuild-$1/$(basename $f) || n=$((n+1)); done; echo "  tệp node khác: $n"; done
```

**Kết quả**

```text
forest map kego: R 105 m, box 6 km at 1000,-1500 m, 919 land cells (+304 lake), 6 land cells left out in 2 pieces, 20587 nodes, 13 clusters (cap 72) [72, 72, 72, 72, 72, 72, 66, 72, 72, 71, 62, 72, 72], BS 1000,-5410, detour p90 2.43
  map.json giống
  clusters.csv giống
  domain-cells.csv giống
  sky.csv giống
  tệp node khác: 0
forest map algonquin: R 105 m, box 6 km at -500,-1500 m, 907 land cells (+342 lake), 5 land cells left out in 2 pieces, 20420 nodes, 13 clusters (cap 72) [72, 72, 72, 65, 72, 72, 72, 72, 72, 72, 72, 53, 69], BS -500,-5410, detour p90 1.10
  map.json giống
  clusters.csv giống
  domain-cells.csv giống
  sky.csv giống
  tệp node khác: 0
forest map bausau: R 105 m, box 5.3 km at -1850,650 m, 913 land cells (+44 lake), 0 land cells left out in 0 pieces, 21211 nodes, 13 clusters (cap 72) [71, 67, 72, 72, 72, 72, 69, 72, 71, 68, 63, 72, 72], BS -1864,-2890, detour p90 1.09
  map.json giống
  clusters.csv giống
  domain-cells.csv giống
  sky.csv giống
  tệp node khác: 0
```
