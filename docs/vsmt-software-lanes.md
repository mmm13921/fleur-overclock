# MEYS V7.9 — Software VSMT lanes

## Scope

V7.9 extends the V7.8 software-lane policy into the real Linux 4.19 scheduler-domain hierarchy and FAIR load-balancing path. It does not create hardware SMT or extra execution resources.

## Runtime controls

- `/proc/sys/kernel/sched_vsmt_enable`: 0 = off (default); 1 = basic software lane placement; 2 = paired software-lane placement with Domain2 lane-aware balancing.
- `/proc/sys/kernel/sched_vsmt_ratio`: default 2; accepted range 2–128.
- Ratio 2 maps each pair of lane IDs to one physical CPU for preference calculations. All execution remains on the eight physical CPUs.

## Scheduler and load balancing

- FAIR wakeup placement retains the V7.8 lane tie-break behavior.
- EEVDF keeps vruntime as its primary key; lane identity only breaks exact vruntime ties.
- The scheduler topology has three levels: domain0 physical CPU pairs, domain1 firmware capacity cluster, and domain2 full-system VSMT balancing.
- In mode 2, Domain2's FAIR detach path prefers tasks whose lane maps into the destination physical cluster. The scan is bounded; normal task detachment remains the fallback.
- Affinity, task state, cache-hot protection, throttling, HMP/EAS, capacity, WALT accounting and physical runqueues remain authoritative.

## Limits

Software lanes are scheduling tags. They cannot run two tasks simultaneously on one physical core and are not reported as Linux logical CPUs. Domain0's pair groups contain two independent physical CPUs; they do not represent hardware SMT siblings.

## Validation

The build emits `vsmt-audit.txt` with source-integration checks. Device validation must separately confirm that domain0/domain1/domain2 appear with the expected CPU spans and that mode 2 changes task migration preference without breaking normal fallback balancing.
