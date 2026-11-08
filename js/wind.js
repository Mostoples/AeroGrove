// Angin sepoi-sepoi: garis aliran udara, daun melayang, dan butir embun.
// Pemakaian: <canvas id="wind" data-intensity="1"></canvas> lalu <script src="js/wind.js"></script>
(function () {
  const cv = document.getElementById('wind');
  if (!cv) return;
  const ctx = cv.getContext('2d');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let intensity = parseFloat(cv.dataset.intensity || '1');
  let W, H, dpr, t = 0;
  let gust = 0; // dorongan dari gerakan mouse
  const mouse = { x: -999, y: -999, vx: 0 };

  const streams = [], leaves = [], mist = [];

  function resize() {
    dpr = Math.min(devicePixelRatio || 1, 2);
    W = cv.width = innerWidth * dpr;
    H = cv.height = innerHeight * dpr;
    cv.style.width = innerWidth + 'px';
    cv.style.height = innerHeight + 'px';
  }

  function newStream(initial) {
    return {
      x: initial ? Math.random() * W : -Math.random() * W * 0.3,
      y: Math.random() * H,
      len: (120 + Math.random() * 260) * dpr,
      speed: (0.6 + Math.random() * 1.2) * dpr,
      amp: (8 + Math.random() * 22) * dpr,
      freq: 0.002 + Math.random() * 0.004,
      phase: Math.random() * Math.PI * 2,
      w: (0.6 + Math.random() * 1.2) * dpr,
      a: 0.08 + Math.random() * 0.16
    };
  }
  const LEAF_COLORS = ['#2fa873', '#5cc493', '#1f8a5e', '#94dcb7', '#17694a'];
  function newLeaf(initial) {
    return {
      x: initial ? Math.random() * W : -40 * dpr,
      y: Math.random() * H,
      s: (6 + Math.random() * 9) * dpr,
      vx: (0.5 + Math.random() * 1.1) * dpr,
      rot: Math.random() * 6.28,
      vr: (Math.random() - 0.5) * 0.04,
      sway: Math.random() * 6.28,
      c: LEAF_COLORS[(Math.random() * LEAF_COLORS.length) | 0],
      a: 0.35 + Math.random() * 0.4
    };
  }
  function newMist(initial) {
    return {
      x: initial ? Math.random() * W : -10,
      y: Math.random() * H,
      r: (0.8 + Math.random() * 2) * dpr,
      vx: (0.3 + Math.random() * 0.8) * dpr,
      a: 0.15 + Math.random() * 0.35,
      tw: Math.random() * 6.28
    };
  }

  function populate() {
    streams.length = leaves.length = mist.length = 0;
    const area = (innerWidth * innerHeight) / (1400 * 800);
    const ns = Math.round(26 * area * intensity) + 6;
    const nl = Math.round(10 * area * intensity) + 3;
    const nm = Math.round(40 * area * intensity) + 8;
    for (let i = 0; i < ns; i++) streams.push(newStream(true));
    for (let i = 0; i < nl; i++) leaves.push(newLeaf(true));
    for (let i = 0; i < nm; i++) mist.push(newMist(true));
  }

  function drawLeaf(l) {
    ctx.save();
    ctx.translate(l.x, l.y);
    ctx.rotate(l.rot);
    ctx.globalAlpha = l.a;
    ctx.fillStyle = l.c;
    ctx.beginPath();
    ctx.moveTo(0, -l.s);
    ctx.quadraticCurveTo(l.s * 0.9, 0, 0, l.s);
    ctx.quadraticCurveTo(-l.s * 0.9, 0, 0, -l.s);
    ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,.6)';
    ctx.lineWidth = 0.8 * dpr;
    ctx.beginPath(); ctx.moveTo(0, -l.s * 0.8); ctx.lineTo(0, l.s * 0.8); ctx.stroke();
    ctx.restore();
  }

  function frame() {
    t++;
    gust *= 0.96;
    const boost = 1 + gust;
    ctx.clearRect(0, 0, W, H);

    // garis angin
    ctx.lineCap = 'round';
    for (const s of streams) {
      s.x += s.speed * boost * 2.2;
      if (s.x - s.len > W) Object.assign(s, newStream(false));
      const grad = ctx.createLinearGradient(s.x - s.len, 0, s.x, 0);
      grad.addColorStop(0, 'rgba(148,220,183,0)');
      grad.addColorStop(0.6, `rgba(120,200,170,${s.a})`);
      grad.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.strokeStyle = grad;
      ctx.lineWidth = s.w;
      ctx.beginPath();
      for (let i = 0; i <= 24; i++) {
        const px = s.x - s.len + (s.len * i) / 24;
        const py = s.y + Math.sin(px * s.freq + s.phase + t * 0.01) * s.amp;
        i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
      }
      ctx.stroke();
    }

    // embun / butir air sejuk
    for (const m of mist) {
      m.x += m.vx * boost * 1.6;
      m.y += Math.sin(t * 0.02 + m.tw) * 0.3 * dpr;
      if (m.x > W + 10) Object.assign(m, newMist(false));
      ctx.globalAlpha = m.a * (0.6 + 0.4 * Math.sin(t * 0.05 + m.tw));
      ctx.fillStyle = '#bfe8f4';
      ctx.beginPath(); ctx.arc(m.x, m.y, m.r, 0, 6.28); ctx.fill();
    }
    ctx.globalAlpha = 1;

    // daun
    for (const l of leaves) {
      l.sway += 0.02;
      l.x += l.vx * boost * 1.8;
      l.y += Math.sin(l.sway) * 0.8 * dpr + 0.15 * dpr;
      l.rot += l.vr * boost + Math.sin(l.sway) * 0.01;
      // daun menghindari kursor seperti tertiup
      const dx = l.x - mouse.x * dpr, dy = l.y - mouse.y * dpr;
      const d2 = dx * dx + dy * dy, R = 120 * dpr;
      if (d2 < R * R) {
        const f = (1 - Math.sqrt(d2) / R) * 3;
        l.x += (dx / R) * f * dpr; l.y += (dy / R) * f * dpr; l.rot += 0.05;
      }
      if (l.x > W + 40 || l.y > H + 40 || l.y < -40) Object.assign(l, newLeaf(false));
      drawLeaf(l);
    }
    requestAnimationFrame(frame);
  }

  addEventListener('mousemove', e => {
    mouse.vx = Math.abs(e.clientX - mouse.x);
    if (mouse.x > -999) gust = Math.min(2.5, gust + mouse.vx * 0.004);
    mouse.x = e.clientX; mouse.y = e.clientY;
  });
  addEventListener('resize', () => { resize(); populate(); });

  // API publik agar halaman lain bisa mengatur kekuatan angin (mis. kecepatan fan)
  window.AeroWind = {
    setIntensity(v) { intensity = v; populate(); },
    gust(v) { gust = Math.min(3, gust + v); }
  };

  resize(); populate();
  if (!reduce) frame();
})();
