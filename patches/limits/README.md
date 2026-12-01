> **وضعیت پروژه 2026-12-02:** نامزد MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README درباره آرشیو/حوزه patch است؛ وجود patch در آرشیو به معنی اعمال آن در build جاری نیست. مرجع جامع: [knowledge/current-state.md](../../knowledge/current-state.md).

---

# Scheduler limits patch

Scheduler-only sysctl limit and `-1` handling. Signed and unsigned integer values use type-matched handlers; `-1` maps to the maximum positive value for the backing type.

The custom handlers must follow Linux 4.19's `proc_handler` ABI (`void *buffer` is kernel memory). They copy that buffer with `kmalloc` + `memcpy`; they must never call `memdup_user_nul` or any other usercopy helper from inside the proc handler. The build audit checks this ABI to prevent a recurrence of the previous write failure.

Boolean, enum, WALT, uclamp, vendor threshold, and RT semantic bounds are preserved. VM and governor patches remain separate.
See [the specification](scheduler-vm-tunable-limits.md).
