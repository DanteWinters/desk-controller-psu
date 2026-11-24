#!/bin/sh
# Regenerates libraries, schematic and board from design.py, then runs ERC/DRC.
set -e
cd "$(dirname "$0")"
K=/Applications/KiCad/KiCad.app/Contents
PY=$K/Frameworks/Python.framework/Versions/Current/bin/python3
CLI=$K/MacOS/kicad-cli
P=..
N=$($PY -c 'import design; print(design.NAME)')
OUT=${TMPDIR:-/tmp}/${N}_build; mkdir -p "$OUT"
$PY pro.py
$PY sch.py
$CLI sch erc -o "$OUT/erc.rpt" $P/$N.kicad_sch 2>/dev/null | grep Found || true
$CLI sch export netlist -o "$OUT/net.net" $P/$N.kicad_sch >/dev/null 2>&1
$PY pcb.py "$OUT/net.net" 2>&1 | grep -v -E "wxApp|Fontconfig|memory leak" || true
$CLI pcb drc --refill-zones --schematic-parity --severity-all -o "$OUT/drc.rpt" $P/$N.kicad_pcb 2>/dev/null | grep Found || true
echo "reports: $OUT"
