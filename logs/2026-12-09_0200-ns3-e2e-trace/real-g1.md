# Pha 0 trên kênh rừng thật, dải LoRa g1, mã sau mục 502 (xác nhận đầu cuối, lọc bản trùng, trace)

- Bắt đầu: 2026-12-09 02:16:07, chạy 1091 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
LD_LIBRARY_PATH=/home/user/ns3-dev/build/lib /home/user/ns3-dev/build/src/wsn-p0/examples/ns3.46-p0-run-optimized --work=/tmp/claude-0/s/300327426531/scratchpad/forest/pl-kego-200-disc --out=/tmp/claude-0/s/300327426531/scratchpad/e2real-g1 --stages=cells,ch,up --loraBand=g1 --trace=/tmp/claude-0/s/300327426531/scratchpad/e2real-g1/trace.csv.gz 2>/dev/null | tail -1; python3 -m json.tool /tmp/claude-0/s/300327426531/scratchpad/e2real-g1/pl-kego-200-disc-up.json | grep -v '^ *"[0-9-]*": [0-9]*,\?$'
```

**Kết quả**

```text
{"map": "pl-kego-200-disc", "nodes": 4971, "cells": 253, "seed": 1, "replay": false, "ideal": false, "max_loss_db": 122, "mean_neighbours": 1254.6, "deliveries": 98940343, "frames": {"advert": 45473, "beacon": 39768, "repair": 6562, "report": 9944, "report_repair": 5826, "report_request": 8180, "request": 1500}, "frames_total": 117253, "frames_per_node": 23.6, "bytes": {"advert": 3186291, "beacon": 755592, "repair": 465679, "report": 719432, "report_repair": 423348, "report_request": 69166, "request": 27276}, "channel_access_failures": 27, "frames_received": 5918422, "reports_missing_before_repair": 11554, "reports_missing_after_repair": 5196, "nodes_missing_adverts": 0, "cells_cl_differs": 0, "cgw_pairs_differ": 0, "split_cells": 0, "cgw_pairs": 637, "cgw_differ_detail": [], "simulated_s": 664, "ch": {"clusters": 18, "msgs_sent": 4614, "msgs_delivered": 4614, "msgs_late": 0, "frags_sent": 4632, "frags_dropped": 0, "dropped_no_route": 0, "rerouted": 4, "mac_failures": 12898, "false_acks": 0, "unmatched_confirms": 0, "e2e": true, "e2e_acks_sent": 4625, "e2e_acked": 4598, "e2e_retx": 31, "e2e_gave_up": 0, "dup_frags": 288, "dup_dropped": 1392, "max_delay_s": 4.38, "failed": "", "undelivered": [], "frames": {"data": 57810, "resend": 12898}, "msgs_by_type": {"accept": 10, "centre": 18, "entry": 230, "handover": 21, "nbrupdate": 217, "newcluster": 46, "offer": 1274, "parent": 46, "propose": 18, "seed": 1375, "size": 1238, "updateup": 121}, "end_s": 3635}, "wall_s": 1089.4}
{
    "map": "pl-kego-200-disc",
    "lora_band": "g1",
    "start_s": 3636,
    "chs": 18,
    "ch_hops": {
    },
    "tables_expected": 253,
    "tables_at_ch": 253,
    "tables_at_bs": 253,
    "table_bytes": 145554,
    "cells_reached": 253,
    "mesh_up_done_s": 120.7,
    "lora_up_done_s": 18703.9,
    "bs_compute_wall_s": {
        "aiassign": 1.7,
        "aicells": 278.9,
        "aicost": 0,
        "axis": 0.1
    },
    "lora_down_done_s": 18831.8,
    "mesh_down_done_s": 18832.8,
    "mesh_up": {
        "msgs_sent": 488,
        "msgs_delivered": 488,
        "frags": 3550,
        "frames": 14274,
        "resent": 3033,
        "bytes": 1646705,
        "dropped_no_route": 0,
        "dropped_retries": 0,
        "false_acks": 0,
        "unmatched_confirms": 0,
        "at_cl_not_target": 0,
        "dup_dropped": 251,
        "max_delay_s": 5.65
    },
    "mesh_all": {
        "msgs_sent": 741,
        "msgs_delivered": 741,
        "frags": 4013,
        "frames": 16200,
        "resent": 3349,
        "bytes": 1750261,
        "dropped_no_route": 0,
        "dropped_retries": 0,
        "false_acks": 0,
        "unmatched_confirms": 0,
        "at_cl_not_target": 0,
        "dup_dropped": 293,
        "max_delay_s": 5.65
    },
    "lora": {
        "frames": {
            "ack": 2081,
            "beacon": 21,
            "data": 1882,
            "data_retry": 762,
            "down": 108,
            "down_retry": 12
        },
        "bytes": {
            "ack": 14567,
            "beacon": 84,
            "data": 352673,
            "data_retry": 151559,
            "down": 20322,
            "down_retry": 2055
        },
        "retries": 774,
        "series": 8,
        "held": 0,
        "ack_skipped": 103,
        "rx_ok": 21425,
        "rx_lost": 1260,
        "air_ch_max_s": 188,
        "air_ch_mean_s": 48.6,
        "air_bs_s": 38.1
    },
    "done": true
}
```
