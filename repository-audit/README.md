# Repository audit index

This audit is anchored to the live repository state inspected on **2026-12-25**.

## Main branch inventory

- [Directory-by-directory inventory](directory-inventory.md): all 92 folders and their direct files/subfolders.
- [Complete main file index](main-file-index.tsv): all 418 tracked files with exact repository path, parent directory, byte size and Git blob SHA.

## Starting point and latest verified build

- First kernel-builder commit: `624aa5665b49b327f0b936492597dc759512dd90` (2026-11-02).
- Latest successful kernel CI: [run 51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325), branch `test/meys-v9.2-cpu-software`, commit `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.
- Flashable AnyKernel3 artifact: [17859822303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303); SHA-256 `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`.
- The CI run proves compile and package success, not device boot success.

## Branches inspected

- `main`: `2cf5c0787857e2258df9ec890a2c8ad8d1af0f30`
- `MEYS-6.18`: `7a07713a066ffdfdff2235a4cc1acbd2d33890cb`
- `MEYS-V9.0`: `ed68edda7029e1139325965581e3828fd7e2f612`
- `MEYS-V9.1`: `61befcfa5aa9f289ce2675a1fa2a87d5a90e19b6`
- `MEYS-V9.2`: `12e691034b8181a18268455bb13788c92c611387`
- `test/meys-v9.2-arm64-backports`: `dd336e89370a879b668b63fabd517bf625c8b69c`
- `test/meys-v9.2-cpu-effective`: `456bd30ef372b39b22a7b88b3f8cd3b9cf858002`
- `test/meys-v9.2-cpu-software`: `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`

## Change-history sources and limits

- [Full repository change ledger](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md) preserves the archived all-branch commit index and the previously recorded technical changes.
- [Git archive index](../commits/README.md) explains the 2026-12-20 archive snapshot (171 historical refs, 2,740 unique commits) and its relationship to the live refs.
- The archived commit-index.tsv is a point-in-time commit metadata index; it is not itself a per-file patch history.
- GitHub's compare endpoint caps the changed-file list at 300 files per comparison. Therefore any comparison that returns exactly 300 files is capped and cannot be called a complete file-diff inventory. The main branch comparison from the first builder commit returned 300 entries, so the remaining per-file history still needs individual commit-path extraction.
- Kernel-source branches contain tens of thousands of upstream files. Imported upstream files must be distinguished from changes authored for MEYS; they must not be described as user-authored MEYS changes just because they exist in the branch tree.
- No kernel source branch is merged by this audit. Historical archives remain untouched.


## Per-file change statistics

- [Main changed-file statistics](main-change-stats.md)
- [Raw changed-file TSV](main-changed-files.tsv)

