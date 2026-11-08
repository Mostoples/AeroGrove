#!/bin/bash
# Tunggu render Blender + showreel selesai, lalu pasang klip ke HyperFrames dan render company profile bernarasi.
cd "$(dirname "$0")/.."
LOG=tools/finish.log
until grep -q "OK .*CompanyProfile" ../../blender/edit.log 2>/dev/null; do sleep 60; done
echo "$(date +%T) blender selesai, siapkan klip" >> $LOG
python -W ignore tools/prep_assets.py clips >> $LOG 2>&1
FF=$(dirname "$(which ffmpeg)"); export PATH="/c/Users/mosto/.tools/node22:$FF:$PATH"
HF="node $HOME/.claude/plugins/cache/hyperframes/hyperframes/0.9.13/skills/hyperframes/scripts/plugin-cli.mjs"
$HF check --json > tools/check_final.json 2>>$LOG
echo "$(date +%T) render HyperFrames" >> $LOG
$HF render --quality delivery -o ../AeroGrove_CompanyProfile.mp4 >> $LOG 2>&1 && echo "Render complete" >> $LOG || echo "Render failed" >> $LOG
