"""Synthesize the 16s soundtrack for reel.html: 120 BPM track + SFX synced to the animation.
usage: python3 build_audio.py out.wav
Everything is generated here (no samples), so there are no licence questions."""
import sys, numpy as np, wave

SR = 48000
DUR = 16.0
N = int(SR * DUR)
BEAT = 0.5
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(SR * d)) / SR
def note(m): return 440.0 * 2 ** ((m - 69) / 12)
def add(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    sig = sig[: len(buf) - i]
    buf[i:i + len(sig)] += sig * gain
def lp(x, a):  # one-pole low-pass
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
def env(d, a=0.005, r=None):
    tt = t_(d); e = np.minimum(1, tt / a)
    return e * (np.exp(-tt / r) if r else 1)

def pluck(f, d=0.7, bright=0.5):
    n = int(SR * d); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p); out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.994 + 0.004 * bright)
    return out * env(d, 0.002, d * 0.5)

def pad(fs, d):
    tt = t_(d); s = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt + 0.5) for f in fs)
    e = np.minimum(1, tt / 0.35) * np.minimum(1, (d - tt) / 0.4)
    return s * e / len(fs)

def kick(d=0.4):
    tt = t_(d); f = 45 + 95 * np.exp(-tt / 0.045)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt / 0.16)

def clap(d=0.25):
    tt = t_(d); nz = rng.uniform(-1, 1, len(tt))
    nz = nz - lp(nz, 0.15)
    e = np.exp(-tt / 0.06) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * tt) > 0) * (tt < 0.03))
    return nz * e

def hat(d=0.06):
    tt = t_(d); nz = rng.uniform(-1, 1, len(tt)); nz = nz - lp(nz, 0.5)
    return nz * np.exp(-tt / 0.018)

def bass(f, d):
    tt = t_(d); s = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
    return s * np.minimum(1, tt / 0.01) * np.exp(-tt / (d * 0.8))

def pop(f=900, d=0.12):
    tt = t_(d); fr = f * (1 + 1.2 * np.exp(-tt / 0.012))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / 0.03)

def whoosh(d=0.5, up=True):
    tt = t_(d); nz = rng.uniform(-1, 1, len(tt))
    x = tt / d; a = 0.03 + 0.5 * (x if up else 1 - x) ** 2
    y = np.empty_like(nz); s = 0.0
    for i, v in enumerate(nz): s += a[i] * (v - s); y[i] = s
    return y * np.sin(np.pi * x) ** 1.5 * 2.2

def tick(d=0.05):
    tt = t_(d); return np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt / 0.008)

music = np.zeros(N); sfx = np.zeros(N)
# progression: Cmaj7 | Am7 | Fmaj7 | G6  (2 s per bar)
CH = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 64]]
ROOT = [36, 33, 41, 43]
for bar in range(8):
    t0 = bar * 2.0; ch = CH[bar % 4]
    if t0 >= 15.5: break
    # pad: soft before the drop, fuller after
    add(music, pad([note(m) for m in ch], 2.05), t0, 0.10 if t0 < 10 else 0.16)
    # pluck arpeggio on 8ths
    seq = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12, ch[3] + 12]
    for k, m in enumerate(seq):
        at = t0 + k * 0.25
        if at >= 15.5: break
        add(music, pluck(note(m), 0.6, 0.7 if t0 >= 10 else 0.3), at, 0.22)
    for b in range(4):
        at = t0 + b * BEAT
        if at >= 15.5: break
        if t0 >= 2.0: add(music, hat(), at + 0.25, 0.10)          # offbeat hats
        if t0 >= 4.0 and (t0 < 9.5 and b in (0, 2) or t0 >= 10): add(music, kick(), at, 0.75)
        if t0 >= 4.0 and b in (1, 3) and not (9.5 <= at < 10): add(music, clap(), at, 0.28)
        if t0 >= 4.0: add(music, bass(note(ROOT[bar % 4]), 0.45), at, 0.32 if t0 >= 10 else 0.22)
# riser into the drop + drop impact
tt = t_(1.5); add(music, whoosh(1.5, True) * np.minimum(1, tt / 1.2), 8.5, 0.35)
add(music, kick(0.6), 10.0, 0.9); add(music, clap(0.4), 10.0, 0.25)
# ending hit at 15.5 and tail
add(music, pad([note(m) for m in [48, 60, 64, 67, 72]], 0.5) * np.exp(-t_(0.5) / 0.25), 15.5, 0.5)
add(music, kick(0.5), 15.5, 0.9)
for m in [72, 76, 79, 84]: add(music, pluck(note(m), 0.5, 0.9), 15.5, 0.18)
music[int(15.9 * SR):] *= np.linspace(1, 0, N - int(15.9 * SR))

# ---- SFX synced to reel.html ----
add(sfx, pop(700), 0.0, 0.35)                                    # hook lands
add(sfx, whoosh(0.45, False), 1.55, 0.45)                        # hook squeezes into dot
add(sfx, pop(500, 0.18), 1.92, 0.5)                              # dot
for i in range(6): add(sfx, pop(820 + i * 90), 2.0 + i * 0.25, 0.32)   # tiles spring in
add(sfx, whoosh(0.7, True), 5.4, 0.5)                            # tile expands
for i in range(3): add(sfx, tick(), 7.0 + i * 0.5, 0.45)          # chips
for i in range(3): add(sfx, pop(1100 + i * 150, 0.08), 8.05 + i * 0.12, 0.25)  # swatches
add(sfx, whoosh(0.5, True), 9.5, 0.55)                           # flood
for i in range(4): add(sfx, pop(950 + i * 120, 0.1), 10.35 + i * 0.45, 0.3); add(sfx, tick(), 10.5 + i * 0.45, 0.25)
add(sfx, whoosh(0.5, False), 12.6, 0.45)                         # contract
for i in range(3): add(sfx, kick(0.2) * 0.6 + pop(300, 0.2), 13.3 + i * 0.25, 0.35)  # prints land
add(sfx, pop(880), 14.3, 0.3)                                    # CTA

mix = music * 0.85 + sfx * 0.75
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
peak = np.max(np.abs(mix)); mix = mix / peak * 0.7
st = np.stack([mix, np.roll(mix, int(0.0007 * SR))], 1)   # tiny haas width
pcm = (st * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', sys.argv[1])
