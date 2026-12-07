> **وضعیت پروژه 2026-12-07:** مرجع وضعیت جاری [knowledge/current-state.md](../knowledge/current-state.md) است. این پوشه را با فهرست patchهای فعال build یکی فرض نکن؛ manifest و audit را ملاک قرار بده.

---

# Scripts

Active scripts used by build workflows and manual validation live here.

- `build_kernel.sh`: pinned-source kernel build pipeline and profile dispatch.
- `apply_*.py` / `apply_*.sh`: source patchers; each must be paired with the workflow/profile that invokes it.
- `audit_*.py`: static source, config, or image audits.
- `anykernel_*.sh`: AnyKernel3 packaging/install metadata.
- `*_runtime_check.sh`, `cpuset_v2.sh`: post-boot read-only checks/helpers.

VSMT currently has design documents only; no VSMT patcher, kernel implementation or build workflow is registered on main. Do not create or invoke a placeholder script as proof of implementation. Once source integration is ready, add a fail-fast patcher, matching audit and isolated experimental workflow together.

Historical or alternate patch snapshots are kept under `patches/`; do not assume every archived patch is active. Preserve parameter values unless a change is explicitly requested.
