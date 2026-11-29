# MT6781 modem power-management compatibility

This folder archives the active modem resume compatibility patch and its comparison notes.

The patch adapts the Fleur 4.14 CCCI lifecycle guard to the Fleux V12 / Linux 4.19 per-transport syscore architecture:
- DPMAIF and CLDMA skip resume only for `GATED`, `WAITING_TO_STOP`, and `INVALID`.
- HS1/HS2 handshake and recovery states remain eligible; no `READY`-only gate is used.
- Original DPMAIF and CLDMA hardware-state gates and restore bodies are retained.
- NULL checks are added at the syscore/resume boundaries.
- No duplicate generic HIF resume callback or broad 4.14 transport port is introduced.

The active build entry point is `scripts/apply_modem_pm_compat.py`; keep this archived copy synchronized. CI compile and static audits do not prove radio recovery.
