"""Animated SVG/GSAP explainer scenes for the AeroGrove company profile.
Each function gets T(vo_id, word, end=False) -> local seconds, and the scene duration; returns a scene file.
Numbers: outlet temperature from the AeroGrove wet-bulb model at 33 °C / 60 % RH (≈28.2 °C)."""
import math

CSS = '''
    #root { position: absolute; inset: 0; overflow: hidden; font-family: Inter, sans-serif;
            background: radial-gradient(1100px 700px at 75% 20%, #dff3e8, transparent 70%), linear-gradient(180deg, #fbfefc, #e9f6ef); }
    .kick { position: absolute; left: 120px; top: 92px; font-weight: 700; font-size: 28px; letter-spacing: .14em; text-transform: uppercase; color: #17694a; }
    .head { position: absolute; left: 120px; top: 132px; font-family: "Playfair Display", serif; font-weight: 700; font-size: 60px; color: #0b3d2a; }
    svg { position: absolute; left: 0; top: 0; }
    .lbl { font-family: Inter, sans-serif; font-weight: 700; font-size: 30px; fill: #0b3d2a; }
    .sub { font-family: Inter, sans-serif; font-weight: 500; font-size: 29px; fill: #3c6b58; }
'''


DARK = '''
    #root { background: radial-gradient(1000px 650px at 20% 10%, #1b6b4b, transparent 70%), linear-gradient(180deg, #0f4a33, #082d1f); }
    .kick { color: #94dcb7; } .head { color: #fff; } .lbl { fill: #fff; } .sub { fill: #c8eedb; }
'''


def page(cid, dur, body, js, dark=False, kicker='', head=''):
    return f'''<template>
  <style>{CSS}{DARK if dark else ''}</style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
    <div id="{cid}-kick" class="kick">{kicker}</div>
    <div id="{cid}-head" class="head">{head}</div>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{cid}-kick", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.5, ease: "power3.out"}}, 0.25);
    tl.fromTo("#{cid}-head", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.6, ease: "power3.out"}}, 0.35);
{js}
    tl.to({{}}, {{duration: 0.01}}, {dur - 0.05:.2f});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
'''


def pop(sel, t, d=0.5, fr='{opacity: 0, scale: 0.85}', to='{opacity: 1, scale: 1}', ease='back.out(1.6)'):
    to = to[:-1] + f', duration: {d}, ease: "{ease}", transformOrigin: "50% 50%"}}'
    return f'    tl.fromTo("{sel}", {fr}, {to}, {t:.3f});'


def fade(sel, t, d=0.45, y=12):
    return f'    tl.fromTo("{sel}", {{opacity: 0, y: {y}}}, {{opacity: 1, y: 0, duration: {d}, ease: "power2.out"}}, {t:.3f});'


def draw(sel, t, d=0.9, length=1400):
    return f'    tl.fromTo("{sel}", {{strokeDasharray: {length}, strokeDashoffset: {length}}}, {{strokeDashoffset: 0, duration: {d}, ease: "power2.inOut"}}, {t:.3f});'


def flow(sel, t0, dur, period=0.9, dash='26 22'):
    """Seek-safe flowing dashes: a finite tween of dashoffset across the scene."""
    n = max(1, int(dur / period))
    return (f'    tl.set("{sel}", {{strokeDasharray: "{dash}"}}, 0);\n'
            f'    tl.fromTo("{sel}", {{strokeDashoffset: 0}}, {{strokeDashoffset: {-48 * n}, duration: {dur:.2f}, ease: "none"}}, {t0:.3f});')


# ---------------------------------------------------------------- 1. airflow cross-section
def airflow(T, dur):
    cid = 'airflow'
    t_fan, t_tube, t_water, t_layers = T('how1', 'fan'), T('how1', 'porous'), T('how1', 'water'), T('how1', 'kept')
    t_evap, t_heat, t_cool = T('how2', 'evaporates'), T('how2', 'absorbs'), T('how2', 'cooler')
    Y = 520
    hot = ''.join(f'<path id="af-hot{i}" d="M 120 {Y - 120 + i * 80} C 220 {Y - 150 + i * 80}, 320 {Y - 90 + i * 80}, 470 {Y - 120 + i * 80}" '
                  f'stroke="#e8743b" stroke-width="10" fill="none" stroke-linecap="round"/>' for i in range(4))
    cool = ''.join(f'<path id="af-cool{i}" d="M 1420 {Y - 120 + i * 80} C 1520 {Y - 150 + i * 80}, 1640 {Y - 90 + i * 80}, 1790 {Y - 120 + i * 80}" '
                   f'stroke="#3fb6e6" stroke-width="10" fill="none" stroke-linecap="round"/>' for i in range(4))
    blades = ''.join(f'<path d="M 0 0 C 20 -30, 70 -40, 90 -8 C 60 0, 25 8, 0 0 Z" fill="#9fb3aa" transform="rotate({a})"/>' for a in range(0, 360, 72))
    tubes = ''.join(f'''<g id="af-tube{i}"><rect x="760" y="{Y - 175 + i * 120}" width="380" height="104" rx="52" fill="#c46a3a"/>
        <rect x="770" y="{Y - 160 + i * 120}" width="360" height="74" rx="37" fill="#7a3415"/>
        <path id="af-in{i}" d="M 790 {Y - 123 + i * 120} L 1110 {Y - 123 + i * 120}" stroke="#ef8a3d" stroke-width="8" stroke-linecap="round"/></g>''' for i in range(3))
    pores = ''.join(f'<circle cx="{775 + (k * 37) % 360}" cy="{Y - 172 + (k * 53) % 330}" r="3" fill="#5a240c" opacity=".45"/>' for k in range(60))
    drops = ''.join(f'<ellipse id="af-d{k}" class="af-drop" cx="{775 + k * 30}" cy="{Y - 210}" rx="5" ry="10" fill="#58b7e0"/>' for k in range(12))
    vapor = ''.join(f'<circle id="af-v{k}" cx="{790 + k * 34}" cy="{Y - 200}" r="{6 + (k % 3) * 2}" fill="#ffffff" stroke="#9ed8ef" stroke-width="2"/>' for k in range(10))
    leaves = ''.join(f'<ellipse cx="{1290 + (k % 2) * 34}" cy="{Y - 160 + k * 46}" rx="26" ry="14" fill="{["#2fa873", "#1f8a5e", "#5cc493"][k % 3]}" transform="rotate({-30 + (k % 2) * 60} {1290 + (k % 2) * 34} {Y - 160 + k * 46})"/>' for k in range(8))
    body = f'''    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <g id="af-hotg">{hot}
        <text class="lbl" x="120" y="{Y + 240}">Hot air</text><text id="af-tin" class="sub" x="120" y="{Y + 278}">33.0 °C · 60 % RH</text></g>
      <g id="af-fan" transform="translate(600 {Y - 2})"><circle r="118" fill="#e6efea" stroke="#0b3d2a" stroke-width="10"/>
        <g id="af-blades">{blades}</g><circle r="16" fill="#0b3d2a"/></g>
      <text id="af-fanl" class="lbl" x="520" y="{Y + 175}">Solar fan</text>
      <rect id="af-mat" x="726" y="{Y - 185}" width="26" height="370" rx="6" fill="#5f8a50"/>
      <text id="af-matl" class="sub" x="750" y="{Y - 196}" text-anchor="end">wet coir mat</text>
      <g id="af-tubes">{tubes}{pores}</g>
      <text id="af-tubel" class="lbl" x="770" y="{Y + 205}">Terracotta + coir tubes</text>
      <g id="af-water"><rect x="760" y="{Y - 232}" width="380" height="16" rx="8" fill="#58b7e0"/>{drops}</g>
      <text id="af-waterl" class="sub" x="880" y="{Y - 250}">water curtain</text>
      <g id="af-vapor">{vapor}</g>
      <g id="af-layers"><rect x="1180" y="{Y - 190}" width="18" height="370" rx="9" fill="#c9a85c"/><rect x="1210" y="{Y - 190}" width="18" height="370" rx="9" fill="#c9a85c"/>{leaves}</g>
      <text id="af-layl" class="sub" x="1170" y="{Y + 215}">bamboo · plants</text>
      <g id="af-coolg">{cool}
        <text class="lbl" x="1460" y="{Y + 240}">Cool air</text><text id="af-tout" class="sub" x="1460" y="{Y + 278}">≈ 28.2 °C</text></g>
      <g id="af-badge" transform="translate(1600 250)"><circle r="88" fill="#17694a"/>
        <text x="0" y="-6" text-anchor="middle" font-family="Inter" font-weight="900" font-size="54" fill="#fff">−4.8</text>
        <text x="0" y="34" text-anchor="middle" font-family="Inter" font-weight="700" font-size="28" fill="#c8eedb">°C cooler</text></g>
    </svg>'''
    js = [fade('#af-hotg', 0.6, 0.6),
          flow('#af-hotg path', 0.6, dur - 0.7),
          pop('#af-fan', t_fan, 0.55), fade('#af-fanl', t_fan + 0.1),
          f'    tl.fromTo("#af-blades", {{rotation: 0}}, {{rotation: {int(dur * 540)}, duration: {dur - t_fan:.2f}, ease: "none", svgOrigin: "0 0"}}, {t_fan:.3f});',
          fade('#af-mat', T('how1', 'coir'), 0.45, 0), fade('#af-matl', T('how1', 'coir') + 0.1),
          pop('#af-tubes', t_tube, 0.6, '{opacity: 0, x: 40}', '{opacity: 1, x: 0}', 'power3.out'), fade('#af-tubel', t_tube + 0.15),
          flow('#af-tubes path', t_tube, dur - t_tube),
          fade('#af-water', t_water, 0.4), fade('#af-waterl', t_water + 0.1)]
    n = int((dur - t_water) / 0.85)
    for k in range(12):
        js.append(f'    tl.fromTo("#af-d{k}", {{y: 0, opacity: 0.9}}, {{y: 400, opacity: 0.2, duration: 0.85, ease: "power1.in", repeat: {n}}}, {t_water + (k % 4) * 0.21:.3f});')
    js += [pop('#af-layers', t_layers, 0.5, '{opacity: 0, x: 30}', '{opacity: 1, x: 0}', 'power3.out'), fade('#af-layl', t_layers + 0.1)]
    nv = int((dur - t_evap) / 1.6)
    for k in range(10):
        js.append(f'    tl.fromTo("#af-v{k}", {{y: 0, opacity: 0}}, {{y: -120, opacity: 0.0, duration: 1.6, ease: "sine.out", repeat: {nv}, keyframes: {{opacity: [0, 0.95, 0]}}}}, {t_evap + (k % 5) * 0.3:.3f});')
    js += [f'    tl.fromTo("#af-tubes path", {{stroke: "#ef8a3d"}}, {{stroke: "#3fb6e6", duration: 1.4, ease: "sine.inOut"}}, {t_heat:.3f});',
           fade('#af-coolg', t_heat + 0.5, 0.6), flow('#af-coolg path', t_heat + 0.5, dur - t_heat - 0.6),
           pop('#af-badge', t_cool - 0.3, 0.6)]
    return page(cid, dur, body, '\n'.join(js), kicker='How it works', head='Evaporative cooling, step by step')


# ---------------------------------------------------------------- 2. modularity
def module_svg(pid, x, y, s, planted=True, bolts=True):
    """One 1×1 m cassette at (x,y) with side s px: bamboo frame, 3×3 tubes, 5 planted (checkerboard)."""
    p = s / 3
    out = [f'<g id="{pid}"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * .03:.1f}" fill="#f3e6c4" stroke="#b8954a" stroke-width="{s * .045:.1f}"/>']
    for r in range(3):
        for c in range(3):
            cx, cy = x + p / 2 + c * p, y + p / 2 + r * p
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{p * .42:.1f}" fill="#c46a3a"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{p * .3:.1f}" fill="#6e2e12"/>')
            if planted and (r + c) % 2 == 0:
                out.append(f'<g class="{pid}-leaf">' + ''.join(
                    f'<ellipse cx="{cx + math.cos(a) * p * .16:.1f}" cy="{cy + math.sin(a) * p * .16:.1f}" rx="{p * .17:.1f}" ry="{p * .09:.1f}" '
                    f'fill="{["#2fa873", "#1f8a5e", "#5cc493"][i % 3]}" transform="rotate({math.degrees(a):.0f} {cx + math.cos(a) * p * .16:.1f} {cy + math.sin(a) * p * .16:.1f})"/>'
                    for i, a in enumerate([k * 2 * math.pi / 5 + 0.3 for k in range(5)])) + '</g>')
    if bolts:
        for (bx, by) in ((x, y), (x + s, y), (x, y + s), (x + s, y + s)):
            out.append(f'<circle class="bolt" cx="{bx:.1f}" cy="{by:.1f}" r="{max(5, s * .035):.1f}" fill="#24302b"/>')
    out.append('</g>')
    return ''.join(out)


def modular(T, dur):
    cid = 'modular'
    S, X, Y = 440, 400, 330
    p = S / 3
    big = [f'<g id="md-frame"><rect x="{X}" y="{Y}" width="{S}" height="{S}" rx="14" fill="#f3e6c4" stroke="#b8954a" stroke-width="22"/></g>']
    tubes, leaves = [], []
    for r in range(3):
        for c in range(3):
            cx, cy = X + p / 2 + c * p, Y + p / 2 + r * p
            tubes.append(f'<g class="md-tube"><circle cx="{cx}" cy="{cy}" r="{p * .42:.1f}" fill="#c46a3a"/><circle cx="{cx}" cy="{cy}" r="{p * .3:.1f}" fill="#6e2e12"/></g>')
            if (r + c) % 2 == 0:
                leaves.append(f'<g class="md-leaf">' + ''.join(
                    f'<ellipse cx="{cx + math.cos(a) * 24:.1f}" cy="{cy + math.sin(a) * 24:.1f}" rx="26" ry="13" fill="{["#2fa873", "#1f8a5e", "#5cc493"][i % 3]}" '
                    f'transform="rotate({math.degrees(a):.0f} {cx + math.cos(a) * 24:.1f} {cy + math.sin(a) * 24:.1f})"/>' for i, a in enumerate([k * 1.2566 + .3 for k in range(5)])) + '</g>')
    dims = (f'<g id="md-dim"><path d="M {X} {Y + S + 46} L {X + S} {Y + S + 46}" stroke="#0b3d2a" stroke-width="3"/>'
            f'<path d="M {X} {Y + S + 34} v 24 M {X + S} {Y + S + 34} v 24" stroke="#0b3d2a" stroke-width="3"/>'
            f'<text class="lbl" x="{X + S / 2}" y="{Y + S + 92}" text-anchor="middle">1 m</text>'
            f'<path d="M {X - 46} {Y} L {X - 46} {Y + S}" stroke="#0b3d2a" stroke-width="3"/>'
            f'<path d="M {X - 58} {Y} h 24 M {X - 58} {Y + S} h 24" stroke="#0b3d2a" stroke-width="3"/>'
            f'<text class="lbl" x="{X - 70}" y="{Y + S / 2 + 10}" text-anchor="end">1 m</text></g>')
    drip = (f'<g id="md-drip"><rect x="{X - 10}" y="{Y - 34}" width="{S + 20}" height="14" rx="7" fill="#58b7e0"/>'
            + ''.join(f'<ellipse id="md-dr{k}" cx="{X + 30 + k * 60}" cy="{Y - 14}" rx="5" ry="9" fill="#58b7e0"/>' for k in range(8)) + '</g>')
    fan = (f'<g id="md-fan"><circle cx="{X + S + 70}" cy="{Y + S / 2}" r="58" fill="none" stroke="#7d918a" stroke-width="6" stroke-dasharray="12 10"/>'
           f'<text class="sub" x="{X + S + 70}" y="{Y + S / 2 + 98}" text-anchor="middle">DC fan (behind)</text></g>')
    notes = [('md-n1', T('mod2', 'nine'), '9 terracotta–coir tubes'), ('md-n2', T('mod2', 'bamboo'), 'Bamboo frame'),
             ('md-n3', T('mod2', 'drip'), 'Wet coir mat + own drip line'), ('md-n4', T('mod2', 'fan'), 'Small DC fan'),
             ('md-n5', T('mod3', 'Five'), '5 planted · 4 open for airflow')]
    nsvg = ''.join(f'<g id="{i}"><circle cx="1110" cy="{360 + k * 82}" r="11" fill="#2fa873"/><text class="lbl" x="1138" y="{371 + k * 82}">{txt}</text></g>'
                   for k, (i, _, txt) in enumerate(notes))
    # wall of 6 × 2 cassettes
    gs, gx, gy = 190, 960 - 3 * 190, 330
    grid = ''.join(module_svg(f'md-m{k}', gx + (k % 6) * gs, gy + (k // 6) * gs, gs - 6) for k in range(12))
    manifold = f'<path id="md-water" d="M {gx - 30} {gy - 30} L {gx + 6 * gs + 24} {gy - 30}" stroke="#3fa9d9" stroke-width="14" stroke-linecap="round" fill="none"/>'
    bus = f'<path id="md-power" d="M {gx - 30} {gy + 2 * gs + 26} L {gx + 6 * gs + 24} {gy + 2 * gs + 26}" stroke="#f2b632" stroke-width="12" stroke-linecap="round" fill="none"/>'
    glabels = (f'<text id="md-gl1" class="lbl" x="{gx}" y="{gy - 48}">6 × 2 m wall = 12 identical cassettes</text>'
               f'<text id="md-gl2" class="sub" x="{gx + 6 * gs}" y="{gy - 48}" text-anchor="end">water manifold</text>'
               f'<text id="md-gl3" class="sub" x="{gx + 6 * gs}" y="{gy + 2 * gs + 76}" text-anchor="end">12 V DC bus (solar + battery)</text>'
               f'<text id="md-gl4" class="sub" x="{gx}" y="{gy + 2 * gs + 76}">corner bolts lock neighbouring cassettes</text>')
    body = f'''    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <g id="md-single">{''.join(big)}<g id="md-tubes">{''.join(tubes)}</g><g id="md-leaves">{''.join(leaves)}</g>{dims}{drip}{fan}{nsvg}</g>
      <g id="md-grid">{grid}</g>{manifold}{bus}{glabels}
    </svg>'''
    t1, t9, tb = T('mod1', 'cassette'), T('mod2', 'nine'), T('mod2', 'bamboo')
    t5, tsame, tlock, tw, tv = T('mod3', 'Five'), T('mod3', 'same'), T('mod4', 'bolts'), T('mod4', 'water'), T('mod4', 'twelve')
    js = [pop('#md-frame', t1, 0.6, '{opacity: 0, scale: 0.6}'), draw('#md-dim path', T('mod1', 'metre'), 0.6, 600), fade('#md-dim text', T('mod1', 'metre') + 0.2),
          f'    tl.fromTo(".md-tube", {{opacity: 0, scale: 0.4}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", stagger: 0.07, transformOrigin: "50% 50%"}}, {t9:.3f});',
          f'    tl.fromTo("#md-frame rect", {{strokeWidth: 22}}, {{strokeWidth: 34, duration: 0.3, yoyo: true, repeat: 1, ease: "sine.inOut"}}, {tb:.3f});',
          fade('#md-drip', T('mod2', 'drip'), 0.4)]
    nd = int((tsame + 2 - T('mod2', 'drip')) / 0.7)
    for k in range(8):
        js.append(f'    tl.fromTo("#md-dr{k}", {{y: 0, opacity: 1}}, {{y: 70, opacity: 0, duration: 0.7, ease: "power1.in", repeat: {nd}}}, {T("mod2", "drip") + (k % 3) * 0.2:.3f});')
    js.append(pop('#md-fan', T('mod2', 'fan'), 0.5))
    for i, tt, _ in notes:
        js.append(fade(f'#{i}', tt + 0.05, 0.4, 0))
    js.append(f'    tl.fromTo(".md-leaf", {{opacity: 0, scale: 0.2}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)", stagger: 0.12, transformOrigin: "50% 50%"}}, {t5:.3f});')
    # single cassette → wall of 12
    tg = tsame + 0.2
    js += [f'    tl.to("#md-single", {{opacity: 0, scale: 0.4, x: 470, y: 130, duration: 0.7, ease: "power3.inOut", transformOrigin: "0% 0%"}}, {tg:.3f});',
           f'    tl.fromTo("#md-grid > g", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.6)", stagger: 0.06, transformOrigin: "50% 50%"}}, {tg + 0.35:.3f});',
           fade('#md-gl1', tg + 0.9),
           f'    tl.fromTo(".bolt", {{scale: 0.2, fill: "#24302b"}}, {{scale: 1.6, fill: "#f2b632", duration: 0.35, ease: "back.out(3)", stagger: 0.015, transformOrigin: "50% 50%"}}, {tlock:.3f});',
           f'    tl.to(".bolt", {{scale: 1, fill: "#24302b", duration: 0.4}}, {tlock + 1.3:.3f});', fade('#md-gl4', tlock + 0.3),
           draw('#md-water', tw, 0.8, 1300), fade('#md-gl2', tw + 0.4), draw('#md-power', tv, 0.8, 1300), fade('#md-gl3', tv + 0.4)]
    js.insert(0, '    tl.set("#md-water, #md-power", {strokeDasharray: 1300, strokeDashoffset: 1300}, 0);\n'
                 '    tl.set("#md-gl1, #md-gl2, #md-gl3, #md-gl4, #md-grid > g", {opacity: 0}, 0);')
    return page(cid, dur, body, '\n'.join(js), kicker='Modularity', head='One standard 1 × 1 m cassette')


# ---------------------------------------------------------------- 3. urban heat island
def uhi(T, dur):
    cid = 'uhi'
    G = 760
    bld = ''.join(f'<rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="#1e4d3a" opacity=".55"/>' for x, w, h in
                  ((60, 160, 330), (230, 120, 250), (1560, 150, 360), (1720, 160, 280)))
    rays = ''.join(f'<path id="uh-r{i}" d="M 1430 300 L {760 + i * 160} {G}" stroke="#ffcf5a" stroke-width="6" stroke-linecap="round" opacity=".85"/>' for i in range(5))
    heat = ''.join(f'<path id="uh-h{i}" d="M {420 + i * 150} {G - 10} c 20 -30 -20 -50 0 -80 c 20 -30 -20 -50 0 -80" stroke="#ff6a3d" stroke-width="7" fill="none" stroke-linecap="round"/>' for i in range(8))
    shelter = (f'<g id="uh-shelter"><rect x="860" y="{G - 300}" width="16" height="300" fill="#7b4a2a"/><rect x="1300" y="{G - 300}" width="16" height="300" fill="#7b4a2a"/>'
               f'<rect x="820" y="{G - 318}" width="540" height="26" rx="6" fill="#1f3a8a"/><rect x="820" y="{G - 330}" width="540" height="14" rx="6" fill="#c46a3a"/>'
               + ''.join(f'<circle cx="{915 + (k % 8) * 54}" cy="{G - 225 + (k // 8) * 54}" r="21" fill="#c46a3a" stroke="#7a3415" stroke-width="7"/>' for k in range(24))
               + f'<rect x="890" y="{G - 60}" width="400" height="60" fill="#e9ecea"/></g>')
    shadow = f'<path id="uh-shadow" d="M 820 {G} L 1360 {G} L 1420 {G + 34} L 760 {G + 34} Z" fill="#000" opacity=".25"/>'
    vapor = ''.join(f'<path id="uh-c{i}" d="M 1360 {G - 220 + i * 50} C 1430 {G - 240 + i * 50}, 1500 {G - 200 + i * 50}, 1580 {G - 220 + i * 50}" stroke="#7fd6ff" stroke-width="8" fill="none" stroke-linecap="round"/>' for i in range(3))
    plants = ''.join(f'<ellipse cx="{915 + (k % 8) * 54}" cy="{G - 222 + (k // 8) * 54}" rx="16" ry="9" fill="#2fa873"/>' for k in range(0, 24, 2))
    ac = (f'<g id="uh-ac"><rect x="360" y="{G - 170}" width="120" height="80" rx="8" fill="#cfd6d3" stroke="#6b7c75" stroke-width="5"/>'
          f'<circle cx="420" cy="{G - 130}" r="26" fill="none" stroke="#6b7c75" stroke-width="5"/>'
          + ''.join(f'<path d="M {490 + i * 26} {G - 160} c 16 20 -16 40 0 60" stroke="#ff6a3d" stroke-width="6" fill="none"/>' for i in range(3))
          + f'<path id="uh-x" d="M 350 {G - 190} L 570 {G - 70} M 570 {G - 190} L 350 {G - 70}" stroke="#d93a2b" stroke-width="12" stroke-linecap="round"/></g>')
    badges = [('uh-b1', T('uhi1', 'Shade'), '1', 'Shade', 300), ('uh-b2', T('uhi2', 'Evaporation'), '2', 'Evaporation + plants', 384),
              ('uh-b3', T('uhi3', 'no'), '3', 'No waste heat', 468)]
    bsvg = ''.join(f'<g id="{i}" transform="translate(470 {x})"><rect x="-18" y="-40" width="{len(txt) * 17 + 90}" height="64" rx="32" fill="#ffffff"/>'
                   f'<circle cx="18" cy="-8" r="22" fill="#2fa873"/><text x="18" y="2" text-anchor="middle" font-family="Inter" font-weight="900" font-size="28" fill="#fff">{n}</text>'
                   f'<text x="54" y="2" font-family="Inter" font-weight="700" font-size="28" fill="#0b3d2a">{txt}</text></g>' for i, _, n, txt, x in badges)
    # network map
    import random
    rnd = random.Random(5)
    streets = ''.join(f'<path d="M {x} 270 L {x + rnd.randint(-40, 40)} 850" stroke="#2d6b52" stroke-width="10" opacity=".7"/>' for x in range(260, 1700, 180)) + \
              ''.join(f'<path d="M 200 {y} L 1720 {y + rnd.randint(-30, 30)}" stroke="#2d6b52" stroke-width="10" opacity=".7"/>' for y in range(300, 850, 130))
    hotspots = ''.join(f'<circle class="uh-hot" cx="{rnd.randint(300, 1650)}" cy="{rnd.randint(320, 800)}" r="{rnd.randint(60, 110)}" fill="#ff6a3d" opacity=".28"/>' for _ in range(9))
    kinds = [('bus', '#ffffff'), ('park', '#94dcb7'), ('school', '#f2b632')]
    spots = []
    for k in range(18):
        kind, colr = kinds[k % 3]
        x, y = 320 + (k % 6) * 255 + rnd.randint(-60, 60), 360 + (k // 6) * 160 + rnd.randint(-45, 45)
        spots.append(f'<g class="uh-spot uh-{kind}"><circle class="uh-halo" cx="{x}" cy="{y}" r="46" fill="#3fb6e6" opacity=".3"/><circle cx="{x}" cy="{y}" r="16" fill="{colr}" stroke="#0b3d2a" stroke-width="5"/></g>')
    legend = ''.join(f'<g transform="translate({1080 + i * 230} 222)"><circle r="14" fill="{c}" stroke="#0b3d2a" stroke-width="4"/><text x="28" y="9" font-family="Inter" font-weight="700" font-size="28" fill="#fff">{n}</text></g>'
                     for i, (n, c) in enumerate((('Bus stops', '#ffffff'), ('Parks', '#94dcb7'), ('Schools', '#f2b632'))))
    body = f'''    <svg width="1920" height="1080" viewBox="0 0 1920 1080">
      <g id="uh-street"><circle id="uh-sun" cx="1430" cy="300" r="70" fill="#ffcf5a"/>{rays}{bld}
        <rect x="0" y="{G}" width="1920" height="60" fill="#2b2f2e"/><rect x="0" y="{G + 60}" width="1920" height="200" fill="#11402d"/>
        <g id="uh-heat">{heat}</g>{shadow}{shelter}<g id="uh-plants">{plants}</g><g id="uh-vapor">{vapor}</g>{ac}{bsvg}
        <g id="uh-th" transform="translate(1800 470)"><rect x="-16" y="-170" width="32" height="210" rx="16" fill="#fff"/>
          <rect id="uh-merc" x="-8" y="-150" width="16" height="190" rx="8" fill="#ff6a3d"/><circle cy="58" r="30" fill="#ff6a3d" id="uh-bulb"/></g></g>
      <g id="uh-map"><rect x="160" y="250" width="1600" height="620" rx="40" fill="#0d3a29"/>{streets}{hotspots}{''.join(spots)}{legend}
</g>
    </svg>'''
    t0, t1, t2, t3, t4 = T('uhi0', 'heat'), T('uhi1', 'Shade'), T('uhi2', 'Evaporation'), T('uhi3', 'air'), T('uhi4', 'Repeated')
    js = ['    tl.set("#uh-map", {opacity: 0}, 0);',
          '    tl.set("#uh-shelter, #uh-shadow, #uh-plants, #uh-vapor, #uh-ac, #uh-x, #uh-b1, #uh-b2, #uh-b3", {opacity: 0}, 0);',
          fade('#uh-street', 0.3, 0.6, 0), flow('#uh-heat path', 0.4, t4 - 0.3, 0.8, '18 16'),
          f'    tl.fromTo("#uh-heat", {{opacity: 0.35}}, {{opacity: 1, duration: 1.2}}, {t0 - 0.5:.3f});',
          pop('#uh-shelter', t1 - 0.2, 0.6, '{opacity: 0, y: 60}', '{opacity: 1, y: 0}', 'power3.out'),
          f'    tl.fromTo("#uh-shadow", {{opacity: 0}}, {{opacity: 0.25, duration: 0.5}}, {t1 + 0.2:.3f});',
          f'    tl.to("#uh-r2, #uh-r3", {{opacity: 0.15, duration: 0.5}}, {t1 + 0.2:.3f});',
          f'    tl.to("#uh-heat path:nth-child(n+3):nth-child(-n+6)", {{opacity: 0.1, duration: 0.6}}, {t1 + 0.4:.3f});',
          pop('#uh-b1', t1, 0.5),
          f'    tl.fromTo("#uh-vapor", {{opacity: 0}}, {{opacity: 1, duration: 0.5}}, {t2:.3f});', flow('#uh-vapor path', t2, t4 - t2),
          f'    tl.fromTo("#uh-plants", {{opacity: 0}}, {{opacity: 1, duration: 0.5}}, {T("uhi2", "plants"):.3f});',
          pop('#uh-b2', t2 + 0.1, 0.5),
          f'    tl.fromTo("#uh-merc", {{scaleY: 1}}, {{scaleY: 0.62, fill: "#3fb6e6", duration: 1.2, transformOrigin: "50% 100%"}}, {T("uhi2", "heat"):.3f});',
          f'    tl.to("#uh-bulb", {{fill: "#3fb6e6", duration: 1.2}}, {T("uhi2", "heat"):.3f});',
          f'    tl.fromTo("#uh-ac", {{opacity: 0}}, {{opacity: 1, duration: 0.4}}, {t3 - 0.4:.3f});',
          f'    tl.fromTo("#uh-x", {{opacity: 0, scale: 0.4}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", transformOrigin: "50% 50%"}}, {T("uhi3", "waste"):.3f});',
          pop('#uh-b3', T('uhi3', 'no'), 0.5),
          f'    tl.to("#uh-street", {{opacity: 0, scale: 0.9, duration: 0.6, ease: "power2.in", transformOrigin: "50% 50%"}}, {t4 - 0.2:.3f});',
          f'    tl.fromTo("#uh-map", {{opacity: 0, scale: 1.08}}, {{opacity: 1, scale: 1, duration: 0.7, ease: "power3.out", transformOrigin: "50% 50%"}}, {t4 + 0.2:.3f});',
          f'    tl.fromTo(".uh-bus", {{opacity: 0}}, {{opacity: 1, duration: 0.4, ease: "power2.out", stagger: 0.08}}, {T("uhi4", "bus"):.3f});',
          f'    tl.fromTo(".uh-park", {{opacity: 0}}, {{opacity: 1, duration: 0.4, ease: "power2.out", stagger: 0.08}}, {T("uhi4", "parks"):.3f});',
          f'    tl.fromTo(".uh-school", {{opacity: 0}}, {{opacity: 1, duration: 0.4, ease: "power2.out", stagger: 0.08}}, {T("uhi4", "schools"):.3f});',
          f'    tl.fromTo(".uh-halo", {{attr: {{r: 18}}}}, {{attr: {{r: 62}}, duration: 2.4, ease: "sine.out"}}, {T("uhi4", "network"):.3f});',
          f'    tl.to(".uh-hot", {{opacity: 0.06, duration: 2.0}}, {T("uhi4", "network"):.3f});']
    return page(cid, dur, body, '\n'.join(js), dark=True, kicker='Urban heat island strategy', head='How AeroGrove helps cool the city')
