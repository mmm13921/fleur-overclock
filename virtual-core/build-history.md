# Virtual Core Build and Commit History

## Code changes

- `0b7c7556b93eec007001e14ceda8a0d241776293` — `feat: make virtual scheduler lane count configurable`; added `sched_nr_cpu` with default 16 and independent `meys_vcore_enable`.
- `003343068ed155a0a58c7c326721ccf93deb5e56` — duplicate each physical CPU's `/proc/cpuinfo` record into two virtual IDs.
- `fe3dd3c418eca261293d88475f7c8ee11c7c0230` — correct structural audit for the cpuinfo replica loop.
- `153d27b09dc99d783f6d0f672ea4e28860dca38a` — mirror per-CPU `/proc/stat` rows as virtual pairs.
- `49bbcadb92796ec6fee8a645e0aa08c47e335668` — double virtual per-row busy accounting, capped at 100%.
- `f0c9229f13928a1877fd18a039e48df2594af15d` — move the patch helper definition before its first use so the `CONFIG_NR_CPUS=16` patch can run.

## Build evidence

- Build #335, [run 47677300372](https://github.com/mmm13921/fleur-overclock/actions/runs/47677300372): success; build/package/artifact steps succeeded. User reported that it booted. This run predates the later doubled-load and compile-mask patch revisions.
- Build #339, [run 47679645654](https://github.com/mmm13921/fleur-overclock/actions/runs/47679645654): commit `f0c9229f13928a1877fd18a039e48df2594af15d`; latest status checked 2026-12-06 was `in_progress` at `Build MEYS V7.7`. AnyKernel packaging had not started and no artifact existed at that check.

## Evidence rules

A successful workflow proves only the steps it actually completed. Keep source audit, compile, packaging, ZIP integrity, artifact upload, device boot and runtime behavior as separate fields. A build that is still in progress must not be called successful or flashable.
