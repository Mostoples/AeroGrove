// Panduan "Sambungkan ke alat": tombol apa pun dengan atribut data-connect membuka dialog ini.
// Situs HTTPS tidak bisa mengakses alat di jaringan lokal, jadi WiFi diatur di halaman milik alat (192.168.4.1)
// dan di sini hanya dipantau apakah datanya sudah sampai di Firebase.
import { auth, onAuthStateChanged } from './firebase.js';
import { watchDevice, isLive } from './device.js';

const DEVICE_URL = 'http://192.168.4.1';
let last = null, failed = false, loaded = false;

const dlg = document.createElement('dialog');
dlg.className = 'cn';
dlg.setAttribute('aria-labelledby', 'cnTitle');
dlg.innerHTML = `
  <button class="cn-x" type="button" aria-label="Tutup">×</button>
  <h3 id="cnTitle">Sambungkan ke alat</h3>
  <p class="small">Cukup sekali. Setelah itu alat menyambung sendiri setiap dinyalakan.</p>
  <div class="cn-state" role="status"><i></i><div><b></b><span></span></div></div>
  <ol>
    <li><b>Nyalakan alat</b>Tunggu sekitar 10 detik. Biarkan halaman ini tetap terbuka.</li>
    <li><b>Sambungkan HP atau laptop ke WiFi AEROGROVE</b>Password-nya sesuai <code>AP_PASS</code> di <code>config.h</code>. Kalau muncul "tidak ada internet", pilih tetap tersambung. Di HP, matikan data seluler sebentar.</li>
    <li><b>Buka halaman alat</b>Cari bagian <b class="in">WiFi internet</b>, pilih WiFi rumah atau hotspot <b class="in">2,4 GHz</b>, isi password, lalu tekan <b class="in">Simpan &amp; sambungkan</b>.
      <div class="cn-row"><a class="btn btn-primary" href="${DEVICE_URL}" target="_blank" rel="noopener">Buka 192.168.4.1</a><button class="btn btn-ghost" type="button" data-copy>Salin alamat</button></div></li>
    <li><b>Kembali ke WiFi biasa</b>Buka lagi halaman ini. Status di atas berubah menjadi "Alat terhubung" begitu data masuk.</li>
  </ol>
  <details><summary>Masih belum terhubung?</summary><ul>
    <li>ESP32 tidak bisa memakai WiFi 5 GHz. Di hotspot iPhone, aktifkan "Maksimalkan Kompatibilitas".</li>
    <li>WiFi yang meminta login lewat browser (sekolah, kafe) tidak bisa dipakai. Gunakan hotspot HP.</li>
    <li>Hotspot harus tetap menyala selama alat dipakai.</li>
    <li>Pastikan nama dan password WiFi benar, lalu matikan dan nyalakan lagi alatnya.</li>
  </ul></details>`;
document.body.append(dlg);

const ago = ms => { const m = Math.round(ms / 60000); return m < 1 ? 'kurang dari 1 menit lalu' : m < 60 ? `${m} menit lalu` : m < 1440 ? `${Math.round(m / 60)} jam lalu` : `${Math.round(m / 1440)} hari lalu`; };
function render() {
  const on = isLive(last), box = dlg.querySelector('.cn-state');
  const [title, text] = on ? ['Alat terhubung', `Suhu masuk ${last.tIn == null ? 'tidak terbaca' : last.tIn.toFixed(1) + '°C'}, kipas ${Math.round(last.fanPct)}%.`]
    : failed ? ['Data alat tidak bisa dibaca', 'Muat ulang halaman, lalu periksa aturan database Firebase.']
    : !loaded ? ['Memeriksa alat…', 'Membaca data terakhir.']
    : ['Menunggu data dari alat…', last && last.ts ? `Terakhir mengirim data ${ago(Math.max(0, Date.now() - last.ts))}.` : 'Alat belum pernah mengirim data.'];
  box.classList.toggle('on', on);
  // ubah teks hanya bila berbeda, supaya pembaca layar tidak mengulang
  for (const [sel, v] of [['b', title], ['span', text]]) { const el = box.querySelector(sel); if (el.textContent !== v) el.textContent = v; }
  document.querySelectorAll('[data-connect]').forEach(b => { b.textContent = on ? 'Alat terhubung' : 'Sambungkan ke alat'; });
}

document.querySelectorAll('[data-connect]').forEach(b => b.addEventListener('click', () => { render(); dlg.showModal(); }));
dlg.querySelector('.cn-x').onclick = () => dlg.close();
dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
dlg.querySelector('[data-copy]').onclick = async e => {
  const b = e.currentTarget;
  try { await navigator.clipboard.writeText(DEVICE_URL); b.textContent = 'Tersalin'; } catch { b.textContent = DEVICE_URL; }
  setTimeout(() => { b.textContent = 'Salin alamat'; }, 2500);
};

let stop = null;
onAuthStateChanged(auth, u => {
  if (stop) { stop(); stop = null; }
  if (u) stop = watchDevice(t => { last = t; loaded = true; failed = false; render(); }, () => { failed = true; render(); });
});
setInterval(render, 5000);
