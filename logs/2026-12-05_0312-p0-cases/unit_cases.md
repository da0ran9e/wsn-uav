# Trường hợp nhỏ dựng tay cho hai thuật toán

- Bắt đầu: 2026-12-05 03:56:52, chạy 1 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
python3 logs/2026-12-05_0312-p0-cases/unit_cases.py
```

**Kết quả**

```text
pass  cell of one node: it is the CL  
pass  two linked nodes: the stronger is the CL  
pass  two nodes without a usable link: split, CL by capability, nobody reaches the other  full=[False, False]
pass  line of three: the middle node is the only one near the middle, so it is CL despite lower capability  
pass  line of four, perfect links: every node gets every advertisement, no repair  sent=10
pass  line of four, the middle link never delivers: the halves cannot be repaired (a split cell)  
pass  three cells in a row, K = 2, candidates at both ends: two clusters of 2 and 1 cells  
pass  K = 3 with two candidate cells: two clusters only  clusters=2
pass  CGW graph in two pieces, one without a candidate: its cell stays out of every cluster  
pass  CGW graph in two pieces, each with a candidate, K = 1: each piece still gets its cluster  
pass  no candidate cell at all: no cluster, no error  
all pass
```
