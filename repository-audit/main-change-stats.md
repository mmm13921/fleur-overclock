# Main branch changed-file statistics since first kernel build

- Base: `624aa5665b49b327f0b936492597dc759512dd90` (2026-11-02).
- Head: `2cf5c0787857e2258df9ec890a2c8ad8d1af0f30` (main snapshot inspected).
- Compare status: `ahead`; ahead 525; behind 0; commits 525.
- GitHub compare returned 300 file records, which is the endpoint's 300-file cap. Across returned records: 22672 additions, 91 deletions.
- The full file-level statistics returned by GitHub are preserved in [`main-changed-files.tsv`](main-changed-files.tsv).
- This is not a complete changed-file set: the compare API caps the list at 300, while the current tree contains 418 files. The other paths remain indexed in [`main-file-index.tsv`](main-file-index.tsv), but are not assigned fabricated diff counts.
- This comparison includes repository additions such as workflows, scripts, patch archives, docs and audit files. It does not imply that all those paths are kernel-source changes.
