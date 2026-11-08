"""Build the AeroGrove logo-intro composition (6.5 s) from brand/v3/mark.svg.
  python build.py   →   index.html   (render: hyperframes render -o logo_intro.mp4)
Beats are timed to the music sting: whoosh 0–2 s, bell at ~2.05 s (leaf), chord at 3.5 s (wordmark)."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
svg = open(os.path.join(HERE, '..', '..', 'brand', 'v3', 'mark.svg'), encoding='utf-8').read()
svg = svg[svg.index('<svg'):]
svg = svg.replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 0 960 560" width="960" height="560">',
                  '<svg id="mk" xmlns="http://www.w3.org/2000/svg" viewBox="-60 0 960 560" width="1056" height="616">')
# id unik untuk animasi
svg = svg.replace('<path d="M 30 518 L 252 160 L 252 518 Z" fill="url(#terra)"/>', '<path id="triFill" d="M 30 518 L 252 160 L 252 518 Z" fill="url(#terra)"/>')
svg = svg.replace('<rect x="246" y="146" width="26" height="380" rx="10" fill="url(#bambooV)"/>', '<rect id="poleV" x="246" y="146" width="26" height="380" rx="10" fill="url(#bambooV)"/>')
svg = re.sub(r'<ellipse cx="([\d.]+)" cy="([\d.]+)" rx="(\d+)" ry="([\d.]+)" fill="url\(#hole\)"/>',
             lambda m: f'<ellipse class="hole" cx="{m[1]}" cy="{m[2]}" rx="{m[3]}" ry="{m[4]}" fill="url(#hole)"/>', svg)
wind_paths = re.findall(r'(<path d="M 5\d\d [^"]*"[^>]*/>)', svg)
for k, p in enumerate(wind_paths):
    svg = svg.replace(p, p.replace('<path ', f'<path id="wd{k}" ', 1), 1)

T = 6.5
html = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #f8f1e4; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      #bg {{ position: absolute; inset: 0; background: radial-gradient(1200px 760px at 50% 42%, #fffaf0, #f3e8d4 70%, #eadcc2); }}
      #stage {{ position: absolute; inset: 0; }}
      #mkwrap {{ position: absolute; left: 432px; top: 70px; width: 1056px; height: 616px; }}
      #word {{ position: absolute; left: 0; right: 0; top: 650px; text-align: center; font-family: "Playfair Display", serif; font-weight: 700;
               font-size: 196px; letter-spacing: -2px; line-height: 1; white-space: nowrap; }}
      #word span {{ display: inline-block; }}
      .a {{ color: #33592c; }} .g {{ color: #b9622d; }}
      #oleaf {{ position: absolute; width: 26%; left: 38%; top: 53%; }}
      #lo {{ position: relative; }}
      #tag {{ position: absolute; left: 0; right: 0; top: 900px; display: flex; align-items: center; justify-content: center; gap: 34px;
              font-family: "Playfair Display", serif; font-weight: 600; font-size: 40px; letter-spacing: 12px; color: #3b5733; }}
      #tag i {{ display: block; width: 130px; height: 2px; background: #b9622d; opacity: .7; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1920" data-height="1080" data-fps="30">
      <div id="bg"></div>
      <div id="stage">
        <div id="mkwrap">{svg}</div>
        <div id="word"><span class="a l">A</span><span class="a l">e</span><span class="a l">r</span><span id="lo" class="a l">o<svg id="oleaf" viewBox="0 0 100 100"><path d="M 18 88 C 20 50 48 18 88 12 C 86 52 58 84 18 88 Z" fill="#6aa35a"/><path d="M 22 84 C 44 62 64 40 84 16" stroke="#f3ead2" stroke-width="4" fill="none"/></svg></span><span class="g l">G</span><span class="g l">r</span><span class="g l">o</span><span class="g l">v</span><span class="g l">e</span></div>
        <div id="tag"><i id="tl"></i><span id="tagtxt">BREATHE &nbsp;•&nbsp; COOL &nbsp;•&nbsp; THRIVE</span><i id="tr"></i></div>
      </div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      // seluruh panggung: dorongan kamera pelan
      tl.fromTo("#stage", {{ scale: 1.06 }}, {{ scale: 1.0, duration: {T}, ease: "sine.out", transformOrigin: "50% 45%" }}, 0);
      // busur menggambar diri
      tl.fromTo("#arc", {{ strokeDasharray: 700, strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: 1.1, ease: "power2.inOut" }}, 0.2);
      // segitiga terakota naik dari bawah (clip, tanpa transform SVG)
      tl.fromTo("#terraTri", {{ clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.7, ease: "power3.out" }}, 0.55);
      tl.fromTo(".hole", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2, ease: "power1.out", stagger: 0.018 }}, 0.95);
      // bambu tumbuh
      tl.fromTo("#bamboo", {{ clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.75, ease: "power3.out" }}, 0.75);
      // huruf A hijau
      tl.fromTo("#greenA", {{ clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.8, ease: "power3.inOut" }}, 1.15);
      tl.fromTo("#ground", {{ clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.6, ease: "power2.out" }}, 1.5);
      // daun palang tumbuh dari pangkal kiri-bawah (bell ~2.05 s)
      tl.fromTo("#leafBar", {{ clipPath: "inset(100% 100% 0 0)", opacity: 0.4 }}, {{ clipPath: "inset(0% 0% 0 0)", opacity: 1, duration: 0.7, ease: "power3.out" }}, 1.85);
      // herba tumbuh
      tl.fromTo("#herbs", {{ clipPath: "inset(100% 0 0 0)" }}, {{ clipPath: "inset(0% 0 0 0)", duration: 0.9, ease: "power3.out" }}, 1.7);
      tl.fromTo("#lav ellipse, #lav2 ellipse", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25, ease: "power1.out", stagger: 0.03 }}, 2.15);
      // angin berhembus
      tl.fromTo("#wd0, #wd1, #wd2", {{ x: -80, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.8, ease: "power2.out", stagger: 0.12 }}, 2.2);
      tl.fromTo("#windG", {{ x: 0 }}, {{ x: 14, duration: 3.4, ease: "sine.inOut" }}, 3.0);
      // bintang
      tl.fromTo("#spark", {{ opacity: 0, clipPath: "inset(50% 50% 50% 50%)" }}, {{ opacity: 1, clipPath: "inset(0% 0% 0% 0%)", duration: 0.5, ease: "back.out(2)" }}, 2.6);
      tl.to("#spark", {{ opacity: 0.55, duration: 0.45, yoyo: true, repeat: 3, ease: "sine.inOut" }}, 3.3);
      // wordmark (chord 3.5 s)
      tl.fromTo("#word .l", {{ y: 60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.55, ease: "power3.out", stagger: 0.05 }}, 3.3);
      tl.fromTo("#oleaf", {{ scale: 0, rotation: -40 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2.5)", transformOrigin: "20% 85%" }}, 3.95);
      // tagline
      tl.fromTo("#tagtxt", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 4.15);
      tl.fromTo("#tl, #tr", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.7, ease: "power2.out", transformOrigin: "50% 50%" }}, 4.3);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(html)
print('wind ids', len(wind_paths), 'holes', svg.count('class="hole"'))
