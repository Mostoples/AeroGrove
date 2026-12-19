// Data langsung dari purwarupa (firmware aerogrove_ap): <root>/status dan <root>/cmd di Firebase.
// Belum ada data atau data terlalu lama = perangkat dianggap belum terhubung (tampilan 0).
import { db, ref, set, onValue } from './firebase.js';

const ROOT = 'aerogrove';
export const STALE_MS = 30000;          // alat mengirim tiap 5 detik
const PUMP_ON_DUTY = 35;                // duty bawaan pompa di config.h

let offset = 0;                         // selisih jam browser dan server
onValue(ref(db, '.info/serverTimeOffset'), s => { offset = s.val() || 0; });
export const isLive = t => !!(t && t.ts && t.src !== 'sim' && Math.abs(Date.now() + offset - t.ts) < STALE_MS);

// Samakan nama kolom firmware dengan yang dipakai halaman web. null = tidak diukur alat ini.
function normalize(v) {
  if (!v || typeof v !== 'object') return null;
  const n = x => typeof x === 'number' ? x : null, c = v.cmd || {}, on = r => !!(r && (r.mist1 || r.mist2));
  return {
    ts: v.ts, src: 'device', mode: v.mode || 'auto',
    tIn: n(v.tIn), tOut: n(v.tOut), rhIn: n(v.rhIn), rhOut: n(v.rhOut),
    fanPct: n(v.fan) ?? 0, rpm: null, pump: (n(v.pump) ?? 0) > 0, flow: n(v.flow) ?? 0, dry: !!v.dry,
    mist: on(v.relay), light: !!(v.led && v.led.pat !== 'off'),
    iBat: n(v.iBat), water: null, soc: null, solarW: null, loadW: null,
    // mode otomatis: tampilkan keluaran nyata, sehingga pindah ke manual berjalan mulus
    cmd: v.mode === 'manual' ? { mode: 'manual', fan: n(c.fan) ?? 0, pump: (n(c.pump) ?? 0) > 0, light: !!c.ledOn, mist: on(c.relay) }
      : { mode: 'ai', fan: n(v.fan) ?? 0, pump: (n(c.pump) ?? 0) > 0, light: !!(v.led && v.led.pat !== 'off'), mist: on(v.relay) }
  };
}

export function watchDevice(cb, onError) {
  return onValue(ref(db, `${ROOT}/status`), s => cb(normalize(s.val())), e => { console.warn('Data alat tidak bisa dibaca:', e.message); onError && onError(e); });
}

// c: { mode: 'ai' | 'manual', fan, pump, light, mist }. Alat mengambil lalu menghapus perintah, jadi keadaan lengkap selalu dikirim.
export function sendDevice(c) {
  return set(ref(db, `${ROOT}/cmd`), { mode: c.mode === 'ai' ? 'auto' : 'manual', fan: Math.round(c.fan), pump: c.pump ? PUMP_ON_DUTY : 0, ledon: c.light ? 1 : 0, mist1: c.mist ? 1 : 0, mist2: c.mist ? 1 : 0 });
}
