# Scheduler and VM tunable limits

This directory stores the active scheduler/VM limit patch and its specification. Keep `apply_tunable_limits.py` identical to `scripts/apply_tunable_limits.py`. Signed and unsigned scheduler values use separate type-aware handlers; `-1` maps to the maximum positive value for the backing type. Semantic Boolean, enum, percentage, WALT window, and RT bounds are preserved. See [the full specification](scheduler-vm-tunable-limits.md).
