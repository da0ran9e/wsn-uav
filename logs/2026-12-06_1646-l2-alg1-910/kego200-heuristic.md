# Thuật toán 1 (P0-DEV 9.10), bản heuristic, Kẻ Gỗ 200/km², seed 1, ngân sách 10 kJ, thêm tối đa 4 AI cell

- Bắt đầu: 2026-12-06 16:49:41, chạy 789 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 paper/j1/analysis/p0_aicells3.py /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/ai487 --version heuristic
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
{"map": "pl-kego-200-disc", "version": "heuristic", "ai": 10, "peak": 8.632, "reason": "budget met", "judge_calls": 102, "seconds": 788.2, "times": {"1": 0.01, "2": 0.41, "3": 8.81, "4": 542.91, "6": 235.79}}
[{"cells": 253, "source": "heuristic", "k": 7, "first": 7, "distinct_smallest": 191, "from_chains": 0, "lower_bound": 5, "bound_cells": [[3, -2], [2, -16], [21, -21], [17, -8], [14, -21]], "sizes": {"7": 201}, "seconds": 0.41}]
{"ai": 7, "what": "minimum", "peak": 13.408, "hot_ai": [9, -5], "hot_node": 1926, "lost_max": 33, "lost_mean": 20.86}
{"ai": 8, "what": "added", "peak": 13.6, "hot_ai": [3, -13], "hot_node": 355, "lost_max": 33, "lost_mean": 15.5}
{"ai": 9, "what": "added", "peak": 10.363, "hot_ai": [17, -16], "hot_node": 4010, "lost_max": 26, "lost_mean": 8.89}
{"ai": 10, "what": "added", "peak": 8.632, "hot_ai": [2, -11], "hot_node": 236, "lost_max": 22, "lost_mean": 4.9}
```
