CPUIdle runtime controls (experimental)

The policy is enforced in the common cpuidle_select path after the active governor selects a state. This covers the MTK vendor governor, MTK menu, generic menu, ladder and other registered governors without replacing their own prediction algorithms.

1) sched_idle_exit_latency_us (microseconds; default -1; range -1..1000000): maximum allowed exit latency. -1 restores the PM QoS default; 0 permits only state 0; a positive value rejects states with greater declared exit latency.
2) sched_idle_max_state (state index; default 0; range 0..10): 0 leaves the governor unrestricted; a positive value caps the deepest state index.
3) sched_idle_min_residency_us (microseconds; default 0; range 0..1000000): 0 disables the extra guard; a positive value requires the predicted next-timer idle window to meet the threshold before any state above index 0 can be selected.

PM QoS remains aggregated with requests from other kernel clients. Global and per-CPU state-disable flags are respected. These controls constrain state selection; they do not physically accelerate silicon wakeup. Lower latency limits and shallower states can improve responsiveness at the cost of higher idle power. Confirm actual state names, latencies and usage counters on the target device before tuning. A successful build still requires runtime validation of wake latency, idle-state counters, temperature and power.
