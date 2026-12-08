# N5: chọn AI cell bản bộ giải bằng C++ và HiGHS 1.12.0, so với p0_aicells3.py --version solver (ai487)

- Bắt đầu: 2026-12-08 11:10:46, chạy 481 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
/tmp/claude-0/s/300327426531/scratchpad/bin/p0-ai-check /tmp/claude-0/s/300327426531/scratchpad/forest/c467ch-s1 pl-kego-200-disc /tmp/claude-0/s/300327426531/scratchpad/n5/cells aicells && cmp /tmp/claude-0/s/300327426531/scratchpad/n5/cells/pl-kego-200-disc-aicells3-solver.csv /tmp/claude-0/s/300327426531/scratchpad/ai487/pl-kego-200-disc-aicells3-solver.csv && echo 'aicells3-solver.csv: giống từng byte'; python3 -c "
import json
a = json.load(open('/tmp/claude-0/s/300327426531/scratchpad/n5/cells/pl-kego-200-disc-aicells3-solver.json')); b = json.load(open('/tmp/claude-0/s/300327426531/scratchpad/ai487/pl-kego-200-disc-aicells3-solver.json'))
for o in (a, b):
    for k in ('seconds', 'times', 'scipy', 'highs'):
        o.pop(k, None)
    for p in o['per_piece']:
        p.pop('seconds', None)
print('json giống nhau, trừ thời gian chạy và tên bộ giải:', a == b)
print('khác ở:', [k for k in b if a.get(k) != b[k]])
"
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
{"map": "pl-kego-200-disc", "ai": 9, "judge_calls": 88}
aicells3-solver.csv: giống từng byte
json giống nhau, trừ thời gian chạy và tên bộ giải: True
khác ở: []
```
