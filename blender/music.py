"""Synthesizer musik latar AeroGrove (numpy/scipy) — tanpa sampel eksternal.

  python music.py upbeat 48 out.wav        # showreel: 100 BPM, Am–F–C–G, pluck + drum
  python music.py calm 130 out.wav         # company profile: 84 BPM, piano lembut + pad
Setiap trek diawali sting logo (whoosh + lonceng) selama intro 6,5 dtk.
"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
rng = np.random.default_rng(11)

def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def env_adsr(n, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    e = np.full(n, s, dtype=np.float64)
    e[:a] = np.linspace(0, 1, a) if a else 1
    if d: e[a:a + d] = np.linspace(1, s, min(d, max(0, n - a)))[: max(0, min(d, n - a))]
    if r and n > r: e[-r:] *= np.linspace(1, 0, r)
    return e

def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'high', fs=SR, output='sos'), x)
def bp(x, f0, f1, order=2):
    return sosfilt(butter(order, [f0, f1], 'band', fs=SR, output='sos'), x)

def reverb(x, secs=2.6, wet=0.28, damp=5000):
    n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = lp(ir, damp); ir /= np.abs(ir).sum() ** 0.5 * 18
    pre = int(0.02 * SR)
    ir = np.concatenate([np.zeros(pre), ir])
    out = np.zeros_like(x)
    for ch in range(x.shape[1]):
        irc = np.roll(ir, ch * 37)
        out[:, ch] = fftconvolve(x[:, ch], irc)[: len(x)]
    return x * (1 - wet) + out * wet * 3

def place(buf, sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    sig = sig[: len(buf) - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(sig), 0] += sig * l * 1.414
    buf[i:i + len(sig), 1] += sig * r * 1.414

# ---------------------------------------------------------------- instrumen
def saw(f, n, det=0.0):
    t = np.arange(n) / SR
    ph = (f * (1 + det) * t) % 1.0
    return 2 * ph - 1

def pad(freqs, dur, bright=1800):
    n = int(dur * SR); s = np.zeros(n)
    for f in freqs:
        for d in (-0.006, 0.0, 0.007):
            s += saw(f, n, d) * 0.33
    s = lp(s, bright, 2)
    lfo = 1 + 0.12 * np.sin(2 * np.pi * 0.25 * np.arange(n) / SR)
    return s * env_adsr(n, min(1.2, dur * 0.4), 0.5, 0.85, min(1.5, dur * 0.45)) * lfo / len(freqs)

def pluck(f, dur=0.9, bright=0.5):
    """Karplus–Strong."""
    n = int(dur * SR); N = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, N); buf = lp(np.tile(buf, 3), 6000)[N:2 * N]
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % N]
        buf[i % N] = (buf[i % N] + buf[(i + 1) % N]) * 0.5 * (0.994 + 0.004 * bright)
    return out * np.exp(-np.linspace(0, 3, n))

def pluck_fast(f, dur=0.8):
    """Pluck sintetis (cepat): harmonik meluruh."""
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k in range(1, 9):
        s += np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * (3 + k * 2.2)) / k ** 1.1
    return s * (1 - np.exp(-t * 400))

def epiano(f, dur=2.5, vel=0.8):
    """Piano lembut / Rhodes: additif dengan sedikit inharmonik + tremolo."""
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    parts = [(1, 1.0, 1.6), (2, 0.45, 2.4), (3, 0.18, 3.5), (4, 0.10, 4.5), (7.02, 0.03, 8)]
    for k, a, dec in parts:
        s += a * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * dec)
    s *= (1 + 0.08 * np.sin(2 * np.pi * 4.5 * t))
    s *= 1 - np.exp(-t * 300)
    r = int(0.2 * SR)
    if n > r: s[-r:] *= np.linspace(1, 0, r)
    return s * vel * 0.5

def bell(f, dur=3.5):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for k, a, dec in ((1, 1, 1.2), (2.76, 0.5, 2.0), (5.40, 0.25, 3.2), (8.93, 0.12, 4.5), (13.3, 0.05, 6)):
        s += a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dec)
    return s * (1 - np.exp(-t * 600)) * 0.35

def bass(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.tanh(3 * np.sin(2 * np.pi * f * t))
    return lp(s, 900) * env_adsr(n, 0.01, 0.15, 0.7, 0.08) * 0.6

def kick(dur=0.45):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 45 + 95 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7) + 0.3 * np.exp(-t * 300) * rng.standard_normal(n) * 0.2

def clap(dur=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = bp(rng.standard_normal(n), 900, 3500)
    e = np.exp(-t * 18) + 0.6 * np.exp(-((t - 0.012) * 900) ** 2) + 0.6 * np.exp(-((t - 0.024) * 900) ** 2)
    return nz * e * 0.6

def hat(dur=0.08, open_=False):
    n = int((0.3 if open_ else dur) * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000) * np.exp(-t * (12 if open_ else 60)) * 0.25

def shaker(dur=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 4000, 10000) * np.sin(np.pi * np.minimum(t / dur, 1)) ** 2 * 0.18

def whoosh(dur=2.2, peak=1.4):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    out = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        tt = t[i]; fc = 300 + 3500 * np.exp(-((tt - peak) / 0.55) ** 2)
        out[i:i + blk] = bp(nz[i:i + blk + 2048], fc * 0.6, min(fc * 1.6, 18000))[:len(nz[i:i + blk])]
    e = np.exp(-((t - peak) / 0.6) ** 2)
    return lp(out, 9000) * e * 0.9

def wind_bed(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = np.cumsum(rng.standard_normal(n)); nz -= lp(nz, 0.5); nz /= np.abs(nz).max() + 1e-9
    w = bp(nz, 250, 1400) * (0.5 + 0.35 * np.sin(2 * np.pi * t / 7.3) + 0.15 * np.sin(2 * np.pi * t / 3.1))
    return w * 0.35

# ---------------------------------------------------------------- aransemen
def sting(buf):
    """Sting logo: angin masuk (0–2 dtk) → lonceng saat daun tumbuh (2,1 dtk) → akord saat wordmark (3,5 dtk)."""
    place(buf, whoosh(2.4, 1.0), 0.0, -0.3, 0.32)
    place(buf, whoosh(2.0, 1.2), 0.25, 0.4, 0.2)
    for k, (n, p) in enumerate(((84, -0.3), (88, 0.3), (91, 0.0))):
        place(buf, bell(midi(n), 4.0), 2.05 + k * 0.09, p, 0.22)
    for n, p in ((60, -0.4), (67, 0.4), (72, -0.2), (76, 0.2), (79, 0.0)):
        place(buf, epiano(midi(n), 4.5, 0.7), 3.5, p, 0.3)
    place(buf, np.sin(2 * np.pi * 48 * np.arange(int(1.5 * SR)) / SR) * np.exp(-np.arange(int(1.5 * SR)) / SR * 3), 3.5, 0, 0.3)

def song_upbeat(dur, start):
    bpm = 100; beat = 60 / bpm; bar = 4 * beat
    prog = [(57, [57, 60, 64, 69]), (53, [53, 57, 60, 65]), (48, [55, 60, 64, 67]), (55, [55, 59, 62, 67])]  # Am F C G
    n = int(dur * SR); B = np.zeros((n, 2)); D = np.zeros((n, 2)); duck = np.ones(n)
    t = start; i = 0
    arp = [0, 1, 2, 3, 2, 1, 3, 2]
    while t < dur:
        root, ch = prog[i % 4]
        sec = i // 4  # 0: intro tipis, 1+: penuh
        place(B, pad([midi(x) for x in ch], bar + 0.6, 1400 + 500 * min(sec, 2)), t, 0, 0.42)
        for k in range(8):
            nn = ch[arp[k]] + 12
            place(B, pluck_fast(midi(nn), 0.7), t + k * beat / 2, -0.35 if k % 2 else 0.35, 0.22 if sec else 0.16)
        if sec >= 1:
            for k in range(8):
                place(B, bass(midi(root - 12), beat / 2 * 0.9), t + k * beat / 2, 0, 0.55)
            for k in range(4):
                place(D, kick(), t + k * beat, 0, 0.85)
                s0 = int((t + k * beat) * SR); L = int(0.25 * SR)
                if s0 < n: duck[s0:s0 + L] = np.minimum(duck[s0:s0 + L], np.linspace(0.45, 1, min(L, n - s0)))
            for k in (1, 3): place(D, clap(), t + k * beat, 0.05, 0.3)
            for k in range(16):
                place(D, hat(open_=(k % 4 == 2)), t + k * beat / 4, 0.3, 0.28 if k % 2 else 0.16)
        if sec >= 2 and i % 2 == 0:  # melodi lonceng
            for k, nn in enumerate((ch[3] + 12, ch[2] + 12, ch[3] + 14)):
                place(B, bell(midi(nn), 2.0), t + k * beat * 1.5, 0.2, 0.18)
        t += bar; i += 1
    B *= duck[:, None]
    return B, D

def song_calm(dur, start):
    bpm = 84; beat = 60 / bpm; bar = 4 * beat
    prog = [(48, [60, 64, 67, 71]), (47, [59, 62, 67, 74]), (45, [57, 60, 64, 71]), (41, [57, 60, 65, 69])]  # Cmaj7 G/B Am7 Fmaj7
    n = int(dur * SR); B = np.zeros((n, 2)); D = np.zeros((n, 2))
    t = start; i = 0
    mel = [76, 74, 72, 74, 79, 76, 74, 72, 71, 72, 74, 76, 72, 69, 71, 72]
    while t < dur:
        root, ch = prog[i % 4]; sec = i // 4
        place(B, pad([midi(x) for x in ch], bar + 1.0, 1100), t, 0, 0.32)
        # piano: akord pecah lembut
        pat = [0, 2, 1, 3, 2, 1, 2, 3]
        for k in range(8):
            place(B, epiano(midi(ch[pat[k]]), 2.2, 0.55 + 0.1 * (k == 0)), t + k * beat / 2, -0.25 + 0.5 * (k % 2), 0.35)
        place(B, epiano(midi(root), 3.5, 0.8), t, 0, 0.45)
        place(B, bass(midi(root - 12), bar * 0.95), t, 0, 0.35 if sec else 0.0)
        if sec >= 1:  # melodi
            for k in range(4):
                place(B, epiano(midi(mel[(i * 4 + k) % len(mel)] + 12), 1.8, 0.5), t + k * beat, 0.15, 0.32)
        if sec >= 2:  # perkusi ringan
            for k in range(8): place(D, shaker(), t + k * beat / 2, 0.35, 0.6 if k % 2 else 0.35)
            for k in (0, 2): place(D, kick() * 0.6, t + k * beat, 0, 0.45)
        if sec >= 3 and i % 4 == 3:
            place(B, bell(midi(ch[3] + 12), 3.0), t + 2 * beat, -0.2, 0.2)
        t += bar; i += 1
    return B, D

def render(mood, dur, path, intro=6.5):
    n = int(dur * SR); mix = np.zeros((n, 2))
    sting(mix)
    if mood == 'upbeat': B, D = song_upbeat(dur, intro - 0.3)
    else: B, D = song_calm(dur, intro - 0.2)
    mix += reverb(B, 2.8, 0.32) + reverb(D, 1.2, 0.12)
    w = wind_bed(dur); mix[:, 0] += w * 0.5; mix[:, 1] += np.roll(w, 3000) * 0.5
    mix = reverb(mix * 0.0, 0.1, 0) + mix if False else mix
    mix = hp(mix.T, 30).T
    fade = int(3.0 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    mix[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
    mix /= np.abs(mix).max() + 1e-9
    mix = np.tanh(mix * 1.4) / np.tanh(1.4) * 0.89
    wavfile.write(path, SR, (mix * 32767).astype(np.int16))
    print('MUSIC', mood, f'{dur:.1f}s', path)

if __name__ == '__main__':
    render(sys.argv[1], float(sys.argv[2]), sys.argv[3])
