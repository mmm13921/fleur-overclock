# MEYS 6.18 — ACK source import

- Android kernel manifest commit: 46a1a5274ff0b40419952c861a8958bba5f28cfc
- ACK common commit: af886cd3b23be3b19c732d788e40124fb196c29d
- Target: Linux 6.18 / Android 17+

The repository root now tracks the ACK common kernel source.
MT6781 device-specific drivers and device tree are not yet claimed as ported.
They must be integrated directly into the ACK source tree in subsequent commits.
No build-time source patching is permitted.
