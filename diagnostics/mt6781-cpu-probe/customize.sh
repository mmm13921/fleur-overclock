#!/system/bin/sh
SKIPUNZIP=0
ui_print "- MEYS MT6781 CPU Probe"
ui_print "- Read-only diagnostic module; no overclock or voltage changes"
PLAT="$(getprop ro.board.platform)"
DEV="$(getprop ro.product.device)"
ui_print "- Device: ${DEV:-unknown}; platform: ${PLAT:-unknown}"
case "$ARCH" in arm64) ;; *) abort "! Only arm64 is supported";; esac
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$MODPATH/service.sh" 0 0 0755
set_perm "$MODPATH/collect.sh" 0 0 0755
ui_print "- Report will be saved under /data/adb/MEYS-MT6781-DIAG/"
ui_print "- No CSRAM/PLL/PMIC/SSPM register is written."
