"""The case that failed in cases2.py (Bàu Sấu 816, H = 3, solver: a second run differed): 4 copies of step 2 of the solver version run at
the same time, so the machine is as busy as in cases2.py, with the default node limit of p0_aicells3.py; all must give the same sets.

    python3 determinism.py FOREST
"""
import os, random, sys, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "../../paper/j1/analysis")]
import p0_aicells3 as Q  # noqa: E402
from p0_aicells import balls  # noqa: E402
from p0_ch import load  # noqa: E402

F = sys.argv[1]


def one(k):
    C, m, H = f"{F}/c467ch-s1", "pl-bausau-816-disc", 3
    summ, info, cells, adj, cand, _ = load(C, m)
    n = {c: int(info[c]["nodes"]) for c in cells}
    P = Q.Piece(cells, balls(cells, adj, H), n)
    a = Q.args([C, m, "/dev/null", "--version", "solver", "--H", str(H)])
    t = time.time()
    covs, inf = Q.solver_covers(P, adj, H, a, random.Random(1))
    return k, [sorted(S) for S in covs], inf["k"], inf["stop"], round(time.time() - t, 1)


if __name__ == "__main__":
    with Pool(4) as pool:
        out = pool.map(one, range(4))
    for k, covs, size, stop, sec in out:
        print("copy", k, "AI cells", size, "covers", len(covs), "stop", stop, "seconds", sec)
    print("all the same:", all(o[1] == out[0][1] for o in out))
