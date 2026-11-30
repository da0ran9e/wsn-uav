"""Table of the lake and wetland survey (chatlog item 445) from paper/j1/maps-forest/<site>/stats.json, in the order of run.sh.
    python3 logs/2026-11-30_1225-forest-wet-scan/table.py"""
import json, re
NAMES = {"bausau": "Cát Tiên, Bàu Sấu (VN)", "dongnai": "KBT Đồng Nai, hồ Trị An (VN)", "uminhthuong": "U Minh Thượng (VN)",
         "babe": "Ba Bể (VN)", "kego": "KBT Kẻ Gỗ (VN)", "chitwan": "Chitwan (Nepal)", "kaziranga": "Kaziranga (Ấn Độ)",
         "tanjungputing": "Tanjung Puting (Indonesia)", "bialowieza": "Białowieża (Ba Lan)", "hossa": "Hossa (Phần Lan)",
         "muritz": "Müritz (Đức)", "plitvice": "Plitvice (Croatia)", "algonquin": "Algonquin (Canada)", "quetico": "Quetico (Canada)",
         "okefenokee": "Okefenokee (Mỹ)"}
sites = re.findall(r"^(\w+) [-\d.]+ [-\d.]+ --", open("logs/2026-11-30_1225-forest-wet-scan/run.sh").read(), re.M)
print("| Khu | Cửa sổ đạt / xét | Vùng xét km² | Cây gỗ % | Đất trống % | Nước % | Đầm cỏ % | Cell lỗ % (WC / OSM) | Cây gỗ trên đất % | Độ lồi | Cụm lỗ trong (≥ 3 cell) | Đất liền lớn nhất | Cặp bờ / cell đất | Độ vòng p90 |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for s in sites:
    try: st = json.load(open(f"paper/j1/maps-forest/{s}/stats.json"))
    except FileNotFoundError: print(f"| {NAMES[s]} | chưa có |"); continue
    f = st["find"] or {}
    p = lambda k: f"{100 * st[k]:.0f}"
    print(f"| [{NAMES[s]}]({s}/summary.md) | {f.get('windows_ok', '-')} / {f.get('windows', '-')} | {st['aoi_km2']} | {p('wc_tree_share')} | "
          f"{p('wc_open_share')} | {100 * st['wc_water_share']:.1f} | {100 * st['wc_wet_share']:.1f} | {100 * st['cells_hole_share']:.1f} "
          f"({100 * st['cells_hole_share_wc']:.1f} / {100 * st['cells_hole_share_osm']:.1f}) | {p('land_tree_share_wc')} | {st['land_convexity']} | "
          f"{st['holes_interior']} ({st['holes_interior_ge3']}) | {st['land_lcc_share']} | {st['shore_pairs_per_land_cell']} | {st['detour_p90']} |")
