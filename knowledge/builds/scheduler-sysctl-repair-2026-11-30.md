# Scheduler sysctl type and limit repair — 2026-11-30

## Objective
Repair the lost scheduler tunable limit layer and the EEVDF `sched_base_slice` control. Preserve the active MEYS V7 base (successful source run `46300641289`, Fleux V12 / MT6781) and keep unrelated filesystem, modem, HMP, WALT, and EEVDF changes intact.

## Root cause
The EEVDF patch declared `sysctl_sched_base_slice` as `unsigned int` but exposed it through `proc_dointvec_minmax` (signed parser) and imposed a 100,000,000 ceiling. This prevented values above `INT_MAX` and prevented the `-1` sentinel. The old limit patch also treated signed and unsigned scheduler data as if the handler alone reliably described the storage type, and could strip semantic bounds from Boolean/enum controls.

## Changes committed
- `eevdf/patches/0001-eevdf-core-618.py`: removed the signed/artificial base-slice bound declarations; the generated entry uses the unsigned parser and is normalized by the active limits layer.
- `scripts/apply_tunable_limits.py`: added type-specific `-1` wrappers for signed int, unsigned int, and unsigned long scheduler controls; `-1` maps to `INT_MAX`, `UINT_MAX`, or `ULONG_MAX` according to the handler/storage contract. The EEVDF base slice is explicitly unsigned and accepts `0..UINT_MAX`.
- Explicit unsigned targets: `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload`.
- Protected semantic controls: EEVDF Boolean feature switches and WALT bool/enum/percentage/window parameters, plus existing RT/enum controls.
- Unsupported custom numeric handlers now fail the patch audit rather than silently claiming `-1` support.
- Synchronized `patches/limits/apply_tunable_limits.py` with the active script and updated both limit specifications and README files.

## Build
- Build label: `MEYS V7`
- Build branch: `sched-minus-one`
- Latest code commit used by the build workflow: `3383b9560b1701c299f23bc4a0c697b37a4b08eb`
- Workflow run: https://github.com/mmm13921/fleur-overclock/actions/runs/46313606745
- At report creation: queued; compile, packaging, and artifact results pending.
- The previous successful artifact from run `46310480254` does not contain this repair and must not be used to validate the corrected behavior.

## Validation still required
1. Patch audit passes with all expected scheduler sysctl entries and no unsupported custom handler.
2. Kernel compilation succeeds.
3. AnyKernel3 ZIP passes archive integrity validation.
4. Device test: write/read `0`, a value above `INT_MAX`, `4294967295`, and `-1` to `/proc/sys/kernel/sched_base_slice`; verify `-1` reads back as `4294967295`. Test other unsigned scheduler controls similarly.
5. Boot and runtime stability remain unverified until the user tests the ZIP on fleur.

Do not promote this experimental build to the stable baseline without explicit device confirmation.
