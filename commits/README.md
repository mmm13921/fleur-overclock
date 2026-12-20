# Complete Git history archive

This directory contains a complete Git bundle of the branch and tag refs fetched
before branch cleanup, plus a readable branch manifest and a deduplicated commit index.

Reassemble and verify the bundle parts in lexical order:

```sh
cat repository-all-branches.bundle.part-* > repository-all-branches.bundle
sha256sum -c repository-all-branches.bundle.sha256
git bundle verify repository-all-branches.bundle
git clone --mirror repository-all-branches.bundle restored.git
```

The bundle preserves the original Git commit graph and file trees; the TSV index is
for browsing and is not a substitute for the bundle.
