# Scheduler and VM tunable limits

This directory stores the active scheduler/VM limit patch and its specification. Keep `apply_tunable_limits.py` identical to `scripts/apply_tunable_limits.py`. The EEVDF base-slice control is unsigned and has explicit `-1 -> UINT_MAX` handling. Semantic Boolean, enum, and RT bounds are preserved. See [the full specification](scheduler-vm-tunable-limits.md).
