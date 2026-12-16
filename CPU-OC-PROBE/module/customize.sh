#!/system/bin/sh
SKIPUNZIP=0
ui_print "- MT6781 CPU OC Probe v0.1.0"
PLAT=$(getprop ro.board.platform)
DEV=$(getprop ro.product.device)
ARCH=$(getprop ro.product.cpu.abi)
ui_print "- Platform: $PLAT"
ui_print "- Device: $DEV"
case "$PLAT" in
  mt6781|mt6785) ;;
  *) abort "! Unsupported platform: $PLAT";;
esac
case "$ARCH" in
  arm64*) ;;
  *) abort "! 64-bit ARM required";;
esac
ui_print "- Read-only diagnostic module; no CPU/voltage/SSPM settings are changed."
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$MODPATH/service.sh" 0 0 0755
set_perm "$MODPATH/dump.sh" 0 0 0755
