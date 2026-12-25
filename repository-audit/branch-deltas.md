# Branch-by-branch change audit

**Audit date:** 2026-12-25  
**Starting point:** first kernel-builder commit `624aa5665b49b327f0b936492597dc759512dd90` (2026-11-02).  
**Current boot-confirmed V9.2 baseline:** [run 51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325), branch `test/meys-v9.2-cpu-software`, commit `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`. The user confirmed successful device boot on 2026-12-25.

## Live branch tips

| Branch | Current head | Interpretation |
|---|---|---|
| `main` | `a24f3c314be2c2d52ce29068074f88ac902a5ce9` | Repository docs, scripts, patch archives, workflows, research, history index, and consolidated MEYS V9.2 documentation. |
| `MEYS-6.18` | `7a07713a066ffdfdff2235a4cc1acbd2d33890cb` | Separate Linux 6.18 porting line; its large upstream kernel tree must be distinguished from MEYS-authored patches. |
| `MEYS-V9.0` | `ed68edda7029e1139325965581e3828fd7e2f612` | V9.0 source line. |
| `MEYS-V9.1` | `61befcfa5aa9f289ce2675a1fa2a87d5a90e19b6` | V9.1 EEVDF line. |
| `MEYS-V9.2` | `12e691034b8181a18268455bb13788c92c611387` | Separate scheduler/I/O Kconfig experiment. |
| `test/meys-v9.2-arm64-backports` | `dd336e89370a879b668b63fabd517bf625c8b69c` | ARM64 errata backport experiment; no boot confirmation recorded. |
| `test/meys-v9.2-cpu-effective` | `456bd30ef372b39b22a7b88b3f8cd3b9cf858002` | CPU-effective line plus G200-derived DC ZVA fallback; later head not boot-confirmed in the recorded evidence. |
| `test/meys-v9.2-cpu-software` | `d425e53f2998d3fc83bba5f05a060a5d5831ba5f` | Current boot-confirmed V9.2 CPU-software baseline. |

## Confirmed MEYS-specific deltas and touched paths

### Main repository line

The main branch now contains a consolidated `MEYS-V9.2/` documentation set: overview, detailed change log, build/configuration evidence, and separate experimental-track status. The boot-confirmed source remains on `test/meys-v9.2-cpu-software`; no full kernel-source branch was merged into main.

The comparison from the first kernel-builder commit to current `main` reports **525 commits**. GitHub's compare response returned its maximum **300 changed-file records** (22,672 additions and 91 deletions across those returned records); it is therefore capped and is not a complete file-diff export. The current main tree itself is fully indexed: **418 files in 92 directories**. See [directory inventory](directory-inventory.md) and [file/blob index](main-file-index.tsv).

Main's tracked content includes:
- `.github/workflows/`: build, test, archive, cleanup, and release workflows.
- `BPF/`: Android eBPF notes, patch, config, apply/check scripts.
- `Compiler/`: GlobalISel, IPSCCP, Machine Outliner, ThinLTO documentation.
- `Fleux 16 Patch/`: EEVDF backport patch.
- `RAM-OC/`: RAM and memory-overclock research/notes.
- `VSMT/`: architecture, integration, interfaces and validation.
- `patches/`: scheduler, WALT, HMP, EEVDF, filesystem, modem, capacity, tunable limits and OC patchers.
- `scripts/`: build, patch application, audits, runtime checks, AnyKernel installers.
- `knowledge/` and `docs/`: device, scheduler, modem, storage, build, and failure records.
- `archive/` and `branch-archive/`: historical snapshots; these are intentionally preserved rather than rewritten.
- `commits/`: historical Git bundle, branch manifest, commit index, and current branch-head snapshot.

### MEYS-V9.2 scheduler/Kconfig experiment

Files changed on this independent branch:
- `block/Kconfig.iosched`: legacy scheduler menu/choices reworked; NOOP is the legacy single-queue fallback; MQ deadline and Kyber are configured for blk-mq; old legacy CFQ/deadline/BFQ options were removed from this Kconfig.
- `arch/arm64/configs/fleur_defconfig`: enables `CONFIG_MQ_IOSCHED_DEADLINE=y`, `CONFIG_MQ_IOSCHED_KYBER=y`, and `CONFIG_IOSCHED_NOOP=y`.
This is a distinct experiment from the CPU-software branch's CFQ + MQ deadline configuration. Do not combine without auditing the block elevator implementation and runtime scheduler selection.

### ARM64 errata experiment

Branch `test/meys-v9.2-arm64-backports` changes:
- `.github/workflows/meys-v92-build.yml`: branch trigger.
- `arch/arm64/Kconfig`: proposed errata config symbols.
- `arch/arm64/configs/fleur_defconfig`: enables the proposed errata options.
- `arch/arm64/include/asm/tlbflush.h`: generalizes repeat-TLBI guards.
- `arch/arm64/kernel/cpu_errata.c`: adds MIDR matching entries.
- `docs/arm64-errata-backport.md`: records rationale and caveats.
These are experimental and not boot-confirmed. MIDR ranges and workaround applicability require upstream/vendor verification before merge.

### CPU-effective / G200-derived fallback

Branch `test/meys-v9.2-cpu-effective` adds a change to:
- `arch/arm64/lib/clear_page.S`: checks `DCZID_EL0.DZP`; keeps the `DC ZVA` fast path when allowed and uses pair stores when prohibited.
This is a correctness/compatibility fallback, not a measured FPS optimization. The user-confirmed boot of commit `164230d863b926a826efee162f9d80ee0286ee99` applies to that exact earlier V9.2 CPU-effective build, not automatically to this later head.

### CPU-software build

Branch `test/meys-v9.2-cpu-software` includes:
- `arch/arm64/configs/fleur_defconfig`: explicit LSE atomics and experiment-specific I/O defaults.
- `arch/arm64/lib/clear_page.S`: includes the DC ZVA prohibited fallback.
- `.github/workflows/meys-v92-build.yml`: branch trigger, clean build workflow, and configuration assertions.
Workflow assertions include LSE atomics, CFQ legacy default, MQ deadline, SUGOV_EXT, 8 CPUs and ThinLTO; the experiment also asserts WALT/HMP/HMP_PLUS/VSMT are disabled. The run [51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325) completed successfully and produced AnyKernel3 artifact [17859822303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303). It is not marked boot-confirmed.

### MEYS-6.18 porting line

The branch contains a very large Linux 6.18 kernel tree. A recursive Git tree response is marked truncated by GitHub; its full per-path diff must be reconstructed from branch commits/subtrees rather than inferred from the partial tree. Do not count upstream Linux source imports as user-authored MEYS changes. Keep this line isolated from the 4.19 V9.2 source unless a specific backport is audited and requested.

## Exact file-level change counts for the isolated V9.2 experiments

The following counts are from the branch comparisons previously recorded against the V9.2 CPU-effective baseline commit `164230d863b926a826efee162f9d80ee0286ee99`; they are not counts against the first-build commit.

| Experiment branch | Changed paths | Additions | Deletions | Files |
|---|---:|---:|---:|---|
| `MEYS-V9.2` scheduler/Kconfig | 2 | 19 | 71 | `arch/arm64/configs/fleur_defconfig` (+6); `block/Kconfig.iosched` (+13/-71) |
| `test/meys-v9.2-arm64-backports` | 6 | 93 | 3 | workflow (+1/-1), `arch/arm64/Kconfig` (+36), defconfig (+4), `tlbflush.h` (+2/-2), `cpu_errata.c` (+21), errata documentation (+29) |
| `test/meys-v9.2-cpu-effective` | 1 | 16 | 1 | `arch/arm64/lib/clear_page.S` |
| `test/meys-v9.2-cpu-software` | 3 | 23 | 2 | workflow (+4/-1), defconfig (+3), `clear_page.S` (+16/-1) |

The CPU-software branch's successful Actions run is [51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325). The exact ZIP is linked from the run artifact. The user confirmed this exact build boots on the target device.

## Audit completeness rules

1. The main branch's 418 files and 92 directories are listed exhaustively at the audited tree SHA.
2. The 2,740-commit archive index is a 2026-12-20 snapshot; newer live refs are separately listed above.
3. A compare result with 300 file records is capped. It must not be presented as a complete per-file patch inventory.
4. Every technical change must be linked to a commit and exact path before calling it verified. Imported upstream code, archived snapshots, experimental patches, CI-only edits, and boot-confirmed changes are different categories.
5. No kernel source was merged or modified by this audit. Only audit/documentation indexes were added to `main`.
