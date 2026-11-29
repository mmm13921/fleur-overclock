# MT6781 modem suspend/resume comparison

## Revisions compared

- Target: `daliboss/fleux`, ref `v12`, pinned source commit `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9` (Linux 4.19.325).
- 4.19 reference: `MiCode/Xiaomi_Kernel_OpenSource`, ref `sea-t-oss` (Redmi Note 12S, Linux 4.19.191).
- 4.14 reference: `MiCode/Xiaomi_Kernel_OpenSource`, ref `fleur-s-oss` (Fleur, Linux 4.14.186).

The MT6781 platform implementation is carried under `drivers/misc/mediatek/eccci/mt6785`; that directory name does not mean this target is MT6785. The 4.14 branch is an older platform baseline, not a drop-in source for the 4.19.325 target.

## Key architectural difference

Fleur 4.14 routes modem system suspend/resume through `ccci_modem_syssuspend()` and `ccci_modem_sysresume()`. Its platform resume calls `ccci_modem_restore_reg()`, which reads the CCCI FSM and returns early only for `GATED`, `WAITING_TO_STOP`, or `INVALID`. Otherwise it restores CLDMA state (where implemented) and calls `ccci_hif_resume()`. This intentionally does not require `READY`, so HS1/HS2 handshake and recovery states are not blocked.

Fleux V12 / Linux 4.19 has a different ownership model:
- `ccci_hif_suspend()` and `ccci_hif_resume()` are empty in the generic HIF dispatcher.
- DPMAIF registers its own `syscore_ops` in `ccci_hif_dpmaif.c`.
- CLDMA registers its own `syscore_ops` and delegates to `cldma_plat_suspend()/cldma_plat_resume()`.
- `ccci_modem_plt_resume()` in the MT6781 platform file is diagnostic-only; adding a generic `ccci_hif_resume()` call there would not restore the 4.19 transports and risks duplicate restoration if HIF ownership changes.

Therefore the 4.14 lifecycle rule is adapted at each 4.19 transport's existing resume callback. The patch does not transplant the old generic callback architecture or replace transport implementations.

## Implemented MDM behavior

Both DPMAIF and CLDMA resume callbacks now:
1. Check their controller pointer before dereferencing it.
2. Read and log the CCCI FSM state.
3. Skip restoration only for `GATED`, `WAITING_TO_STOP`, and `INVALID`, matching the 4.14 lifecycle guard.
4. Allow all other FSM states, including HS1/HS2 startup and modem recovery; there is no `READY`-only gate.
5. Preserve each transport's original hardware-state condition: DPMAIF requires `PWRON` or `EXCEPTION`; CLDMA requires `HIF_CLDMA_STATE_PWRON`.
6. Keep the existing DPMAIF and CLDMA per-HIF syscore callback ownership and restore bodies. No duplicate generic HIF resume call is added.

The DPMAIF syscore suspend callback also checks `dpmaif_ctrl` before reading its fields. CLDMA's resume callback checks `cldma_ctrl` before reading its state. The patcher statically verifies the three FSM exclusions, the hardware-state gates, and both NULL guards. Its FSM regex uses single regex escapes so the audit actually detects the intended C conditions.

## What is deliberately not ported

No whole 4.14 CCCI directory, modem power sequence, RF calibration, modem firmware, device tree, PMIC rails, secure-monitor calls, or clock-provider code is copied. Those paths are coupled to kernel version, platform data, and device-tree contracts. The 4.19 transport restore implementations remain authoritative.

## Validation boundary

CI can establish patch application, source-level invariants, kernel compilation, and AnyKernel3 archive integrity. It cannot prove radio recovery or confirm the cause of the observed RIL-daemon exit. Device validation must include long screen-off/idle periods, wake, calls, mobile data, airplane-mode cycling, and log capture from radio logcat plus CCCI/DPMAIF/CLDMA/CCIF kernel messages. Keep a known-good boot image available.
