# Đếm sự kiện trong trace của lần chạy kênh thật, dải g1

- Bắt đầu: 2026-12-09 02:34:53, chạy 2 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/trace_p0.py /tmp/claude-0/s/300327426531/scratchpad/e2real-g1/trace.csv.gz
```

**Kết quả**

```text
618023 rows

bs: 4240.2 s to 22339.9 s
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

lora: 3636.0 s to 22467.9 s
  rx                         21425
  tx                          4866
  rx_lost                     1260
  timeout                      774
  budget_wait                  602
  deliver                      271
  ack_skip                     103
  parent                        21
  series_wait                    8

mesh: 3636.1 s to 22468.8 s
  hop_tx                     19549
  rx                         16604
  mac_ok                     16199
  mac_fail                    3349
  deliver                      741
  send                         741
  dup_drop                     293

run: 665.0 s to 3636.0 s
  stage_start                    2
  stage_end                      1

up: 3636.1 s to 22468.8 s
  cell_reached                 253
  table_at_ch                  253
  table_tx                     253
  result_at_ch                  18
  result_at_seed                18

nodes with the most rows:
  lora   node   1428     3787
  lora   node   3048     3467
  lora   node     -1     2872
  lora   node   4642     2756
  lora   node   1546     2220
  lora   node    832     2218
  lora   node   1082     2164
  lora   node    734     1514
  lora   node   2119     1501
  lora   node   2648     1450
```
