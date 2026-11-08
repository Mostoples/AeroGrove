#!/bin/bash
set -uo pipefail
export PATH="/c/Users/mosto/.tools/node22:/c/Users/mosto/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0-full_build/bin:/c/Users/mosto/AppData/Local/Microsoft/WindowsApps:/usr/bin:/bin:/mingw64/bin:/c/Windows/System32:$PATH"
cd /c/Users/mosto/Desktop/COOLING/video/hf_profile
LOG=/c/Users/mosto/Desktop/COOLING/blender/chain.log
fail(){ echo "$(date +%T) FAILED: $1" >> $LOG; exit 1; }
HF="node /c/Users/mosto/.claude/plugins/cache/hyperframes/hyperframes/0.9.13/skills/hyperframes/scripts/plugin-cli.mjs"
echo "$(date '+%F %T') profile start" >> $LOG
python -W ignore tools/make_vo.py > tools/vo.log 2>&1 || fail vo
(cd tools && python -W ignore build_hf.py) > tools/build.log 2>&1 || fail build
python -W ignore tools/prep_assets.py cards music clips > tools/prep.log 2>&1 || fail prep
grep -q placeholder tools/prep.log && fail placeholder
$HF render --quality delivery -o ../AeroGrove_CompanyProfile.mp4 > tools/render.log 2>&1 || fail render
grep -q "Render complete" tools/render.log || fail render_incomplete
echo "$(date +%T) profile ok" >> $LOG
cd ../..
ffmpeg -y -v error -i video/AeroGrove_Showreel.mp4 -vf scale=1280:-2 -c:v libx264 -preset slow -crf 26 -maxrate 2M -bufsize 4M -c:a aac -b:a 128k -movflags +faststart assets/video/showreel.mp4 || fail web1
ffmpeg -y -v error -i video/AeroGrove_CompanyProfile.mp4 -vf scale=1280:-2 -c:v libx264 -preset slow -crf 26 -maxrate 2M -bufsize 4M -c:a aac -b:a 128k -movflags +faststart assets/video/profile.mp4 || fail web2
ffmpeg -y -v error -ss 5.5 -i video/AeroGrove_Showreel.mp4 -frames:v 1 -vf scale=1280:-2 -q:v 4 assets/video/showreel.jpg
ffmpeg -y -v error -ss 9 -i video/AeroGrove_CompanyProfile.mp4 -frames:v 1 -vf scale=1280:-2 -q:v 4 assets/video/profile.jpg
echo "$(date '+%F %T') ASSEMBLE_DONE" >> $LOG
