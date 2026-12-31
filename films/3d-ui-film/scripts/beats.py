#!/usr/bin/env python3
"""beats.py — where the beats of a track are, so that the picture can be cut to them. Needs ffmpeg, numpy, scipy.

    python3 beats.py song.mp3                       # tempo, bars, how loud each bar is, where it drops and where it hits
    python3 beats.py song.mp3 --cut 6-8,8-14,6-7~,16-23 music.wav
                                                    # the film's music: these bars one after another, joined on the bar lines, then a short tail. 6-7~ is a bar holding its breath: quiet and muffled. Film time 0 is the first beat
    python3 beats.py music.wav --at 2,4.02,7.9      # are these moments of the film (cuts, landings, clicks) on the beat?
    python3 beats.py music.wav --film film.mp4      # the film's hard cuts, found by looking, against the beat

    from beats import Song; s = Song('music.wav')   # in a scene: s.bar(3), s.beat(14), s.beat(14.5) are seconds; s.near(7.9) the closest half beat"""
import json, os, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d as soft
SR, H = 22050, 110   # 200 looks a second

def _pcm(p, sr=SR): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
class Song:
    def __init__(s, path, bpm=None):
        """bpm: say it when you know it; found otherwise."""
        x = _pcm(path); s.dur = len(x)/SR; n = 1024; w = np.hanning(n); k = max(1, (len(x)-n)//H); x = np.pad(x, (n//2, n)); k = int(s.dur*SR/H); f = np.fft.rfftfreq(n, 1/SR)
        A = np.stack([np.abs(np.fft.rfft(x[i*H:i*H+n]*w)) for i in range(k)]); L = np.log1p(30*A); d = np.maximum(0, np.diff(L, axis=0, prepend=L[:1])); s.fps = SR/H
        s.on = soft(d.sum(1), 1.2); s.low = soft(d[:, f < 160].sum(1), 1.2); s.power = (A**2).sum(1); t = np.arange(k)/s.fps; m = s.on/s.on.std()+1.5*s.low/(s.low.std()+1e-9); m = m-soft(m, 60)
        def comb(b, step):
            T = 60/b; ph = np.arange(0, T, step); g = np.arange(int(s.dur/T)); v = np.interp((ph[:, None]+g*T).ravel(), t, m).reshape(len(ph), -1).mean(1); i = v.argmax(); return v[i], ph[i]
        s.sure = 9.; known = path+'.beats'
        if bpm is None and os.path.exists(known):   # --cut wrote down exactly where they are
            k = json.load(open(known)); s.bpm, s.first = k['bpm'], k['first']; s.T = 60/s.bpm; return
        if bpm is None:
            c = np.arange(76, 180, .25); v = np.array([comb(b, .01)[0]*np.exp(-.5*(np.log2(b/120)/.9)**2) for b in c]); bpm = c[v.argmax()]
        c = np.arange(bpm-.4, bpm+.4, .01); bpm = c[np.argmax([comb(b, .005)[0] for b in c])]; bpm = round(bpm) if abs(bpm-round(bpm)) < .06 else bpm
        s.bpm = float(bpm); s.T = 60/s.bpm; s.first = comb(s.bpm, .0025)[1]
        # a bar starts on the beat where the bass comes in and where the music changes
        g = s.first+np.arange(int((s.dur-s.first)/s.T))*s.T; lo = np.interp(g, t, s.low); P = np.log10(1e-6+np.array([s.power[int(a*s.fps):int((a+s.T)*s.fps)+1].mean() for a in g])); new = np.abs(np.diff(P, prepend=P[0]))
        z = lambda v: (v-v.mean())/(v.std()+1e-9); score = [z(lo)[i::4].mean()+1.5*z(new)[i::4].mean() for i in range(4)]; s.first += int(np.argmax(score))*s.T
        if s.first > 4*s.T-.06: s.first -= 4*s.T
        s.sure = float(sorted(score)[-1]-sorted(score)[-2])
    def beat(s, n): return s.first+n*s.T
    def bar(s, n): return s.beat(4*n)
    def near(s, t, part=.5): return s.beat(round((t-s.first)/s.T/part)*part)
    def off(s, t, part=.5): return t-s.near(t, part)
    def bars(s):
        v = [s.power[int(max(0, s.bar(i))*s.fps):int(s.bar(i+1)*s.fps)].mean() for i in range(int((s.dur-s.first)/s.T/4))]; return 10*np.log10(np.array(v)/max(v)+1e-6)
    def hits(s, many=8):
        import warnings; warnings.simplefilter('ignore')
        g = np.arange(int((s.dur-s.first)/s.T)); t = np.array([s.beat(i) for i in g]); q = np.arange(len(s.on))/s.fps; v = np.interp(t, q, s.on)+np.interp(t, q, s.low)*2; e = np.nan_to_num([10*np.log10((s.power[int(a*s.fps):int((a+2*s.T)*s.fps)+1].mean()+1e-6)/(s.power[int(max(0, a-2*s.T)*s.fps):max(0, int(a*s.fps))+1].mean()+1e-6)) for a in t])
        r = v/v.max()+np.clip(e, 0, 12)/8; return sorted((int(i), float(t[i]), float(e[i])) for i in np.argsort(-r)[:many])

def arrange(s, path, plan, out, tail=2.5):
    from scipy import signal
    sr = 48000; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); f = 480; y = np.zeros((0, 2)); at = 0; parts = plan.split(',')
    for n, p in enumerate(parts):
        i, j = map(int, p.strip('~').split('-')); a, b = max(0, s.bar(i)), s.bar(j); extra = tail if n == len(parts)-1 else f/sr
        if b > s.dur+.05: raise SystemExit(f'bars {p}: the song ends at bar {(s.dur-s.first)/s.T/4:.1f}')
        c = x[int(a*sr):int((b+extra)*sr)].copy()
        if '~' in p: c = signal.sosfilt(signal.butter(2, 420, 'low', fs=sr, output='sos'), c, axis=0)*.5
        m = min(f, len(c)); c[:m] *= np.linspace(0, 1, m)[:, None] if n else 1; k = int(round(at*sr)); z = np.zeros((max(len(y), k+len(c)), 2)); z[:len(y)] = y
        if n: z[k:k+f] *= np.linspace(1, 0, f)[:, None]; z[k+f:] = 0
        z[k:k+len(c)] += c; y = z; print(f'film bar {at/s.T/4:4.0f}  {at:6.2f} s  <- song bars {p}'); at += (j-i)*4*s.T
    k = int(at*sr); fade = np.clip(1-(np.arange(len(y)-k)/sr-.2)/(tail-.2), 0, 1); y[k:] *= fade[:, None]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', out], input=y.astype(np.float32).tobytes(), check=True); json.dump({'bpm': s.bpm, 'first': 0.}, open(out+'.beats', 'w')); print(f'{out}: {at:.2f} s and a tail of {len(y)/sr-at:.1f} s; {s.bpm:.2f} BPM, beat n is at {s.T:.4f} * n')
def cuts(film):
    """The hard cuts: a frame unlike the one before it, in a stretch where the frames around it are alike."""
    w, h = 96, 54; fps = eval(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', film], capture_output=True, text=True).stdout.strip().strip(','))
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', film, '-vf', f'scale={w}:{h}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, w*h*3).astype(np.int16)
    d = np.abs(np.diff(a, axis=0)).mean(1); return [(i+1)/fps for i in range(len(d)) if d[i] > 9 and d[i] > 3*np.median(d[max(0, i-6):i+7])]
def report(s, ts, what):
    if not ts: return print(f'no {what}')
    o = [s.off(t) for t in ts]; ok = [abs(x) <= .05 for x in o]; print(f'{sum(ok)} of {len(ts)} {what} on a beat or half beat (within 50 ms; {min(1, .2/s.T):.0%} would be by chance)')
    for t, x, k in zip(ts, o, ok):
        if not k: print(f'  {t:.2f}  {abs(x)*1000:.0f} ms {"late" if x > 0 else "early"}: move it to {s.near(t):.2f}')

if __name__ == '__main__':
    a = sys.argv[1:]; s = Song(a[0]); mode = a[1] if len(a) > 1 else ''
    print(f'{s.bpm:.2f} BPM, a beat {s.T:.3f} s, a bar {4*s.T:.3f} s, bar 0 starts at {s.first:.3f}, {s.dur:.1f} s long'+('' if s.sure > .35 else ' (not sure which beat starts the bar: listen, or look at the bars below)'))
    if mode == '--cut': arrange(s, a[0], a[2], a[3])
    elif mode == '--at': report(s, [float(x) for x in a[2].split(',')], 'moments')
    elif mode == '--film': report(s, cuts(a[2]), 'hard cuts')
    else:
        b = s.bars(); print('bar  starts   how loud'); [print(f'{i:3d} {s.bar(i):7.2f}  {"#"*max(0, int(24+x))} {x:.0f}'+('   <- steps back' if i and x < b[i-1]-3 else '   <- comes in' if i and x > b[i-1]+3 else '')) for i, x in enumerate(b)]
        print('strongest beats:', ', '.join(f'{t:.2f} (bar {n//4}, beat {n%4+1})' for n, t, _ in s.hits()))
