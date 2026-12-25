# Complete Git history archive

This directory contains a complete Git bundle of the branch and tag refs fetched
before branch cleanup, plus a readable branch manifest and a deduplicated commit index.

## Current branch heads and latest build

The files `manifest.json`, `branches.tsv` and `commit-index.tsv` describe the archived 2026-12-20 snapshot. They are intentionally immutable historical records and do not update automatically when branches move.

For the live refs checked on 2026-12-25, see [`current-branch-heads.tsv`](current-branch-heads.tsv). The latest successful V9.2 CPU-software build is [Actions run 51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325), branch `test/meys-v9.2-cpu-software`, commit `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`; its AnyKernel3 artifact is `17859822303`. The user confirmed this exact build boots successfully on the target device; it is the current V9.2 working baseline.

The human-readable [full change ledger](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md) links the archived history, later main documentation updates, and current branch tips. Do not treat the archive bundle as containing post-2026-12-20 commits.

---

Reassemble and verify the bundle parts in lexical order:

```sh
cat repository-all-branches.bundle.part-* > repository-all-branches.bundle
sha256sum -c repository-all-branches.bundle.sha256
git bundle verify repository-all-branches.bundle
git clone --mirror repository-all-branches.bundle restored.git
```

The bundle preserves the original Git commit graph and file trees; the TSV index is
for browsing and is not a substitute for the bundle.


## MEYS V9.2 documentation

See [the consolidated V9.2 overview](../MEYS-V9.2/README.md), [change log](../MEYS-V9.2/CHANGELOG.md), [build configuration](../MEYS-V9.2/BUILD-CONFIG.md), and [experimental tracks](../MEYS-V9.2/EXPERIMENTAL-TRACKS.md).
