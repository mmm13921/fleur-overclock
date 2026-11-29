# Scheduler sysctl type and limit repair — 2026-11-30

## Objective
Repair the lost scheduler tunable limit layer and the EEVDF `sched_base_slice` control. Preserve the active MEYS V7 base (successful source run `46300641289`, Fleux V12 / MT6781) and keep unrelated filesystem, modem, HMP, WALT, and EEVDF changes intact.

## Root cause
The EEVDF patch declared `sysctl_sched_base_slice` as `unsigned int` but exposed it through `proc_dointvec_minmax` (signed parser) and imposed a 100,000,000 ceiling. This prevented values above `INT_MAX` and prevented the `-1` sentinel. The old limit patch also treated signed and unsigned scheduler data as if the handler alone reliably described the storage type, and could strip semantic bounds from Boolean/enum controls.

## Changes committed to main
- `scripts/apply_tunable_limits.py` and `patches/limits/apply_tunable_limits.py` are byte-for-byte synchronized.
- `eevdf/patches/0001-eevdf-core-618.py`: removed signed/artificial base-slice bound declarations; the generated entry uses the unsigned parser and is normalized by the active limits layer.
- Type-specific wrappers cover signed int, unsigned int, and unsigned long scheduler controls; `-1` maps to `INT_MAX`, `UINT_MAX`, or `ULONG_MAX` according to the handler/storage contract. The EEVDF base slice is explicitly unsigned and accepts `0..UINT_MAX`.
- Explicit unsigned targets: `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload`.
- Protected semantic controls: EEVDF Boolean feature switches; WALT bool/enum/percentage/window parameters; uclamp, HMP threshold arrays, vendor Boolean controls, and coupled RT controls.
- Unsupported custom numeric handlers fail the patch audit instead of being silently reported as unbounded.
- Updated `patches/limits/`, `docs/scheduler-vm-tunable-limits.md`, and the knowledge-base report/index.

## Experimental build result
- Build label: `MEYS V7`
- Build branch: `sched-minus-one`
- Build commit: `2a238e6312193d3b4f807ace3aec2da3f0a34851`
- Workflow run: https://github.com/mmm13921/fleur-overclock/actions/runs/46314976613
- Result: **success** — scheduler patch audit PASS, all other patch audits PASS, kernel compile PASS, AnyKernel3 packaging PASS, ZIP integrity test PASS.
- Scheduler audit explicitly confirms:
  - `sched_base_slice`: unsigned parser, minimum 0, `-1 -> UINT_MAX`, ordinary input `0..UINT_MAX`.
  - `sched_nr_migrate`, `sched_migration_cost_ns`, `sched_walt_cpu_high_irqload`: unsigned input and `-1 -> UINT_MAX`.
  - No unsupported custom scheduler handlers remain in the patch scope.
- Artifact: `MEYS-V7`, 28,765,843 bytes. Flashable ZIP: `MEYS-V7-AnyKernel3.zip`, 15,886,284 bytes.
- ZIP SHA-256: `1d4b08a152045b0f14f3f540df168d3e5f93f8fceceaf9e4e25f79ea02da00eb`.

## Device validation
Build and packaging are verified, but device runtime behavior and boot are not yet user-confirmed. After flashing, test ordinary values and a value above `INT_MAX` first. `UINT_MAX` / `-1` on `sched_base_slice` is an extreme timeslice value and may make the device unresponsive; only test briefly and restore the normal value `700000` immediately. Do not promote this experimental build to the stable baseline without explicit device confirmation.
