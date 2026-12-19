// Fungsi bersama: tanaman, tim, dan model pendinginan evaporatif.
window.AG = (function () {
  const herbs = [
    { id: 'sirih-belanda', e: '🍃', name: 'Sirih Belanda', latin: 'Epipremnum aureum',
      desc: 'Tanaman rambat berdaun hati yang menjuntai dari tabung. Tahan tempat teduh dan mudah diperbanyak dengan setek.',
      tags: ['Merambat', 'Tahan teduh'], calm: 6, fresh: 6, air: 8 },
    { id: 'peppermint', e: '🌿', name: 'Peppermint', latin: 'Mentha × piperita',
      desc: 'Mengandung mentol yang memberi sensasi dingin dan segar saat dihirup.',
      tags: ['Sensasi dingin', 'Segar'], calm: 5, fresh: 10, air: 4 },
    { id: 'serai', e: '🌾', name: 'Serai', latin: 'Cymbopogon citratus',
      desc: 'Aroma sitrus yang menyegarkan dan secara tradisional dipakai untuk mengusir nyamuk.',
      tags: ['Sitrus', 'Pengusir nyamuk'], calm: 6, fresh: 8, air: 5 },
    { id: 'fern', e: '🌱', name: 'Boston Fern', latin: 'Nephrolepis exaltata',
      desc: 'Daunnya rimbun dan transpirasinya tinggi, sehingga menambah kelembapan dan kesejukan.',
      tags: ['Transpirasi tinggi', 'Rimbun'], calm: 6, fresh: 6, air: 8 },
    { id: 'spider', e: '🪴', name: 'Spider Plant', latin: 'Chlorophytum comosum',
      desc: 'Tanaman yang tangguh, mudah dirawat, dan populer sebagai tanaman penyegar udara.',
      tags: ['Tangguh', 'Mudah dirawat'], calm: 5, fresh: 6, air: 8 }
  ];

  const team = [
    { n: 'Rizkyta Aufa Mutiagassania', s: 'SMA Negeri 1 Surakarta' },
    { n: 'Almira Edgina Nareswari Haryadi', s: 'SMA Negeri 1 Surakarta' },
    { n: 'Aida Malya Roselani', s: 'SMA Negeri 7 Surakarta' },
    { n: 'Muhammad Athayya Al Ghofary', s: 'SMA Negeri 1 Surakarta' },
    { n: 'Dela Astiara', s: 'SMA Negeri 1 Surakarta' },
    { n: 'Farannisa Nadine Hermawan', s: 'SMA Negeri 7 Surakarta' }
  ];

  const initials = n => n.split(/\s+/).slice(0, 2).map(w => w[0]).join('').toUpperCase();

  // Suhu bola basah (Stull 2011), T dalam °C, RH dalam %
  function wetBulb(T, RH) {
    return T * Math.atan(0.151977 * Math.sqrt(RH + 8.313659)) + Math.atan(T + RH)
      - Math.atan(RH - 1.676331) + 0.00391838 * Math.pow(RH, 1.5) * Math.atan(0.023101 * RH) - 4.686035;
  }
  const es = T => 0.6108 * Math.exp(17.27 * T / (T + 237.3)); // kPa

  // fan 0–100%, water: aliran air aktif?, plants: jumlah jenis tanaman aktif
  function cool(T, RH, fan = 60, water = true, plants = 5) {
    const Tw = wetBulb(T, RH);
    // aliran pelan = kontak lebih lama = efektivitas lebih tinggi
    let eff = water ? 0.80 - 0.25 * (fan / 100) : 0.04;
    eff += 0.008 * plants; // transpirasi tanaman (kontribusi kecil)
    eff = Math.min(eff, 0.85);
    const Tout = T - eff * (T - Tw);
    const dT = T - Tout;
    const eOut = (RH / 100) * es(T) + 0.066 * dT; // kPa, garis psikrometrik
    const RHout = Math.min(100, (eOut / es(Tout)) * 100);
    const airflow = 0.15 + 0.85 * (fan / 100); // m³/s per modul (estimasi)
    return { Tw, Tout, dT, RHout, eff, airflow };
  }

  // Heat index sederhana (Steadman/Rothfusz) untuk "terasa seperti"
  function feels(T, RH) {
    const F = T * 9 / 5 + 32;
    if (F < 80) return T;
    const HI = -42.379 + 2.04901523 * F + 10.14333127 * RH - .22475541 * F * RH - .00683783 * F * F
      - .05481717 * RH * RH + .00122874 * F * F * RH + .00085282 * F * RH * RH - .00000199 * F * F * RH * RH;
    return (HI - 32) * 5 / 9;
  }

  function fillRange(el) {
    const p = ((el.value - el.min) / (el.max - el.min)) * 100;
    el.style.setProperty('--p', p + '%');
  }

  return { herbs, team, initials, wetBulb, cool, feels, fillRange };
})();
