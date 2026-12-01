> **وضعیت پروژه 2026-12-02:** نامزد MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README درباره آرشیو/حوزه patch است؛ وجود patch در آرشیو به معنی اعمال آن در build جاری نیست. مرجع جامع: [knowledge/current-state.md](../../knowledge/current-state.md).

---

# Conservative CPUFreq governor and DBS sampling

This folder contains the conservative-governor audit/documentation and the DBS sampling-rate patch script.

The conservative governor itself is provided by the Fleux kernel source/configuration; this archive does not claim a new governor implementation. The DBS sampling-rate change is a separate patch and must only be treated as active when a build workflow explicitly applies it.

See `conservative-governor.md` for configuration and runtime validation notes. Active scripts/docs remain under `scripts/` and `docs/`.
