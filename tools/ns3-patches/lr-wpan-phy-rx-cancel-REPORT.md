# LrWpanPhy stays in BUSY_RX with no packet when a TX_ON request that cancelled a reception is overridden by RX_ON

Technical report for `tools/ns3-patches/lr-wpan-phy-rx-cancel.patch`, written to be filed as an ns-3 issue (CLAUDE.md section 6,
chatlog item 451). Status: confirmed bug, patch applied in this repo's ns-3 trees, **not reported upstream yet** (filing needs the
user's approval). Logs: `logs/2026-11-30_1039-s0-ns3/` (discovery, ns-3.46 and 3.49 runs) and `logs/2026-12-02_1430-lrwpan-report/`
(minimal reproduction).

## Summary

`LrWpanPhy` can be left in `IEEE_802_15_4_PHY_BUSY_RX` with no packet being received, and then ignores every frame until it
transmits again. It happens when, during a reception:

1. `PlmeSetTRXStateRequest(TX_ON)` arrives: the PHY marks the current reception as cancelled (`m_currentRxPacket.second = true`,
   `m_isRxCanceled = true`), keeps `BUSY_RX` and schedules the change to `TX_ON` after the turnaround time (12 symbols, 192 us);
2. `PlmeSetTRXStateRequest(RX_ON)` arrives before the turnaround ends: the pending `TX_ON` event is cancelled, and since the PHY
   is in `BUSY_RX` the request is confirmed with `RX_ON` without any state change;
3. the cancelled frame ends: `EndRx` sees `m_isRxCanceled` and skips the change to `RX_ON`, assuming that the forced state change
   of step 1 already moved the PHY out of `BUSY_RX`. That change was undone in step 2, so the PHY stays in `BUSY_RX` with
   `m_currentRxPacket = {nullptr, true}`.

## Affected versions

ns-3.46 and ns-3.49 (latest release, 2026-10-06); `src/lr-wpan/model/lr-wpan-phy.cc` of master on 2026-11-30 is identical to
ns-3.49. Earlier releases not checked. The relevant code of `PlmeSetTRXStateRequest` and `EndRx` is the same in 3.46 and 3.49.

## Steps to reproduce

`tools/ns3-patches/lr-wpan-rx-cancel-repro.cc` (about 80 lines, ns-3.47 or later because of the RSSI argument of
`PdDataIndication`): two `LrWpanPhy` on a `SingleModelSpectrumChannel`, no MAC.

- t = 1 s: the sender transmits frame A (100 B, about 3.4 ms on air); the receiver goes to `BUSY_RX`.
- t = 1.001 s: `receiver->PlmeSetTRXStateRequest(IEEE_802_15_4_PHY_TX_ON)`.
- t = 1.0011 s (100 us later, before the 192 us turnaround ends): `receiver->PlmeSetTRXStateRequest(IEEE_802_15_4_PHY_RX_ON)`.
- t = 1.01 s: the sender transmits frame B. The program counts `PdDataIndication` calls after frame A and exits 0 if frame B was
  received.

Build in `scratch/` (`./ns3 run lr-wpan-rx-cancel-repro`) or against an installed tree, e.g.
`g++ -std=c++20 -O2 -DNS3_BUILD_PROFILE_OPTIMIZED -I build/include repro.cc -L build/lib -lns3.49-lr-wpan-optimized
-lns3.49-spectrum-optimized ... -lns3.49-core-optimized`.

## Expected and actual behaviour

Expected: frame A is dropped (the reception was terminated by the TX_ON request), the PHY is in `RX_ON` when frame A ends, and frame
B is received. Actual on ns-3.49: the PHY never leaves `BUSY_RX`, frame B is lost.

ns-3.49 release code:

```text
192 us  receiver PHY: TRX_OFF -> RX_ON
1000128 us  receiver PHY: RX_ON -> BUSY_RX
1001000 us  receiver MAC: PLME-SET-TRX-STATE.request(TX_ON)
1001100 us  receiver MAC: PLME-SET-TRX-STATE.request(RX_ON)
frames received after the cancelled one: 0 (expected 1)
0 us  receiver PHY: BUSY_RX -> TRX_OFF
exit 1
```

ns-3.49 with the proposed fix:

```text
192 us  receiver PHY: TRX_OFF -> RX_ON
1000128 us  receiver PHY: RX_ON -> BUSY_RX
1001000 us  receiver MAC: PLME-SET-TRX-STATE.request(TX_ON)
1001100 us  receiver MAC: PLME-SET-TRX-STATE.request(RX_ON)
1003392 us  receiver PHY: BUSY_RX -> RX_ON
1010128 us  receiver PHY: RX_ON -> BUSY_RX
1013392 us  receiver PHY: BUSY_RX -> RX_ON
1013392 us  receiver: frame of 100 B received
frames received after the cancelled one: 1 (expected 1)
exit 0
```

(The last state change at 0 us is printed while the simulator is destroyed.)

## Root cause

In `LrWpanPhy::PlmeSetTRXStateRequest`, the `TX_ON` branch for a PHY in `BUSY_RX` with a current packet sets
`m_currentRxPacket.second = true` and `m_isRxCanceled = true`, sets `m_trxStatePending = TX_ON` and schedules `EndSetTRXState`
after `aTurnaroundTime`. A later request for another state cancels `m_setTRXState` and resets `m_trxStatePending` to `IDLE`; for
`RX_ON` while `m_trxState == BUSY_RX`, it confirms `RX_ON` and returns. Nothing clears `m_isRxCanceled`. `LrWpanPhy::EndRx` then
runs, for a cancelled packet:

```cpp
if (!m_isRxCanceled)
{
    ChangeTrxState(IEEE_802_15_4_PHY_RX_ON);
}
else
{
    // The state of The PHY was already changed when the packet was canceled
    // due to a forced operation.
    m_isRxCanceled = false;
}
```

The comment holds when the forced change took place, but not when it was cancelled before the turnaround ended.

## Impact

The PHY stays in `BUSY_RX` with no packet until the MAC next asks for `TX_ON` (the `TX_ON` branch takes it out of `BUSY_RX`); a node
that only receives stays deaf. On ns-3.46 the first frame arriving at such a PHY goes through the busy branch of `StartRx`, and
`CheckInterference` dereferences the null current packet: the process crashes (SIGSEGV, stack `LrWpanPhy::CheckInterference` <-
`LrWpanPhy::StartRx` <- `SingleModelSpectrumChannel::StartRx`). On ns-3.49 the busy branch no longer crashes and frames are dropped
silently. In the simulation where we met it (one cluster of 80 hexagonal cells with 1,753 `LrWpanNetDevice`, default unslotted
CSMA-CA, dense unicast traffic), the MAC issued the TX_ON / RX_ON pair within 192 us about 4.3 s into the run; on ns-3.46 the run crashed, on ns-3.49
it finished 1 of 8 tasks in 900 s with 398,263 MAC transmission failures. We have not traced which MAC path issues the pair; the PHY
should end in the requested state whatever the order of the requests.

## Proposed fix

In `EndRx`, also leave `BUSY_RX` when the reception was cancelled but the PHY is still in `BUSY_RX` (the forced change was overridden),
and always clear the flag:

```diff
--- a/src/lr-wpan/model/lr-wpan-phy.cc
+++ b/src/lr-wpan/model/lr-wpan-phy.cc
@@ -606,16 +606,16 @@
             m_phyRxDropTrace(currentPacket);
             m_currentRxPacket = std::make_pair(nullptr, true);

-            if (!m_isRxCanceled)
+            if (!m_isRxCanceled || m_trxState == IEEE_802_15_4_PHY_BUSY_RX)
             {
                 ChangeTrxState(IEEE_802_15_4_PHY_RX_ON);
             }
-            else
-            {
-                // The state of The PHY was already changed when the packet was canceled
-                // due to a forced operation.
-                m_isRxCanceled = false;
-            }
+            // The state of The PHY was otherwise already changed when the packet was canceled due to a forced operation.
+            m_isRxCanceled = false;
         }
     }
 }
```

The cancelled frame is still dropped, as the TX_ON request asked. Other cases keep the old behaviour: without cancellation the PHY goes
to `RX_ON` as before, and after a completed forced change (`TX_ON`, `TRX_OFF`) the PHY is no longer in `BUSY_RX`, so the extra test is
false. An alternative would be to clear `m_isRxCanceled` and restore the reception when the pending `TX_ON` is cancelled in
`PlmeSetTRXStateRequest`, but the frame has already been marked as dropped there.

## Testing

- The minimal program above: frame B lost without the fix, received with it (ns-3.49; log `logs/2026-12-02_1430-lrwpan-report/repro.md`).
- The failing simulation: with the fix, 8 of 8 tasks done at 57.9 s on ns-3.46 and 57.7 s on ns-3.49 (`logs/2026-11-30_1039-s0-ns3/`).
- Regression in a simulation that never hit the bug (8 clusters, about 13,000 nodes, ns-3.46): 110 output files byte-identical with and
  without the fix, so the fix does not change normal runs.
- Not yet run: the lr-wpan test suite of ns-3 (`./test.py -s lr-wpan-*`), to do before a merge request.

## Environment

Ubuntu container, gcc 13.3, cmake 3.28, ns-3 optimized builds (`./ns3 configure -d optimized`), release tarballs ns-3.46 and ns-3.49 from
GitLab.
