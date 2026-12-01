> **وضعیت پروژه 2026-12-02:** نامزد جاری MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ کامپایل هنوز تأیید نهایی نشده و artifact/boot موجود نیست. این پوشه را با فهرست patchهای فعال build یکی فرض نکن؛ manifest و audit را ملاک قرار بده. مرجع: [knowledge/current-state.md](../knowledge/current-state.md).

---

# Scripts

Active scripts used by build workflows and manual validation live here.

- `build_kernel.sh`: pinned-source kernel build pipeline and profile dispatch.
- `apply_*.py` / `apply_*.sh`: source patchers; each must be paired with the workflow/profile that invokes it.
- `audit_*.py`: static source, config, or image audits.
- `anykernel_*.sh`: AnyKernel3 packaging/install metadata.
- `*_runtime_check.sh`, `cpuset_v2.sh`: post-boot read-only checks/helpers.

Historical or alternate patch snapshots are kept under `patches/`; do not assume every archived patch is active. Preserve parameter values unless a change is explicitly requested.
