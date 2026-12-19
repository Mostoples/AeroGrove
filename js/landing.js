(function () {
  const $ = s => document.querySelector(s);
  const $$ = s => [...document.querySelectorAll(s)];

  // nav
  addEventListener('scroll', () => $('#nav').classList.toggle('scrolled', scrollY > 30));
  $('#menuBtn').onclick = () => $('#navLinks').classList.toggle('open');
  $$('#navLinks a').forEach(a => a.onclick = () => $('#navLinks').classList.remove('open'));

  // tanaman
  $('#herbGrid').innerHTML = AG.herbs.map((h, i) => `
    <div class="herb reveal d${i % 5}" tabindex="0">
      <div class="herb-inner">
        <div class="herb-face herb-front"><div class="emo" style="animation-delay:${-i * .7}s">${h.e}</div><h3>${h.name}</h3><small>${h.latin}</small></div>
        <div class="herb-face herb-back"><h4>${h.e} ${h.name}</h4><p>${h.desc}</p><div>${h.tags.map(t => `<span class="tag">${t}</span>`).join('')}</div></div>
      </div>
    </div>`).join('');
  $$('.herb').forEach(h => {
    h.onclick = () => h.classList.toggle('flip');
    h.onkeydown = e => { if (e.key === 'Enter') h.classList.toggle('flip'); };
  });

  // tim
  $('#teamGrid').innerHTML = AG.team.map((m, i) => `
    <div class="member reveal d${i % 3}"><div class="avatar">${AG.initials(m.n)}</div>
    <div><h4>${m.n}</h4><span>${m.s}</span></div></div>`).join('');

  // reveal + counter + thermometer
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('in');
    e.target.querySelectorAll('[data-count]').forEach(countUp);
    e.target.querySelectorAll('.bar i').forEach(b => b.style.width = b.dataset.w + '%');
    io.unobserve(e.target);
  }), { threshold: .15 });
  $$('.reveal').forEach(el => io.observe(el));

  function countUp(el) {
    const end = +el.dataset.count, suf = el.dataset.suffix || '';
    const t0 = performance.now();
    (function step(t) {
      const k = Math.min(1, (t - t0) / 1400);
      el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3))) + suf;
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }

  // tilt pada gambar hero
  const tilt = $('#tilt');
  tilt.parentElement.addEventListener('mousemove', e => {
    if (tilt.parentElement.classList.contains('gl')) return;   // model 3D punya gerakan sendiri
    const r = tilt.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
    tilt.style.transform = `rotateY(${x * 10}deg) rotateX(${-y * 10}deg)`;
  });
  tilt.parentElement.addEventListener('mouseleave', () => tilt.style.transform = '');

  // stack lapisan: model WebGL (view) bila tersedia, selain itu lapisan CSS
  const stack = $('#stack'), inner = $('#stackInner');
  let view = null, rotating = false, ang = -38, raf;
  const setOpen = on => {
    stack.classList.toggle('exploded', on); view && view.explode(on);
    $('#explode').textContent = on ? 'Satukan Modul' : 'Urai Modul';
  };
  const select = i => {
    $$('.slab, .layer-item').forEach(s => s.classList.toggle('active', s.dataset.i == i));
    view && view.select(i); setOpen(true);
  };
  const spinCss = () => { ang += .4; inner.style.transform = `rotateX(58deg) rotateZ(${ang}deg)`; raf = requestAnimationFrame(spinCss); };
  const setSpin = on => {
    rotating = on; $('#rotate').textContent = on ? 'Hentikan' : 'Putar 3D';
    cancelAnimationFrame(raf);
    if (view) view.spin(on); else if (on) spinCss();
  };
  $$('.slab, .layer-item').forEach(el => el.addEventListener('click', () => select(el.dataset.i)));
  $('#explode').onclick = () => setOpen(!stack.classList.contains('exploded'));
  $('#rotate').onclick = () => setSpin(!rotating);
  window.AGLayers = { select, attach(v) { view = v; v.explode(stack.classList.contains('exploded')); setSpin(!matchMedia('(prefers-reduced-motion: reduce)').matches); } };
  // drag untuk memutar (hanya lapisan CSS; model WebGL punya kendali sendiri)
  let drag = null;
  stack.addEventListener('pointerdown', e => { if (!view) drag = e.clientX; });
  addEventListener('pointerup', () => drag = null);
  addEventListener('pointermove', e => {
    if (drag === null) return;
    ang += (e.clientX - drag) * .4; drag = e.clientX;
    inner.style.transform = `rotateX(58deg) rotateZ(${ang}deg)`;
  });

  // simulator
  const rT = $('#rT'), rRH = $('#rRH'), rF = $('#rF');
  function sim() {
    [rT, rRH, rF].forEach(AG.fillRange);
    const T = +rT.value, RH = +rRH.value, F = +rF.value;
    const r = AG.cool(T, RH, F, true, 5);
    $('#vT').textContent = T + '°C'; $('#vRH').textContent = RH + '%'; $('#vF').textContent = F + '%';
    $('#outT').innerHTML = r.Tout.toFixed(1) + '<sup>°C</sup>';
    $('#outD').textContent = `▼ ${r.dT.toFixed(1)}°C lebih sejuk`;
    $('#outWB').textContent = r.Tw.toFixed(1) + '°C';
    $('#outRH').textContent = Math.round(r.RHout) + '%';
  }
  [rT, rRH].forEach(el => el.addEventListener('input', sim));
  rF.addEventListener('input', () => { sim(); window.AeroWind && AeroWind.gust(+rF.value / 100); });
  sim();

  // pembangun dinding modular 1 × 1 m
  const mw = $('#mw'), mh = $('#mh');
  function buildWall() {
    [mw, mh].forEach(AG.fillRange);
    const W = +mw.value, Hh = +mh.value, n = W * Hh;
    const size = Math.max(30, Math.min(72, Math.floor(560 / W)));
    const wall = $('#modWall');
    wall.style.gridTemplateColumns = `repeat(${W}, ${size}px)`;
    wall.innerHTML = Array.from({ length: n }, (_, i) =>
      `<div class="mod" style="--ms:${size}px;animation-delay:${i * 0.04}s">${Array.from({ length: 9 }, (_, k) => `<i class="${(Math.floor(k / 3) + k % 3) % 2 ? '' : 'p'}"></i>`).join('')}</div>`).join('');
    $('#mwV').textContent = W + ' m'; $('#mhV').textContent = Hh + ' m';
    $('#msMod').textContent = n; $('#msTube').textContent = n * 9; $('#msPlant').textContent = n * 5; $('#msFan').textContent = n;
    $('#msW').textContent = n * 8 + ' W'; $('#msWater').textContent = n * 3 + ' L/j';
  }
  [mw, mh].forEach(el => el.addEventListener('input', () => { buildWall(); window.AeroWind && AeroWind.gust(0.4); }));
  $$('[data-mp]').forEach(b => b.onclick = () => { const [w, h] = b.dataset.mp.split(','); mw.value = w; mh.value = h; buildWall(); });
  buildWall();
})();
