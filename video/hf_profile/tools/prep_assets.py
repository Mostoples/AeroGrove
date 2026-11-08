"""Copy/encode media for the HyperFrames project.
  python tools/prep_assets.py [cards] [music] [clips]
- cards: English PIL cards from blender/script_en.py → assets/cards
- music: calm track from blender/music.py, length = root duration → assets/music/calm.wav
- clips: Blender frame sequences → assets/clips/<shot>.mp4 (missing shots get a labelled placeholder)
"""
import os, sys, json, glob, re, shutil, subprocess

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BL = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'blender')
sys.path.insert(0, BL)
FF = shutil.which('ffmpeg') or r'C:\Users\mosto\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin\ffmpeg.exe'
what = set(sys.argv[1:]) or {'cards', 'music', 'clips'}
plan = json.load(open(os.path.join(HERE, 'tools', 'plan.json')))
total = plan[-1]['start'] + plan[-1]['dur']

if 'cards' in what:
    import script_en as E
    out = os.path.join(HERE, 'assets', 'cards')
    for fn, path in (('c_p_open.png', E.card_title('c_p_open', 'Company Profile', 'AeroGrove', E.TITLE_EN, extra='SMA Negeri 1 Surakarta · SMA Negeri 7 Surakarta')),
                     ('c_app.png', E.card_app('c_app', os.path.join(BL, 'tex', 'app_dashboard.png'))),
                     ('c_team.png', E.card_team('c_team')),
                     ('c_p_end.png', E.card_logo('c_p_end', 'Cool air from nature, for tropical public spaces.', 'aero-grove.web.app')),
                     ('c_credit.png', E.card_credits('c_credit'))):
        shutil.copy(path, os.path.join(out, fn)); print('card', fn)

if 'music' in what:
    import music
    music.render('calm', total + 1.0, os.path.join(HERE, 'assets', 'music', 'calm.wav'))

if 'clips' in what:
    shots = sorted({s for p in plan if p['kind'] == 'video' for s in p['vis']})
    for s in shots:
        out = os.path.join(HERE, 'assets', 'clips', f'{s}.mp4')
        files = sorted(glob.glob(os.path.join(BL, 'frames', s, 'f_*.png')))
        need = 156 if s == 'LOGO_intro' else 120
        if len(files) >= need:
            first = int(re.findall(r'\d+', os.path.basename(files[0]))[0])
            cmd = [FF, '-y', '-v', 'error', '-framerate', '24', '-start_number', str(first), '-i', os.path.join(BL, 'frames', s, 'f_%04d.png'),
                   '-vf', 'eq=saturation=1.06:contrast=1.03,format=yuv420p', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
                   '-g', '12', '-movflags', '+faststart', out]
            tag = 'ok'
        else:
            cmd = [FF, '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=0x17694a:s=1920x1080:r=24:d=5',
                   '-vf', f"drawtext=text='{s} (rendering)':fontcolor=white:fontsize=60:x=(w-tw)/2:y=(h-th)/2:fontfile='C\\:/Windows/Fonts/segoeui.ttf'",
                   '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-g', '12', out]
            tag = 'placeholder'
        subprocess.run(cmd, check=True); print('clip', s, tag)
