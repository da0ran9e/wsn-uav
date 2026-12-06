"""Step 2 of algorithm 1 (P0-DEV 9.10, p0_aicells3.py), both versions, on the 12 maps of seed 1: size of the minimum covers, bounds,
diversity, time; every set checked to be a cover.

    python3 step2.py CELLS_DIR OUT.json
"""
import json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../paper/j1/analysis")]
import p0_aicells3 as Q  # noqa: E402
from p0_aicells import balls, pieces  # noqa: E402
from p0_ch import load  # noqa: E402

MAPS = [f"pl-{s}-{d}-disc" for s in ("kego", "algonquin", "bausau") for d in (100, 200, 400, 816)]


def main():
    C, out = sys.argv[1], sys.argv[2]
    res = {}
    for m in MAPS:
        summ, info, cells, adj, cand, _ = load(C, m)
        n = {c: int(info[c]["nodes"]) for c in cells}
        ball = balls(cells, adj, 5)
        res[m] = {}
        for ver in ("heuristic", "solver"):
            a = Q.args([C, m, "/dev/null", "--version", ver])
            rng = random.Random(1)
            row = []
            for p in pieces(cells, adj):
                P = Q.Piece(p, ball, n)
                t = time.time()
                covs, inf = (Q.heuristic_covers if ver == "heuristic" else Q.solver_covers)(P, adj, 5, a, rng)
                if ver == "solver":
                    inf["disjoint_bound"] = len(Q.disjoint_bound(P, adj, 5))
                ok = all(P.is_cover(S) for S in covs)
                diff = min((len(set(x) - set(y)) for i, x in enumerate(covs) for y in covs[:i]), default=None)
                inf.pop("bound_cells", None)
                row.append(dict(inf, cells=len(p), n_covers=len(covs), all_covers=ok, cover_sizes=sorted({len(S) for S in covs}),
                                min_differ=diff, wall=round(time.time() - t, 2)))
            res[m][ver] = row
            print(m, ver, json.dumps(row), flush=True)
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
