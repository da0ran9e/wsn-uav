# Kiểm giả định của p0_ai.py trên cấu trúc cell mới: đồ thị cell, số chặng và ETX trong cell, vai CH

- Bắt đầu: 2026-12-04 16:00:47, chạy 19 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-04_1558-ai-review/ai_check.py /tmp/claude-0/-home-user-wsn-uav/98443ff4-47f6-50e4-8347-73e324c4e08a/scratchpad/forest
```

**Kết quả**

```text
map            R    pairs noCGW weak | H5 global: AI uncovered_on_CGW_graph maxhop | cluster: AI uncovered | transit hops mean/p90, ETX | src->CGW hops, ETX | CGW->CL hops, ETX | CGW link ETX | m/cell-hop | AI∩CH global/cluster  CH cells
kego-816     105  2400    0    3 |  19    0    5 |  29    0 |  1.13/  2 etx 1.39   1.02 etx 1.21   1.01 etx 1.16  gw etx 1.00     182 |  1/ 2  13
algo-816     105  2440    0    0 |  18    0    5 |  28    0 |  1.13/  2 etx 1.38   1.02 etx 1.21   1.01 etx 1.17  gw etx 1.00     182 |  0/ 3  13
baus-816     105  2498    0    0 |  15    0    5 |  22    0 |  1.13/  2 etx 1.39   1.02 etx 1.22   1.01 etx 1.17  gw etx 1.00     182 |  0/ 4  13
kego-400     140  1307    0    9 |  12    0    5 |  17    0 |  1.30/  2 etx 1.62   1.13 etx 1.39   1.06 etx 1.29  gw etx 1.01     242 |  0/ 4  13
algo-400     140  1344    0    4 |  10    0    5 |  19    0 |  1.30/  2 etx 1.63   1.12 etx 1.39   1.06 etx 1.30  gw etx 1.01     242 |  0/ 2  13
baus-400     140  1381    0    0 |   9    0    5 |  16    0 |  1.30/  2 etx 1.63   1.13 etx 1.40   1.06 etx 1.29  gw etx 1.01     242 |  0/ 7  13
kego-200     200   642    4   20 |   6    0    5 |  13    0 |  1.53/  2 etx 2.01   1.33 etx 1.72   1.21 etx 1.56  gw etx 1.04     346 |  0/ 9  13
algo-200     200   643    1    5 |   7    0    5 |  13    0 |  1.54/  2 etx 2.01   1.33 etx 1.71   1.20 etx 1.55  gw etx 1.03     346 |  1/12  13
baus-200     200   655    0    1 |   5    0    5 |  13    0 |  1.53/  2 etx 1.99   1.33 etx 1.72   1.22 etx 1.57  gw etx 1.03     346 |  2/11  13
kego-100     285   317   13   54 |   3    1    6 |  15    0 |  1.79/  2 etx 2.59   1.57 etx 2.19   1.48 etx 1.99  gw etx 1.08     494 |  0/12  15
algo-100     285   297    3   41 |   4    7    8 |  14    0 |  1.82/  3 etx 2.60   1.57 etx 2.19   1.50 etx 2.03  gw etx 1.08     494 |  0/10  14
baus-100     285   307    0   30 |   3    0    5 |  14    0 |  1.82/  3 etx 2.59   1.58 etx 2.21   1.51 etx 2.04  gw etx 1.07     494 |  0/11  14
```
