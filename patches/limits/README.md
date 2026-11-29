# Scheduler limits patch

Scheduler-only sysctl limit and `-1` handling. Signed and unsigned integer values use type-matched handlers; `-1` maps to the maximum positive value for the backing type.

The custom handlers must follow Linux 4.19's `proc_handler` ABI (`void *buffer` is kernel memory). They copy that buffer with `kmalloc` + `memcpy`; they must never call `memdup_user_nul` or any other usercopy helper from inside the proc handler. The build audit checks this ABI to prevent a recurrence of the previous write failure.

Boolean, enum, WALT, uclamp, vendor threshold, and RT semantic bounds are preserved. VM and governor patches remain separate.
See [the specification](scheduler-vm-tunable-limits.md).
