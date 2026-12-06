# Thuật toán 1 (P0-DEV 9.10), bản solver, Kẻ Gỗ 200/km², seed 1, ngân sách 10 kJ, thêm tối đa 4 AI cell

- Bắt đầu: 2026-12-06 16:49:41, chạy 569 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/p0_aicells3.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/ai487 --version solver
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
{"map": "pl-kego-200-disc", "version": "solver", "ai": 9, "peak": 9.656, "reason": "budget met", "judge_calls": 88, "seconds": 568.4, "times": {"1": 0.0, "2": 0.56, "3": 7.6, "4": 517.62, "6": 42.47}}
[{"cells": 253, "heuristic": 7, "lp": 6.0, "lower_bound": 6, "milp_status": 0, "source": "MILP optimal", "k": 6, "covers": 8, "stop": "enough", "from_chains": 0, "seconds": 0.55, "disjoint_bound": 5, "bound_cells": [[3, -2], [2, -16], [21, -21], [17, -8], [14, -21]]}]
{"ai": 6, "what": "minimum", "peak": 16.2, "hot_ai": [15, -7], "hot_node": 3719, "lost_max": 50, "lost_mean": 24.83}
{"ai": 7, "what": "added", "peak": 14.219, "hot_ai": [8, -5], "hot_node": 1586, "lost_max": 44, "lost_mean": 17.43}
{"ai": 8, "what": "added", "peak": 13.735, "hot_ai": [3, -12], "hot_node": 380, "lost_max": 37, "lost_mean": 11.0}
{"ai": 9, "what": "added", "peak": 9.656, "hot_ai": [6, -14], "hot_node": 934, "lost_max": 18, "lost_mean": 5.0}
```
