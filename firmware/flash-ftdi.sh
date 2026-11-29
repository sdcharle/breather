#!/usr/bin/env bash
# Program an ATtiny861 (or ATtiny85) with an FT232R USB-serial adapter.
#
#   ./flash-ftdi.sh check          talk to the chip, print its signature
#   ./flash-ftdi.sh fuses          set fuses: 8 MHz internal, BOD 2.7 V (once per chip)
#   ./flash-ftdi.sh flash [file]   write a .hex (default: newest one under breather/build)
#
# Environment:
#   PART=t85      target an ATtiny85 instead (default t861)
#   SLOW=1        slow the bit-bang clock down (try this if "initialization failed")
#   AVRDUDE=...   path to avrdude (default: PATH, then the Arduino IDE's copy)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
PART="${PART:-t861}"

if [[ -z "${AVRDUDE:-}" ]]; then
  if command -v avrdude >/dev/null; then
    AVRDUDE="$(command -v avrdude)"
  else
    AVRDUDE="$(ls -d "$HOME"/Library/Arduino15/packages/arduino/tools/avrdude/*/bin/avrdude \
                     "$HOME"/.arduino15/packages/arduino/tools/avrdude/*/bin/avrdude 2>/dev/null | tail -1 || true)"
  fi
fi
[[ -x "$AVRDUDE" ]] || { echo "avrdude not found. Install it (brew install avrdude) or set AVRDUDE=/path/to/avrdude" >&2; exit 1; }

conf=()
sysconf="$(dirname "$AVRDUDE")/../etc/avrdude.conf"
[[ -f "$sysconf" ]] && conf+=(-C "$sysconf")
conf+=(-C "+$here/ft232r6.conf")

args=("${conf[@]}" -c ft232r6 -P usb -p "$PART")
[[ -n "${SLOW:-}" ]] && args+=(-B 10kHz)

case "${1:-}" in
  check)
    "$AVRDUDE" "${args[@]}" -v
    ;;
  fuses)
    # lfuse E2: internal 8 MHz, no CKDIV8.  hfuse DD: SPIEN on, BOD 2.7 V.  efuse FF.
    "$AVRDUDE" "${args[@]}" -U lfuse:w:0xE2:m -U hfuse:w:0xDD:m -U efuse:w:0xFF:m
    ;;
  flash)
    hex="${2:-$(ls -t "$here"/breather/build/*/*.hex "$here"/breather/*.hex 2>/dev/null | grep -v with_bootloader | head -1 || true)}"
    [[ -f "$hex" ]] || { echo "No .hex found. In the Arduino IDE: Sketch > Export Compiled Binary, or pass a path." >&2; exit 1; }
    echo "Flashing $hex"
    "$AVRDUDE" "${args[@]}" -U "flash:w:$hex:i"
    ;;
  *)
    sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
    exit 1
    ;;
esac
