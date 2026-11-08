"""Merakit video AeroGrove dari frame render Blender + kartu judul (PIL) + musik sintetis (FFmpeg).

  python edit.py showreel|profile|all
Output: ../video/AeroGrove_Showreel.mp4, ../video/AeroGrove_CompanyProfile.mp4
"""
import os, sys, subprocess, glob, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, 'frames')
TMP = os.path.join(HERE, 'edit_tmp'); os.makedirs(TMP, exist_ok=True)
OUT = os.path.join(os.path.dirname(HERE), 'video'); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1920, 1080, 24
XF = 0.5  # durasi transisi

F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s)
SERIF, SERIF_I = 'georgiab.ttf', 'georgiai.ttf'
SANS, SANS_B, SANS_L = 'segoeui.ttf', 'segoeuib.ttf', 'segoeuil.ttf'
G900, G700, G500, G300, G100 = (11, 61, 42), (23, 105, 74), (47, 168, 115), (148, 220, 183), (231, 247, 239)

TEAM = [('Rizkyta Aufa Mutiagassania', 'SMA Negeri 1 Surakarta'), ('Almira Edgina Nareswari Haryadi', 'SMA Negeri 1 Surakarta'),
        ('Aida Malya Roselani', 'SMA Negeri 7 Surakarta'), ('Muhammad Athayya Al Ghofary', 'SMA Negeri 1 Surakarta'),
        ('Dela Astiara', 'SMA Negeri 1 Surakarta'), ('Farannisa Nadine Hermawan', 'SMA Negeri 7 Surakarta')]
TITLE_EN = 'Eco-Modular Cooling Wall with Bamboo-Terracotta Composite and Aromatic Herbs Mitigating Urban Heat Island Effects in Tropical Public Space'


FFMPEG = __import__('shutil').which('ffmpeg') or r'C:\Users\mosto\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin\ffmpeg.exe'

def run(cmd):
    if cmd[0] == 'ffmpeg': cmd = [FFMPEG] + cmd[1:]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        print(r.stderr[-2500:]); raise SystemExit('ffmpeg gagal')


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def leaf_mark(d, x, y, s, fill=G300):
    d.polygon([(x, y - s), (x + s * .62, y), (x, y + s * .9), (x - s * .62, y)], fill=fill)
    d.line([(x, y - s * .7), (x, y + s * .9)], fill=(255, 255, 255), width=max(2, int(s / 12)))


# ---------------------------------------------------------------- overlay & kartu
def lower_third(name, kicker, title, sub=None):
    """Overlay transparan kiri-bawah."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ft, fk, fs = F(SERIF, 64), F(SANS_B, 26), F(SANS, 30)
    tl = wrap(d, title, ft, 1100); sl = wrap(d, sub, fs, 1100) if sub else []
    bh = 70 + len(tl) * 76 + len(sl) * 42 + 30
    x0, y0 = 90, H - 90 - bh
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 - 10, y0 + 10, x0 + 1240, y0 + bh + 20), 28, fill=(0, 0, 0, 90))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x0 + 1220, y0 + bh), 26, fill=(11, 61, 42, 205))
    d.rounded_rectangle((x0, y0, x0 + 10, y0 + bh), 5, fill=G500 + (255,))
    d.text((x0 + 44, y0 + 34), kicker.upper(), font=fk, fill=G300)
    y = y0 + 74
    for l in tl: d.text((x0 + 44, y), l, font=ft, fill='white'); y += 76
    for l in sl: d.text((x0 + 44, y + 4), l, font=fs, fill=G100); y += 42
    p = os.path.join(TMP, name + '.png'); im.save(p); return p


def bg(seed_dark=True):
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        c = tuple(int(a + (b - a) * t) for a, b in zip((23, 105, 74), (8, 45, 31))) if seed_dark else tuple(int(a + (b - a) * t) for a, b in zip((250, 253, 251), (226, 244, 234)))
        d.line([(0, y), (W, y)], fill=c)
    # bentuk angin melengkung
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    import math
    for k in range(9):
        pts = [(x, 300 + k * 70 + 40 * math.sin(x / 260 + k)) for x in range(-20, W + 40, 20)]
        o.line(pts, fill=(148, 220, 183, 40 if seed_dark else 70), width=3)
    im = Image.alpha_composite(im.convert('RGBA'), ov.filter(ImageFilter.GaussianBlur(1)))
    return im


def card_title(name, kicker, title, sub=None, dark=True, extra=None):
    im = bg(dark); d = ImageDraw.Draw(im)
    fg, fg2, acc = ('white', G100, G300) if dark else (G900, (91, 122, 108), G700)
    mk = Image.open(os.path.join(BRAND, 'aerogrove_mark_dark.png' if dark else 'aerogrove_mark.png')).convert('RGBA'); mk.thumbnail((330, 200))
    im.alpha_composite(mk, (W // 2 - mk.width // 2, 160)); d = ImageDraw.Draw(im)
    d.text((W // 2, 370), kicker.upper(), font=F(SANS_B, 30), fill=acc, anchor='mm')
    ft = F(SERIF, 110 if len(title) < 22 else 76)
    y = 470
    for l in wrap(d, title, ft, 1500):
        d.text((W // 2, y), l, font=ft, fill=fg, anchor='mm'); y += int(ft.size * 1.15)
    if sub:
        fs = F(SANS_L, 36)
        y += 20
        for l in wrap(d, sub, fs, 1400):
            d.text((W // 2, y), l, font=fs, fill=fg2, anchor='mm'); y += 50
    if extra:
        d.text((W // 2, H - 110), extra, font=F(SANS, 28), fill=acc, anchor='mm')
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


def card_case(name, num, place, desc, bullets):
    im = bg(True); d = ImageDraw.Draw(im)
    d.text((140, 250), f'CASE STUDY {num:02d}', font=F(SANS_B, 32), fill=G300)
    d.text((140, 300), place, font=F(SERIF, 96), fill='white')
    y = 440
    for l in wrap(d, desc, F(SANS_L, 38), 1300):
        d.text((140, y), l, font=F(SANS_L, 38), fill=G100); y += 54
    y += 40
    for b in bullets:
        d.ellipse((140, y + 14, 158, y + 32), fill=G500)
        d.text((180, y), b, font=F(SANS, 34), fill='white'); y += 58
    d.text((W - 140, H - 90), 'Concept scenario · 3D visualisation', font=F(SANS, 24), fill=G300, anchor='rm')
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


def card_layers(name):
    im = bg(False); d = ImageDraw.Draw(im)
    d.text((W // 2, 150), 'FOUR LAYERS, ONE COOL BREEZE', font=F(SANS_B, 30), fill=G700, anchor='mm')
    d.text((W // 2, 230), 'The AeroGrove multi-layer system', font=F(SERIF, 76), fill=G900, anchor='mm')
    items = [((120, 128, 124), '1', 'Solar DC fan', 'Pulls in hot air and pushes it through the wet layers.'),
             ((166, 72, 30), '2', 'Wet coir mat + terracotta', 'The wet mat does the cooling; porous tubes store water and hold plants.'),
             ((184, 149, 74), '3', 'Bamboo frame', 'Light, renewable local material that holds each module.'),
             (G500, '4', 'Aromatic plants', 'Lavender, peppermint, lemongrass, Boston fern, spider plant.')]
    for i, (c, n, t, s) in enumerate(items):
        x = 150 + i * 415; y = 380
        d.rounded_rectangle((x, y, x + 385, y + 520), 34, fill=(255, 255, 255), outline=(214, 235, 224), width=3)
        d.rounded_rectangle((x + 36, y + 40, x + 126, y + 130), 26, fill=c)
        d.text((x + 81, y + 85), n, font=F(SANS_B, 48), fill='white', anchor='mm')
        yy = y + 170
        for l in wrap(d, t, F(SERIF, 40), 320): d.text((x + 36, yy), l, font=F(SERIF, 40), fill=G900); yy += 50
        yy += 16
        for l in wrap(d, s, F(SANS, 28), 320): d.text((x + 36, yy), l, font=F(SANS, 28), fill=(91, 122, 108)); yy += 40
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


def card_team(name):
    im = bg(True); d = ImageDraw.Draw(im)
    d.text((W // 2, 140), 'RESEARCH TEAM', font=F(SANS_B, 30), fill=G300, anchor='mm')
    d.text((W // 2, 220), 'The people behind AeroGrove', font=F(SERIF, 80), fill='white', anchor='mm')
    for i, (n, s) in enumerate(TEAM):
        x = 170 + (i % 3) * 540; y = 360 + (i // 3) * 270
        d.rounded_rectangle((x, y, x + 500, y + 220), 30, fill=(26, 98, 70), outline=(92, 196, 147), width=2)
        ini = ''.join(w[0] for w in n.split()[:2])
        d.rounded_rectangle((x + 30, y + 40, x + 130, y + 140), 30, fill=G500)
        d.text((x + 80, y + 90), ini, font=F(SANS_B, 40), fill='white', anchor='mm')
        yy = y + 42
        for l in wrap(d, n, F(SANS_B, 30), 330): d.text((x + 150, yy), l, font=F(SANS_B, 30), fill='white'); yy += 38
        d.text((x + 150, yy + 8), s, font=F(SANS, 24), fill=G300)
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


def card_credits(name):
    im = bg(True); d = ImageDraw.Draw(im)
    d.text((W // 2, 120), 'ASSET & DATA CREDITS', font=F(SANS_B, 30), fill=G300, anchor='mm')
    lines = open(os.path.join(HERE, 'assets', 'CREDITS.txt'), encoding='utf-8').read().splitlines()
    y = 200
    d.text((W // 2, y), 'Environment 3D models from Sketchfab (CC BY 4.0):', font=F(SANS_B, 28), fill='white', anchor='mm'); y += 50
    for l in [l for l in lines if 'CCity' not in l]:
        t = l.split(' https')[0].replace(' (CC Attribution)', '')
        d.text((W // 2, y), t, font=F(SANS, 24), fill=G100, anchor='mm'); y += 36
    y += 30
    d.text((W // 2, y), 'Calibration data (Kaggle): BMKG Indonesia Climate · Asia Daily Weather (Open-Meteo) ·', font=F(SANS, 24), fill=G100, anchor='mm'); y += 36
    d.text((W // 2, y), 'ASHRAE Global Thermal Comfort DB II · Solar Power Generation Data', font=F(SANS, 24), fill=G100, anchor='mm'); y += 60
    d.text((W // 2, y), 'AeroGrove shelter modelled procedurally in Blender (CLI). Cooling figures are model estimates.', font=F(SANS_I if False else SANS, 24), fill=G300, anchor='mm')
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


def card_app(name, shot):
    im = bg(False); d = ImageDraw.Draw(im)
    d.text((140, 260), 'WEB APP', font=F(SANS_B, 30), fill=G700)
    d.text((140, 310), 'Monitor and control', font=F(SERIF, 58), fill=G900)
    d.text((140, 385), 'every module', font=F(SERIF, 58), fill=G900)
    y = 520
    for b in ['Live temperature, humidity & solar dashboard', 'Fan, water curtain & warm-light control', 'Data-calibrated cooling simulator', 'Field observation logbook (Firebase)']:
        d.ellipse((140, y + 14, 158, y + 32), fill=G500); d.text((180, y), b, font=F(SANS, 30), fill=(60, 90, 78)); y += 54
    d.text((140, y + 40), 'aero-grove.web.app', font=F(SANS_B, 40), fill=G700)
    if os.path.exists(shot):
        s = Image.open(shot).convert('RGB'); s.thumbnail((900, 620))
        x, yy = W - s.width - 120, (H - s.height) // 2
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x - 10, yy + 20, x + s.width + 10, yy + s.height + 40), 30, fill=(11, 61, 42, 80))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(24)))
        mask = Image.new('L', s.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, s.width, s.height), 22, fill=255)
        im.paste(s, (x, yy), mask)
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


BRAND = os.path.join(os.path.dirname(HERE), 'brand')

def card_logo(name, sub=None, extra=None):
    im = bg(True); d = ImageDraw.Draw(im)
    lg = Image.open(os.path.join(BRAND, 'aerogrove_logo_white.png')).convert('RGBA'); lg.thumbnail((1250, 400))
    im.alpha_composite(lg, ((W - lg.width) // 2, 300))
    y = 300 + lg.height + 60
    if sub:
        for l in wrap(d, sub, F(SANS_L, 34), 1400):
            d.text((W // 2, y), l, font=F(SANS_L, 34), fill=G100, anchor='mm'); y += 48
    if extra: d.text((W // 2, H - 110), extra, font=F(SANS_B, 32), fill=G300, anchor='mm')
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


# ---------------------------------------------------------------- segmen video
GRADE = 'eq=saturation=1.08:contrast=1.04,unsharp=5:5:0.4'

def seg_shot(tag, shot, dur, start=0.0, overlay=None, speed=1.0):
    files = sorted(glob.glob(os.path.join(FR, shot, 'f_*.png')))
    if not files: raise SystemExit('frame belum ada: ' + shot)
    first = int(os.path.basename(files[0])[2:-4])
    out = os.path.join(TMP, tag + '.mp4')
    pat = os.path.join(FR, shot, 'f_%04d.png')
    src_len = len(files) / FPS
    need = dur * speed + start
    loop = []
    vf = f'trim=start={start},setpts=(PTS-STARTPTS)/{speed}'
    if need > src_len:  # bila shot lebih pendek: perlambat sedikit
        vf = f'setpts=PTS*{need / src_len:.4f}/{speed}'
    vf += f',fps={FPS},{GRADE},scale={W}:{H}'
    cmd = ['ffmpeg', '-y', '-framerate', str(FPS), '-start_number', str(first), '-i', pat]
    if overlay:
        cmd += ['-loop', '1', '-framerate', str(FPS), '-i', overlay]
        fc = f'[0:v]{vf}[b];[1:v]format=rgba,fade=in:st=0.35:d=0.5:alpha=1,fade=out:st={dur - 0.8}:d=0.5:alpha=1[o];[b][o]overlay=0:0:shortest=1,format=yuv420p[v]'
        cmd += ['-filter_complex', fc, '-map', '[v]']
    else:
        cmd += ['-vf', vf + ',format=yuv420p']
    cmd += ['-t', f'{dur}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-an', out]
    run(cmd); return out, dur


def seg_card(tag, img, dur, zoom=True):
    out = os.path.join(TMP, tag + '.mp4')
    n = int(dur * FPS)
    vf = (f"scale=2304:1296,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}" if zoom else f'scale={W}:{H}')
    run(['ffmpeg', '-y', '-loop', '1', '-i', img, '-vf', vf + ',format=yuv420p', '-t', f'{dur}', '-r', str(FPS),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-an', out])
    return out, dur


def music(dur, out, mood='calm'):
    import music as mus
    wav = out.rsplit('.', 1)[0] + '.wav'
    mus.render('upbeat' if mood == 'upbeat' else 'calm', dur, wav)
    run(['ffmpeg', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '256k', out])


def assemble(segs, out, mood):
    ins, fc = [], ''
    for s, _ in segs: ins += ['-i', s]
    total = segs[0][1]; last = '[0:v]'
    for i in range(1, len(segs)):
        off = total - XF
        lab = f'[x{i}]'
        fc += f'{last}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{lab};'
        last = lab; total = off + segs[i][1]
    fc += f'{last}fade=in:d=0.3,fade=out:st={total - 1.0}:d=1.0,format=yuv420p[v]'
    aud = os.path.join(TMP, f'music_{mood}.m4a'); music(total + 0.5, aud, mood)
    run(['ffmpeg', '-y', *ins, '-i', aud, '-filter_complex', fc, '-map', '[v]', '-map', f'{len(segs)}:a',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out])
    print('OK', out, f'{total:.1f}s')


# ---------------------------------------------------------------- naskah
def showreel():
    S = []
    S.append(seg_shot('sr_logo', 'LOGO_intro', 6.5))
    S.append(seg_shot('sr1', 'A01_establish', 4.0))
    S.append(seg_shot('sr2', 'A02_orbit', 4.0, start=0.5, speed=1.2))
    S.append(seg_shot('sr3', 'A03_modules', 3.5, overlay=lower_third('o_sr3', 'Lapisan hidup', 'Tanaman aromatik vertikal'), speed=1.2))
    S.append(seg_shot('sr4', 'A05_airflow', 3.5, speed=1.2))
    S.append(seg_shot('sr5', 'S03_explode', 4.5, start=0.2, overlay=lower_third('o_sr5', 'Modular', 'Terakota · Bambu · Tanaman · Kipas')))
    S.append(seg_shot('sr6', 'A04_backfan', 3.0, speed=1.3))
    S.append(seg_shot('sr7', 'A06_roof', 3.0, speed=1.3, overlay=lower_third('o_sr7', 'Mandiri energi', 'Panel surya + baterai')))
    S.append(seg_shot('sr8', 'B03_orbit', 3.0, speed=1.3))
    S.append(seg_shot('sr9', 'C01_establish', 3.0, speed=1.3))
    S.append(seg_shot('sr10', 'C02_corridor', 3.0, speed=1.3))
    S.append(seg_shot('sr11', 'A07_wide_bus', 4.0))
    S.append(seg_card('sr_end', card_logo('c_sr_end', TITLE_EN, 'aero-grove.web.app'), 5))
    assemble(S, os.path.join(OUT, 'AeroGrove_Showreel.mp4'), 'upbeat')


def profile():
    S = []
    S.append(seg_shot('p_logo', 'LOGO_intro', 6.5))
    S.append(seg_card('p_open', card_title('c_p_open', 'Company Profile', 'AeroGrove', TITLE_EN, extra='SMA Negeri 1 Surakarta · SMA Negeri 7 Surakarta'), 6))
    S.append(seg_shot('p1', 'A07_wide_bus', 5, overlay=lower_third('o_p1', 'Masalah', 'Kota tropis makin panas',
             'Suhu maksimum harian Surakarta rata-rata 31–33°C (BMKG 2010–2020); di kota besar Jawa suhu terasa mencapai 35–39°C.')))
    S.append(seg_shot('p2', 'A01_establish', 5, overlay=lower_third('o_p2', 'Urban Heat Island', 'Halte bus: panas, terbuka, tanpa AC',
             'Aspal dan beton menyimpan panas, sedangkan penunggu bus tidak punya tempat berteduh yang sejuk.')))
    S.append(seg_shot('p3', 'S01_turntable', 5, overlay=lower_third('o_p3', 'Solusi', 'AeroGrove: dinding pendingin modular',
             'Pendinginan evaporatif pasif berbasis material alami dan tanaman, ditenagai matahari.')))
    S.append(seg_card('p_layers', card_layers('c_layers'), 6))
    S.append(seg_shot('p4', 'S03_explode', 5, overlay=lower_third('o_p4', 'Modular', 'Setiap lapisan bisa dilepas & diganti')))
    S.append(seg_shot('p5', 'A04_backfan', 5, overlay=lower_third('o_p5', 'Cara kerja', 'Tirai air mengalir seperti hujan',
             'Kipas di belakang mendorong udara melewati terakota–serabut kelapa yang basah.')))
    S.append(seg_shot('p6', 'A05_airflow', 5, overlay=lower_third('o_p6', 'Hasil', 'Udara keluar ±4–5°C lebih sejuk',
             'Estimasi model bola basah pada 33°C / RH 60%. Akan divalidasi dengan pengukuran lapangan.')))
    S.append(seg_shot('p7', 'A06_roof', 5, overlay=lower_third('o_p7', 'Energi', 'Panel surya + baterai + lampu hangat',
             'Rata-rata ±5,3 jam matahari puncak per hari di Jawa (Open-Meteo 2023–2026).')))
    S.append(seg_card('p_case1', card_case('c_case1', 1, 'Halte Bus Kota', 'Halte di koridor jalan utama Surakarta: ruang tunggu terbuka dengan paparan matahari tinggi.',
             ['Dinding pendingin di belakang bangku', 'Atap panel surya + lampu warm light', 'Aroma lavender & peppermint saat menunggu']), 5))
    S.append(seg_shot('p8', 'A02_orbit', 5))
    S.append(seg_shot('p9', 'A08_people', 4.5, overlay=lower_third('o_p9', 'Studi kasus 01', 'Menunggu bus jadi lebih nyaman')))
    S.append(seg_shot('p10', 'A03_modules', 4.5))
    S.append(seg_card('p_case2', card_case('c_case2', 2, 'Taman Kota', 'Paviliun teduh di taman publik sebagai titik istirahat sejuk bagi pengunjung.',
             ['Menyatu dengan lanskap hijau', 'Tempat duduk dengan hembusan angin sejuk', 'Edukasi tanaman aromatik']), 5))
    S.append(seg_shot('p11', 'B01_establish', 4.5))
    S.append(seg_shot('p12', 'B02_walk', 4.5, overlay=lower_third('o_p12', 'Studi kasus 02', 'Titik sejuk di tengah taman')))
    S.append(seg_shot('p13', 'B04_detail', 4.5))
    S.append(seg_card('p_case3', card_case('c_case3', 3, 'Lapangan Sekolah', 'Koridor modul AeroGrove di halaman sekolah untuk kegiatan luar ruang siswa.',
             ['Tiga modul berjajar membentuk koridor sejuk', 'Media belajar energi terbarukan', 'Mendukung sekolah ramah lingkungan']), 5))
    S.append(seg_shot('p14', 'C01_establish', 4.5))
    S.append(seg_shot('p15', 'C02_corridor', 4.5, overlay=lower_third('o_p15', 'Studi kasus 03', 'Koridor sejuk untuk siswa')))
    S.append(seg_shot('p16', 'C03_students', 4))
    S.append(seg_card('p_app', card_app('c_app', os.path.join(HERE, 'tex', 'app_dashboard.png')), 6))
    S.append(seg_card('p_team', card_team('c_team'), 6))
    S.append(seg_shot('p17', 'S02_front', 4.5))
    S.append(seg_card('p_credit', card_credits('c_credit'), 5, zoom=False))
    S.append(seg_card('p_end', card_logo('c_p_end', 'Udara sejuk dari alam, untuk ruang publik tropis.', 'aero-grove.web.app'), 5))
    assemble(S, os.path.join(OUT, 'AeroGrove_CompanyProfile.mp4'), 'calm')


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('showreel', 'all'): showreel()
    if what in ('profile', 'all'): profile()
    if what == 'cards':
        for f in (lambda: card_title('t1', 'Company Profile', 'AeroGrove', TITLE_EN, extra='x'), lambda: card_layers('t2'),
                  lambda: card_team('t3'), lambda: card_credits('t4'), lambda: card_case('t5', 1, 'Halte Bus Kota', 'desc desc', ['a', 'b']),
                  lambda: lower_third('t6', 'Hasil', 'Udara keluar ±4–5°C lebih sejuk', 'Estimasi model bola basah pada 33°C / RH 60%.'),
                  lambda: card_app('t7', os.path.join(HERE, 'tex', 'app_dashboard.png'))):
            print(f())
