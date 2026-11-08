"""Build the HyperFrames company-profile project from the voice-over timings.
  python tools/build_hf.py
Writes index.html + compositions/*.html. Visual sources in assets/: clips/<shot>.mp4 (Blender),
cards/*.png (PIL cards), vo/*.mp3 + vo.json (edge-tts), music/calm.wav.
"""
import json, os, html

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = {r['id']: r for r in json.load(open(os.path.join(HERE, 'assets', 'vo', 'vo.json'), encoding='utf-8'))}
LEAD, GAP, TAIL, XF = 0.55, 0.38, 0.75, 0.45

# scene = (id, kind, visual, vo_ids, kicker, fixed_duration)
#   kind: video (visual = list of shots) | comp (visual = composition file) | card (visual = png)
SCENES = [
    ('logo', 'video', ['LOGO_intro'], [], None, 6.5),
    ('title', 'card', 'c_p_open.png', ['intro'], None, None),
    ('problem', 'video', ['A07_wide_bus'], ['problem'], 'The problem', None),
    ('heat', 'video', ['A01_establish'], ['uhi'], 'Urban heat island', None),
    ('solution', 'video', ['S01_turntable'], ['solution'], 'The solution', None),
    ('airflow', 'comp', 'airflow', ['how1', 'how2'], None, None),
    ('layers', 'video', ['S03_explode'], ['layers'], 'Four layers', None),
    ('modular', 'comp', 'modular', ['mod1', 'mod2', 'mod3', 'mod4'], None, None),
    ('assemble', 'video', ['S04_modular'], ['assemble'], 'Modular assembly', None),
    ('result', 'video', ['A05_airflow', 'A03_modules'], ['result'], 'The result', None),
    ('energy', 'video', ['A06_roof', 'A04_backfan'], ['energy'], 'Solar powered', None),
    ('uhi', 'comp', 'uhi', ['uhi0', 'uhi1', 'uhi2', 'uhi3', 'uhi4'], None, None),
    ('case1', 'video', ['A02_orbit', 'A08_people'], ['case1'], 'Case study 01 · City bus stop', None),
    ('case2', 'video', ['B01_establish', 'B02_walk', 'B04_detail'], ['case2'], 'Case study 02 · City park', None),
    ('case3', 'video', ['C01_establish', 'C02_corridor', 'C03_students'], ['case3'], 'Case study 03 · School yard', None),
    ('app', 'card', 'c_app.png', ['app'], None, None),
    ('team', 'card', 'c_team.png', ['team'], None, None),
    ('outro', 'video', ['S02_front'], ['outro'], None, None),
    ('endcard', 'card', 'c_p_end.png', [], None, 4.5),
    ('credits', 'card', 'c_credit.png', [], None, 5.0),
]

# ------------------------------------------------------------------ timing
t = 0.0
plan = []
for sid, kind, vis, vos, kicker, fixed in SCENES:
    lines, cur = [], LEAD
    for v in vos:
        lines.append((v, cur)); cur += VO[v]['duration'] + GAP
    dur = fixed if fixed else cur - GAP + TAIL
    start = max(0.0, t - (XF if plan else 0))
    plan.append(dict(id=sid, kind=kind, vis=vis, vos=lines, kicker=kicker, start=round(start, 3), dur=round(dur + (XF if plan else 0), 3)))
    t = start + dur + (XF if len(plan) > 1 else 0)
TOTAL = round(plan[-1]['start'] + plan[-1]['dur'], 2)


def word_t(sc, vo_id, needle, end=False):
    """Local time (within scene) when a word containing `needle` is spoken."""
    for v, off in sc['vos']:
        if v == vo_id:
            for w in VO[v]['words']:
                if needle.lower() in w['text'].lower():
                    return round(off + (w['end'] if end else w['start']), 3)
            return round(off, 3)
    raise KeyError(vo_id)


def esc(s): return html.escape(s, quote=True)


# ------------------------------------------------------------------ root
root = []
z = 1
tl_root = []
for sc in plan:
    sid, s, d = sc['id'], sc['start'], sc['dur']
    if sc['kind'] == 'video':
        shots = sc['vis']; seg = d / len(shots)
        for k, shot in enumerate(shots):
            st = s + k * seg; sd = seg + (XF if k < len(shots) - 1 else 0)
            rate = min(1.0, max(0.55, 5.0 / sd)) if shot != 'LOGO_intro' else 1.0
            vid = f'v-{sid}-{k}'
            root.append(f'<video id="{vid}" class="clip" src="assets/clips/{shot}.mp4" data-start="{st:.3f}" data-duration="{sd:.3f}" '
                        f'data-playback-rate="{rate:.3f}" data-track-index="1" muted playsinline style="z-index:{z}"></video>')
            if st > 0: tl_root.append(f'tl.fromTo("#{vid}", {{opacity: 0}}, {{opacity: 1, duration: {XF}, ease: "sine.inOut"}}, {st:.3f});')
            z += 1
    elif sc['kind'] == 'card':
        cid = f'card-{sid}'
        open(os.path.join(HERE, 'compositions', f'{cid}.html'), 'w', encoding='utf-8').write(f"""<template>
  <style>#root {{ position: absolute; inset: 0; overflow: hidden; background: #0b3d2a; }} #root img {{ width: 1920px; height: 1080px; display: block; }}</style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
    <img id="{cid}-img" src="assets/cards/{sc['vis']}" alt="" data-layout-allow-overflow>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{cid}-img", {{scale: 1.0}}, {{scale: 1.045, duration: {d:.3f}, ease: "none"}}, 0);
    window.__timelines["{cid}"] = tl;
  </script>
</template>
""")
        root.append(f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" class="clip" '
                    f'data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="1" data-track-kind="graphics" '
                    f'data-width="1920" data-height="1080" style="z-index:{z}"></div>')
        tl_root.append(f'tl.fromTo("#{cid}", {{opacity: 0}}, {{opacity: 1, duration: {XF}, ease: "sine.inOut"}}, {s:.3f});')
        z += 1
    else:
        root.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sc["vis"]}.html" class="clip" '
                    f'data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="1" data-track-kind="graphics" '
                    f'data-width="1920" data-height="1080" style="z-index:{z}"></div>')
        tl_root.append(f'tl.fromTo("#{sid}", {{opacity: 0}}, {{opacity: 1, duration: {XF}, ease: "sine.inOut"}}, {s:.3f});')
        z += 1

# voice-over + music (ducked under the voice)
audio = []
vo_windows = []
for sc in plan:
    for v, off in sc['vos']:
        a = sc['start'] + off
        audio.append(f'<audio id="vo-{v}" class="clip" src="{VO[v]["src"]}" data-start="{a:.3f}" data-duration="{VO[v]["duration"]:.3f}" data-volume="1" data-track-index="5"></audio>')
        vo_windows.append((a, a + VO[v]['duration']))
pts = [{'t': 0, 'v': 1.0}, {'t': 6.0, 'v': 1.0}]
BED, DUCK = 0.42, 0.13
for a, b in vo_windows:
    pts += [{'t': round(max(a - 0.35, 0), 3), 'v': BED}, {'t': round(a, 3), 'v': DUCK}, {'t': round(b, 3), 'v': DUCK}, {'t': round(b + 0.45, 3), 'v': BED}]
pts.append({'t': round(TOTAL, 3), 'v': BED})
# merge overlapping points (keep time order)
pts = sorted({p['t']: p for p in pts}.values(), key=lambda p: p['t'])
auto = json.dumps({'version': 1, 'lanes': [{'target': 'volume', 'points': pts}]})
audio.append(f"<audio id=\"music\" class=\"clip\" src=\"assets/music/calm.wav\" data-start=\"0\" data-duration=\"{TOTAL:.3f}\" data-volume=\"1\" "
             f"data-fade-out=\"3\" data-track-index=\"6\" data-automation='{auto}'></audio>")

# overlays: kicker chips + captions (one host each)
root.append(f'<div id="labels" data-composition-id="labels" data-composition-src="compositions/labels.html" class="clip" data-start="0" '
            f'data-duration="{TOTAL:.3f}" data-track-index="3" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:900"></div>')
root.append(f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" class="clip" data-start="0" '
            f'data-duration="{TOTAL:.3f}" data-track-index="4" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:950"></div>')

index = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --ground: #0b3d2a; --ink: #ffffff; --g500: #2fa873; --g300: #94dcb7; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: var(--ground); }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: Inter, sans-serif; }}
      #bg {{ position: absolute; inset: 0; background: #0b3d2a; }}
      video {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }}
      .card {{ position: absolute; inset: 0; overflow: hidden; }}
      .card img {{ width: 1920px; height: 1080px; display: block; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1920" data-height="1080" data-fps="30">
      <div id="bg"></div>
      {chr(10).join('      ' + x for x in root).strip()}
      {chr(10).join('      ' + x for x in audio).strip()}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join('      ' + x for x in tl_root).strip()}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(index)

# ------------------------------------------------------------------ captions
groups = []
for sc in plan:
    for v, off in sc['vos']:
        ws = VO[v]['words']; base = sc['start'] + off
        cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            brk = (len(cur) >= 6 or i == len(ws) - 1 or w['text'].endswith(('.', ',', ':', '?'))
                   or (i + 1 < len(ws) and ws[i + 1]['start'] - w['end'] > 0.15 and len(cur) >= 3))
            if brk:
                groups.append((round(base + cur[0]['start'] - 0.05, 3), round(base + cur[-1]['end'] + 0.18, 3), ' '.join(x['text'] for x in cur)))
                cur = []
# keep one group visible at a time
fixed = []
for i, (a, b, txt) in enumerate(groups):
    if i + 1 < len(groups): b = min(b, groups[i + 1][0] - 0.02)
    fixed.append((a, b, txt))
cap_html, cap_js = [], []
for i, (a, b, txt) in enumerate(fixed):
    cap_html.append(f'<div id="cg{i}" class="cg"><span>{esc(txt)}</span></div>')
    cap_js.append(f'tl.set("#cg{i}", {{visibility: "visible"}}, {a}); tl.fromTo("#cg{i} span", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.18, ease: "power2.out"}}, {a});'
                  f' tl.to("#cg{i} span", {{opacity: 0, duration: 0.12, ease: "power2.in"}}, {round(b - 0.12, 3)}); tl.set("#cg{i}", {{visibility: "hidden"}}, {b});')
open(os.path.join(HERE, 'compositions', 'captions.html'), 'w', encoding='utf-8').write(f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cg {{ position: absolute; left: 0; right: 0; bottom: 92px; text-align: center; visibility: hidden; overflow: visible; }}
    .cg span {{ display: inline-block; max-width: 1500px; padding: 12px 30px; border-radius: 18px; background: rgba(8, 40, 28, 0.62);
               color: #fff; font-family: Inter, sans-serif; font-weight: 700; font-size: 46px; line-height: 1.25; letter-spacing: -0.01em; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>
    {chr(10).join('    ' + x for x in cap_html).strip()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in cap_js).strip()}
    window.__timelines["captions"] = tl;
  </script>
</template>
''')

# ------------------------------------------------------------------ kicker labels
lab_html, lab_js = [], []
for sc in plan:
    if not sc['kicker']: continue
    a = round(sc['start'] + 0.6, 3); b = round(sc['start'] + sc['dur'] - 0.5, 3); i = sc['id']
    lab_html.append(f'<div id="lb-{i}" class="lb"><div id="lb-{i}-in" class="chip"><i></i>{esc(sc["kicker"])}</div></div>')
    lab_js.append(f'tl.set("#lb-{i}", {{visibility: "visible"}}, {a}); tl.fromTo("#lb-{i}-in", {{opacity: 0, x: -30}}, {{opacity: 1, x: 0, duration: 0.45, ease: "power3.out"}}, {a});'
                  f' tl.to("#lb-{i}-in", {{opacity: 0, x: -16, duration: 0.3, ease: "power2.in"}}, {round(b - 0.3, 3)}); tl.set("#lb-{i}", {{visibility: "hidden"}}, {b});')
open(os.path.join(HERE, 'compositions', 'labels.html'), 'w', encoding='utf-8').write(f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .lb {{ position: absolute; left: 110px; top: 96px; visibility: hidden; }}
    .chip {{ display: inline-flex; align-items: center; gap: 16px; padding: 14px 28px 14px 20px; border-radius: 999px;
             background: rgba(255, 255, 255, 0.92); color: #0b3d2a; font-family: Inter, sans-serif; font-weight: 700;
             font-size: 30px; letter-spacing: 0.06em; text-transform: uppercase; box-shadow: 0 10px 30px rgba(0,0,0,.18); }}
    .chip i {{ width: 14px; height: 14px; border-radius: 50%; background: #2fa873; box-shadow: 0 0 0 6px rgba(47,168,115,.22); }}
  </style>
  <div id="root" data-composition-id="labels" data-width="1920" data-height="1080">
    {chr(10).join('    ' + x for x in lab_html).strip()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + x for x in lab_js).strip()}
    window.__timelines["labels"] = tl;
  </script>
</template>
''')

# ------------------------------------------------------------------ explainer scenes
import explainers
SC = {p['id']: p for p in plan}
for name in ('airflow', 'modular', 'uhi'):
    sc = SC[name]
    src = getattr(explainers, name)(lambda v, n, end=False, _sc=sc: word_t(_sc, v, n, end), sc['dur'])
    open(os.path.join(HERE, 'compositions', f'{name}.html'), 'w', encoding='utf-8').write(src)

json.dump(plan, open(os.path.join(HERE, 'tools', 'plan.json'), 'w'), indent=1)
print('TOTAL', TOTAL, 's,', len(plan), 'scenes,', len(fixed), 'caption groups')
for p in plan: print(f"  {p['id']:9s} {p['start']:7.2f} +{p['dur']:5.2f}")
