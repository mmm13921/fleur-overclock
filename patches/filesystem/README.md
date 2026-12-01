> **وضعیت پروژه 2026-12-02:** نامزد MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README درباره آرشیو/حوزه patch است؛ وجود patch در آرشیو به معنی اعمال آن در build جاری نیست. مرجع جامع: [knowledge/current-state.md](../../knowledge/current-state.md).

---

# Filesystem, F2FS and Project ID compatibility

This folder archives the filesystem/mount backport and F2FS Project ID compatibility patch series, together with the related active patch applicators.

## Scope
- Official Fleur 4.19.191 filesystem/mount compatibility backport.
- F2FS inode Project ID metadata compatibility.
- FUSE passthrough/coherency compatibility helper.

Project ID metadata compatibility is not equivalent to project-quota enforcement. Do not enable on-disk quota features or reformat userdata based solely on these patches.

The older numbered patch archive remains under `patches/apply/`. Active build scripts remain under `scripts/`; keep both archive copies synchronized.
