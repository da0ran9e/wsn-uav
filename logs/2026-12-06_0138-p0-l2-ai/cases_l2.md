# Các trường hợp của ba thuật toán layer 2

- Bắt đầu: 2026-12-06 02:50:11, chạy 978 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-06_0138-p0-l2-ai/cases_l2.py /tmp/claude-0/s/300327426531/scratchpad/forest logs/2026-12-06_0138-p0-l2-ai/cases_l2.json
```

**Kết quả**

```text
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
HighsMipSolverData::transformNewIntegerFeasibleSolution tmpSolver.run();
FAILED {'map': 'pl-bausau-816-disc', 'kind': 'H', 'case': 'H = 3', 'cells': 886, 'devices': 20711, 'H': 3, 'graph_pieces': 1, 'ok': False, 'error': 'timeout'}
{'H': '35/36 pass', 'cut': '108/108 pass', 'skew': '36/36 pass', 'unit': '10/10 pass'}
slowest: (95.6, 'pl-kego-816-disc', 'H = 8')
one cell | AI 1 fewest 1 max/mean load 20 20.0 s 0.0
line of 40 | AI 4 fewest 4 max/mean load 200 200.0 s 0.2
disc of 127 | AI 3 fewest 3 max/mean load 860 846.7 s 1.2
disc of 127, one cell with 2000 devices | AI 3 fewest 3 max/mean load 2380 1506.7 s 1.0
disc of 127, H = 20 | AI 1 fewest 1 max/mean load 2540 2540.0 s 3.3
ring around a lake | AI 5 fewest 5 max/mean load 720 720.0 s 1.3
two pieces | AI 2 fewest 2 max/mean load 1220 1220.0 s 0.4
disc cut by a wall with one gap | AI 3 fewest 3 max/mean load 860 846.7 s 1.2
star of six arms of 11 | AI 7 fewest 7 max/mean load 200 191.4 s 1.5
disc of 127, H = 1 | AI 22 fewest 22 max/mean load 140 115.5 s 6.5
```
