#!/usr/bin/env bash
set -euo pipefail

: "${ACK_ROOT:?ACK_ROOT is required}"
: "${MEYS_ROOT:?MEYS_ROOT is required}"
: "${DEVICE_TREE_ROOT:?DEVICE_TREE_ROOT is required}"
: "${REFERENCE_KERNEL_ROOT:?REFERENCE_KERNEL_ROOT is required}"
: "${OUT_DIR:?OUT_DIR is required}"

mkdir -p "$OUT_DIR"
REPORT="$OUT_DIR/stage3-source-inventory.txt"
COMPAT="$OUT_DIR/mt6781-compatible-inventory.txt"

{
  echo "MEYS 6.18 — Stage 3 source inventory"
  echo "Generated UTC: $(date -u +%FT%TZ)"
  echo
  for spec in \
    "ACK:$ACK_ROOT" \
    "MEYS_REFERENCE:$MEYS_ROOT" \
    "FLEUR_DEVICE_TREE:$DEVICE_TREE_ROOT" \
    "MT6781_REFERENCE_KERNEL:$REFERENCE_KERNEL_ROOT"; do
    name=${spec%%:*}
    path=${spec#*:}
    echo "[$name]"
    git -C "$path" rev-parse HEAD 2>/dev/null || echo "git revision unavailable"
    git -C "$path" describe --always --dirty 2>/dev/null || true
    echo
  done

  echo "[ACK MediaTek DTS files]"
  find "$ACK_ROOT/arch/arm64/boot/dts/mediatek" -maxdepth 2 -type f \
    \( -iname '*6781*' -o -iname '*fleur*' \) -print 2>/dev/null | sort || true
  echo
  echo "[MEYS vendor MT6781 DTS files]"
  find "$MEYS_ROOT/arch/arm64/boot/dts/mediatek" -maxdepth 2 -type f \
    \( -iname '*6781*' -o -iname '*fleur*' \) -print 2>/dev/null | sort || true
  echo
  echo "[Fleur device-tree source files]"
  find "$DEVICE_TREE_ROOT" -maxdepth 4 -type f \
    \( -iname '*.mk' -o -iname '*.bp' -o -iname '*.prop' -o -iname '*.rc' -o -iname '*.xml' \) \
    -print 2>/dev/null | sort | head -n 500
  echo
  echo "[Reference kernel DTS paths]"
  find "$REFERENCE_KERNEL_ROOT/arch/arm64/boot/dts" -maxdepth 4 -type f \
    \( -iname '*6781*' -o -iname '*fleur*' -o -iname '*mtk*' \) \
    -print 2>/dev/null | sort | head -n 1000
} > "$REPORT"

{
  echo "# Compatible strings extracted from the MEYS MT6781/fleur DTS reference"
  echo "# A match below is only a search hit, not proof of binding or driver compatibility."
  find "$MEYS_ROOT/arch/arm64/boot/dts/mediatek" -maxdepth 2 -type f \
    \( -iname '*6781*' -o -iname '*fleur*' \) -print0 2>/dev/null |
    xargs -0 -r grep -hE 'compatible[[:space:]]*=' |
    grep -oE '"[^"]+"' | tr -d '"' | sort -u > "$OUT_DIR/.compat.tmp" || true
  while IFS= read -r compat; do
    [ -n "$compat" ] || continue
    printf '\n[%s]\n' "$compat"
    found=0
    for root in \
      "$ACK_ROOT/Documentation/devicetree/bindings" \
      "$ACK_ROOT/drivers/clk/mediatek" \
      "$ACK_ROOT/drivers/pinctrl/mediatek" \
      "$ACK_ROOT/drivers/soc/mediatek" \
      "$ACK_ROOT/drivers/phy/mediatek" \
      "$ACK_ROOT/drivers/thermal" \
      "$ACK_ROOT/drivers/cpufreq" \
      "$ACK_ROOT/drivers/devfreq" \
      "$ACK_ROOT/drivers/irqchip" \
      "$ACK_ROOT/drivers/clocksource" \
      "$ACK_ROOT/drivers/firmware" \
      "$ACK_ROOT/drivers/regulator" \
      "$ACK_ROOT/drivers/i2c" \
      "$ACK_ROOT/drivers/spi" \
      "$ACK_ROOT/drivers/usb" \
      "$ACK_ROOT/drivers/mmc" \
      "$ACK_ROOT/drivers/gpu" \
      "$ACK_ROOT/drivers/media" \
      "$ACK_ROOT/drivers/input" \
      "$ACK_ROOT/drivers/misc/mediatek" \
      "$ACK_ROOT/sound/soc/mediatek"; do
      [ -d "$root" ] || continue
      hits=$(grep -RIlF --include='*.yaml' --include='*.yml' --include='*.c' --include='*.h' \
        -- "$compat" "$root" 2>/dev/null | head -n 12 || true)
      if [ -n "$hits" ]; then
        found=1
        printf '%s\n' "$hits" | sed "s#^$ACK_ROOT/##"
      fi
    done
    if [ "$found" -eq 0 ]; then
      echo "NO_LITERAL_MATCH_IN_SCANNED_ACK_PATHS"
    fi
  done < "$OUT_DIR/.compat.tmp"
  rm -f "$OUT_DIR/.compat.tmp"
} > "$COMPAT"

echo "Inventory report: $REPORT"
echo "Compatible report: $COMPAT"
