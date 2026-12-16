from pathlib import Path
import sys

if len(sys.argv) not in (4, 5):
    raise SystemExit("Usage: audit_android_storage.py SOURCE_DIR CONFIG_PATH REPORT_PATH [sdcardfs|fuse|native-v13]")

src, config_path, report_path = map(lambda p: Path(p).resolve(), sys.argv[1:4])
storage_mode = sys.argv[4] if len(sys.argv) == 5 else "fuse"
if storage_mode not in ("sdcardfs", "fuse", "fuse-v13", "native-v13"):
    raise SystemExit("storage mode must be sdcardfs or fuse")
cfg = set(config_path.read_text().splitlines())

def require_config(symbol):
    if "CONFIG_" + symbol + "=y" not in cfg:
        raise SystemExit("Android storage audit: CONFIG_" + symbol + " is not enabled as built-in")

def require_text(path, tokens, label):
    target = src / path
    if not target.is_file():
        raise SystemExit("Android storage audit: required source file missing: " + path)
    content = target.read_text()
    for token in tokens:
        if token not in content:
            raise SystemExit("Android storage audit: " + label + " missing " + repr(token) + " in " + path)
    return content

if storage_mode != "native-v13":
    for symbol in (
        "FUSE_FS", "CONFIGFS_FS", "OVERLAY_FS", "F2FS_FS",
        "F2FS_FS_XATTR", "F2FS_FS_POSIX_ACL", "F2FS_FS_ENCRYPTION",
        "FS_ENCRYPTION", "FS_ENCRYPTION_INLINE_CRYPT", "QUOTA",
        "QUOTA_NETLINK_INTERFACE", "EXT4_FS", "EXT4_FS_POSIX_ACL",
        "EXT4_FS_ENCRYPTION", "FS_POSIX_ACL",
    ):
        require_config(symbol)

if storage_mode == "native-v13":
    defconfig = src / "arch/arm64/configs/fleur_defconfig"
    if not defconfig.is_file():
        raise SystemExit("Fleux V13 fleur_defconfig is missing")
    import re
    def_values = {}
    for line in defconfig.read_text().splitlines():
        match = re.match(r"^(CONFIG_[A-Z0-9_]+)=(.*)$", line)
        unset = re.match(r"^# (CONFIG_[A-Z0-9_]+) is not set$", line)
        if match:
            name, value = match.groups()
        elif unset:
            name, value = unset.group(1), "not set"
        else:
            continue
        if name.startswith(("CONFIG_FS", "CONFIG_F2FS", "CONFIG_EXT4",
                            "CONFIG_FUSE", "CONFIG_EROFS", "CONFIG_OVERLAY",
                            "CONFIG_QUOTA", "CONFIG_SDCARD", "CONFIG_EXFAT",
                            "CONFIG_VFAT", "CONFIG_MSDOS", "CONFIG_NLS",
                            "CONFIG_UNICODE")):
            def_values[name] = value
    # Compare only symbols that the checked-out Fleux Kconfig tree still
    # defines. Old vendor defconfigs can retain legacy EXFAT symbols after
    # the filesystem implementation has moved on; Kconfig silently drops
    # those unknown entries during olddefconfig, which is not a real drift.
    defined_symbols = set()
    for kconfig_path in src.rglob("Kconfig"):
        try:
            kconfig_text = kconfig_path.read_text(errors="ignore")
        except OSError:
            continue
        defined_symbols.update(
            re.findall(r"(?m)^\\s*(?:menu)?config\\s+([A-Z0-9_]+)\\b", kconfig_text)
        )

    cfg_values = {}
    for line in cfg:
        if line.startswith("CONFIG_") and "=" in line:
            name, value = line.split("=", 1)
            cfg_values[name] = value
        elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
            name = line[2:].split(" ", 1)[0]
            cfg_values[name] = "not set"
    mismatches = []
    ignored_legacy_symbols = []
    for name, expected in def_values.items():
        if name.removeprefix("CONFIG_") not in defined_symbols:
            ignored_legacy_symbols.append(name)
            continue
        actual = cfg_values.get(name, "not set")
        if actual != expected:
            mismatches.append(f"{name}: defconfig={expected}, final={actual}")
    if mismatches:
        raise SystemExit("Fleux V13 filesystem config differs from fleur_defconfig: " + "; ".join(mismatches))
elif storage_mode == "sdcardfs":
    require_config("SDCARD_FS")
    require_text("fs/sdcardfs/Makefile", ("sdcardfs-y",), "sdcardfs build integration")
    require_text("fs/sdcardfs/main.c", ("sdcardfs_fs_type",), "sdcardfs filesystem registration")
    require_text("fs/sdcardfs/derived_perm.c", ("get_derived_permission_new", "setup_derived_state"), "Android derived-permission path")
elif storage_mode != "native-v13" and "CONFIG_SDCARD_FS=y" in cfg:
    raise SystemExit("Android storage audit: sdcardfs unexpectedly enabled in FUSE profile")

# Keep Fleux's FUSE passthrough implementation for the shared-storage parent
# mount. The stock 4.19.191 runtime evidence showed sdcardfs stacked over
# /data/media for Android/data and Android/obb.
require_text(
    "fs/fuse/Makefile",
    ("fuse-objs", "passthrough.o"),
    "FUSE passthrough build integration",
)
require_text(
    "fs/fuse/file.c",
    ("fuse_passthrough_setup",),
    "FUSE open/passthrough integration",
)
require_text(
    "fs/fuse/passthrough.c",
    (
        "fuse_passthrough_read_iter",
        "fuse_passthrough_write_iter",
        "fuse_passthrough_mmap",
        "int fuse_passthrough_setup",
    ),
    "FUSE passthrough implementation",
)
require_text(
    "include/uapi/linux/fuse.h",
    (
        "#define FUSE_PASSTHROUGH",
        "FUSE_DEV_IOC_PASSTHROUGH_OPEN",
        "passthrough_fh",
    ),
    "FUSE passthrough UAPI",
)
# Private app data (/data/user/0 and /data/user_de/0) depends on VFS, fscrypt,
# inode metadata and filesystem ACL/xattr semantics, not on sdcardfs.
require_text("fs/crypto/policy.c", ("fscrypt_ioctl_set_policy", "fscrypt_inherit_context"),
             "fscrypt policy and directory-inheritance path")
require_text("fs/crypto/keysetup.c", ("fscrypt_get_encryption_info",),
             "fscrypt key setup path")
require_text("fs/ext4/super.c", ("ext4_cryptops",),
             "EXT4 fscrypt integration")
require_text("fs/f2fs/super.c", ("f2fs_cryptops",),
             "F2FS fscrypt integration")
require_text("fs/namei.c", ("vfs_create", "vfs_unlink", "vfs_rename"),
             "VFS create/unlink/rename operations")
require_text("fs/attr.c", ("notify_change",),
             "VFS ownership/mode metadata update path")
require_text("fs/xattr.c", ("vfs_setxattr", "vfs_getxattr"),
             "VFS xattr path")

if storage_mode not in ("fuse-v13", "native-v13"):
    require_text(
        "fs/f2fs/f2fs.h",
        (
            "F2FS_FEATURE_FUNCS(project_quota, PRJQUOTA);",
            "F2FS_FEATURE_FUNCS(extra_attr, EXTRA_ATTR);",
        ),
        "F2FS Project ID feature handlers",
    )
    require_text(
        "fs/f2fs/file.c",
        ("case F2FS_IOC_FSSETXATTR:", "f2fs_ioc_setproject", "f2fs_transfer_project_quota"),
        "F2FS Project ID ioctl path",
    )

report_path.parent.mkdir(parents=True, exist_ok=True)
lines = [
    "result=PASS",
    "target=" + ("Fleux V13 native fleur_defconfig storage profile" if storage_mode in ("fuse-v13", "native-v13") else "Fleux V12 Android app-data compatibility profile"),
    "upstream_base=" + ("daliboss/fleux v13" if storage_mode in ("fuse-v13", "native-v13") else "daliboss/fleux v12"),
    "upstream_commit=" + ("19fb30ded8c5f0dfe5ed0c4d7b0308ea8b8639fc" if storage_mode in ("fuse-v13", "native-v13") else "6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"),
    "reference_runtime=official Fleur 4.19.191",
    "shared_storage_mode=" + storage_mode,
    "private_app_data=/data/user/0 and /data/user_de/0 via VFS + fscrypt + F2FS/EXT4",
    "shared_app_data=/storage/emulated/0/Android/data and Android/obb via " + storage_mode,
    "filesystem_config=" + ("fleur_defconfig unchanged" if storage_mode == "native-v13" else "HyperOS compatibility overrides applied"),
    "legacy_defconfig_symbols_not_in_kconfig=" + (",".join(ignored_legacy_symbols) if storage_mode == "native-v13" and ignored_legacy_symbols else "none"),
    "CONFIG_CONFIGFS_FS=" + ("from fleur_defconfig" if storage_mode == "native-v13" else "y"),
    "CONFIG_SDCARD_FS=" + ("from fleur_defconfig" if storage_mode == "native-v13" else ("y" if storage_mode == "sdcardfs" else "n")),
    "FUSE_FS=" + ("from fleur_defconfig" if storage_mode == "native-v13" else "y"),
    "FUSE_passthrough=" + ("Fleux V13 upstream source" if storage_mode == "native-v13" else "retained for shared-storage parent mount"),
    "overlayfs=" + ("from fleur_defconfig" if storage_mode == "native-v13" else "enabled"),
    "F2FS_xattr_acl_encryption=" + ("from fleur_defconfig" if storage_mode == "native-v13" else "enabled"),
    "inline_file_encryption=" + ("from fleur_defconfig" if storage_mode == "native-v13" else "enabled"),
    "F2FS_project_id=" + ("native Fleux V13 implementation; no MEYS compatibility patch" if storage_mode in ("fuse-v13", "native-v13") else "compatibility path retained"),
    "runtime_expectation=verify /proc/filesystems, /proc/mounts, Android/data and Android/obb on device",
    "runtime_limit=CI cannot prove lock-screen stability; validate boot, touch and storage on device",
    "userdata_mutation=none",
    "userdata_reformat=not required or performed",
]
report_path.write_text("\n".join(lines) + "\n")
print(report_path.read_text(), end="")
