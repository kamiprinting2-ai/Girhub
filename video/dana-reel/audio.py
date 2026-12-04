"""Soundtrack for one five-reels video: music at the video's BPM + SFX from <video>.sfx.json.
usage: python3 audio.py V meta.json out.wav  (all synthesized, no samples)"""
import sys, json, wave, numpy as np
V, meta, outp = int(sys.argv[1]), json.load(open(sys.argv[2])), sys.argv[3]
SR = 48000; DUR = meta['DUR']; BPM = meta['BPM']; B = 60 / BPM; N = int(SR * DUR); rng = np.random.default_rng(V)
def T(d): return np.arange(int(SR * d)) / SR
def nf(m): return 440 * 2 ** ((m - 69) / 12)
def add(buf, s, at, g=1.0):
    i = int(at * SR)
    if 0 <= i < len(buf): s = s[:len(buf) - i]; buf[i:i + len(s)] += s * g
def lp(x, a):
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s += a * (v - s); y[i] = s
    return y
def pluck(f, d=.6, br=.5):
    n = int(SR * d); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); o = np.empty(n)
    for i in range(n): o[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * (.994 + .004 * br)
    return o * np.minimum(1, T(d) / .002) * np.exp(-T(d) / (d * .5))
def keys(f, d):  # soft electric piano
    t = T(d); s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t/.3) + .15*np.sin(2*np.pi*3*f*t)*np.exp(-t/.15)
    return s * np.minimum(1, t/.004) * np.exp(-t/(d*.6))
def pad(fs, d):
    t = T(d); s = sum(np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*2.005*f*t) for f in fs)
    return s * np.minimum(1, t/.4) * np.minimum(1, (d-t)/.4) / len(fs)
def kick(d=.4):
    t = T(d); f = 45 + 95*np.exp(-t/.045); return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t/.16)
def noise(d): return rng.uniform(-1, 1, int(SR*d))
def clap(d=.25):
    t = T(d); n = noise(d); n = n - lp(n, .15); return n * np.exp(-t/.06)
def hat(d=.06):
    t = T(d); n = noise(d); n = n - lp(n, .5); return n * np.exp(-t/.018)
def bass(f, d):
    t = T(d); return (np.sin(2*np.pi*f*t) + .25*np.sin(4*np.pi*f*t)) * np.minimum(1, t/.01) * np.exp(-t/(d*.8))
def pop(f=900, d=.12):
    t = T(d); fr = f*(1+1.2*np.exp(-t/.012)); return np.sin(2*np.pi*np.cumsum(fr)/SR) * np.exp(-t/.03)
def whoosh(d=.5, up=True):
    t = T(d); n = noise(d); x = t/d; a = .03 + .5*(x if up else 1-x)**2; y = np.empty_like(n); s = 0.0
    for i, v in enumerate(n): s += a[i]*(v-s); y[i] = s
    return y * np.sin(np.pi*x)**1.5 * 2.2
def tick(d=.05): t = T(d); return np.sin(2*np.pi*2400*t) * np.exp(-t/.008)
def paper(d=.35):  # paper rustle
    t = T(d); n = noise(d); n = n - lp(n, .3); return n * (np.abs(np.sin(2*np.pi*23*t))**3) * np.exp(-t/.15) * .8
def mx(*xs):
    n=max(len(x) for x in xs); return sum(np.pad(x,(0,n-len(x))) for x in xs)
def tape(): return mx(paper(.18)*.8, pop(420, .08)*.5)
def press(): return mx(kick(.25)*.7, lp(noise(.3), .08)*np.exp(-T(.3)/.08)*1.5)
def swipe(): return whoosh(.3, True)*.8
SFX = dict(pop=lambda: pop(800), tick=tick, thump=lambda: kick(.35), whoosh=lambda: whoosh(.55), paper=paper, tape=tape, press=press, swipe=swipe)
# per-video music style
STY = {1: dict(ch=[[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,67]], inst='pluck', drums='four', bars_in=1),
       2: dict(ch=[[60,64,67,72],[57,60,64,69],[53,57,60,65],[55,59,62,67]], inst='keys', drums='soft', bars_in=1),
       3: dict(ch=[[62,65,69,72],[58,62,65,69],[60,64,67,72],[57,60,64,69]], inst='pluck', drums='half', bars_in=1),
       4: dict(ch=[[57,60,64,67],[60,64,67,71],[62,65,69,72],[53,57,60,64]], inst='pluck', drums='four', bars_in=0),
       5: dict(ch=[[64,67,71,74],[60,64,67,71],[62,66,69,72],[59,62,66,69]], inst='keys', drums='soft', bars_in=1)}[V]
mus = np.zeros(N); sfx = np.zeros(N); bar = 4*B; end = DUR - .45
for k in range(int(DUR/bar) + 1):
    t0 = k*bar; ch = STY['ch'][k % 4]
    if t0 >= end: break
    add(mus, pad([nf(m) for m in ch], bar + .1), t0, .10)
    arp = [ch[0]+12, ch[1]+12, ch[2]+12, ch[3]+12, ch[2]+12, ch[1]+12, ch[2]+12, ch[3]+12]
    for j, m in enumerate(arp):
        at = t0 + j*B/2
        if at >= end: break
        add(mus, pluck(nf(m), .55, .6) if STY['inst'] == 'pluck' else keys(nf(m), .9), at, .2 if STY['inst'] == 'pluck' else .14)
    for b in range(4):
        at = t0 + b*B
        if at >= end: break
        on = k >= STY['bars_in']
        add(mus, hat(), at + B/2, .09)
        if on and STY['drums'] == 'four': add(mus, kick(), at, .7)
        if on and STY['drums'] == 'half' and b in (0, 2): add(mus, kick(), at, .65)
        if on and STY['drums'] == 'soft' and b == 0: add(mus, kick(), at, .5)
        if on and b in (1, 3): add(mus, clap(), at, .22 if STY['drums'] != 'soft' else .12)
        if on: add(mus, bass(nf(ch[0]-24), B*.9), at, .3)
add(mus, pad([nf(m) for m in [48, 60, 64, 67, 72]], .6)*np.exp(-T(.6)/.3), end, .5); add(mus, kick(.5), end, .8)
mus[int((DUR-.3)*SR):] *= np.linspace(1, 0, N - int((DUR-.3)*SR))
for at, kind in meta['SFX']: add(sfx, SFX[kind](), at, .35)
mix = np.tanh((mus*.85 + sfx*.75)*1.1)/np.tanh(1.1); mix = mix/np.max(np.abs(mix))*.7
st = np.stack([mix, np.roll(mix, int(.0007*SR))], 1)
with wave.open(outp, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
print('wrote', outp)
