#!/bin/bash
# Rakit video dari frame render: showreel → intro logo → company profile (HyperFrames) → versi web. Berhenti di error pertama.
set -euo pipefail
cd /c/Users/mosto/Desktop/COOLING/blender
LOG=$PWD/chain.log
FF=$(dirname "$(which ffmpeg)")
export PATH="/c/Users/mosto/.tools/node22:$FF:$PATH"
HF="node $HOME/.claude/plugins/cache/hyperframes/hyperframes/0.9.13/skills/hyperframes/scripts/plugin-cli.mjs"
echo "$(date '+%F %T') assemble start" >> $LOG
./render_all.sh >> render.log 2>&1
python -W ignore script_en.py showreel > edit.log 2>&1
echo "$(date +%T) showreel ok" >> $LOG
ffmpeg -y -v error -i ../video/hf_logo/logo_intro.mp4 -i edit_tmp/music_upbeat.wav -t 6.5 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -af afade=out:st=5.5:d=1 ../video/AeroGrove_LogoIntro.mp4
cd ../video/hf_profile
python -W ignore tools/make_vo.py > tools/vo.log 2>&1
(cd tools && python -W ignore build_hf.py) > tools/build.log 2>&1
python -W ignore tools/prep_assets.py cards music clips > tools/prep.log 2>&1
grep -q placeholder tools/prep.log && { echo "$(date +%T) ERROR placeholder clip" >> $LOG; exit 1; }
$HF check --json > tools/check_final.json 2>/dev/null || true
$HF render --quality delivery -o ../AeroGrove_CompanyProfile.mp4 > tools/render.log 2>&1
grep -q "Render complete" tools/render.log
echo "$(date +%T) profile ok" >> $LOG
cd ../..
ffmpeg -y -v error -i video/AeroGrove_Showreel.mp4 -vf scale=1280:-2 -c:v libx264 -preset slow -crf 26 -maxrate 2M -bufsize 4M -c:a aac -b:a 128k -movflags +faststart assets/video/showreel.mp4
ffmpeg -y -v error -i video/AeroGrove_CompanyProfile.mp4 -vf scale=1280:-2 -c:v libx264 -preset slow -crf 26 -maxrate 2M -bufsize 4M -c:a aac -b:a 128k -movflags +faststart assets/video/profile.mp4
ffmpeg -y -v error -ss 5.5 -i video/AeroGrove_Showreel.mp4 -frames:v 1 -vf scale=1280:-2 -q:v 4 assets/video/showreel.jpg
ffmpeg -y -v error -ss 9 -i video/AeroGrove_CompanyProfile.mp4 -frames:v 1 -vf scale=1280:-2 -q:v 4 assets/video/profile.jpg
echo "$(date '+%F %T') ASSEMBLE_DONE" >> $LOG
