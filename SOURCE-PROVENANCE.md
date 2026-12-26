# MEYS Source Provenance and Attribution

This document distinguishes MEYS-authored project material from inherited kernel source and other third-party components. It is an attribution and engineering record; it does not claim ownership of code authored by others.

## Project identity

- Project: MEYS Kernel
- Project maintainer identity: `meysamd51`
- Repository: https://github.com/mmm13921/fleur-overclock
- Primary device target: Redmi Note 11S 4G (`fleur`), MediaTek MT6781

## MEYS-maintained material

The MEYS project maintains its own project documentation, build and test automation, configuration work, experiment records, integration changes, and original code or patches authored specifically for MEYS. Copyright in each original contribution belongs to its actual author or rights holder. Where the project owner authored the material and controls the relevant rights, the following notice may be used for that material only:

`Copyright (c) 2026 meysamd51 — MEYS project`

Do not apply this notice to imported files, copied upstream code, vendor code, generated material, or contributions whose rights are held by someone else.

## Kernel source origin

The MEYS 4.19 kernel development history includes an imported Fleux kernel source baseline. The upstream project repository recorded in the existing build and source integration is:

- Upstream project: Fleux
- Source repository: https://gitlab.com/daliboss/fleux
- Imported baseline documented by the V9.x branch documentation: Fleux V15

The source integration and build tooling have historically retrieved source from that upstream location. Therefore, the upstream identity and source URL are retained here for provenance and must not be removed merely to change project branding.

The exact imported commit and per-file origin must be taken from the relevant branch history and source manifests. This document does not assert that every file in every branch originated from that one repository.

## Other third-party source

Depending on branch and kernel generation, the repository may also include or derive from Linux kernel, Android Common Kernel, MediaTek, Xiaomi, device-tree, firmware-interface, and other third-party materials. Each component remains subject to its own original authorship, license, copyright notices, and redistribution requirements. Verify the relevant source revision and license at the file or component level.

## Attribution and licensing rules

- Preserve all existing copyright notices, SPDX identifiers, license texts, `CREDITS`, `COPYING`, and `LICENSES` content.
- Preserve legally required attribution and notices from upstream and third-party components.
- Clearly identify MEYS-authored modifications without claiming authorship of the underlying inherited code.
- Keep source URLs, imported revisions, and patch origins traceable in commits and build manifests.
- Do not infer copyright ownership from repository administration, Git author metadata, branding, or a maintainer account.
- Any transfer of third-party rights or relicensing requires valid authorization from the relevant rights holder.

## Scope

This record identifies project ownership boundaries and known source origins. It is not a copyright assignment, a transfer of third-party rights, or a declaration of exclusive ownership over the complete kernel tree.
