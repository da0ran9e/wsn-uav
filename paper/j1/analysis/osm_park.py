"""Cut a square window out of a forest or protected area: trails, streams, land cover, terrain, holes (J1, chatlog items 410, 444-445).

    python3 paper/j1/analysis/osm_park.py NAME LAT LON CACHE_DIR OUT_DIR FIG_DIR [--size 10] [--rel ID | --way ID] [--R 100] [--find KM]
                                         [--mask]

The window is SIZE x SIZE km centred at (LAT, LON), about what one fixed-wing sortie covers. Steps:
  0 with --find KM the centre moves to the SIZE km window, among those in a KM x KM box around (LAT, LON) on a 1 km step, with the
    longest shore (edges between land and open water or herbaceous wetland, on a 1/1000-degree grid of ESA WorldCover, about
    110 m) per km² of land, among the windows at least 80 % inside the protected area (when given), with at least 60 % tree
    cover on land and 5-35 % water or wetland; without such a window the centre stays;
  1 the protected-area boundary (OSM relation or closed way, optional), clipped to the window; the area of interest (AOI) is
    window AND boundary, or the whole window without a boundary;
  2 every OSM element in the window from the API map call, in 0.03-degree tiles split in four on HTTP 400 (cached);
  3 trails (highway=path|footway|track|bridleway|steps|via_ferrata), roads (other highway values), streams
    (waterway=river|stream|canal|ditch|drain|brook), water areas, wetlands (natural=wetland; wetland=swamp|mangrove is wooded,
    the rest open), forest (landuse=forest, natural=wood), buildings, peaks and huts or shelters;
  4 terrain from the public Terrarium tiles (zoom 13, about 19 m pixels at the equator), resampled on a 25 m grid: elevation,
    slope, hillshade;
  5 land cover from ESA WorldCover 2021 v200 (10 m, from Sentinel-1 and -2) on a 10 m grid: tree cover (classes 10, and 95
    mangroves), open land (20 shrub, 30 grass, 40 crop, 60 bare, 100 moss), built-up (50), permanent water (80), herbaceous
    wetland (90);
  6 the hexagonal cells of radius R (flat-top, --R, default 100 m) over the AOI: share within R of a trail or road (corridor
    cells), share with centre in OSM forest, in OSM water, with slope above 30 degrees, the local relief (max - min elevation
    within R), and per cell the share of each land-cover class among the 10 m pixels closest to its centre;
  7 holes of the network (SIM-PLAN S1): cells at least half water or herbaceous wetland in WorldCover, or with centre in OSM water,
    or in open OSM wetland where WorldCover sees less than half tree cover (WorldCover misses lakes that dry out or fill with grass,
    OSM misses unmapped ones and often tags wooded wetland without wetland=swamp). On the land cells (AOI cells that are not holes): convexity (land cells / lattice
    cells of the window in the convex hull of the land cells), hole components (adjacent hole cells) and those touching neither
    the AOI edge (interior holes), the largest connected share, shore density (land-hole cell adjacencies per land cell), and the
    detour of multi-hop paths (hops over land cells / hops over the full lattice, for cell pairs at least 1 km apart, from 40
    sources in the largest land component).
Writes OUT_DIR/{summary.md, stats.json, trails.geojson, streams.geojson, cells.csv} (local metres around the centre; cells.csv: per
AOI cell its centre, WorldCover shares of tree, open land, water, herbaceous wetland, and whether it is a hole), FIG_DIR/park-NAME.png
(no text) and FIG_DIR/park-NAME-labelled.png (legend, scale bar). With --mask also OUT_DIR/mask.npz, the 10 m grid of step 5 for
uav-l2/tools/forest_map.py (cells of any radius, nodes kept off water): lc (WorldCover class), aoi, osm_water, osm_marsh (pixel
centre inside the AOI, OSM water, open OSM wetland; bit-packed), with the grid's half side, step and centre. Data (c) OpenStreetMap contributors, ODbL; elevation:
Terrarium tiles (SRTM and other sources), AWS open data; land cover (c) ESA WorldCover project 2021, contains modified Copernicus
Sentinel data (2021) processed by the ESA WorldCover consortium, CC BY 4.0.
"""
import argparse, io, json, math, os, time, urllib.error, urllib.request, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPoint, box, mapping
from shapely.ops import unary_union, linemerge, polygonize
from shapely import prepared
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

ap = argparse.ArgumentParser()
ap.add_argument("name"); ap.add_argument("lat", type=float); ap.add_argument("lon", type=float)
ap.add_argument("cache"); ap.add_argument("out"); ap.add_argument("figs")
ap.add_argument("--size", type=float, default=10.0); ap.add_argument("--tile", type=float, default=0.03)
ap.add_argument("--rel"); ap.add_argument("--way")
ap.add_argument("--R", type=float, default=100.0, help="cell radius (corner), m")
ap.add_argument("--find", type=float, default=0.0, help="search a FIND x FIND km box for the window (step 0)")
ap.add_argument("--mask", action="store_true", help="also write OUT/mask.npz (10 m land cover, AOI and OSM water masks)")
A = ap.parse_args()
UA = {"User-Agent": "research-map-probe/0.1"}
for d in (A.cache, A.out, A.figs): os.makedirs(d, exist_ok=True)
KY = 111320.0
to_xy = lambda lat, lon: ((lon - A.lon) * KX, (lat - A.lat) * KY)


def centre(lat, lon):
    """Set the window centre: local metres around it, the half side, the lat/lon bounds."""
    global KX, half, w, e, s, n, WIN
    A.lat, A.lon = lat, lon
    KX = 111320 * math.cos(math.radians(lat))
    half = A.size * 500
    w, e, s, n = lon - half / KX, lon + half / KX, lat - half / KY, lat + half / KY
    WIN = box(-half, -half, half, half)
centre(A.lat, A.lon)


def get(url, path):
    """Download url to path once; None on HTTP 400/509 (map call over the node limit: split the tile)."""
    if not os.path.exists(path):
        for _ in range(3):
            try:
                open(path, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()); break
            except urllib.error.HTTPError as ex:
                if ex.code in (400, 509):
                    time.sleep(1); return None
                print("  retry", url, ex); time.sleep(5)
            except Exception as ex:
                print("  retry", url, ex); time.sleep(5)
        time.sleep(1)
    return path if os.path.exists(path) else None


def parse(path, nodes, ntags, ways, rels):
    root = ET.parse(path).getroot()
    for nd in root.iter("node"):
        nodes[nd.get("id")] = (float(nd.get("lat")), float(nd.get("lon")))
        t = {x.get("k"): x.get("v") for x in nd.iter("tag")}
        if t: ntags[nd.get("id")] = t
    for wy in root.iter("way"):
        ways[wy.get("id")] = ([r.get("ref") for r in wy.iter("nd")], {t.get("k"): t.get("v") for t in wy.iter("tag")})
    for rl in root.iter("relation"):
        rels[rl.get("id")] = ([(m.get("ref"), m.get("role")) for m in rl.iter("member") if m.get("type") == "way"],
                              {t.get("k"): t.get("v") for t in rl.iter("tag")})


def rings(mem, ways, nodes, roles=("outer", "")):
    lines = [LineString([to_xy(*nodes[x]) for x in ways[r][0] if x in nodes]) for r, role in mem
             if role in roles and r in ways and len(ways[r][0]) > 1]
    lines = [l for l in lines if len(l.coords) > 1]
    return list(polygonize(linemerge(lines))) if lines else []


def boundary():
    """Step 1: the protected area in local metres around the current centre, and its name; (None, None) without one."""
    if not (A.rel or A.way): return None, None
    bn, bnt, bw, br = {}, {}, {}, {}
    kind, oid = ("relation", A.rel) if A.rel else ("way", A.way)
    f = get(f"https://www.openstreetmap.org/api/0.6/{kind}/{oid}/full", f"{A.cache}/{kind}-{oid}.osm")
    if not f: return None, None
    parse(f, bn, bnt, bw, br)
    if A.rel:
        mem, t = br[A.rel]
        outer = unary_union(rings(mem, bw, bn))
        inner = unary_union(rings(mem, bw, bn, roles=("inner",)))
        poly = outer.difference(inner) if not inner.is_empty else outer
    else:
        refs, t = bw[A.way]
        poly = Polygon([to_xy(*bn[x]) for x in refs if x in bn])
    return poly.buffer(0), t.get("name")


WC_URL = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{}_Map.tif"
WC_RES = 1 / 12000                                          # degrees per WorldCover pixel


def wc_read(w0, s0, e0, n0, dec):
    """WorldCover classes on a north-up lat/lon grid of WC_RES * dec degree pixels over (w0, s0, e0, n0), 0 without data; cached."""
    path = f"{A.cache}/wc-{w0:.5f}-{s0:.5f}-{e0:.5f}-{n0:.5f}-{dec}.npy"
    if os.path.exists(path): return np.load(path)
    import rasterio
    from rasterio.windows import from_bounds
    from rasterio.enums import Resampling
    res = WC_RES * dec
    out = np.zeros((round((n0 - s0) / res), round((e0 - w0) / res)), np.uint8)
    for la in range(math.floor(s0 / 3) * 3, math.floor(n0 / 3) * 3 + 1, 3):     # 3 x 3 degree tiles named by the SW corner
        for lo in range(math.floor(w0 / 3) * 3, math.floor(e0 / 3) * 3 + 1, 3):
            tw, ts, te, tn = max(w0, lo), max(s0, la), min(e0, lo + 3), min(n0, la + 3)
            c0, c1, r0, r1 = round((tw - w0) / res), round((te - w0) / res), round((n0 - tn) / res), round((n0 - ts) / res)
            if c1 <= c0 or r1 <= r0: continue
            tag = f"{'N' if la >= 0 else 'S'}{abs(la):02d}{'E' if lo >= 0 else 'W'}{abs(lo):03d}"
            try:
                with rasterio.open("/vsicurl/" + WC_URL.format(tag)) as src:
                    out[r0:r1, c0:c1] = src.read(1, window=from_bounds(tw, ts, te, tn, src.transform), out_shape=(r1 - r0, c1 - c0),
                                                 resampling=Resampling.nearest)
            except rasterio.errors.RasterioIOError:
                print("  no WorldCover tile", tag)          # open sea
    np.save(path, out)
    return out


def find_centre(km, bpoly):
    """Step 0 (see the docstring). Returns the record of the chosen window, or of the scan when none qualifies."""
    hb = km * 500
    w0, e0, s0, n0 = A.lon - hb / KX, A.lon + hb / KX, A.lat - hb / KY, A.lat + hb / KY
    a = wc_read(w0, s0, e0, n0, 4)
    H, W = a.shape[0] // 3 * 3, a.shape[1] // 3 * 3
    blk = lambda m: m[:H, :W].reshape(H // 3, 3, W // 3, 3).mean(axis=(1, 3))
    res = WC_RES * 12
    by, bx = res * KY, res * KX                              # block side, m
    LO, LA = np.meshgrid(w0 + (np.arange(W // 3) + 0.5) * res, n0 - (np.arange(H // 3) + 0.5) * res)
    if bpoly is not None:
        shapely.prepare(bpoly)
        inside = shapely.contains_xy(bpoly, (LO - A.lon) * KX, (LA - A.lat) * KY)
    else:
        inside = np.ones(LO.shape, bool)
    hole = (blk((a == 80) | (a == 90)) > 0.5) & inside
    land = (blk(a > 0) > 0.5) & ~hole & inside
    tree = blk((a == 10) | (a == 95)) * land
    sh = np.zeros(LO.shape)                                  # shore length of each land block, m
    sh[:, :-1] += land[:, :-1] * hole[:, 1:] * by; sh[:, 1:] += land[:, 1:] * hole[:, :-1] * by
    sh[:-1, :] += land[:-1, :] * hole[1:, :] * bx; sh[1:, :] += land[1:, :] * hole[:-1, :] * bx
    ny, nx = round(A.size * 1000 / by), round(A.size * 1000 / bx)
    def wsum(m):
        c = np.zeros((m.shape[0] + 1, m.shape[1] + 1)); c[1:, 1:] = m.cumsum(0).cumsum(1)
        return c[ny:, nx:] - c[:-ny, nx:] - c[ny:, :-nx] + c[:-ny, :-nx]
    S_in, S_land, S_hole, S_tree, S_sh = (wsum(m.astype(float)) for m in (inside, land, hole, tree, sh))
    step = (slice(None, None, max(1, round(1000 / by))), slice(None, None, max(1, round(1000 / bx))))
    with np.errstate(divide="ignore", invalid="ignore"):
        f_in, f_hole = S_in / (ny * nx), S_hole / (S_land + S_hole)
        f_tree, shore = S_tree / S_land, S_sh / 1000 / (S_land * bx * by / 1e6)
    ok = np.zeros(f_in.shape, bool)
    ok[step] = (f_in[step] >= (0.8 if bpoly is not None else 0)) & (f_tree[step] >= 0.6) & (f_hole[step] >= 0.05) & (f_hole[step] <= 0.35)
    rec = {"box_km": km, "start": [A.lat, A.lon], "windows": int(np.isfinite(f_in[step]).sum()), "windows_ok": int(ok.sum())}
    if not ok.any():
        print(f"step 0: no window of {rec['windows']} qualifies; the centre stays"); return rec
    i, j = np.unravel_index(np.argmax(np.where(ok, shore, -1)), ok.shape)
    rec.update(lat=round(float(n0 - (i + ny / 2) * res), 5), lon=round(float(w0 + (j + nx / 2) * res), 5), inside=round(float(f_in[i, j]), 3),
               hole_share=round(float(f_hole[i, j]), 3), tree_share_land=round(float(f_tree[i, j]), 3),
               shore_km_per_km2=round(float(shore[i, j]), 2))
    print(f"step 0: {rec['windows_ok']} of {rec['windows']} windows qualify; centre {rec['lat']}, {rec['lon']}")
    return rec


# 0 window search, 1 boundary
find = None
if A.find:
    find = find_centre(A.find, boundary()[0])
    if "lat" in find: centre(find["lat"], find["lon"])
bpoly, bname = boundary()
aoi = bpoly.intersection(WIN) if bpoly is not None else WIN
print(f"{A.name}: AOI {aoi.area / 1e6:.1f} km² of the {A.size:.0f} x {A.size:.0f} km window ({bname})")

# 2 tiles
nodes, ntags, ways, rels = {}, {}, {}, {}
def fetch_box(x0, y0, x1, y1, tag):
    f = get(f"https://www.openstreetmap.org/api/0.6/map?bbox={x0:.6f},{y0:.6f},{x1:.6f},{y1:.6f}", f"{A.cache}/{tag}.osm")
    if f:
        parse(f, nodes, ntags, ways, rels); return 1
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return sum(fetch_box(*b, f"{tag}{k}") for k, b in enumerate(((x0, y0, xm, ym), (xm, y0, x1, ym), (x0, ym, xm, y1), (xm, ym, x1, y1))))
i, y = 0, s
while y < n - 1e-9:
    x = w
    while x < e - 1e-9:
        fetch_box(x, y, min(x + A.tile, e), min(y + A.tile, n), f"t{A.lat:.4f}_{A.lon:.4f}_{i}_"); i += 1; x += A.tile
    y += A.tile
print(f"{i} tiles, {len(nodes)} nodes, {len(ways)} ways, {len(rels)} relations")

# 3 features
TRAIL = {"path", "footway", "track", "bridleway", "steps", "via_ferrata"}
NOROAD = {"proposed", "construction", "abandoned", "platform", "raceway", "elevator", "corridor"}
STREAM = {"river", "stream", "canal", "ditch", "drain", "brook"}
is_forest = lambda t: t.get("landuse") == "forest" or t.get("natural") == "wood"
is_water = lambda t: t.get("natural") == "water" or t.get("waterway") == "riverbank" or t.get("landuse") in ("reservoir", "basin")
is_marsh = lambda t: t.get("natural") == "wetland" and t.get("wetland") not in ("swamp", "mangrove")   # open wetland
is_swamp = lambda t: t.get("natural") == "wetland" and t.get("wetland") in ("swamp", "mangrove")       # wooded wetland
trails, roads, streams, waterp, forest, marshp, swampp, nbld = [], [], [], [], [], [], [], 0
for wid, (refs, t) in ways.items():
    pts = [to_xy(*nodes[x]) for x in refs if x in nodes]
    if len(pts) < 2: continue
    closed = refs[0] == refs[-1] and len(pts) >= 4
    hw = t.get("highway")
    if hw in TRAIL: trails.append(LineString(pts))
    elif hw and hw not in NOROAD: roads.append(LineString(pts))
    if t.get("waterway") in STREAM: streams.append(LineString(pts))
    if closed and is_water(t): waterp.append(Polygon(pts).buffer(0))
    if closed and is_forest(t): forest.append(Polygon(pts).buffer(0))
    if closed and is_marsh(t): marshp.append(Polygon(pts).buffer(0))
    if closed and is_swamp(t): swampp.append(Polygon(pts).buffer(0))
    if "building" in t: nbld += 1
for rid, (mem, t) in rels.items():
    if t.get("type") != "multipolygon" or not (is_forest(t) or is_water(t) or is_marsh(t) or is_swamp(t)): continue
    ps = rings(mem, ways, nodes)
    if not ps: continue
    g = unary_union(ps)
    inner = rings(mem, ways, nodes, roles=("inner",))
    if inner: g = g.difference(unary_union(inner))
    (forest if is_forest(t) else waterp if is_water(t) else marshp if is_marsh(t) else swampp).append(g.buffer(0))
    if "building" in t: nbld += 1
clip = lambda gs: [g.intersection(aoi) for g in gs if g.intersects(aoi)]
trails, roads, streams = clip(trails), clip(roads), clip(streams)
forest_u = unary_union(clip(forest)) if forest else Polygon()
water_u = unary_union(clip(waterp)) if waterp else Polygon()
marsh_u = unary_union(clip(marshp)).difference(water_u) if marshp else Polygon()
swamp_u = unary_union(clip(swampp)) if swampp else Polygon()
peaks = [to_xy(*nodes[k]) for k, t in ntags.items() if t.get("natural") == "peak" and aoi.contains(Point(to_xy(*nodes[k])))]
huts = [to_xy(*nodes[k]) for k, t in ntags.items() if (t.get("tourism") in ("alpine_hut", "wilderness_hut") or
        t.get("amenity") == "shelter") and aoi.contains(Point(to_xy(*nodes[k])))]
L = lambda gs: sum(g.length for g in gs) / 1000

# 4 terrain (Terrarium, zoom 13)
Z = 13
def tile_xy(lat, lon):
    k = 2 ** Z
    return (lon + 180) / 360 * k, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * k
tx0, ty0 = tile_xy(n, w); tx1, ty1 = tile_xy(s, e)
TX = range(int(tx0), int(tx1) + 1); TY = range(int(ty0), int(ty1) + 1)
mos = np.zeros((256 * len(TY), 256 * len(TX)))
for j, ty in enumerate(TY):
    for i2, tx in enumerate(TX):
        f = get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png", f"{A.cache}/dem-{Z}-{tx}-{ty}.png")
        im = np.asarray(Image.open(f).convert("RGB"), dtype=float)
        mos[256 * j:256 * j + 256, 256 * i2:256 * i2 + 256] = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
G = 25.0
gx = np.arange(-half, half + G, G); gy = np.arange(-half, half + G, G)
XX, YY = np.meshgrid(gx, gy)
lon_g, lat_g = A.lon + XX / KX, A.lat + YY / KY
px = (np.array([tile_xy(la, lo) for la, lo in zip(lat_g.ravel(), lon_g.ravel())]) - [TX[0], TY[0]]) * 256
c, r = np.clip(px[:, 0], 0, mos.shape[1] - 1.001), np.clip(px[:, 1], 0, mos.shape[0] - 1.001)
c0, r0 = c.astype(int), r.astype(int); fc, fr = c - c0, r - r0
elev = ((mos[r0, c0] * (1 - fc) + mos[r0, c0 + 1] * fc) * (1 - fr) + (mos[r0 + 1, c0] * (1 - fc) + mos[r0 + 1, c0 + 1] * fc) * fr).reshape(XX.shape)
dzdy, dzdx = np.gradient(elev, G)
slope = np.degrees(np.arctan(np.hypot(dzdx, dzdy)))
inside = np.array([aoi.contains(Point(p)) for p in zip(XX.ravel(), YY.ravel())]).reshape(XX.shape)
ev, sv = elev[inside], slope[inside]
az, alt = math.radians(315), math.radians(45)
asp = np.arctan2(-dzdx, dzdy)
shade = np.clip(np.sin(alt) * np.cos(np.radians(slope)) + np.cos(alt) * np.sin(np.radians(slope)) * np.cos(az - asp), 0, 1)

# 5 land cover (WorldCover) on a 10 m grid, row 0 at the south edge
wc = wc_read(w, s, e, n, 1)
g10 = np.arange(-half + 5, half, 10.0)
PX, PY = np.meshgrid(g10, g10)
LC = wc[np.clip(((n - (A.lat + PY / KY)) / WC_RES).astype(int), 0, wc.shape[0] - 1),
        np.clip(((A.lon + PX / KX - w) / WC_RES).astype(int), 0, wc.shape[1] - 1)]
GROUPS = {"tree": (10, 95), "open": (20, 30, 40, 60, 100), "crop": (40,), "built": (50,), "water": (80,), "wet": (90,)}
if A.mask:
    within = lambda g: shapely.contains_xy(g, PX, PY) if not g.is_empty else np.zeros(PX.shape, bool)
    for g in (aoi, water_u, marsh_u):
        if not g.is_empty: shapely.prepare(g)
    pk = lambda m: np.packbits(m.ravel())
    np.savez_compressed(f"{A.out}/mask.npz", lc=LC, aoi=pk(within(aoi)), osm_water=pk(within(water_u)), osm_marsh=pk(within(marsh_u)),
                        shape=np.array(PX.shape), half=half, step=10.0, lat=A.lat, lon=A.lon)

# 6 cells
R = A.R
corr = prepared.prep(unary_union(trails + roads).buffer(R)) if (trails or roads) else None
pf, pw, pm, ps = prepared.prep(forest_u), prepared.prep(water_u), prepared.prep(marsh_u), prepared.prep(swamp_u)
dx, dy = 1.5 * R, math.sqrt(3) * R
LAT = np.array([(ci * dx, cj * dy + (dy / 2 if ci % 2 else 0)) for ci in range(int(-half / dx) - 1, int(half / dx) + 2)
                for cj in range(int(-half / dy) - 1, int(half / dy) + 2)])
LAT = LAT[(np.abs(LAT[:, 0]) <= half) & (np.abs(LAT[:, 1]) <= half)]      # lattice of the window
in_aoi = np.array([aoi.contains(Point(p)) for p in LAT])
cells = []
for x0, y0 in LAT[in_aoi]:
    p = Point(x0, y0)
    ii, jj = int(round((y0 + half) / G)), int(round((x0 + half) / G))
    k = int(R / G)
    sub = elev[max(ii - k, 0):ii + k + 1, max(jj - k, 0):jj + k + 1]
    cells.append((corr.contains(p) if corr else False, pf.contains(p), pw.contains(p), slope[ii, jj] > 30, float(sub.max() - sub.min()),
                  pm.contains(p), ps.contains(p)))
C = np.array(cells, dtype=float)
P = LAT[in_aoi]
nc = len(P)
cell_of = np.full(len(LAT), -1); cell_of[in_aoi] = np.arange(nc)
pc = cell_of[cKDTree(LAT).query(np.column_stack([PX.ravel(), PY.ravel()]))[1]]     # AOI cell of each 10 m pixel, -1 outside
lc = LC.ravel()
m = (pc >= 0) & (lc > 0)
npx = np.bincount(pc[m], minlength=nc)
frac = {g: np.bincount(pc[m], weights=np.isin(lc[m], v), minlength=nc) / np.maximum(npx, 1) for g, v in GROUPS.items()}
wc_share = {g: round(float((frac[g] * npx).sum() / max(npx.sum(), 1)), 3) for g in GROUPS}

# 7 holes, land convexity, components, detour (hex neighbours: centres sqrt(3) R apart)
hole_wc = frac["water"] + frac["wet"] >= 0.5
hole_osm = (C[:, 2] > 0) | ((C[:, 5] > 0) & (frac["tree"] < 0.5))
hole = hole_wc | hole_osm
np.savetxt(f"{A.out}/cells.csv", np.column_stack([P, *(frac[g] for g in ("tree", "open", "water", "wet")), hole]),
           fmt=["%.0f", "%.0f", "%.2f", "%.2f", "%.2f", "%.2f", "%d"], delimiter=",", header="x,y,tree,open,water,wet,hole", comments="")
land = ~hole
nbr = cKDTree(P).query_pairs(1.8 * R, output_type="ndarray")
def components(mask):
    parent = list(range(nc))
    def f(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i, j in nbr:
        if mask[i] and mask[j]: parent[f(i)] = f(j)
    comp = {}
    for i in np.flatnonzero(mask): comp.setdefault(f(i), []).append(i)
    return list(comp.values())
edge = np.array([aoi.boundary.distance(Point(x, y)) < 1.75 * R for x, y in P])
hole_comps = components(hole)
land_comps = components(land)
hull = MultiPoint([tuple(x) for x in P[land]]).convex_hull if land.sum() > 2 else None
in_hull = int(shapely.intersects_xy(hull, LAT[:, 0], LAT[:, 1]).sum()) if hull is not None else 0
shore = sum(1 for i, j in nbr if land[i] != land[j])
NB = cKDTree(LAT).query_pairs(1.8 * R, output_type="ndarray")
def graph(mask):
    ed = NB[mask[NB[:, 0]] & mask[NB[:, 1]]]
    return coo_matrix((np.ones(len(ed)), (ed[:, 0], ed[:, 1])), shape=(len(LAT), len(LAT))).tocsr()
detour = np.array([np.nan])
if land_comps:
    lcc = np.flatnonzero(in_aoi)[max(land_comps, key=len)]                 # lattice indices of the largest land component
    land_lat = np.zeros(len(LAT), bool); land_lat[np.flatnonzero(in_aoi)[land]] = True
    src = np.random.default_rng(1).choice(lcc, min(40, len(lcc)), replace=False)
    d_land = dijkstra(graph(land_lat), directed=False, unweighted=True, indices=src)[:, lcc]
    d_full = dijkstra(graph(np.ones(len(LAT), bool)), directed=False, unweighted=True, indices=src)[:, lcc]
    far = np.linalg.norm(LAT[lcc][None, :, :] - LAT[src][:, None, :], axis=2) >= 1000
    if far.any(): detour = d_land[far] / d_full[far]
st = {
    "name": A.name, "boundary": bname, "lat": A.lat, "lon": A.lon, "window_km": A.size, "aoi_km2": round(aoi.area / 1e6, 1),
    "trail_km": round(L(trails), 1), "road_km": round(L(roads), 1), "stream_km": round(L(streams), 1),
    "trail_km_per_km2": round(L(trails) / (aoi.area / 1e6), 2), "forest_share_osm": round(forest_u.area / aoi.area, 3),
    "water_share": round(water_u.area / aoi.area, 3), "buildings": nbld, "peaks": len(peaks), "huts_shelters": len(huts),
    "elev_min": round(float(ev.min())), "elev_median": round(float(np.median(ev))), "elev_max": round(float(ev.max())),
    "slope_median_deg": round(float(np.median(sv)), 1), "slope_gt20_share": round(float((sv > 20).mean()), 3),
    "slope_gt30_share": round(float((sv > 30).mean()), 3), "cells": nc,
    "cells_corridor_share": round(float(C[:, 0].mean()), 3), "cells_forest_share": round(float(C[:, 1].mean()), 3),
    "cells_water_share": round(float(C[:, 2].mean()), 3), "cells_steep_share": round(float(C[:, 3].mean()), 3),
    "cell_relief_median_m": round(float(np.median(C[:, 4]))), "cell_relief_p90_m": round(float(np.percentile(C[:, 4], 90))),
    "R_m": R, "marsh_share_osm": round(marsh_u.area / aoi.area, 3), "swamp_forest_share_osm": round(swamp_u.area / aoi.area, 3),
    **{f"wc_{g}_share": v for g, v in wc_share.items()},
    "land_tree_share_wc": round(float(frac["tree"][land].mean()), 3) if land.any() else None,
    "cells_open_share_wc": round(float((frac["open"] >= 0.5).mean()), 3),
    "cells_hole_share": round(float(hole.mean()), 3), "cells_hole_share_wc": round(float(hole_wc.mean()), 3),
    "cells_hole_share_osm": round(float(hole_osm.mean()), 3),
    "land_cells": int(land.sum()), "land_convexity": round(int(land.sum()) / in_hull, 3) if in_hull else None,
    "hole_components": len(hole_comps), "holes_interior": sum(1 for c in hole_comps if not edge[c].any()),
    "holes_interior_ge3": sum(1 for c in hole_comps if not edge[c].any() and len(c) >= 3),
    "land_lcc_share": round(max(map(len, land_comps)) / land.sum(), 3) if land_comps else None,
    "shore_pairs_per_land_cell": round(shore / land.sum(), 3) if land.sum() else None,
    "detour_median": round(float(np.nanmedian(detour)), 3), "detour_p90": round(float(np.nanpercentile(detour, 90)), 3),
    "find": find,
}
json.dump(st, open(f"{A.out}/stats.json", "w"), indent=1, ensure_ascii=False)
gj = lambda gs, p: json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": mapping(g), "properties": {}} for g in gs if not g.is_empty]}, open(p, "w"))
gj(trails, f"{A.out}/trails.geojson"); gj(streams, f"{A.out}/streams.geojson")
pct = lambda v: f"{100 * v:.1f}"
open(f"{A.out}/summary.md", "w").write(f"""---
status: current
updated: {time.strftime('%Y-%m-%d')}
---
# {A.name}: cửa sổ {A.size:.0f} × {A.size:.0f} km

Tâm {A.lat:.4f}, {A.lon:.4f}{f" (chọn trong hộp {A.find:g} × {A.find:g} km quanh {find['start'][0]:.4f}, {find['start'][1]:.4f}, xem bước 0 của script)" if find and 'lat' in find else ''};
ranh giới OSM: {bname or 'không dùng'}. Vùng xét (cửa sổ giao ranh giới) {st['aoi_km2']} km². Dữ liệu (c) OpenStreetMap contributors,
ODbL; độ cao từ Terrarium tiles z13; lớp phủ (c) ESA WorldCover project 2021, CC BY 4.0. Sinh bằng `paper/j1/analysis/osm_park.py`.

- Đường mòn {st['trail_km']} km ({st['trail_km_per_km2']} km/km²), đường xe {st['road_km']} km, suối và sông {st['stream_km']} km.
- Lớp phủ WorldCover trong vùng xét: cây gỗ {pct(wc_share['tree'])} %, đất trống (bụi, cỏ, ruộng, đất trơ) {pct(wc_share['open'])} % (riêng ruộng
  {pct(wc_share['crop'])} %), khu dân cư {pct(wc_share['built'])} %, mặt nước {pct(wc_share['water'])} %, đầm lầy cỏ {pct(wc_share['wet'])} %. Theo OSM: mặt nước
  {pct(st['water_share'])} %, đầm lầy không cây {pct(st['marsh_share_osm'])} %, rừng đầm lầy {pct(st['swamp_forest_share_osm'])} %.
- {st['buildings']} toà nhà, {st['peaks']} đỉnh, {st['huts_shelters']} lán hoặc chỗ trú.
- Độ cao {st['elev_min']}–{st['elev_max']} m (trung vị {st['elev_median']} m); độ dốc trung vị {st['slope_median_deg']}°,
  {100 * st['slope_gt20_share']:.0f} % diện tích dốc trên 20°, {100 * st['slope_gt30_share']:.0f} % dốc trên 30°.
- {nc} cell R = {R:g} m: {100 * st['cells_corridor_share']:.0f} % cách đường mòn hoặc đường xe không quá {R:g} m,
  {100 * st['cells_steep_share']:.0f} % dốc trên 30°; chênh cao trong bán kính {R:g} m quanh tâm cell trung vị {st['cell_relief_median_m']} m,
  phân vị 90 là {st['cell_relief_p90_m']} m; {pct(st['cells_open_share_wc'])} % cell có từ nửa diện tích là đất trống.
- Lỗ của mạng (cell có từ nửa diện tích là mặt nước hoặc đầm lầy cỏ theo WorldCover, hoặc có tâm trong mặt nước của OSM, hoặc trong
  đầm lầy không cây của OSM mà WorldCover thấy dưới nửa cell có cây): {pct(st['cells_hole_share'])} % cell (riêng WorldCover {pct(st['cells_hole_share_wc'])} %, riêng OSM {pct(st['cells_hole_share_osm'])} %). {st['land_cells']} cell đất, cây gỗ trung bình {pct(st['land_tree_share_wc'] or 0)} % diện tích cell đất; độ lồi
  {st['land_convexity']}; {st['hole_components']} cụm lỗ, {st['holes_interior']} cụm nằm trọn bên trong ({st['holes_interior_ge3']} cụm từ 3 cell);
  cụm đất liền lớn nhất chiếm {st['land_lcc_share']} số cell đất; {st['shore_pairs_per_land_cell']} cặp cell kề đất–lỗ mỗi cell đất; đường
  nhiều chặng qua cell đất dài gấp {st['detour_median']} lần đường qua lưới đầy đủ (trung vị; phân vị 90 là {st['detour_p90']}).
""")

# figures
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
COL = {"tree": ("#2e7d32", 0.33), "mangrove": ("#00695c", 0.6), "open": ("#e0c068", 0.5), "built": ("#757575", 0.8),
       "water": ("#1e88e5", 0.95), "wet": ("#26a69a", 0.9)}
pal = np.zeros((256, 4))
for name, vals in (("tree", (10,)), ("mangrove", (95,)), ("open", GROUPS["open"]), ("built", (50,)), ("water", (80,)), ("wet", (90,))):
    h, a = COL[name]
    for v in vals: pal[v] = [int(h[k:k + 2], 16) / 255 for k in (1, 3, 5)] + [a]
def draw(labelled):
    fig, ax = plt.subplots(figsize=(8, 8), dpi=150)
    ax.imshow(shade, extent=(-half - G / 2, half + G / 2, -half - G / 2, half + G / 2), origin="lower", cmap="gray", vmin=0, vmax=1.3)
    ax.imshow(pal[LC], extent=(-half, half, -half, half), origin="lower", interpolation="nearest")
    for g, k, al in ((swamp_u, "mangrove", 0.45), (marsh_u, "wet", 0.7), (water_u, "water", 0.9)):          # OSM areas
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon" and not p.is_empty: ax.fill(*p.exterior.xy, lw=0, color=COL[k][0], alpha=al)
    for g in streams:
        for l in getattr(g, "geoms", [g]):
            if l.geom_type == "LineString": ax.plot(*l.xy, color="#1e88e5", lw=0.6)
    for gs, col, lw in ((roads, "#212121", 1.0), (trails, "#d84315", 0.8)):
        for g in gs:
            for l in getattr(g, "geoms", [g]):
                if l.geom_type == "LineString": ax.plot(*l.xy, color=col, lw=lw)
    if aoi is not WIN:
        for p in getattr(aoi, "geoms", [aoi]):
            if p.geom_type == "Polygon": ax.plot(*p.exterior.xy, color="#6a1b9a", lw=1.2)
    if huts: ax.plot(*zip(*huts), "^", color="#ffb300", ms=5, mec="k", mew=0.4)
    ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_aspect("equal"); ax.axis("off")
    if labelled:
        lab = {"tree": "cây gỗ", "mangrove": "rừng ngập (đầm có cây, ngập mặn)", "open": "đất trống: bụi, cỏ, ruộng", "built": "khu dân cư",
               "water": "mặt nước", "wet": "đầm lầy cỏ"}
        ax.legend(handles=[Patch(color=COL[k][0], alpha=max(COL[k][1], 0.5), label=v) for k, v in lab.items()] +
                          [Line2D([], [], color="#1e88e5", lw=1, label="suối, sông"), Line2D([], [], color="#d84315", lw=1.5, label="đường mòn"),
                           Line2D([], [], color="#212121", lw=1.5, label="đường xe"), Line2D([], [], color="#6a1b9a", lw=1.5, label="ranh giới khu bảo vệ"),
                           Line2D([], [], marker="^", ls="", color="#ffb300", mec="k", label="lán, chỗ trú")],
                  loc="upper right", fontsize=7, framealpha=0.85)
        ax.plot([-half + 300, -half + 1300], [-half + 300] * 2, color="k", lw=3)
        ax.text(-half + 800, -half + 420, "1 km", ha="center", fontsize=8)
    fig.savefig(f"{A.figs}/park-{A.name}{'-labelled' if labelled else ''}.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
draw(False); draw(True)
print(json.dumps(st, ensure_ascii=False))
