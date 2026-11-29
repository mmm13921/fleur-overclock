# Scheduler sysctl repair — 2026-11-30

## Scope
Scheduler parameters only. VM sysctl policy is not part of this repair; existing VM and governor patches remain separate and unchanged.

## Base
- Active base: successful MEYS V7 / Fleux V12 / MT6781 source build from workflow run `46300641289`.
- Experimental branch: `sched-minus-one`.
- Kernel label: `MEYS V7`.

## Root cause and repair
The EEVDF `sched_base_slice` backing variable is `unsigned int`, but its sysctl entry was using the signed `proc_dointvec_minmax` parser and had an artificial 100,000,000 ceiling. This prevented values above `INT_MAX` and prevented `-1` from being interpreted as the maximum.

The EEVDF patch now leaves base-slice bound setup to the scheduler limits layer. The active limits script uses type-specific handlers for signed int, unsigned int, and unsigned long scheduler controls. Writing `-1` maps to the maximum positive value for the backing type: `INT_MAX`, `UINT_MAX`, or `ULONG_MAX`. The lower bound is zero where supported.

Explicit unsigned-int controls include `sched_base_slice`, `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload`. Boolean, enum, percentage, WALT window, uclamp, vendor-threshold, and coupled RT controls retain semantic bounds. Custom scheduler handlers without a type-safe adapter fail the audit instead of being silently declared supported.

The active script `scripts/apply_tunable_limits.py` and archived patch-layer copy `patches/limits/apply_tunable_limits.py` are byte-for-byte identical on both `main` and `sched-minus-one`.

## Experimental build result
- Workflow: https://github.com/mmm13921/fleur-overclock/actions/runs/46314976613
- Result: successful build, successful AnyKernel3 packaging, ZIP integrity check passed.
- Build commit: `2a238e6312193d3b4f807ace3aec2da3f0a34851`.
- Artifact: `MEYS-V7` (`MEYS-V7-AnyKernel3.zip`).
- Artifact size: 28,765,843 bytes.
- ZIP SHA-256: `1d4b08a152045b0f14f3f540df168d3e5f93f8fceceaf9e4e25f79ea02da00eb`.
- Scheduler limits audit: `result=PASS`; `sched_base_slice` reports unsigned parser, minimum 0, `-1 -> UINT_MAX`, ordinary values `0..UINT_MAX`.

## Runtime validation still required
CI proves patch application, compilation, packaging, and archive integrity. It does not prove device-side sysctl behavior or boot stability. On fleur, test `/proc/sys/kernel/sched_base_slice` with `0`, a value above `INT_MAX`, `4294967295`, and `-1`; confirm `-1` reads back as `4294967295`. Test other unsigned scheduler controls similarly. Do not promote this experimental build to the stable baseline until the device test passes.
