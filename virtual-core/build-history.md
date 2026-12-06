# Virtual Core Build and Commit History

## Experimental branch

Branch: cpu16-v77, based on MEYS V7.7. The stable kernel source and release artifacts are separate from this experiment.

- 4db7c6b451fbcd3fac23a60c1c9e6a8af84ef297 — fixed Linux 4.19 sysctl min/max definitions after unsupported SYSCTL_ZERO/ONE macros caused a failure.
- Build #17, run 47698685289: workflow completed and produced AnyKernel3 artifact MEYS-V7.7-CPU16-AnyKernel3. This proves compile/package success, not runtime correctness.
- af2332c853e98b28176c94c7632611cc95f6d48d — attempted to connect sched_nr_cpu to fair load balancing. Build #18 run 47701826976 failed in the patcher because the expected fair.c anchor did not match; kernel compilation did not start and no ZIP was produced.
- 9843f85a7c7f9ff890479b306462bc1ad7496d70 — removed the unverified fair.c hook. This revision requires a fresh workflow run and artifact verification.

## Evidence rules

Track patcher/audit, kernel compile, AnyKernel3 packaging, ZIP integrity, artifact upload, device boot and runtime behavior separately. A successful workflow does not prove correct behavior on the phone.
