import { auth, db, ref, set, push, remove, onValue, update, serverTimestamp, query, limitToLast, onAuthStateChanged, signOut } from './firebase.js';

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
let user = null;
const S = { power: true, water: true, light: false, fan: 60, mode: 'auto', herbs: AG.herbs.map(h => h.id) };
const battery = { pct: 72 };
const hist = { inT: [], outT: [] };
let logs = [];

// ---------- util ----------
function toast(t) { const el = $('#toast'); el.textContent = t; el.classList.add('show'); clearTimeout(toast.h); toast.h = setTimeout(() => el.classList.remove('show'), 2200); }
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
function setGauge(id, frac) { $(id).style.strokeDashoffset = 251 * (1 - Math.max(0, Math.min(1, frac))); }
function saveSettings() { if (user) update(ref(db, `users/${user.uid}/settings`), { ...S, updated: serverTimestamp() }).catch(() => toast('Gagal menyimpan pengaturan')); }

// ---------- auth guard ----------
onAuthStateChanged(auth, u => {
  if (!u) { location.replace('login.html'); return; }
  user = u;
  const name = u.displayName || u.email.split('@')[0];
  $('#uName').textContent = name; $('#uMail').textContent = u.email; $('#uAv').textContent = AG.initials(name);
  const h = new Date().getHours();
  $('#greet').textContent = `${h < 11 ? 'Selamat pagi' : h < 15 ? 'Selamat siang' : h < 18 ? 'Selamat sore' : 'Selamat malam'}, ${name.split(' ')[0]} 🌿`;
  onValue(ref(db, `users/${u.uid}/settings`), snap => { const v = snap.val(); if (v) { Object.assign(S, v); delete S.updated; applyUI(); } }, { onlyOnce: true });
  onValue(query(ref(db, `users/${u.uid}/logs`), limitToLast(200)), snap => {
    logs = []; snap.forEach(c => { logs.push({ id: c.key, ...c.val() }); });
    logs.reverse(); renderLogs();
  }, err => { $('#logStat').textContent = 'Tidak dapat memuat: ' + err.message; });
  $('#loader').classList.add('hide');
});
$('#logout').onclick = async () => { await signOut(auth); location.href = 'index.html'; };

// ---------- navigasi ----------
const subs = {
  dashboard: 'Ringkasan kondisi modul AeroGrove · Halte Surakarta', kontrol: 'Atur kipas, tirai air, lampu, dan mode',
  simulasi: 'Perkirakan suhu keluaran berdasarkan cuaca', tanaman: 'Komposisi lapisan vertical farming aromatik',
  logbook: 'Catatan pengukuran lapangan tim', tentang: 'Judul penelitian dan anggota tim'
};
function go(v) {
  $$('#sideNav button').forEach(b => b.classList.toggle('active', b.dataset.view === v));
  $$('.view').forEach(s => s.classList.toggle('active', s.id === 'v-' + v));
  $('#viewSub').textContent = subs[v]; $('#side').classList.remove('open');
  if (v === 'simulasi') sim();
  history.replaceState(null, '', '#' + v);
}
$$('#sideNav button').forEach(b => b.onclick = () => go(b.dataset.view));
$('#openSide').onclick = e => { e.stopPropagation(); $('#side').classList.toggle('open'); };
document.addEventListener('click', e => { if (!e.target.closest('#side')) $('#side').classList.remove('open'); });
if (subs[location.hash.slice(1)]) go(location.hash.slice(1));
setInterval(() => $('#clock').textContent = new Date().toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit', second: '2-digit' }), 1000);

// ---------- kontrol ----------
function effFan() { if (!S.power) return 0; return S.mode === 'eco' ? Math.min(S.fan, 40) : S.mode === 'boost' ? 100 : S.fan; }
function applyUI() {
  $('#cPower').checked = S.power; $('#cWater').checked = S.water; $('#cLight').checked = S.light;
  $('#cFan').value = S.fan; $('#cFanV').textContent = S.fan + '%'; AG.fillRange($('#cFan'));
  $$('#cMode button').forEach(b => b.classList.toggle('active', b.dataset.m === S.mode));
  const f = effFan();
  $$('.module').forEach(m => {
    m.classList.toggle('lit', S.light && S.power);
    m.style.setProperty('--fan-speed', f ? (2.6 - f / 50) + 's' : '0s');
    m.querySelector('.m-fan svg').style.animationPlayState = f ? 'running' : 'paused';
    m.style.setProperty('--rain-op', S.water && S.power ? 1 : 0);
  });
  const use = S.power ? 4 + f * 0.32 + (S.water ? 8 : 0) + (S.light ? 6 : 0) : 0;
  $('#pUse').innerHTML = use.toFixed(0) + '<span>W</span>';
  $('#pFlow').innerHTML = (S.power ? AG.cool(32, 60, f).airflow : 0).toFixed(2) + '<span>m³/s</span>';
  $('#pRun').innerHTML = (use ? (1200 * battery.pct / 100 / use) : 0).toFixed(1) + '<span>jam</span>'; // baterai 100 Ah × 12 V
  window.AeroWind && AeroWind.setIntensity(0.15 + f / 120);
  renderHerbs();
}
$('#cPower').onchange = e => { S.power = e.target.checked; applyUI(); saveSettings(); toast(S.power ? 'Sistem dinyalakan' : 'Sistem dimatikan'); };
$('#cWater').onchange = e => { S.water = e.target.checked; applyUI(); saveSettings(); };
$('#cLight').onchange = e => { S.light = e.target.checked; applyUI(); saveSettings(); };
$('#cFan').oninput = e => { S.fan = +e.target.value; if (S.mode === 'boost' || S.mode === 'eco') S.mode = 'auto'; applyUI(); AeroWind.gust(S.fan / 80); };
$('#cFan').onchange = saveSettings;
$$('#cMode button').forEach(b => b.onclick = () => { S.mode = b.dataset.m; applyUI(); saveSettings(); toast('Mode ' + b.textContent); });

// ---------- data simulasi waktu nyata ----------
// Model cuaca dikalibrasi: klimatologi BMKG (interpolasi Surakarta) + radiasi Open-Meteo + kinerja PV nyata
const CAL = window.AG_CAL;
const esat = T => 0.6108 * Math.exp(17.27 * T / (T + 237.3));
const PANEL_WP = 320; // kapasitas panel atap halte (Wp)
function ambient() {
  const d = new Date(), h = d.getHours() + d.getMinutes() / 60, mo = d.getMonth();
  const c = CAL.climate.monthly[mo];
  // siklus harian: minimum ±06.00, maksimum ±14.00
  const ph = h >= 6 && h <= 14 ? (1 - Math.cos(Math.PI * (h - 6) / 8)) / 2 : (1 + Math.cos(Math.PI * ((h - 14 + 24) % 24) / 16)) / 2;
  const T = c.Tn + (c.Tx - c.Tn) * ph + (Math.random() - .5) * .3;
  const e = c.RH_avg / 100 * esat(c.Tavg); // tekanan uap harian dianggap tetap
  const RH = Math.min(98, e / esat(T) * 100 + (Math.random() - .5) * 1.5);
  const psh = CAL.solar_resource.peak_sun_hours_by_month[mo];
  const G = h > 6 && h < 18 ? psh * Math.PI / 24 * Math.sin(Math.PI * (h - 6) / 12) : 0; // kW/m², integral harian = PSH
  const Tmod = T + CAL.pv.module_heating_C_per_kWm2 * G;
  const solar = PANEL_WP * G * (1 + CAL.pv.temp_coeff_per_C * (Tmod - 25)) * (0.92 + Math.random() * .08);
  return { T, RH, solar: Math.max(0, solar) };
}
// Thermal Sensation Vote (−3 dingin … +3 panas), regresi ASHRAE DB II iklim tropis
function tsv(T, RH, v) { const k = CAL.comfort; return k.a + k.b * T + k.c * RH + k.d * Math.log1p(v); }
const airSpeed = f => f ? 0.2 + 1.3 * f / 100 : 0.1; // m/s di area duduk (estimasi)
function tick() {
  const a = ambient(), f = effFan(), wet = S.water && S.power;
  const r = S.power ? AG.cool(a.T, a.RH, f, wet, S.herbs.length) : { Tout: a.T, dT: 0, RHout: a.RH };
  const use = S.power ? 4 + f * .32 + (S.water ? 8 : 0) + (S.light ? 6 : 0) : 0;
  battery.pct = Math.max(5, Math.min(100, battery.pct + (a.solar - use) / 1200 * 100 / 3600 * 2 * 30)); // dipercepat agar terlihat
  hist.inT.push(a.T); hist.outT.push(r.Tout);
  if (hist.inT.length > 60) { hist.inT.shift(); hist.outT.shift(); }
  const feel = AG.feels(a.T, a.RH), feelOut = AG.feels(r.Tout, r.RHout);
  $('#kIn').innerHTML = a.T.toFixed(1) + '<span>°C</span>'; $('#kFeel').textContent = 'terasa ' + feel.toFixed(0) + '°C';
  $('#kOut').innerHTML = r.Tout.toFixed(1) + '<span>°C</span>'; $('#kDelta').textContent = `▼ ${r.dT.toFixed(1)}°C lebih sejuk`;
  $('#kRH').innerHTML = Math.round(r.RHout) + '<span>%</span>'; $('#kRHin').textContent = 'luar ' + Math.round(a.RH) + '%';
  $('#kSolar').innerHTML = Math.round(a.solar) + '<span>W</span>'; $('#kBatt').textContent = 'baterai ' + Math.round(battery.pct) + '%';
  setGauge('#gBatt', battery.pct / 100); $('#gBattV').textContent = Math.round(battery.pct) + '%';
  const flow = wet ? 2 + f / 50 : 0;
  setGauge('#gWater', flow / 4); $('#gWaterV').textContent = flow.toFixed(1) + ' L/mnt';
  const sv = tsv(r.Tout, r.RHout, airSpeed(f)), svIn = tsv(a.T, a.RH, 0.1);
  setGauge('#gComfort', (3 - sv) / 4);
  $('#gComfortV').textContent = sv < -0.5 ? 'Sejuk' : sv <= 0.5 ? 'Netral' : sv <= 1.5 ? 'Agak hangat' : 'Gerah';
  $('#gComfortS').textContent = `TSV ${sv >= 0 ? '+' : ''}${sv.toFixed(2)} · tanpa AeroGrove ${svIn >= 0 ? '+' : ''}${svIn.toFixed(2)}`;
  drawChart();
}
function drawChart() {
  const cv = $('#chart'); if (!cv.offsetWidth) return;
  const dpr = devicePixelRatio || 1, W = cv.width = cv.offsetWidth * dpr, H = cv.height = cv.offsetHeight * dpr, c = cv.getContext('2d');
  const all = [...hist.inT, ...hist.outT]; if (!all.length) return;
  const lo = Math.floor(Math.min(...all) - 1), hi = Math.ceil(Math.max(...all) + 1), p = 34 * dpr;
  const X = i => p + (W - p * 1.3) * i / 59, Y = v => H - p * .8 - (H - p * 1.4) * (v - lo) / (hi - lo);
  c.font = `${11 * dpr}px Plus Jakarta Sans`; c.fillStyle = '#5b7a6c'; c.strokeStyle = '#e7f7ef'; c.lineWidth = dpr;
  for (let v = lo; v <= hi; v += Math.max(1, Math.round((hi - lo) / 4))) { c.beginPath(); c.moveTo(p, Y(v)); c.lineTo(W, Y(v)); c.stroke(); c.fillText(v + '°', 4 * dpr, Y(v) + 4 * dpr); }
  const line = (arr, col, fill) => {
    c.beginPath(); arr.forEach((v, i) => i ? c.lineTo(X(i), Y(v)) : c.moveTo(X(i), Y(v)));
    c.strokeStyle = col; c.lineWidth = 2.5 * dpr; c.lineJoin = 'round'; c.stroke();
    if (fill) { c.lineTo(X(arr.length - 1), H - p * .8); c.lineTo(X(0), H - p * .8); const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, fill); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fill(); }
    const i = arr.length - 1; c.beginPath(); c.arc(X(i), Y(arr[i]), 4 * dpr, 0, 7); c.fillStyle = col; c.fill();
  };
  line(hist.inT, '#ef8a3d'); line(hist.outT, '#2fa873', 'rgba(47,168,115,.25)');
}

// aliran udara keluar dari modul (partikel)
(function airflow() {
  const cv = $('#mAir'), c = cv.getContext('2d'); const ps = [];
  function f() {
    const W = cv.width = cv.offsetWidth, H = cv.height = cv.offsetHeight;
    const sp = effFan() / 100;
    if (W && Math.random() < sp * 0.9) ps.push({ x: 0, y: 20 + Math.random() * (H - 40), v: 1 + sp * 4 + Math.random(), a: 1 });
    c.clearRect(0, 0, W, H);
    for (let i = ps.length - 1; i >= 0; i--) {
      const p = ps[i]; p.x += p.v; p.y += Math.sin(p.x / 18) * .6;
      const cool = p.x / W; // makin ke kanan makin sejuk
      c.strokeStyle = `rgba(${Math.round(239 - 180 * cool)},${Math.round(138 + 60 * cool)},${Math.round(61 + 140 * cool)},${.55 * (1 - cool * .4)})`;
      c.lineWidth = 2; c.beginPath(); c.moveTo(p.x - 14, p.y); c.lineTo(p.x, p.y); c.stroke();
      if (p.x > W) ps.splice(i, 1);
    }
    requestAnimationFrame(f);
  }
  f();
})();

// ---------- simulasi ----------
function sim() {
  ['#sT', '#sRH', '#sF', '#sP'].forEach(s => AG.fillRange($(s)));
  const T = +$('#sT').value, RH = +$('#sRH').value, F = +$('#sF').value, P = +$('#sP').value, W = $('#sW').checked;
  $('#sTv').textContent = T + '°C'; $('#sRHv').textContent = RH + '%'; $('#sFv').textContent = F + '%'; $('#sPv').textContent = P;
  const r = AG.cool(T, RH, F, W, P);
  $('#sOut').innerHTML = r.Tout.toFixed(1) + '<sup>°C</sup>';
  $('#sD').textContent = `▼ ${r.dT.toFixed(1)}°C lebih sejuk`;
  $('#sWB').textContent = r.Tw.toFixed(1) + '°C'; $('#sRHo').textContent = Math.round(r.RHout) + '%'; $('#sEff').textContent = Math.round(r.eff * 100) + '%';
  const cv = $('#sCurve'); const dpr = devicePixelRatio || 1, Wd = cv.width = cv.offsetWidth * dpr, H = cv.height = cv.offsetHeight * dpr, c = cv.getContext('2d');
  if (!Wd) return;
  const pts = []; for (let h = 30; h <= 95; h++) pts.push([h, AG.cool(T, h, F, W, P).Tout]);
  const lo = Math.min(...pts.map(p => p[1])) - .5, hi = T + .5, pad = 10 * dpr;
  const X = h => pad + (Wd - 2 * pad) * (h - 30) / 65, Y = v => H - pad - (H - 2 * pad) * (v - lo) / (hi - lo);
  c.setLineDash([4 * dpr, 4 * dpr]); c.strokeStyle = '#ef8a3d'; c.lineWidth = dpr; c.beginPath(); c.moveTo(pad, Y(T)); c.lineTo(Wd - pad, Y(T)); c.stroke(); c.setLineDash([]);
  c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(X(p[0]), Y(p[1])) : c.moveTo(X(p[0]), Y(p[1]))); c.strokeStyle = '#2fa873'; c.lineWidth = 3 * dpr; c.stroke();
  c.beginPath(); c.arc(X(RH), Y(r.Tout), 6 * dpr, 0, 7); c.fillStyle = '#17694a'; c.fill();
  c.font = `${10 * dpr}px Plus Jakarta Sans`; c.fillStyle = '#5b7a6c'; c.fillText('RH 30%', pad, H - 1); c.fillText('95%', Wd - pad - 22 * dpr, H - 1);
  sim.last = { T, RH, r };
}
['#sT', '#sRH', '#sF', '#sP'].forEach(s => $(s).addEventListener('input', sim)); $('#sW').onchange = sim;
$$('[data-preset]').forEach(b => b.onclick = () => { const [t, h] = b.dataset.preset.split(','); $('#sT').value = t; $('#sRH').value = h; sim(); AeroWind.gust(1); });
$('#sSave').onclick = () => {
  const { T, RH, r } = sim.last;
  addLog({ loc: 'Simulasi (model)', inT: T, outT: +r.Tout.toFixed(1), rh: RH, note: `Fan ${$('#sF').value}%, ${$('#sP').value} tanaman, tirai air ${$('#sW').checked ? 'aktif' : 'mati'}` });
};

// ---------- tanaman ----------
function renderHerbs() {
  $('#herbPick').innerHTML = AG.herbs.map(h => `<button class="hp ${S.herbs.includes(h.id) ? 'on' : ''}" data-id="${h.id}"><div class="e">${h.e}</div><b>${h.name}</b><small>${h.latin}</small></button>`).join('');
  $$('.hp').forEach(b => b.onclick = () => {
    const id = b.dataset.id; S.herbs = S.herbs.includes(id) ? S.herbs.filter(x => x !== id) : [...S.herbs, id];
    renderHerbs(); saveSettings(); AeroWind.gust(.6);
  });
  const sel = AG.herbs.filter(h => S.herbs.includes(h.id)), n = sel.length || 1;
  const avg = k => sel.length ? sel.reduce((s, h) => s + h[k], 0) / n : 0;
  $('#mood').innerHTML = [['Relaksasi', avg('calm')], ['Kesegaran', avg('fresh')], ['Udara & lembap', avg('air')], ['Keragaman', sel.length * 2]]
    .map(([l, v]) => `<div><b>${v.toFixed(1)}</b><small>${l} /10</small></div>`).join('');
  $('#herbCards').innerHTML = sel.map(h => `<div class="panel"><div style="font-size:2.2rem">${h.e}</div><h3>${h.name}</h3><p class="sub"><i>${h.latin}</i></p><p class="small">${h.desc}</p><div style="margin-top:.6rem">${h.tags.map(t => `<span class="badge" style="margin-right:.3rem">${t}</span>`).join('')}</div></div>`).join('')
    || '<div class="panel empty">Belum ada tanaman dipilih.</div>';
  const em = sel.map(h => h.e).join(' ');
  $('#mPlant').innerHTML = (em || '—') + '<span class="m-tag">Tanaman</span>';
}

// ---------- logbook ----------
function addLog(d) {
  if (!user) return;
  push(ref(db, `users/${user.uid}/logs`), { ...d, at: serverTimestamp() })
    .then(() => toast('Catatan tersimpan ✓')).catch(e => toast('Gagal: ' + e.message));
}
$('#logForm').onsubmit = e => {
  e.preventDefault();
  addLog({ loc: $('#lLoc').value.trim(), inT: +$('#lIn').value, outT: +$('#lOut').value, rh: $('#lRH').value ? +$('#lRH').value : null, note: $('#lNote').value.trim() });
  $('#lIn').value = $('#lOut').value = $('#lRH').value = $('#lNote').value = '';
};
function renderLogs() {
  const avg = logs.length ? logs.reduce((s, l) => s + (l.inT - l.outT), 0) / logs.length : 0;
  $('#logStat').textContent = logs.length ? `${logs.length} catatan · rata-rata ΔT ${avg.toFixed(1)}°C` : 'Belum ada catatan';
  $('#logBody').innerHTML = logs.length ? logs.map(l => `<tr>
    <td>${l.at ? new Date(l.at).toLocaleString('id-ID', { dateStyle: 'short', timeStyle: 'short' }) : '…'}</td>
    <td>${esc(l.loc)}</td><td>${l.inT}°</td><td>${l.outT}°</td><td><span class="badge">▼ ${(l.inT - l.outT).toFixed(1)}°</span></td>
    <td>${l.rh ?? '-'}${l.rh != null ? '%' : ''}</td><td class="small">${esc(l.note)}</td>
    <td><button class="icon-btn" data-del="${l.id}" title="Hapus">✕</button></td></tr>`).join('')
    : '<tr><td colspan="8" class="empty">Belum ada catatan. Tambahkan observasi pertamamu 🌱</td></tr>';
  $$('[data-del]').forEach(b => b.onclick = () => remove(ref(db, `users/${user.uid}/logs/${b.dataset.del}`)).then(() => toast('Catatan dihapus')));
}
$('#exportCsv').onclick = () => {
  const rows = [['waktu', 'lokasi', 'suhu_luar', 'suhu_keluar', 'delta', 'rh', 'catatan'],
    ...logs.map(l => [l.at ? new Date(l.at).toISOString() : '', l.loc, l.inT, l.outT, (l.inT - l.outT).toFixed(1), l.rh ?? '', l.note])];
  const csv = rows.map(r => r.map(v => `"${String(v ?? '').replace(/"/g, '""')}"`).join(',')).join('\n');
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([csv], { type: 'text/csv' })), download: 'aerogrove-logbook.csv' });
  a.click();
};

// ---------- tim ----------
$('#teamGrid').innerHTML = AG.team.map(m => `<div class="member"><div class="avatar">${AG.initials(m.n)}</div><div><h4>${m.n}</h4><span>${m.s}</span></div></div>`).join('');
if (innerWidth < 900) $('#aboutPanel').style.gridTemplateColumns = '1fr';

applyUI(); tick(); setInterval(tick, 1000);

// ---------- info kalibrasi ----------
(function () {
  const c = CAL, m = c.climate.monthly[new Date().getMonth()];
  const items = [
    ['🌡️ Iklim Surakarta', `${c.climate.site}. ${c.climate.n_days.toLocaleString('id-ID')} hari data ${c.climate.years.join('–')}. Bulan ini: min ${m.Tn}°C, maks ${m.Tx}°C, RH ${m.RH_avg}%.`, c.sources.climate],
    ['☀️ Sumber daya surya', `Rata-rata ${(c.solar_resource.peak_sun_hours_by_month.reduce((a, b) => a + b) / 12).toFixed(1)} jam matahari puncak per hari (${c.solar_resource.n_days} hari).`, c.sources.solar_resource],
    ['🔆 Kinerja panel', `Koefisien suhu ${(c.pv.temp_coeff_per_C * 100).toFixed(2)}%/°C, modul memanas ${c.pv.module_heating_C_per_kWm2}°C per kW/m² (${c.pv.n_samples} sampel inverter).`, c.sources.pv],
    ['🧍 Kenyamanan termal', `TSV = ${c.comfort.a} + ${c.comfort.b}·T ${c.comfort.c}·RH ${c.comfort.d}·ln(1+v). n = ${c.comfort.n.toLocaleString('id-ID')}, R² = ${c.comfort.r2}. Suhu netral ±${c.comfort.neutral_temp_RH60_still_air}°C.`, c.sources.comfort]
  ];
  $('#calInfo').innerHTML = items.map(([h, t, s]) => `<div class="kpi"><b>${h}</b><p class="small" style="margin:.3rem 0">${t}</p><span class="badge">${s}</span></div>`).join('');
})();
