"""Background load of the type (b) AI-cell sets of run.sh versus H (chatlog 449): per map and H, the AI cells, cells per AI cell,
and the busiest medium's busy share at rho = 1 and 5 people/h per camera (cc_select.py's busy per unit rate times the rate
fcam rho / 3600 x 528 B per node, fcam 0.3), with the energy a single node would spend carrying that medium for a year
(half the airtime transmitting at 22 mA, half receiving at 6.9 mA, 3 V; CC2652P, paper/j1/SIM-G2G-RADIO-vi.md).
    python3 logs/2026-12-01_0738-p0b-forest/load.py FOREST_DIR"""
import csv, glob, sys
FW = sys.argv[1]
print("| Bản đồ | H | AI cell | cell mỗi AI cell | môi trường bận nhất, ρ = 1 | ρ = 5 | năng lượng một năm của node gánh môi trường đó, ρ = 1 / 5 |")
print("|---|---|---|---|---|---|---|")
for s in ("kego", "algonquin", "bausau"):
    for h in (3, 4, 5, 6, 8, 10):
        rows = list(csv.DictReader(open(glob.glob(f"{FW}/ccb-{s}-h{h}/cc-*.csv")[0])))
        m = sum(int(r["m"]) for r in rows)
        cells = sum(int(r["cells"]) for r in rows)
        ub = max(float(r["busy_per_unit"]) for r in rows)
        b = [ub * 0.3 * rho / 3600 * 528 for rho in (1, 5)]
        e = [x * 365 * 86400 * 3.0 * (0.5 * 0.022 + 0.5 * 0.0069) for x in b]
        print(f"| {s} | {h} | {m} | {cells / m:.0f} | {100 * b[0]:.2f} % | {100 * b[1]:.2f} % | {e[0]:.0f} / {e[1]:.0f} J |")
