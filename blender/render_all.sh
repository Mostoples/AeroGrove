#!/bin/bash
# Render semua shot (lewati yang sudah lengkap). Log: render.log
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$(dirname "$0")"
# LOCK: cegah dua antrean berjalan bersamaan
if ! mkdir .render.lock 2>/dev/null; then echo "queue already running"; exit 1; fi
trap 'rmdir .render.lock' EXIT
SHOTS="halte:A01_establish halte:A02_orbit halte:A03_modules halte:A05_airflow studio:S03_explode studio:S04_modular taman:B01_establish sekolah:C01_establish halte:A04_backfan halte:A06_roof halte:A07_wide_bus halte:A08_people taman:B02_walk taman:B03_orbit taman:B04_detail sekolah:C02_corridor sekolah:C03_students studio:S01_turntable studio:S02_front"
for x in $SHOTS; do
  L=${x%%:*}; C=${x##*:}
  n=$(ls frames/$C 2>/dev/null | wc -l)
  if [ "$n" -ge 120 ]; then echo "skip $C"; continue; fi
  echo "$(date +%T) start $C"
  for attempt in 1 2; do
    "$B" -b scenes/$L.blend -P render_shot.py -- $C anim 100 24 > logs_$C.txt 2>&1
    [ "$(ls frames/$C 2>/dev/null | wc -l)" -ge 120 ] && break
    echo "$(date +%T) retry $C"
  done
  echo "$(date +%T) done $C ($(ls frames/$C | wc -l) frames)"
done
echo ALLDONE
