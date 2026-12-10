#!/sbin/sh
# AnyKernel3 installer for MEYS BOLT PROFILE BASE experimental memory optimization.
properties() { '
kernel.string=MEYS BOLT PROFILE BASE
do.devicecheck=1
do.modules=0
do.systemless=1
do.cleanup=1
do.cleanuponabort=0
device.name1=fleur
device.name2=miel
device.name3=missi
'; }
BLOCK=auto;
IS_SLOT_DEVICE=auto;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;
. tools/ak3-core.sh;
ui_print " ";
ui_print "MEYS BOLT PROFILE BASE";
ui_print "Target: Redmi Note 11S 4G / POCO M4 Pro 4G / MT6781";
ui_print "BOLT profile base: AArch64 vmlinux relocation metadata; no BOLT rewrite without a matching runtime profile";
ui_print "Experimental build; keep a known-good boot image available";
ui_print " ";
dump_boot;
write_boot;
