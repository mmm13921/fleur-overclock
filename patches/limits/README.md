# Scheduler limits patch

Scheduler-only sysctl limit and `-1` handling. Signed and unsigned integer values use type-matched handlers; `-1` maps to the maximum positive value for the backing type. Boolean, enum, WALT, uclamp, vendor threshold, and RT semantic bounds are preserved. VM and governor patches remain separate.
See [the specification](scheduler-vm-tunable-limits.md).
