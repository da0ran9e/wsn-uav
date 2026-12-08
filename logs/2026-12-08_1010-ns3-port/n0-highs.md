# N0: dựng HiGHS 1.12.0 (bộ giải MILP của scipy 1.17.1)

- Bắt đầu: 2026-12-08 10:10:59, chạy 171 s, mã thoát 0
- Thư mục: `/home/user/wsn-uav`

**Lệnh**

```bash
cd /tmp/claude-0/s/300327426531/scratchpad/ext && rm -rf HiGHS && git clone -q --depth 1 --branch v1.12.0 https://github.com/ERGO-Code/HiGHS HiGHS && cmake -S HiGHS -B HiGHS/build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DFAST_BUILD=ON -DCMAKE_INSTALL_PREFIX=/home/user/highs > /dev/null && cmake --build HiGHS/build -j 2 2>&1 | tail -2 && cmake --install HiGHS/build | tail -2 && ls /home/user/highs/lib*
```

**Kết quả**

```text
Note: switching to '755a8e027a99a8d4ecf153a8dde4b2a767cdf384'.

You are in 'detached HEAD' state. You can look around, make experimental
changes and commit them, and you can discard any commits you make in this
state without impacting any branches by switching back to a branch.

If you want to create a new branch to retain commits you create, you may
do so (now or later) by using -c with the switch command. Example:

  git switch -c <new-branch-name>

Or undo this operation with:

  git switch -

Turn off this advice by setting config variable advice.detachedHead to false

/tmp/claude-0/s/300327426531/scratchpad/ext/HiGHS/examples/call_highs_from_c_minimal.c
[100%] Linking CXX executable ../bin/highs
[100%] Built target highs-bin
-- Installing: /home/user/highs/bin/highs
-- Set non-toolchain portion of runtime path of "/home/user/highs/bin/highs" to "$ORIGIN:$ORIGIN/../lib"
cmake
libhighs.so
libhighs.so.1
libhighs.so.1.12.0
pkgconfig
```
