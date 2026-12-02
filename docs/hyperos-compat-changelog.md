# Fleux HyperOS App-Data Compatibility Candidate

Target: Redmi Note 11S 4G / POCO M4 Pro 4G (fleur, MT6781). Kernel base: Fleux V12, Linux 4.19.325.

## Scope of this candidate

This is a compatibility build, not a wholesale replacement of Linux 4.19 filesystem code with Linux 4.14. The official Xiaomi fleur source branch `fleur-s-oss` is Linux 4.14.186; Fleux V12 is Linux 4.19.325. The ABI and VFS internals differ, so copying entire 4.14 directories into 4.19 would risk breaking Android 13 FBE, inline encryption, FUSE passthrough, and current VFS interfaces.

The build profile explicitly enables the legacy `sdcardfs` layer already present in Fleux V12 for the Android/data and Android/obb mount path observed on the stock Fleur 4.19.191 system. The modern Fleux FUSE implementation and passthrough remain built in; this candidate does not replace FUSE with the older 4.14 implementation.

## App-data paths covered by structural audit

- Private app data: `/data/user/0`, `/data/user_de/0`, and `/data/data` use the VFS, F2FS/EXT4, fscrypt, inode metadata, ACL and xattr paths.
- Shared storage: `/storage/emulated/0` remains on the FUSE path.
- App-specific shared storage: `Android/data` and `Android/obb` can use the enabled sdcardfs compatibility layer, matching the stock mount topology reported for Fleur.
- Storage metadata: F2FS project-ID ioctl, project quota transfer and inode persistence are audited.
- Mount and filesystem behavior: the existing official Xiaomi 4.19.191 F2FS and legacy remount compatibility layer is retained.
- Security: fscrypt, inline encryption, ACL, xattr, SELinux security labels and KernelSU inline hook mode remain enabled; no userdata format, wipe or migration is performed.

## Validation limits

CI checks configuration and source integration and produces a flashable AnyKernel3 candidate. CI cannot prove the live mount topology, successful FBE unlock, app write permissions, MediaProvider visibility, or long-idle device stability. On-device validation must inspect `/proc/filesystems`, mount output, logcat and dmesg, then test private app data, Telegram, Recorder, Camera/Media, Downloads, `Android/data` and `Android/obb`.

This candidate does not claim that every 4.14 app-data implementation has been transplanted. The next step is a file-by-file 4.14.186-to-4.19.325 semantic comparison and selective backport only where a specific Android data-path regression is demonstrated. Never format or wipe userdata.
