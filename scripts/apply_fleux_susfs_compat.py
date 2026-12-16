#!/usr/bin/env python3
"""Gate FleuxSU SUSFS extensions that are absent from the pinned Fleux V13 kernel side."""
from pathlib import Path
import re
import sys


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count == 1:
        return text.replace(old, new, 1)
    if count == 0 and new in text:
        return text
    raise SystemExit(f"SUSFS compatibility: expected one {label} anchor, found {count}")


def has_function(source: str, name: str) -> bool:
    pattern = rf"(?m)^\s*(?:int|void|bool)\s+{re.escape(name)}\s*\("
    return re.search(pattern, source) is not None


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: apply_fleux_susfs_compat.py SOURCE_DIR REPORT_PATH")

    src = Path(sys.argv[1]).resolve()
    report = Path(sys.argv[2]).resolve()
    fs_source = src / "fs/susfs.c"
    fs_header = src / "include/linux/susfs.h"
    ksu_root = src / "KernelSU/kernel"
    ksu_kconfig = ksu_root / "Kconfig"
    ksu_sepolicy = ksu_root / "selinux/sepolicy.c"
    ksu_dispatch = ksu_root / "supercall/dispatch.c"
    ksu_tracker = ksu_root / "manager/throne_tracker.c"

    for path in (fs_source, fs_header, ksu_kconfig, ksu_sepolicy, ksu_dispatch, ksu_tracker):
        if not path.is_file():
            raise SystemExit(f"SUSFS compatibility: required source file missing: {path}")

    fs_c = fs_source.read_text()
    fs_h = fs_header.read_text()
    kconfig = ksu_kconfig.read_text()
    sepolicy = ksu_sepolicy.read_text()
    dispatch = ksu_dispatch.read_text()
    tracker = ksu_tracker.read_text()

    required_selinux = ("susfs_add_sus_type", "susfs_add_sus_avd_allowed_by_type")
    missing_selinux = [name for name in required_selinux if not has_function(fs_c, name)]
    required_priority = ("susfs_parse_priority_app_strings", "susfs_set_priority_uid_filter")
    missing_priority = [
        name for name in required_priority
        if not has_function(fs_c, name) or not re.search(rf"\b{name}\s*\(", fs_h)
    ]
    required_path_uid = ("susfs_set_sus_path_uid_filter", "susfs_parse_sus_path_app_strings")
    missing_path_uid = [
        name for name in required_path_uid
        if not has_function(fs_c, name) or not re.search(rf"\b{name}\s*\(", fs_h)
    ]

    missing_path_app_strings = not has_function(fs_c, "susfs_parse_sus_path_app_strings")

    changes = []
    if missing_path_app_strings:
        # The pinned Fleux V13 SUSFS lacks this optional parser API.
        # Disable only this call; retain all other SUS_PATH functionality.
        tracker = replace_once(
            tracker,
            "susfs_parse_sus_path_app_strings();",
            "/* SUSFS app-strings parser unavailable in pinned kernel API */",
            "unsupported SUS_PATH app-strings parser call",
        )
        ksu_tracker.write_text(tracker)
        changes.append("sus_path_app_strings_parser_call=disabled (kernel API missing)")
    if missing_path_uid:
        tracker_old = """#ifdef CONFIG_KSU_SUSFS_SUS_PATH
    // Renew the sus path uid bitmap filter
    susfs_parse_sus_path_app_strings();
#endif // #ifdef CONFIG_KSU_SUSFS_SUS_PATH"""
        tracker_new = """#ifdef CONFIG_KSU_SUSFS_SUS_PATH_APP_FILTER
    // Renew the sus path uid bitmap filter when the kernel API is available.
    susfs_parse_sus_path_app_strings();
#endif // #ifdef CONFIG_KSU_SUSFS_SUS_PATH_APP_FILTER"""
        tracker = replace_once(tracker, tracker_old, tracker_new, "SUS_PATH tracker app UID parser")
        dispatch_old = """    case CMD_SUSFS_SET_SUS_PATH_UID_FILTER: {
        susfs_set_sus_path_uid_filter(arg);
        return 0;
    }"""
        dispatch_new = """#ifdef CONFIG_KSU_SUSFS_SUS_PATH_APP_FILTER
    case CMD_SUSFS_SET_SUS_PATH_UID_FILTER: {
        susfs_set_sus_path_uid_filter(arg);
        return 0;
    }
#endif // #ifdef CONFIG_KSU_SUSFS_SUS_PATH_APP_FILTER"""
        dispatch = replace_once(dispatch, dispatch_old, dispatch_new, "SUS_PATH app UID dispatch")
        changes.append("sus_path_app_uid_filter=disabled (kernel APIs missing); SUS_PATH add/loop retained")

    if missing_priority:
        old_priority = """config KSU_SUSFS_PRIORITY_UID_FILTER
    bool "Enable SUSFS priority UID filter"
    depends on KSU_SUSFS
    default y
    help
        Hide configured application UIDs from getpriority, setpriority,
        ioprio_get, and ioprio_set for unprivileged app processes.

endmenu

endmenu"""
        new_priority = """config KSU_SUSFS_PRIORITY_UID_FILTER
    bool "Enable SUSFS priority UID filter"
    depends on KSU_SUSFS
    default n
    help
        Hide configured application UIDs from getpriority, setpriority,
        ioprio_get, and ioprio_set for unprivileged app processes.
        Disabled by default when the pinned kernel-side SUSFS lacks its API.

endmenu

endmenu"""
        kconfig = replace_once(kconfig, old_priority, new_priority,
                               "priority UID Kconfig block")
        changes.append("priority_uid_filter=disabled (kernel API missing)")
        if "CONFIG_KSU_SUSFS_PRIORITY_UID_FILTER" not in tracker:
            raise SystemExit("SUSFS compatibility: throne_tracker no longer guards priority UID calls")
        if "CONFIG_KSU_SUSFS_PRIORITY_UID_FILTER" not in dispatch:
            raise SystemExit("SUSFS compatibility: dispatch no longer guards priority UID calls")

    if missing_path_uid and "config KSU_SUSFS_SUS_PATH_APP_FILTER" not in kconfig:
        path_uid_config = """config KSU_SUSFS_SUS_PATH_APP_FILTER
    bool "Enable SUS_PATH application UID bitmap filter"
    depends on KSU_SUSFS_SUS_PATH
    default n
    help
        Enable only when the pinned kernel-side SUSFS implements both
        susfs_set_sus_path_uid_filter and susfs_parse_sus_path_app_strings.

"""
        kconfig = replace_once(kconfig, "config KSU_SUSFS_SUS_MOUNT\n",
                               path_uid_config + "config KSU_SUSFS_SUS_MOUNT\\n",
                               "SUS_PATH app UID filter Kconfig insertion")

    if missing_selinux and "config KSU_SUSFS_SELINUX_HIDE" not in kconfig:
        selinux_config = """config KSU_SUSFS_SELINUX_HIDE
    bool "Enable SUSFS SELinux type/AVD hide integration"
    depends on KSU_SUSFS
    default n
    help
        Enable only when the kernel-side SUSFS implements the SELinux hide API.

endmenu

endmenu"""
        kconfig = replace_once(kconfig, "endmenu\n\nendmenu", selinux_config,
                               "SUSFS SELinux Kconfig insertion")

    if missing_selinux:
        old_decl = """#ifdef CONFIG_KSU_SUSFS
extern int susfs_add_sus_avd_allowed_by_type(u32 s_type, u32 t_type, u32 c_type, u32 orig_avd_allowed);
extern int susfs_add_sus_type(const char *secctx, u32 type_value);
#endif // #ifdef CONFIG_KSU_SUSFS"""
        new_decl = """#ifdef CONFIG_KSU_SUSFS_SELINUX_HIDE
extern int susfs_add_sus_avd_allowed_by_type(u32 s_type, u32 t_type, u32 c_type, u32 orig_avd_allowed);
extern int susfs_add_sus_type(const char *secctx, u32 type_value);
#endif // #ifdef CONFIG_KSU_SUSFS_SELINUX_HIDE"""
        sepolicy = replace_once(sepolicy, old_decl, new_decl, "SELinux API declarations")
        old_avd = """#ifdef CONFIG_KSU_SUSFS
        susfs_add_sus_avd_allowed_by_type(src->value, tgt->value, cls->value, node->datum.u.data);
#endif // #ifdef CONFIG_KSU_SUSFS"""
        new_avd = """#ifdef CONFIG_KSU_SUSFS_SELINUX_HIDE
        susfs_add_sus_avd_allowed_by_type(src->value, tgt->value, cls->value, node->datum.u.data);
#endif // #ifdef CONFIG_KSU_SUSFS_SELINUX_HIDE"""
        sepolicy = replace_once(sepolicy, old_avd, new_avd, "SELinux AVD hook")
        old_type = """#ifdef CONFIG_KSU_SUSFS
    susfs_add_sus_type(type_name, type->value);
#endif // #ifdef CONFIG_KSU_SUSFS"""
        new_type = """#ifdef CONFIG_KSU_SUSFS_SELINUX_HIDE
    susfs_add_sus_type(type_name, type->value);
#endif // #ifdef CONFIG_KSU_SUSFS_SELINUX_HIDE"""
        sepolicy = replace_once(sepolicy, old_type, new_type, "SELinux type hook")
        changes.append("selinux_type_avd_integration=disabled (kernel APIs missing)")

    if missing_priority or missing_selinux or missing_path_uid:
        ksu_kconfig.write_text(kconfig)
    if missing_selinux:
        ksu_sepolicy.write_text(sepolicy)
    if missing_path_uid:
        ksu_dispatch.write_text(dispatch)
        ksu_tracker.write_text(tracker)

    if missing_priority:
        if "default n" not in ksu_kconfig.read_text().split("config KSU_SUSFS_PRIORITY_UID_FILTER", 1)[1].split("config ", 1)[0]:
            raise SystemExit("SUSFS compatibility: priority UID filter did not default to n")
    if missing_selinux:
        patched = ksu_sepolicy.read_text()
        if patched.count("CONFIG_KSU_SUSFS_SELINUX_HIDE") < 6:
            raise SystemExit("SUSFS compatibility: SELinux API guards were not fully applied")
    if missing_path_uid:
        if "CONFIG_KSU_SUSFS_SUS_PATH_APP_FILTER" not in ksu_dispatch.read_text():
            raise SystemExit("SUSFS compatibility: path UID dispatch guard was not applied")
        if "CONFIG_KSU_SUSFS_SUS_PATH_APP_FILTER" not in ksu_tracker.read_text():
            raise SystemExit("SUSFS compatibility: path UID tracker guard was not applied")
        if "default n" not in ksu_kconfig.read_text().split("config KSU_SUSFS_SUS_PATH_APP_FILTER", 1)[1].split("config ", 1)[0]:
            raise SystemExit("SUSFS compatibility: path UID filter did not default to n")

    version_match = re.search(r'^#define SUSFS_VERSION\s+"([^"]+)"', fs_h, re.M)
    version = version_match.group(1) if version_match else "unknown"
    lines = [
        "result=PASS",
        "kernel_susfs_version=" + version,
        "missing_kernel_selinux_apis=" + (",".join(missing_selinux) if missing_selinux else "none"),
        "missing_kernel_priority_uid_apis=" + (",".join(missing_priority) if missing_priority else "none"),
        "missing_kernel_sus_path_uid_filter_apis=" + (",".join(missing_path_uid) if missing_path_uid else "none"),
        "missing_kernel_sus_path_app_strings_api=" + ("susfs_parse_sus_path_app_strings" if missing_path_app_strings else "none"),
        "compatibility_changes=" + (",".join(changes) if changes else "none; full kernel-side API available"),
        "base_susfs_inline_hook=retained",
        "other_susfs_features=retained",
        "kernel_susfs_source=unchanged",
        "unresolved_optional_susfs_api_references=guarded",
    ]
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines) + "\n")
    print(report.read_text(), end="")


if __name__ == "__main__":
    main()
