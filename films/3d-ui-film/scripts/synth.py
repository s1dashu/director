#!/usr/bin/env python3
"""synth.py — music and the small sounds of an interface, all made from arithmetic: nothing sampled, nothing to license.

    from synth import Mix
    m = Mix(dur=30, bpm=120)                 # one bar = 240 / bpm seconds
    m.groove(0, 1); m.groove(2, 3)           # a bar from that second; level 0 (air) … 4 (full)
    m.cut(6, words=2); m.click(7.1); m.keys([7.5, 7.6, 7.72])
    m.end(26); m.write('mix.wav')

Run it alone for a demo:  python3 synth.py demo.wav [bpm]
Needs numpy and scipy."""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
T = lambda d: np.arange(int(d*SR))/SR
hz = lambda n: 440*2**((n-69)/12)   # from a MIDI note
def _f(x, a, kind): return signal.sosfilt(signal.butter(2, a, kind, fs=SR, output='sos'), x)
bp = lambda x, a, b: _f(x, [a, b], 'band')
lp = lambda x, a: _f(x, a, 'low')
hp = lambda x, a: _f(x, a, 'high')

# One chord a bar: (bass note, [voicing]). Sevenths, ninths and a suspended last chord keep it turning without resolving.
WARM = [(41, [60, 64, 67, 72]), (40, [59, 62, 67, 71]), (38, [60, 65, 69, 72]), (43, [59, 65, 69, 74])]   # Fmaj9 Em7 Dm9 G9sus


class Mix:
    def __init__(s, dur, bpm=120, chords=WARM, swing=.018, seed=3):
        s.dur, s.N, s.R = dur, int(dur*SR), np.random.default_rng(seed)
        s.bar, s.step, s.chords, s.swing = 240/bpm, 15/bpm, chords, swing
        s.bus = {k: np.zeros((s.N+SR*4, 2)) for k in ('drum', 'bass', 'keys', 'fx')}
        s.send = np.zeros((s.N+SR*4, 2))      # to the room

    def put(s, bus, t, x, gain=1., pan=0., room=0.):
        i = int(round(t*SR))
        if i < 0 or i >= s.N: return
        x = np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*gain*1.41
        b = s.bus[bus]; x = x[:len(b)-i]; b[i:i+len(x)] += x; s.send[i:i+len(x)] += x*room
    def noise(s, d): return s.R.standard_normal(int(d*SR))
    def chord_at(s, t): return s.chords[int((t+1e-6)//s.bar) % len(s.chords)]

    # ---- instruments: each returns a mono sound
    def kick(s, big=False):
        t = T(.92 if big else .42); f = 46+92*np.exp(-t*34)+60*np.exp(-t*160)
        x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*(3.9 if big else 8.5))+lp(s.R.standard_normal(len(t)), 3200)*np.exp(-t*260)*.55
        return np.tanh(x*1.9)*.8
    def snap(s):
        n = int(.26*SR); x = np.zeros(n); t = T(.26)
        for o, g in ((0, .5), (.009, .6), (.021, 1.)):   # fingers never land together
            k = int(o*SR); x[k:] += bp(s.noise(.26), 1050, 3300)[:n-k]*np.exp(-t[:n-k]*(46 if g == 1 else 190))*g
        return x*1.1
    def rim(s): t = T(.09); return np.sin(2*np.pi*1730*t)*np.exp(-t*95)*.55+np.sin(2*np.pi*820*t)*np.exp(-t*70)*.5+bp(s.noise(.09), 2500, 7000)*np.exp(-t*140)*.7
    def shaker(s): t = T(.075); return hp(s.noise(.075), 6200)*np.sin(np.pi*np.clip(t/.05, 0, 1))**2*.5
    @staticmethod
    def wood(f): t = T(.12); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.71*t)*np.exp(-t*60))*np.exp(-t*52)*.6
    def bass(s, n, d):
        t = T(d+.05); f = hz(n); x = sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(2.2+k*2.1))/k**1.15 for k in range(1, 9))
        x = x*np.minimum(1, t/.004)*np.clip((d+.05-t)/.05, 0, 1)+bp(s.R.standard_normal(len(t)), 500, 1500)*np.exp(-t*120)*.25; return np.tanh(x*1.25)*.6
    @staticmethod
    def epiano(n, d, v=.7):   # two-operator FM: a bell in the attack, warm after
        t = T(d+.35); f = hz(n); m = np.sin(2*np.pi*f*t)*1.5*v*np.exp(-t*3.2)+np.sin(2*np.pi*f*14*t)*.16*v*np.exp(-t*22)
        return np.sin(2*np.pi*f*t+m)*np.exp(-t*1.5)*np.minimum(1, t/.003)*np.where(t > d, np.exp(-(t-d)*14), 1)*(1+.10*np.sin(2*np.pi*4.6*t))*.3*v
    @staticmethod
    def mallet(n): t = T(.7); f = hz(n); return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*26)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*60))*.34
    def pad(s, n, d):
        t = T(d+.6); f = hz(n); x = sum(np.sin(2*np.pi*f*c*t+s.R.uniform(0, 6))*a for c, a in ((.997, 1), (1.003, 1), (2.001, .25)))
        return x*np.minimum(1, t/.5)*np.clip((d+.6-t)/.6, 0, 1)*.09

    # ---- music
    def chord(s, t, d, v=.7, room=.25):
        for i, n in enumerate(s.chord_at(t)[1]): s.put('keys', t+i*.004, s.epiano(n, d, v), .62, (-1)**i*.25, room)
    def groove(s, t0, level, skip=()):
        """One bar from t0. level 0 a held pad · 1 thin · 2 walking · 3 full kit · 4 with a tune. skip: [(from, to)] seconds left silent."""
        ok = lambda t: not any(a <= t < b for a, b in skip); at = lambda q: t0+q*s.step+(s.swing if q % 2 else 0); k = s.step/.125
        if level == 0:
            if ok(t0): [s.put('keys', t0, s.pad(n, s.bar), 1, (-1)**i*.5, .5) for i, n in enumerate(s.chord_at(t0)[1])]
            return
        kicks = {1: [0, 10], 2: [0, 7, 10], 3: [0, 3, 7, 10], 4: [0, 3, 6, 8, 11, 14]}[level]; woods = {1: [6], 2: [3, 6, 13], 3: [3, 6, 11, 13], 4: [1, 3, 6, 9, 11, 13, 15]}[level]
        for q in range(16):
            t = at(q)
            if not ok(t): continue
            if q in kicks: s.put('drum', t, s.kick(), .9 if q in (0, 8) else .66)
            if q in (4, 12):
                s.put('drum', t, s.snap(), .62 if level > 1 else .4, .06, .16)
                if level > 2: s.put('drum', t, s.rim(), .3, -.2, .1)
            if level > 1 and q % 2 == 0: s.put('drum', t, s.shaker(), .30 if q % 4 else .18, .38)
            if level > 2 and q % 2: s.put('drum', t, s.shaker(), .16, .45)
            if q in woods: s.put('drum', t, s.wood([620, 780, 930][q % 3]), .26, [-.5, .5, -.3][q % 3], .14)
        b = s.chord_at(t0)[0]
        for q, n, d in ([(0, 0, .3), (3, 0, .12), (6, 12, .1), (8, 0, .28), (10, 7, .12), (13, 10, .1), (14, 12, .12)] if level > 1 else [(0, 0, .4), (10, 7, .16)]):
            if ok(at(q)): s.put('bass', at(q), s.bass(b+n-(12 if b+n > 50 else 0), d*k), .8)
        for q, d, v in ([(2, .12, .7), (7, .1, .55), (10, .28, .75)] if level > 1 else [(2, .2, .55)]):
            if ok(at(q)): s.chord(at(q), d*k, v)
        if level > 3:   # the tune: the chord's own upper notes, falling
            up = sorted(n+12 for n in s.chord_at(t0)[1])
            for q, n in zip((0, 3, 6, 10), (up[3], up[2], up[1], up[2])):
                if ok(at(q)): s.put('keys', at(q), s.mallet(n), .5, .3, .3)

    # ---- the interface
    def click(s, t, g=.6): x = np.concatenate([bp(s.noise(.012), 1800, 6500)*np.exp(-T(.012)*330), np.zeros(int(.055*SR)), bp(s.noise(.012), 2300, 8000)*np.exp(-T(.012)*400)*.55]); s.put('fx', t, x, g*1.5, .05, .05)
    def key(s, t, g=.3): u = T(.05); x = bp(s.noise(.05), 900*s.R.uniform(.8, 1.3), 4800)*np.exp(-u*s.R.uniform(110, 150))+np.sin(2*np.pi*s.R.uniform(170, 230)*u)*np.exp(-u*90)*.5; s.put('fx', t, x, g, s.R.uniform(-.25, .25), .08)
    def keys(s, ts, g=.3): [s.key(t, g) for t in ts]
    def pop(s, t, pitch=1., g=.3, pan=0.): u = T(.09); s.put('fx', t, np.sin(2*np.pi*np.cumsum(380*pitch+520*pitch*np.minimum(1, u/.05))/SR)*np.exp(-u*42), g, pan, .18)
    def whoosh(s, t, d=.34, g=.38): u = T(d); e = np.sin(np.pi*np.clip(u/d, 0, 1)**.7)**2; x = s.noise(d); s.put('fx', t, bp(x, 300, 1400)*e+bp(x, 1400, 5200)*e**2*.6, g, 0, .2)
    def paper(s, t, g=.4): u = T(.16); s.put('fx', t, hp(s.noise(.16), 2200)*np.exp(-u*24)*(1+.7*np.sin(2*np.pi*61*u)), g*.6, s.R.uniform(-.4, .4), .12)
    def stroke(s, t, d, g=.22): u = T(d); s.put('fx', t, bp(s.noise(d), 1500, 5200)*np.sin(np.pi*u/d)**.6*(.7+.3*np.sin(2*np.pi*13*u)), g, .2, .05)   # a pen or a highlighter
    def hit(s, t, g=.9): s.put('drum', t, s.kick(True), g, 0, .25); s.put('drum', t, s.snap(), g*.45, 0, .3)
    def cut(s, t, words=0):
        """A cut to a new shot: a breath into it, a soft hit on it, a wooden tick for each word that comes up."""
        s.whoosh(t-.06); s.hit(t, .5); [s.put('fx', t+.1+i*.085, s.wood(560+i*90), .2, -.2+i*.15, .12) for i in range(words)]
    def end(s, t, hold=0):
        """The closing card: one hit, the first chord opened wide, three bells after it. Rings about 3 s; for a longer card give its length as `hold` and a soft chord stays under it."""
        b, v = s.chords[0]; s.hit(t, 1.)
        for i, n in enumerate([b, b+12, *v, v[1]+12]): s.put('keys', t+i*.006, s.epiano(n, 2.8, .8), .7, (-1)**i*.45, .6)
        for i, n in enumerate((v[3]+12, v[2]+12, v[1]+24)): s.put('keys', t+1+i*.25, s.mallet(n), .38, [.2, -.2, .3][i], .6)
        if hold > 3: [s.put('keys', t+1, s.pad(n, hold-1), .9, (-1)**i*.5, .5) for i, n in enumerate(v)]

    # ---- together: the drums push bass and keys down a little, one short room, soft limiting, a fade over the last seconds
    def render(s, fade=1.2):
        ir = np.stack([lp(hp(s.noise(1.5)*np.exp(-T(1.5)*5), 260), 5200) for _ in range(2)], 1); ir /= np.sqrt((ir**2).sum(0)); n = len(s.send)
        room = np.stack([signal.fftconvolve(s.send[:, i], ir[:, i])[:n] for i in (0, 1)], 1); b = s.bus
        env = signal.sosfiltfilt(signal.butter(1, 14, 'low', fs=SR, output='sos'), np.abs(b['drum']).max(1)); duck = 1/(1+1.6*np.clip(env, 0, 1))[:, None]
        x = b['drum']*.85+b['bass']*.62*duck+b['keys']*.72*duck+b['fx']*.62+room*.55; x = np.stack([hp(x[:, i], 32) for i in (0, 1)], 1)[:s.N]
        k = min(s.N, int(fade*SR)); x[s.N-k:] *= np.cos(np.linspace(0, np.pi/2, k))[:, None]**2
        return np.tanh(x/max(1e-9, np.percentile(np.abs(x), 99.7))*.95)*.84
    def write(s, path, fade=1.2): wavfile.write(path, SR, (s.render(fade)*32767).astype(np.int16)); return path


if __name__ == '__main__':
    bpm = float(sys.argv[2]) if len(sys.argv) > 2 else 120; b = 240/bpm; m = Mix(dur=b*8+3, bpm=bpm)
    for i, level in enumerate((0, 1, 2, 3, 3, 4, 4, 2)): m.groove(i*b, level)
    m.cut(2*b, 2); m.click(3*b+.3); m.keys([3*b+.6+i*.07 for i in range(12)]); m.pop(4*b+.2); m.end(8*b); print(m.write(sys.argv[1]))
