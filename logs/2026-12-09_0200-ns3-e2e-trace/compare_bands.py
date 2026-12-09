"""Compare the LoRa band options of p0-run (chatlog 502) from each run's <map>-up.json and <map>-lora.csv.

    python3 compare_bands.py MAP NAME=RUN_DIR [NAME=RUN_DIR ...]
"""
import csv
import json
import sys

m = sys.argv[1]
cols = ["tables at BS (h)", "results at every cell (h)", "LoRa data", "data resends", "ACK", "ACKs skipped",
        "series", "lost receptions", "max CH air (s)", "mean CH air (s)", "BS air (s)", "busiest CH"]
print("| band | " + " | ".join(cols) + " |")
print("|---|" + "---|" * len(cols))
for arg in sys.argv[2:]:
    name, d = arg.split("=", 1)
    u = json.load(open(f"{d}/{m}-up.json"))
    lo = u["lora"]
    fr = lo["frames"]
    air = [(float(r["air_s"]), r["node"]) for r in csv.DictReader(open(f"{d}/{m}-lora.csv")) if r["node"] != "-1"]
    busiest = max(air)
    vals = [u["lora_up_done_s"] / 3600, u["mesh_down_done_s"] / 3600, fr.get("data", 0), fr.get("data_retry", 0), fr.get("ack", 0),
            lo["ack_skipped"], lo["series"], lo["rx_lost"], lo["air_ch_max_s"], lo["air_ch_mean_s"], lo["air_bs_s"],
            f"{busiest[1]} ({busiest[0]:.0f} s)"]
    print(f"| {name} | " + " | ".join(f"{v:.2f}" if isinstance(v, float) else str(v) for v in vals) + " |")
