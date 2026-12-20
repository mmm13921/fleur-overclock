#!/system/bin/sh
# SPDX-License-Identifier: GPL-2.0
# Read-only Stage 1 evidence collector for MT6781/fleur.
# Run from Android shell/Termux with sufficient read permissions.
# It does not change boot, kernel, partition, or device-tree state.

section() { printf '\n===== %s =====\n' "$1"; }
show_file() {
    [ -r "$1" ] || return 0
    printf '\n--- %s ---\n' "$1"
    cat "$1" 2>/dev/null
}
show_prop() {
    [ -r "$1" ] || return 0
    printf '%s: ' "$1"
    od -An -v -tx1 "$1" 2>/dev/null | tr -d '\n'
    printf '\n'
}

section "IDENTIFICATION (non-unique properties only)"
getprop ro.product.device
getprop ro.board.platform
getprop ro.build.version.release
getprop ro.boot.hardware

section "CPU ONLINE AND TOPOLOGY"
show_file /sys/devices/system/cpu/online
for d in /sys/devices/system/cpu/cpu[0-9]*; do
    [ -d "$d" ] || continue
    printf '\n[%s]\n' "$d"
    show_file "$d/topology/cluster_id"
    show_file "$d/topology/core_id"
    show_file "$d/topology/physical_package_id"
    show_file "$d/topology/thread_siblings_list"
    show_file "$d/regs/identification/midr_el1"
    show_file "$d/regs/identification/mpidr_el1"
    if [ -d "$d/regs/identification" ]; then
        printf "identification registers exposed: "
        ls "$d/regs/identification" 2>/dev/null | tr "\n" " "
        printf "\n"
    fi
done

section "LIVE DEVICE TREE CPU NODES"
for d in /proc/device-tree/cpus/cpu@*; do
    [ -d "$d" ] || continue
    printf '\n[%s]\n' "$d"
    show_prop "$d/reg"
    show_prop "$d/compatible"
    show_prop "$d/enable-method"
done
show_prop /proc/device-tree/cpus/#address-cells
show_prop /proc/device-tree/cpus/#size-cells

section "LIVE DEVICE TREE MEMORY AND RESERVED MEMORY"
show_prop /proc/device-tree/memory/reg
show_prop /proc/device-tree/reserved-memory/#address-cells
show_prop /proc/device-tree/reserved-memory/#size-cells
show_prop /proc/device-tree/reserved-memory/ranges
for d in /proc/device-tree/memory /proc/device-tree/memory@* /proc/device-tree/reserved-memory/*; do
    [ -d "$d" ] || continue
    printf '\n[%s]\n' "$d"
    show_prop "$d/reg"
    show_prop "$d/size"
    show_prop "$d/alignment"
    show_prop "$d/alloc-ranges"
    show_prop "$d/alloc-range"
    show_prop "$d/no-map"
    show_prop "$d/reusable"
    show_prop "$d/compatible"
    show_prop "$d/status"
    show_prop "$d/phandle"
    show_prop "$d/linux,phandle"
done

section "BOOT CONFIGURATION"
show_file /proc/cmdline
show_file /proc/bootconfig

section "BOOT-RELATED PARTITION NAMES AND LINKS"
for d in /dev/block/by-name /dev/block/bootdevice/by-name; do
    if [ -d "$d" ]; then
        printf '\n[%s]\n' "$d"
        ls -l "$d" 2>/dev/null
    fi
done

section "FDT AVAILABILITY"
if [ -r /sys/firmware/fdt ]; then
    ls -l /sys/firmware/fdt
    echo "Raw FDT is readable at /sys/firmware/fdt; collect it separately only if needed."
else
    echo "/sys/firmware/fdt is not readable or not exposed."
fi

section "END"
echo "Read-only capture complete. Redact serial numbers, IMEI, MAC addresses, and personally identifying values before sharing."
