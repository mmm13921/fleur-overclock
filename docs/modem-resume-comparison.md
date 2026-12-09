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


## MDM branch experiment — based on Meys V7 EAS

The `mdm` branch is derived from `meys-v7-eas` and keeps the existing Fleux V12 / MT6781 transport implementation. It does not transplant a whole CCCI/DPMAIF driver or alter modem firmware, RF calibration, clocks, regulators, device tree, or PMIC sequencing.

The experiment extends the existing lifecycle guard: DPMAIF syscore suspend now returns without touching the transport when the CCCI FSM is `GATED`, `WAITING_TO_STOP`, or `INVALID`. The existing NULL-safe DPMAIF suspend/resume and CLDMA resume checks remain. For other FSM states, the original per-HIF suspend/resume path and hardware-state checks remain in force.

**Evidence boundary:** the supplied radio log shows an AT command timeout (`AT+ERFTX=11`, 300000 ms), RILMUXD write failures (`ENODEV`), then a `muxreport` MD1 restart. The supplied file has no kernel log after its `KERNEL LOG` marker. Therefore this change is a targeted suspend/resume mitigation experiment, not a proven root-cause fix. CI can validate patch application and compilation only; prolonged screen-off/idle, wake, LTE data, calls, and airplane-mode recovery must be tested on the phone.


## MEYS V8.8 SEA noirq hook experiment

The separate branch `test/meys-v8.8-sea-noirq-hooks` adds the two strong platform callbacks present in Xiaomi's official `sea-t-oss` MT6781 source:
- `ccci_modem_suspend_noirq()` delegates to `dpmaif_suspend_noirq()`.
- `ccci_modem_resume_noirq()` delegates to `dpmaif_resume_noirq()`.

Fleux V12 already has the DPMAIF noirq implementations and declares them in `hif/ccci_hif_dpmaif.h`, but its `modem_sys1.c` supplies only weak no-op compatibility fallbacks. The SEA platform file includes the DPMAIF header and provides strong definitions that override those fallbacks. This experiment ports only that narrow hook wiring; it does not copy the SEA transport driver wholesale or alter modem firmware, RF, clocks, regulators, device tree, or PMIC sequencing.

The existing V8.8 DPMAIF/CLDMA FSM compatibility patch is retained unchanged. In particular, its active-MD1 DPMAIF syscore-suspend bypass remains in place so this build isolates the additional official noirq device-PM hook wiring. This is a diagnostic experiment, not a confirmed antenna-loss fix. A successful compile cannot prove radio recovery; device testing must include prolonged screen-off idle, wake, LTE data, calls, and airplane-mode cycling.
