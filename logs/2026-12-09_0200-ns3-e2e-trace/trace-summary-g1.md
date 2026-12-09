# Đếm sự kiện trong trace của lần chạy kênh thật, dải g1 (mã cuối)

- Bắt đầu: 2026-12-09 03:01:35, chạy 2 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/trace_p0.py /tmp/claude-0/s/300327426531/scratchpad/e3real-g1/trace.csv.gz
```

**Kết quả**

```text
629773 rows

bs: 4244.9 s to 22383.1 s
  table_at_bs                  253
  compute                        4
  compute_start                  1
  result_tx                      1

cells: 0.0 s to 664.0 s
  flood_covered             141144
  tx                        117253
  flood_forward              35945
  reports_missing             8180
  decide                      4971
  adverts_missing             1500
  access_fail                   27
  phase                          6

ch: 665.0 s to 3620.0 s
  hop_tx                     70708
  rx                         59678
  mac_ok                     57810
  mac_fail                   12898
  e2e_ack_tx                  4625
  deliver                     4598
  e2e_acked                   4598
  emit                        4598
  dup_drop                    1392
  round                        198
  e2e_retx                      31

lora: 3636.0 s to 22504.0 s
  rx                         21120
  tx                          4706
  rx_lost                     1013
  timeout                      614
  budget_wait                  582
  deliver                      271
  parent                        21

mesh: 3636.1 s to 22505.0 s
  hop_tx                     23411
  rx                         20203
  mac_ok                     19652
  mac_fail                    3757
  deliver                      741
  send                         741
  e2e_ack_tx                   679
  e2e_acked                    678
  dup_drop                     367

run: 665.0 s to 3636.0 s
  stage_start                    2
  stage_end                      1

up: 3636.1 s to 22505.0 s
  cell_reached                 253
  table_at_ch                  253
  table_tx                     253
  result_at_ch                  18
  result_at_seed                18

nodes with the most rows:
  lora   node   1428     3637
  lora   node   3048     3341
  lora   node     -1     2858
  lora   node   4642     2727
  lora   node   1546     2117
  lora   node    832     2081
  lora   node   1082     2009
  lora   node    734     1477
  lora   node   2119     1475
  lora   node   2648     1415
```
