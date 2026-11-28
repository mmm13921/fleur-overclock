# MT6781 modem power-management compatibility

This folder archives the active DPMAIF syscore suspend/resume compatibility patch and its comparison notes.

The MDM candidate keeps the original DPMAIF hardware-state gate (PWRON/EXCEPTION), adds NULL safety to the syscore callbacks, and records the CCCI FSM state for diagnosis only. The FSM state is deliberately not a resume precondition because the modem HIF transport is required during HS1/HS2 startup and recovery.

The active build entry point is `scripts/apply_modem_pm_compat.py`; keep this archived copy synchronized with it. CI compilation and static audits do not prove that mobile radio recovery is fixed.
