// AeroGrove AIoT Console — telemetri Firebase, simulator perangkat, AI (RLS + anomali + kontrol), digital twin 3D.
import { auth, db, ref, set, push, remove, onValue, update, serverTimestamp, query, limitToLast, onAuthStateChanged, signOut } from './firebase.js';

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const CAL = window.AG_CAL;
const esat = T => 0.6108 * Math.exp(17.27 * T / (T + 237.3));
const ICON = { halte: 'assets/3d/icon_shelter.png', taman: 'assets/3d/icon_cassette.png', sekolah: 'assets/3d/icon_cassette.png', node: 'assets/3d/icon_node.png' };
const SITE_OFFSET = { halte: 1.2, taman: -0.6, sekolah: 0.3 };   // °C: aspal halte lebih panas, taman lebih teduh

let uid = null, base = '';
const devices = {};      // id -> meta
const latest = {};       // id -> telemetri terakhir
const hist = {};         // id -> array telemetri (lokal)
const cmds = {};         // id -> perintah
const ai = {};           // id -> state model AI
const alerts = [];
let sel = null, simOn = true, simTimer = null, map = null;
const markers = {};

function toast(t) { const el = $('#toast'); el.textContent = t; el.classList.add('show'); clearTimeout(toast.h); toast.h = setTimeout(() => el.classList.remove('show'), 2400); }
const fmt = (v, d = 1) => (v == null || isNaN(v)) ? '–' : (+v).toFixed(d);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ---------------------------------------------------------------- auth & data
onAuthStateChanged(auth, async u => {
  if (!u) { location.replace('login.html'); return; }
  uid = u.uid; base = `fleet/${uid}`;
  $('#uAv').textContent = AG.initials(u.displayName || u.email);
  onValue(ref(db, '.info/connected'), s => { const on = !!s.val(); $('#connDot').style.background = on ? '' : '#d9483b'; $('#connTxt').textContent = on ? 'Firebase terhubung' : 'Offline'; });
  onValue(ref(db, `${base}/devices`), snap => {
    const v = snap.val();
    if (!v) { seedFleet(); return; }
    Object.keys(devices).forEach(k => { if (!v[k]) delete devices[k]; });
    Object.assign(devices, v);
    Object.keys(v).forEach(id => { if (!hist[id]) hist[id] = []; if (!ai[id]) ai[id] = newAI(); });
    if (!sel || !devices[sel]) sel = Object.keys(devices)[0];
    renderFleet(); renderMap(); renderDevTable();
  });
  onValue(ref(db, `${base}/latest`), snap => {
    const v = snap.val() || {};
    for (const [id, t] of Object.entries(v)) {
      const prev = latest[id];
      latest[id] = t;
      if (!prev || prev.ts !== t.ts) { (hist[id] = hist[id] || []).push(t); if (hist[id].length > 180) hist[id].shift(); learn(id, t); }
    }
    refresh();
  });
  onValue(ref(db, `${base}/cmd`), snap => { Object.assign(cmds, snap.val() || {}); syncCmdUI(); });
  onValue(query(ref(db, `${base}/alerts`), limitToLast(30)), snap => {
    alerts.length = 0; snap.forEach(c => { alerts.push({ id: c.key, ...c.val() }); }); alerts.reverse(); renderAlerts();
  });
  $('#loader').classList.add('hide');
  startSim();
});
$('#logout').onclick = async () => { await signOut(auth); location.href = 'index.html'; };

function seedFleet() {
  const seed = {
    'ag-halte-01': { name: 'Halte Slamet Riyadi', type: 'halte', modules: 12, lat: -7.5683, lng: 110.8172, panelWp: 660 },
    'ag-taman-01': { name: 'Taman Balekambang', type: 'taman', modules: 12, lat: -7.5544, lng: 110.8122, panelWp: 660 },
    'ag-sekolah-01': { name: 'SMA Negeri 1 Surakarta', type: 'sekolah', modules: 30, lat: -7.5603, lng: 110.8296, panelWp: 1200 }
  };
  for (const d of Object.values(seed)) d.createdAt = Date.now();
  set(ref(db, `${base}/devices`), seed);
  for (const id of Object.keys(seed)) set(ref(db, `${base}/cmd/${id}`), { mode: 'ai', fan: 60, pump: true, light: false, ts: Date.now() });
}

// ---------------------------------------------------------------- iklim & model fisika (terkalibrasi)
function weather(type, when = new Date()) {
  const h = when.getHours() + when.getMinutes() / 60, c = CAL.climate.monthly[when.getMonth()];
  const ph = h >= 6 && h <= 14 ? (1 - Math.cos(Math.PI * (h - 6) / 8)) / 2 : (1 + Math.cos(Math.PI * ((h - 14 + 24) % 24) / 16)) / 2;
  const T = c.Tn + (c.Tx - c.Tn) * ph + (SITE_OFFSET[type] || 0) * ph;
  const e = c.RH_avg / 100 * esat(c.Tavg);
  const RH = Math.min(97, e / esat(T) * 100);
  const psh = CAL.solar_resource.peak_sun_hours_by_month[when.getMonth()];
  const G = h > 6 && h < 18 ? psh * Math.PI / 24 * Math.sin(Math.PI * (h - 6) / 12) : 0;   // kW/m²
  return { T, RH, G, h };
}
const tsv = (T, RH, v) => { const k = CAL.comfort; return k.a + k.b * T + k.c * RH + k.d * Math.log1p(v); };
const airSpeed = f => f ? 0.2 + 1.3 * f / 100 : 0.1;

// ---------------------------------------------------------------- AI: RLS efektivitas + anomali + kebijakan kontrol
function newAI() { return { eps: 0.6, P: 1, n: 0, base: null, baseN: 0, epsHist: [], resid: 0, flags: {} }; }
function learn(id, t) {
  const A = ai[id]; if (!t || t.fanPct < 5 || !t.pump) return;
  const Tw = AG.wetBulb(t.tIn, t.rhIn), x = t.tIn - Tw; if (x < 0.8) return;
  const y = t.tIn - t.tOut, lam = 0.96;                       // y = ε·x  (RLS skalar dengan faktor lupa)
  const K = A.P * x / (lam + x * A.P * x);
  A.eps += K * (y - A.eps * x); A.P = (A.P - K * x * A.P) / lam; A.n++;
  A.eps = Math.max(0, Math.min(1, A.eps));
  if (A.baseN < 25) { A.base = A.base == null ? A.eps : (A.base * A.baseN + A.eps) / (A.baseN + 1); A.baseN++; }
  A.epsHist.push(A.eps); if (A.epsHist.length > 120) A.epsHist.shift();
  const pred = t.tIn - (A.base ?? A.eps) * x;
  A.resid = 0.8 * A.resid + 0.2 * (t.tOut - pred);
  detect(id, t);
}
function raise(id, key, level, title, msg) {
  const A = ai[id]; if (A.flags[key]) return; A.flags[key] = true;
  push(ref(db, `${base}/alerts`), { device: id, key, level, title, msg, ts: serverTimestamp() });
}
function clear(id, key) { ai[id].flags[key] = false; }
function detect(id, t) {
  const A = ai[id], name = devices[id]?.name || id;
  if (A.baseN >= 25 && A.eps < 0.6 * A.base) raise(id, 'clog', 'bad', `${name}: efektivitas pendinginan turun`, `ε turun dari ${fmt(A.base, 2)} ke ${fmt(A.eps, 2)}. Kemungkinan tabung kering/tersumbat — periksa pipa tetes dan pori terakota.`);
  else if (A.eps > 0.8 * (A.base || 0)) clear(id, 'clog');
  if (t.water < 20) raise(id, 'water', 'warn', `${name}: air tangki ${fmt(t.water, 0)}%`, 'Isi ulang tangki agar tirai air tetap mengalir.'); else if (t.water > 30) clear(id, 'water');
  if (t.fanPct > 30 && t.rpm < 200) raise(id, 'fan', 'bad', `${name}: kipas tidak berputar`, `PWM ${fmt(t.fanPct, 0)}% tetapi ${fmt(t.rpm, 0)} rpm. Periksa kipas atau kabel tachometer.`); else if (t.rpm > 400) clear(id, 'fan');
  if (t.soc < 20) raise(id, 'soc', 'warn', `${name}: baterai ${fmt(t.soc, 0)}%`, 'AI menurunkan kipas ke mode hemat energi.'); else if (t.soc > 30) clear(id, 'soc');
}
function policy(id, w, soc, waterPct) {
  // pilih kipas terkecil yang membawa TSV ≤ 0.5 (netral–sejuk), dengan batas energi baterai
  const A = ai[id], eps = A.base ?? A.eps ?? 0.6;
  const reasons = [];
  let fan = 0, best = null;
  const Tw = AG.wetBulb(w.T, w.RH);
  for (const f of [20, 30, 40, 50, 60, 70, 80, 90, 100]) {
    const e = Math.min(0.85, eps * (1.12 - 0.25 * f / 100) / 0.97);
    const Tout = w.T - e * (w.T - Tw), dT = w.T - Tout;
    const RHo = Math.min(100, (w.RH / 100 * esat(w.T) + 0.066 * dT) / esat(Tout) * 100);
    const s = tsv(Tout, RHo, airSpeed(f));
    if (!best || s < best.s) best = { f, s, Tout };
    if (s <= 0.5) { fan = f; best = { f, s, Tout }; break; }
  }
  if (!fan) fan = best.f;
  const night = w.h < 6 || w.h >= 18;
  if (night && w.T < 27) { fan = 20; reasons.push('Malam dan udara sudah sejuk: kipas minimum.'); }
  if (soc < 30) { fan = Math.min(fan, 40); reasons.push(`Baterai ${fmt(soc, 0)}%: kipas dibatasi 40%.`); }
  else if (w.G > 0.6 && soc > 80) { fan = Math.min(100, fan + 10); reasons.push('Surya melimpah & baterai penuh: kipas dinaikkan 10%.'); }
  const pump = waterPct > 8 && (w.T > 26.5 || tsv(w.T, w.RH, 0.1) > 0.3) && !(night && w.RH > 88);
  if (!pump) reasons.push(waterPct <= 8 ? 'Air hampir habis: pompa dihentikan untuk melindungi motor.' : 'Udara lembap & sejuk: pompa istirahat.');
  const light = night && soc > 25;
  return { fan, pump, light, predTSV: best.s, predOut: best.Tout, reasons };
}

// ---------------------------------------------------------------- simulator perangkat virtual
const faults = {};   // id -> 'clog' | 'water' | 'fan'
const simState = {}; // id -> { soc, water }
function startSim() {
  clearInterval(simTimer);
  if (!simOn) return;
  simTimer = setInterval(simTick, 4000); simTick();
}
function simTick() {
  if (!uid) return;
  const now = new Date();
  for (const [id, d] of Object.entries(devices)) {
    const st = simState[id] = simState[id] || { soc: 74, water: 82 };
    const c = cmds[id] || { mode: 'ai', fan: 60, pump: true, light: false };
    const w = weather(d.type, now);
    let fan = c.fan, pump = c.pump, light = c.light;
    if (c.mode === 'ai') ({ fan, pump, light } = policy(id, w, st.soc, st.water));
    if (c.mode === 'eco') fan = Math.min(fan, 35);
    const f = faults[id];
    const rpm = f === 'fan' ? 0 : fan * 27 + (Math.random() - .5) * 60;
    const effFan = f === 'fan' ? 0 : fan;
    const epsTrue = { halte: 0.66, taman: 0.71, sekolah: 0.63 }[d.type] || 0.65;
    let eps = (pump && st.water > 3 ? epsTrue * (1.12 - 0.25 * effFan / 100) / 0.97 : 0.04);
    if (f === 'clog') eps *= 0.35;
    if (!effFan) eps *= 0.25;
    const Tw = AG.wetBulb(w.T, w.RH);
    const tIn = w.T + (Math.random() - .5) * 0.25, rhIn = w.RH + (Math.random() - .5) * 1.5;
    const tOut = tIn - Math.min(0.85, eps) * (tIn - Tw) + (Math.random() - .5) * 0.2;
    const rhOut = Math.min(99, (rhIn / 100 * esat(tIn) + 0.066 * (tIn - tOut)) / esat(tOut) * 100);
    const solarW = (d.panelWp || 660) * w.G * (1 + CAL.pv.temp_coeff_per_C * (tIn + CAL.pv.module_heating_C_per_kWm2 * w.G - 25)) * (0.93 + Math.random() * .07);
    const loadW = d.modules * 8 * Math.pow(effFan / 100, 2) + (pump ? 18 : 0) + (light ? 24 : 0) + 3;
    const capWh = 100 * 12 * Math.ceil(d.modules / 12);
    st.soc = Math.max(3, Math.min(100, st.soc + (solarW - loadW) * (4 / 3600) * 60 / capWh * 100));   // waktu dipercepat 60×
    const evapLh = pump ? d.modules * 0.35 * (0.3 + effFan / 100) : 0;
    if (f === 'water') st.water = Math.min(st.water, 14);
    st.water = Math.max(0, st.water - evapLh * (4 / 3600) * 60 / 120 * 100);
    if (st.water < 5 && f !== 'water') st.water = 95;                                            // isi ulang otomatis (simulasi)
    const t = { ts: Date.now(), src: 'sim', tIn: +tIn.toFixed(2), rhIn: +rhIn.toFixed(1), tOut: +tOut.toFixed(2), rhOut: +rhOut.toFixed(1),
      fanPct: Math.round(fan), rpm: Math.max(0, Math.round(rpm)), pump: !!pump, light: !!light, water: +st.water.toFixed(1),
      solarW: Math.round(Math.max(0, solarW)), loadW: Math.round(loadW), soc: +st.soc.toFixed(1), mode: c.mode };
    update(ref(db, `${base}/latest`), { [id]: t });
    if (!simTick.n) simTick.n = 0;
    if (simTick.n % 4 === 0) push(ref(db, `${base}/history/${id}`), t);
  }
  simTick.n = (simTick.n || 0) + 1;
}
$('#simToggle').onchange = e => { simOn = e.target.checked; startSim(); toast(simOn ? 'Simulator perangkat aktif' : 'Simulator mati — menunggu data hardware'); };
$$('[data-fault]').forEach(b => b.onclick = () => {
  if (!sel) return; const f = b.dataset.fault;
  if (f === 'none') { delete faults[sel]; if (simState[sel]) simState[sel].water = 85; toast('Perangkat dipulihkan'); }
  else { faults[sel] = f; toast('Gangguan disuntikkan ke ' + (devices[sel]?.name || sel)); }
});

// ---------------------------------------------------------------- tampilan
function status(id) {
  const t = latest[id]; if (!t || Date.now() - t.ts > 60000) return 'off';
  const fl = ai[id]?.flags || {};
  if (fl.clog || fl.fan) return 'bad'; if (fl.water || fl.soc) return 'warn'; return 'ok';
}
function refresh() {
  const ids = Object.keys(devices); if (!ids.length) return;
  const on = ids.filter(id => status(id) !== 'off');
  const dts = on.map(id => latest[id].tIn - latest[id].tOut);
  $('#kOnline').textContent = `${on.length}/${ids.length}`;
  $('#kDT').innerHTML = dts.length ? fmt(dts.reduce((a, b) => a + b) / dts.length) + '<small> °C</small>' : '–';
  $('#kSolar').innerHTML = Math.round(on.reduce((s, id) => s + (latest[id].solarW || 0), 0)) + '<small> W</small>';
  $('#kAlerts').textContent = ids.reduce((s, id) => s + Object.values(ai[id]?.flags || {}).filter(Boolean).length, 0);
  renderFleet(); updateMarkers(); renderDevTable();
  const t = latest[sel];
  if (t) {
    $('#hsIn').textContent = `Intake ${fmt(t.tIn)}°C`; $('#hsOut').textContent = `Outlet ${fmt(t.tOut)}°C`; $('#hsSun').textContent = `Surya ${t.solarW} W`;
    $('#heroCap').textContent = `${devices[sel]?.name || sel} · ${t.src === 'sim' ? 'simulasi' : 'perangkat'} · ${new Date(t.ts).toLocaleTimeString('id-ID')}`;
    $('#tTube').textContent = `ΔT ${fmt(t.tIn - t.tOut)}°C`; $('#tFan').textContent = `Kipas ${t.rpm} rpm`; $('#tDrip').textContent = `Air ${fmt(t.water, 0)}%`;
    $('#telDev').textContent = sel;
    $('#twinDev').textContent = `${devices[sel]?.name} · ${devices[sel]?.modules} modul`;
    $('#twinStats').innerHTML = [['Intake', fmt(t.tIn) + '°C'], ['Outlet', fmt(t.tOut) + '°C'], ['RH outlet', fmt(t.rhOut, 0) + '%'], ['Kipas', t.fanPct + '% · ' + t.rpm + ' rpm'],
      ['Air tangki', fmt(t.water, 0) + '%'], ['Baterai', fmt(t.soc, 0) + '%'], ['Surya', t.solarW + ' W'], ['Beban', t.loadW + ' W']].map(([k, v]) => `<div><b>${v}</b><small>${k}</small></div>`).join('');
  }
  drawTel(); renderAI();
}
function renderFleet() {
  const ids = Object.keys(devices);
  $('#fleetSub').textContent = `${ids.length} perangkat · ${ids.reduce((s, id) => s + (devices[id].modules || 0), 0)} modul`;
  $('#fleet').innerHTML = ids.map(id => {
    const d = devices[id], t = latest[id], st = status(id);
    return `<button class="ax-dev ${id === sel ? 'sel' : ''}" data-id="${esc(id)}"><img src="${ICON[d.type] || ICON.node}" alt=""><div><b>${esc(d.name)}</b><small><span class="ax-stat-dot ${st === 'ok' ? '' : st}"></span>${esc(id)} · ${d.modules} modul</small></div>
      <div class="st">${t ? fmt(t.tOut) + '°' : '–'}<small>${t ? '▼ ' + fmt(t.tIn - t.tOut) + '°C' : 'offline'}</small></div></button>`;
  }).join('');
  $$('.ax-dev').forEach(b => b.onclick = () => select(b.dataset.id));
}
function select(id) { sel = id; refresh(); syncCmdUI(); if (map && devices[id]) map.flyTo([devices[id].lat, devices[id].lng], 15, { duration: .8 }); }

// peta
function renderMap() {
  if (!window.L) return;
  if (!map) {
    map = L.map('map', { zoomControl: true, attributionControl: true, scrollWheelZoom: false }).setView([-7.5636, 110.8203], 13);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap' }).addTo(map);
  }
  for (const [id, d] of Object.entries(devices)) {
    if (markers[id]) { markers[id].setLatLng([d.lat, d.lng]); continue; }
    markers[id] = L.marker([d.lat, d.lng], { icon: pin(id) }).addTo(map).on('click', () => select(id));
    markers[id].bindTooltip(d.name, { direction: 'top', offset: [0, -28] });
  }
  for (const id of Object.keys(markers)) if (!devices[id]) { map.removeLayer(markers[id]); delete markers[id]; }
}
function pin(id) {
  const st = status(id), col = { ok: '#2fa873', warn: '#f2b632', bad: '#d9483b', off: '#9aa8a1' }[st];
  const t = latest[id];
  return L.divIcon({ className: '', html: `<div class="ax-pin" style="background:${col}"><b>${t ? Math.round(t.tOut) + '°' : '·'}</b></div>`, iconSize: [30, 30], iconAnchor: [15, 30] });
}
function updateMarkers() { for (const id of Object.keys(markers)) markers[id].setIcon(pin(id)); }

// grafik telemetri
function canvasCtx(cv) { const dpr = devicePixelRatio || 1; cv.width = cv.offsetWidth * dpr; cv.height = cv.offsetHeight * dpr; const c = cv.getContext('2d'); c.scale(dpr, dpr); return [c, cv.offsetWidth, cv.offsetHeight]; }
function drawTel() {
  const cv = $('#telChart'); if (!cv.offsetWidth) return;
  const [c, W, H] = canvasCtx(cv); const h = (hist[sel] || []).slice(-90); if (h.length < 2) return;
  const A = ai[sel], p = { l: 40, r: 50, t: 12, b: 26 };
  const temps = h.flatMap(t => [t.tIn, t.tOut]); let lo = Math.floor(Math.min(...temps) - 1), hi = Math.ceil(Math.max(...temps) + 1);
  const X = i => p.l + (W - p.l - p.r) * i / (h.length - 1), Y = v => H - p.b - (H - p.t - p.b) * (v - lo) / (hi - lo), Yr = v => H - p.b - (H - p.t - p.b) * v / 100;
  c.font = '11px Plus Jakarta Sans'; c.fillStyle = '#5b7a6c'; c.strokeStyle = '#e7f2ec';
  for (let v = lo; v <= hi; v += Math.max(1, Math.round((hi - lo) / 5))) { c.beginPath(); c.moveTo(p.l, Y(v)); c.lineTo(W - p.r, Y(v)); c.stroke(); c.fillText(v + '°', 8, Y(v) + 4); }
  [0, 50, 100].forEach(v => c.fillText(v + '%', W - p.r + 8, Yr(v) + 4));
  // kipas sebagai batang tipis
  c.fillStyle = 'rgba(47,168,115,.10)';
  h.forEach((t, i) => { const bw = (W - p.l - p.r) / h.length; c.fillRect(X(i) - bw / 2, Yr(t.fanPct), bw * .8, Yr(0) - Yr(t.fanPct)); });
  const line = (k, col, w = 2.5, dash) => { c.beginPath(); h.forEach((t, i) => { const v = typeof k === 'function' ? k(t) : t[k]; const y = k === 'rhOut' ? Yr(v) : Y(v); i ? c.lineTo(X(i), y) : c.moveTo(X(i), y); }); c.strokeStyle = col; c.lineWidth = w; c.setLineDash(dash || []); c.stroke(); c.setLineDash([]); };
  line('rhOut', '#5fb7d6', 1.6);
  if (A?.base) line(t => t.tIn - A.base * (t.tIn - AG.wetBulb(t.tIn, t.rhIn)), 'rgba(185,98,45,.55)', 2, [6, 5]);
  line('tIn', '#ef8a3d'); line('tOut', '#2fa873', 3);
  const last = h[h.length - 1]; c.fillStyle = '#17694a'; c.beginPath(); c.arc(X(h.length - 1), Y(last.tOut), 4.5, 0, 7); c.fill();
}

// AI view
function renderAI() {
  const t = latest[sel], d = devices[sel], A = ai[sel]; if (!t || !d || !A) return;
  const w = { T: t.tIn, RH: t.rhIn, G: Math.max(0, t.solarW / (d.panelWp || 660)), h: new Date(t.ts).getHours() + new Date(t.ts).getMinutes() / 60 };
  const s = tsv(t.tOut, t.rhOut, airSpeed(t.rpm > 200 ? t.fanPct : 0)), sIn = tsv(t.tIn, t.rhIn, 0.1);
  const score = Math.round(Math.max(0, Math.min(100, 100 - (s + 0.5) * 30)));
  $('#ringV').textContent = score; $('#ringL').textContent = s < -0.5 ? 'Sejuk' : s <= 0.5 ? 'Netral nyaman' : s <= 1.5 ? 'Agak hangat' : 'Gerah';
  const fg = $('#ringFg'); fg.style.strokeDashoffset = 314 * (1 - score / 100); fg.style.stroke = score > 65 ? '#2fa873' : score > 40 ? '#f2b632' : '#d9483b';
  $('#aiComfort').innerHTML = [['TSV dengan AeroGrove', (s >= 0 ? '+' : '') + fmt(s, 2)], ['TSV tanpa AeroGrove', (sIn >= 0 ? '+' : '') + fmt(sIn, 2)], ['Kecepatan udara', fmt(airSpeed(t.fanPct), 2) + ' m/s'], ['Bola basah', fmt(AG.wetBulb(t.tIn, t.rhIn)) + '°C']].map(([k, v]) => `<div><b>${v}</b><small>${k}</small></div>`).join('');
  const pol = policy(sel, w, t.soc, t.water), mode = (cmds[sel] || {}).mode || 'ai';
  $('#aiModeBadge').textContent = { ai: 'AI Auto', manual: 'Manual', eco: 'Eko' }[mode];
  const dec = [
    ['🌀', 'Kecepatan kipas', `Kipas terendah yang membawa sensasi termal ke ≤ +0,5 (netral). Prediksi TSV ${fmt(pol.predTSV, 2)}, outlet ${fmt(pol.predOut)}°C.`, pol.fan + '%'],
    ['💧', 'Pompa tirai air', pol.pump ? 'Udara cukup panas/kering sehingga evaporasi efektif.' : 'Ditahan untuk menghemat air/energi.', pol.pump ? 'ON' : 'OFF'],
    ['💡', 'Lampu warm light', pol.light ? 'Senja/malam dan baterai cukup.' : 'Siang hari atau baterai rendah.', pol.light ? 'ON' : 'OFF'],
    ['🔋', 'Neraca energi', `Surya ${t.solarW} W vs beban ${t.loadW} W. Baterai ${fmt(t.soc, 0)}%.`, (t.solarW - t.loadW >= 0 ? '+' : '') + (t.solarW - t.loadW) + ' W'],
    ...pol.reasons.map(r => ['🧠', 'Catatan kebijakan', r, ''])
  ];
  $('#aiDecision').innerHTML = dec.map(([ic, b, p, v]) => `<div class="ax-dec"><div class="ic">${ic}</div><div><b>${b}</b><p>${esc(p)}</p></div><div class="val">${v}</div></div>`).join('');
  $('#effStats').innerHTML = [['ε dipelajari', fmt(A.eps, 3)], ['ε baseline sehat', A.base ? fmt(A.base, 3) : 'belajar…'], ['Sampel', A.n], ['Residual EWMA', fmt(A.resid, 2) + '°C']].map(([k, v]) => `<div><b>${v}</b><small>${k}</small></div>`).join('');
  drawEff(); drawPlan();
}
function drawEff() {
  const cv = $('#effChart'); if (!cv.offsetWidth) return; const [c, W, H] = canvasCtx(cv); const A = ai[sel], e = A.epsHist; if (e.length < 2) return;
  const p = 30, X = i => p + (W - 2 * p) * i / (e.length - 1), Y = v => H - p - (H - 2 * p) * v;
  c.font = '11px Plus Jakarta Sans'; c.fillStyle = '#5b7a6c'; c.strokeStyle = '#e7f2ec';
  [0, .25, .5, .75, 1].forEach(v => { c.beginPath(); c.moveTo(p, Y(v)); c.lineTo(W - p, Y(v)); c.stroke(); c.fillText(v.toFixed(2), 2, Y(v) + 4); });
  if (A.base) { c.setLineDash([6, 5]); c.strokeStyle = '#b9622d'; c.beginPath(); c.moveTo(p, Y(A.base * .6)); c.lineTo(W - p, Y(A.base * .6)); c.stroke(); c.setLineDash([]); c.fillStyle = '#b9622d'; c.fillText('ambang anomali', W - p - 90, Y(A.base * .6) - 6); }
  c.beginPath(); e.forEach((v, i) => i ? c.lineTo(X(i), Y(v)) : c.moveTo(X(i), Y(v))); c.strokeStyle = '#17694a'; c.lineWidth = 2.5; c.stroke();
}
function drawPlan() {
  const cv = $('#planChart'); if (!cv.offsetWidth) return; const [c, W, H] = canvasCtx(cv); const d = devices[sel]; if (!d) return;
  const start = new Date(); start.setMinutes(0, 0, 0); const pts = [];
  for (let k = 0; k < 24; k++) { const tt = new Date(start.getTime() + k * 3600e3); const w = weather(d.type, tt); const pol = policy(sel, w, 70, 80); pts.push({ w, pol, h: tt.getHours() }); }
  const p = 30, X = i => p + (W - 2 * p) * i / 23, Tlo = Math.min(...pts.map(q => q.w.T)) - 1, Thi = Math.max(...pts.map(q => q.w.T)) + 1, Y = v => H - p - (H - 2 * p) * (v - Tlo) / (Thi - Tlo), Yf = v => H - p - (H - 2 * p) * v / 100;
  c.fillStyle = 'rgba(242,182,50,.18)'; c.beginPath(); c.moveTo(X(0), H - p); pts.forEach((q, i) => c.lineTo(X(i), H - p - (H - 2 * p) * q.w.G / 1.2)); c.lineTo(X(23), H - p); c.fill();
  pts.forEach((q, i) => { c.fillStyle = q.pol.pump ? 'rgba(47,168,115,.55)' : 'rgba(47,168,115,.25)'; c.fillRect(X(i) - 5, Yf(q.pol.fan), 10, Yf(0) - Yf(q.pol.fan)); });
  c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(X(i), Y(q.w.T)) : c.moveTo(X(i), Y(q.w.T))); c.strokeStyle = '#ef8a3d'; c.lineWidth = 2.5; c.stroke();
  c.font = '11px Plus Jakarta Sans'; c.fillStyle = '#5b7a6c';
  pts.forEach((q, i) => { if (i % 4 === 0) c.fillText(String(q.h).padStart(2, '0') + ':00', X(i) - 14, H - 8); });
  c.fillText(fmt(Thi - 1, 0) + '°C', 2, Y(Thi - 1) + 4);
}

// alerts
function renderAlerts() {
  $('#alerts').innerHTML = alerts.length ? alerts.map(a => `<div class="ax-alert ${a.level}"><span>${a.level === 'bad' ? '⛔' : '⚠️'}</span><div><b>${esc(a.title)}</b><small>${esc(a.msg)}</small><br><small>${a.ts ? new Date(a.ts).toLocaleString('id-ID') : ''}</small></div></div>`).join('')
    : '<div class="ax-alert ok"><span>✅</span><div><b>Semua perangkat normal</b><small>Belum ada anomali terdeteksi.</small></div></div>';
}

// tabel perangkat
function renderDevTable() {
  $('#devBody').innerHTML = Object.entries(devices).map(([id, d]) => { const t = latest[id] || {};
    return `<tr><td class="ax-mono">${esc(id)}</td><td>${esc(d.name)}</td><td>${d.modules}</td><td><span class="badge">${t.src === 'sim' ? 'simulasi' : t.src ? 'hardware' : '–'}</span></td>
    <td>${t.ts ? new Date(t.ts).toLocaleTimeString('id-ID') : '–'}</td><td>${fmt(t.tIn)}°</td><td>${fmt(t.tOut)}°</td><td>${fmt(t.water, 0)}%</td><td>${fmt(t.soc, 0)}%</td>
    <td><button class="icon-btn" data-del="${esc(id)}" title="Hapus">✕</button></td></tr>`; }).join('');
  $$('[data-del]').forEach(b => b.onclick = () => { const id = b.dataset.del; ['devices', 'latest', 'cmd', 'history'].forEach(k => remove(ref(db, `${base}/${k}/${id}`))); toast('Perangkat dihapus'); });
}
$('#addForm').onsubmit = e => {
  e.preventDefault();
  const id = $('#fId').value.trim().toLowerCase();
  if (!/^[a-z0-9-]{3,32}$/.test(id)) return toast('ID hanya huruf kecil, angka, dan tanda minus');
  const type = $('#fType').value, modules = +$('#fMods').value;
  set(ref(db, `${base}/devices/${id}`), { name: $('#fName').value.trim(), type, modules, lat: +$('#fLat').value, lng: +$('#fLng').value, panelWp: Math.max(330, modules * 55), createdAt: Date.now() });
  set(ref(db, `${base}/cmd/${id}`), { mode: 'ai', fan: 60, pump: true, light: false, ts: Date.now() });
  toast('Perangkat didaftarkan: ' + id); e.target.reset();
};

// kendali
function syncCmdUI() {
  const c = cmds[sel]; if (!c) return;
  $$('#cmdMode button').forEach(b => b.classList.toggle('active', b.dataset.m === c.mode));
  $('#cmdFan').value = c.fan; $('#cmdFanV').textContent = c.fan + '%'; AG.fillRange($('#cmdFan'));
  $('#cmdPump').checked = !!c.pump; $('#cmdLight').checked = !!c.light;
  const manual = c.mode !== 'ai'; ['#cmdFan', '#cmdPump', '#cmdLight'].forEach(s => $(s).disabled = !manual && s !== '#cmdFan' ? true : !manual);
  $('#cmdAck').textContent = c.mode === 'ai' ? 'Mode AI Auto: kipas, pompa, dan lampu diatur oleh kebijakan AI.' : `Perintah terakhir ${new Date(c.ts).toLocaleTimeString('id-ID')}`;
}
function sendCmd(patch) { if (!sel) return; update(ref(db, `${base}/cmd/${sel}`), { ...patch, ts: Date.now() }); }
$$('#cmdMode button').forEach(b => b.onclick = () => sendCmd({ mode: b.dataset.m }));
$('#cmdFan').oninput = e => { $('#cmdFanV').textContent = e.target.value + '%'; AG.fillRange(e.target); };
$('#cmdFan').onchange = e => sendCmd({ fan: +e.target.value });
$('#cmdPump').onchange = e => sendCmd({ pump: e.target.checked });
$('#cmdLight').onchange = e => sendCmd({ light: e.target.checked });

// tab
$$('#tabs button').forEach(b => b.onclick = () => {
  $$('#tabs button').forEach(x => x.classList.toggle('active', x === b));
  $$('.ax-view').forEach(v => v.classList.toggle('active', v.id === 'v-' + b.dataset.v));
  if (b.dataset.v === 'overview' && map) setTimeout(() => map.invalidateSize(), 60);
  setTimeout(refresh, 60);
});

// digital twin: ganti model & toggle lapisan via material
const twin = $('#twin');
$$('#modelSeg button').forEach(b => b.onclick = () => {
  $$('#modelSeg button').forEach(x => x.classList.toggle('active', x === b));
  const m = b.dataset.m;
  twin.src = `assets/3d/${m}.glb`; twin.poster = `assets/3d/icon_${m === 'shelter' ? 'shelter' : m}.png`;
  twin.cameraOrbit = { cassette: '-30deg 75deg 2.8m', shelter: '30deg 72deg 10m', node: '-35deg 70deg 0.75m' }[m];
  twin.cameraTarget = { cassette: '0m 0.5m 0m', shelter: '0m 1.5m 0m', node: '0m 0.1m 0m' }[m];
  $$('#twin .hs').forEach(h => h.hidden = h.dataset.m !== m);
  $('#layerTools').style.display = m === 'node' ? 'none' : '';
});
$$('#layerTools input').forEach(cb => cb.onchange = () => {
  if (!twin.model) return;
  for (const name of cb.dataset.mat.split(',')) {
    const mt = twin.model.getMaterialByName(name); if (!mt) continue;
    const col = mt.pbrMetallicRoughness.baseColorFactor;
    mt.setAlphaMode(cb.checked ? (name === 'Water' ? 'BLEND' : 'OPAQUE') : 'BLEND');
    mt.pbrMetallicRoughness.setBaseColorFactor([col[0], col[1], col[2], cb.checked ? (name === 'Water' ? 0.6 : 1) : 0.0]);
  }
});
twin.addEventListener('load', () => $$('#layerTools input').forEach(cb => { cb.checked = true; }));

addEventListener('resize', () => { drawTel(); drawEff(); drawPlan(); });

// buka tab dari hash URL (#ai, #twin, #devices)
const hashTab = location.hash.slice(1);
if (hashTab) { const b = document.querySelector(`#tabs button[data-v="${hashTab}"]`); if (b) setTimeout(() => b.click(), 300); }
