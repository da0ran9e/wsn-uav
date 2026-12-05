"""Figure of the frames of cell building with frame loss (chatlog 466, paper/j1/P0-DEV-vi.md section 8.9), without text and
-labelled.

    python3 paper/j1/analysis/fig_p0_frames_1205.py CELLS_JSON_DIR [FIG_DIR]

CELLS_JSON_DIR holds c466L-s<seed>-pl-<site>-<density>-disc-cells.json (p0_cells.py --loss, seeds 1-5).
  n12-p0-frames  per density (816, 400, 200, 100 nodes per km2), frames per node by phase, mean of 3 sites x 5 seeds:
                 beacons, the two copies of the neighbour report, the link-state flood, the repair.
"""
import glob, json, re, sys

import numpy as np

CD = sys.argv[1]
FIG = sys.argv[2] if len(sys.argv) > 2 else f"{sys.path[0]}/../figures"
INK, SURF = "#191919", "#ffffff"
PHASES = [("beacons", "#c7c7c7"), ("reports", "#257de0"), ("flood", "#00b894"), ("repair", "#f47230")]
RHOS = (816, 400, 200, 100)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    val = {rho: [] for rho in RHOS}
    for f in glob.glob(f"{CD}/c466L-s*-pl-*-disc-cells.json"):
        rho = int(re.search(r"-(\d+)-disc-cells", f)[1])
        j = json.load(open(f))
        N, L = j["nodes"], j["loss"]
        val[rho].append([j["hello"], L["report_frames"] / N, L["flood_frames"] / N, L["repair_frames"] / N])
    mean = np.array([np.mean(val[r], axis=0) for r in RHOS])
    x = np.arange(len(RHOS))
    for lab in (False, True):
        fig, ax = plt.subplots(figsize=(6.5, 4.2))
        bottom = np.zeros(len(RHOS))
        for k, (name, col) in enumerate(PHASES):
            ax.bar(x, mean[:, k], 0.6, bottom=bottom, color=col, edgecolor=SURF, linewidth=1.5,
                   label={"beacons": "8 beacon", "reports": "bản tin hàng xóm (2 lần)", "flood": "quảng bá trạng thái liên kết",
                          "repair": "vá"}[name])
            bottom += mean[:, k]
        ax.set_xticks(x)
        ax.set_ylim(0, 36)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
        if lab:
            ax.set_xticklabels([f"{r}/km²" for r in RHOS])
            ax.set_title("Số khung mỗi node khi dựng cell có mất khung, theo pha (trung bình 3 miền x 5 seed)", loc="left", fontsize=9)
            ax.legend(frameon=False, fontsize=8, loc="upper right")
        else:
            ax.set_xticklabels([]); ax.set_yticklabels([])
        fig.savefig(f"{FIG}/n12-p0-frames{'-labelled' if lab else ''}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)
    print({r: [round(v, 2) for v in m] for r, m in zip(RHOS, mean)})


if __name__ == "__main__":
    main()
