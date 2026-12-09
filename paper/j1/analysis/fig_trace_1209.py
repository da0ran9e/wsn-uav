"""Figures drawn from the event traces of wsn-p0's p0-run (--trace, chatlog 502), without text and -labelled.

    python3 paper/j1/analysis/fig_trace_1209.py FIG_DIR --run TRACE --ch TRACE --bands NAME=TRACE [NAME=TRACE ...]
                                                [--tag kego200]

  t1 (--run)   frames sent per minute by stage over a whole run: cell building, the CH step, the mesh of the tables
               and results, LoRa (log scale);
  t2 (--ch)    the CH step: when each message reached its CL, counted from the start of its round (the next round
               starts at 15 s), and per round the whole-message resends of the end-to-end ACK;
  t3 (--bands) share of cell tables at the BS over time, one line per LoRa band option.
Writes trace-t<k>-<what>-<tag>.png and -labelled.png.
"""
import argparse, collections, os, sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import fig_axis_1206 as F  # noqa: E402
from trace_p0 import info, rows  # noqa: E402

INK, SURF, GREY, RED, BLUE, ORANGE, GREEN = F.INK, F.SURF, F.GREY, F.RED, F.BLUE, F.ORANGE, F.GREEN
STAGES = [("cells", "tx", BLUE, "dựng cell"), ("ch", "hop_tx", ORANGE, "chọn CH"), ("mesh", "hop_tx", GREEN, "lưới, bảng và kết quả"),
          ("lora", "tx", RED, "LoRa")]
BAND_COLOURS = [BLUE, ORANGE, GREEN, RED]


def plain(ax):
    ax.set_xticklabels([]); ax.set_yticklabels([]); ax.set_xlabel(""); ax.set_ylabel(""); ax.set_title("")
    if ax.get_legend():
        ax.get_legend().remove()


def t1(path, ax, lab):
    per = {s: collections.Counter() for s, _, _, _ in STAGES}
    want = {(s, e) for s, e, _, _ in STAGES}
    for r in rows(path, event={e for _, e, _, _ in STAGES}):
        if (r["stage"], r["event"]) in want:
            per[r["stage"]][int(float(r["t"]) // 60)] += 1
    for s, _, col, name in STAGES:
        if not per[s]:
            continue
        m = np.array(sorted(per[s]))
        ax.vlines(m / 60, 0.8, [per[s][k] for k in m], color=col, linewidth=1.0, alpha=0.85, label=name)
    ax.set_yscale("log")
    ax.set_ylim(0.8, None)
    ax.grid(alpha=0.3)
    if lab:
        ax.set_xlabel("giờ mô phỏng")
        ax.set_ylabel("khung gửi mỗi phút")
        ax.legend(loc="upper right", fontsize=8, frameon=False)
        ax.set_title("Số khung gửi mỗi phút theo giai đoạn (trace của p0-run)", loc="left", fontsize=9)


def t2(path, axs, lab):
    delay, retx, emit = [], collections.Counter(), collections.Counter()
    t0, round_s = None, 15.0
    for r in rows(path, stage="ch", event={"deliver", "e2e_retx", "emit", "round"}):
        if r["event"] == "round" and t0 is None:
            t0 = float(r["t"])
        elif r["event"] == "deliver":
            delay.append(float(info(r)["delay"]))
        elif r["event"] == "e2e_retx":
            retx[int((float(r["t"]) - t0) // round_s)] += 1
        elif r["event"] == "emit":
            emit[int(info(r)["round"])] += 1
    d = np.sort(delay)
    axs[0].step(d, np.arange(1, len(d) + 1) / len(d), where="post", color=INK, linewidth=1.6)
    axs[0].axvline(round_s, color=GREY, linewidth=1.0, linestyle="--")
    axs[0].set_xscale("log")
    axs[0].set_ylim(0, 1.02)
    axs[0].grid(alpha=0.3)
    k = np.array(sorted(set(emit) | set(retx)))
    axs[1].bar(k, [emit[i] for i in k], width=1.0, color=GREY, linewidth=0)
    axs[1].bar(k, [retx[i] for i in k], width=1.0, color=ORANGE, linewidth=0)
    axs[1].set_yscale("symlog", linthresh=1)
    axs[1].grid(alpha=0.3, axis="y")
    if lab:
        axs[0].set_xlabel("giây từ đầu vòng tới lúc tin tới CL nhận")
        axs[0].set_ylabel("tỉ lệ tin")
        axs[0].set_title(f"{len(d)} tin; nét đứt: vòng sau bắt đầu", loc="left", fontsize=9)
        axs[1].set_xlabel("vòng của bước chọn CH")
        axs[1].set_ylabel("số tin")
        axs[1].set_title(f"Xám: tin gửi mỗi vòng; cam: gửi lại cả tin (tổng {sum(retx.values())})", loc="left", fontsize=9)
    return len(d), sum(retx.values())


def t3(bands, ax, lab):
    out = {}
    for (name, path), col in zip(bands, BAND_COLOURS):
        t = sorted(float(r["t"]) for r in rows(path, stage="bs", event="table_at_bs"))
        start = next((float(r["t"]) for r in rows(path, stage="run", event="stage_start") if r["kind"] == "up"), 0.0)
        h = (np.array(t) - start) / 3600
        n = len(h)
        ax.step(np.r_[0, h], np.r_[0, np.arange(1, n + 1)] / max(n, 1), where="post", color=col, linewidth=1.8, label=name)
        out[name] = h[-1] if n else None
    ax.set_ylim(0, 1.02)
    ax.grid(alpha=0.3)
    if lab:
        ax.set_xlabel("giờ từ lúc bắt đầu gửi bảng cell")
        ax.set_ylabel("tỉ lệ bảng cell đã tới BS")
        ax.legend(loc="lower right", fontsize=8, frameon=False)
        ax.set_title("Bảng cell tới BS qua LoRa theo cách dùng dải tần", loc="left", fontsize=9)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fig_dir")
    ap.add_argument("--run")
    ap.add_argument("--ch")
    ap.add_argument("--bands", nargs="*", default=[])
    ap.add_argument("--tag", default="kego200")
    A = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "text.color": INK, "figure.facecolor": SURF, "axes.facecolor": SURF})
    bands = [b.split("=", 1) for b in A.bands]
    for lab in (False, True):
        sfx = "-labelled" if lab else ""
        if A.run:
            fig, ax = plt.subplots(figsize=(9, 3.6)); t1(A.run, ax, lab)
            if not lab:
                plain(ax)
            fig.savefig(f"{A.fig_dir}/trace-t1-timeline-{A.tag}{sfx}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
            plt.close(fig)
        if A.ch:
            fig, axs = plt.subplots(1, 2, figsize=(11, 3.8)); res = t2(A.ch, axs, lab)
            if not lab:
                for ax in axs:
                    plain(ax)
            fig.savefig(f"{A.fig_dir}/trace-t2-chdelay-{A.tag}{sfx}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
            plt.close(fig)
            print("t2 messages, resends:", res)
        if bands:
            fig, ax = plt.subplots(figsize=(7, 3.8)); res = t3(bands, ax, lab)
            if not lab:
                plain(ax)
            fig.savefig(f"{A.fig_dir}/trace-t3-lorabands-{A.tag}{sfx}.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
            plt.close(fig)
            print("t3 hours until the last table:", res)
    print("done")


if __name__ == "__main__":
    main()
