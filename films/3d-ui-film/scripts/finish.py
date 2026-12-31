#!/usr/bin/env python3
"""finish.py — after the render: words cut to the picture, subtitles, sound, and a look at the result. Needs ffmpeg, Pillow, numpy. Copy it, change it.

    from finish import *
    P = split('vo.wav')                                   # one recording → [(from, to)], a phrase each; check that the count is what you expect
    voice('vo.wav', P, [.4, 3.6, 8.2], 30, 'voice.wav')   # each phrase put at its second of the film
    mix('voice.wav', 'music.wav', 30, 'mix.wav')          # music steps back under the words
    film('frames', 'mix.wav', 'film.mp4', [(.4, 3.2, 'Quiet, 一款本地笔记应用'), …], end=('card.png', 27.5))

    python3 finish.py film.mp4                            # length, black and flashing frames, how bright, how loud
    python3 finish.py film.mp4 --at .4,3.6,8.2 lines.jpg  # the picture a second into each phrase, side by side: is what is said on screen?
"""
import glob, os, subprocess, sys, tempfile
import numpy as np
SR = 48000
FONTS = [('/System/Library/Fonts/Hiragino Sans GB.ttc', 2), ('C:/Windows/Fonts/msyhbd.ttc', 0), ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 0)]   # heavy ones: thin strokes drown in the outline
def ff(*a, **k): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True, **k)
def sound(p): return np.frombuffer(ff('-i', p, '-ac', 1, '-ar', SR, '-f', 'f32le', '-', stdout=subprocess.PIPE).stdout, np.float32)
def save(p, x):   # float, so a voice over loud music is not cut off at full scale; film() limits the peaks once, at the end
    ff('-f', 'f32le', '-ar', SR, '-ac', 1 if x.ndim == 1 else 2, '-i', '-', '-c:a', 'pcm_f32le', p, input=x.astype(np.float32).tobytes())

def split(path, quiet=.012, gap=.28, pad=.05):
    """Phrases of a recording, cut where it is silent for `gap` seconds. Too many or too few: change gap."""
    x = sound(path); n = SR//100; e = np.sqrt((x[:len(x)//n*n].reshape(-1, n)**2).mean(1)); on = np.flatnonzero(e > quiet); o = []
    for i in on:
        if o and i-o[-1][1] < gap*100: o[-1][1] = i
        else: o.append([i, i])
    return [(max(0, a/100-pad), b/100+.01+pad) for a, b in o]
def voice(path, phrases, starts, dur, out):
    """Says so when a phrase runs into the next one: move the shot, not the speed of the voice."""
    x = sound(path); y = np.zeros(int(dur*SR), np.float32); assert len(phrases) == len(starts), f'{len(phrases)} phrases, {len(starts)} starts'
    for i, ((a, b), t) in enumerate(zip(phrases, starts)):
        if i+1 < len(starts) and t+b-a > starts[i+1]: print(f'phrase {i+1} ends at {t+b-a:.2f}, after the next one starts ({starts[i+1]})')
        c = x[int(a*SR):int(b*SR)].copy(); f = min(480, len(c)//2); c[:f] *= np.linspace(0, 1, f); c[-f:] *= np.linspace(1, 0, f); j = int(t*SR); c = c[:len(y)-j]; y[j:j+len(c)] += c
    save(out, y)
def mix(voice_path, music_path, dur, out, music=-6, duck=-9, over=None):
    """music and duck in dB: how loud the music is alone, and exactly how much lower while someone speaks. When the music leads the film: music=-1, duck=-6. The film's loudness is set in film(). No voice_path: music only.
    over: instead of one duck for all, each phrase gets what puts the voice that many dB above the music under it (9 is clear; the music never drops more than 12). For a track whose full part is much louder than its start."""
    n = int(dur*SR); m = np.frombuffer(ff('-i', music_path, '-ac', 2, '-ar', SR, '-f', 'f32le', '-', stdout=subprocess.PIPE).stdout, np.float32).reshape(-1, 2)[:n]*10**(music/20); y = np.zeros((n, 2), np.float32); y[:len(m)] = m
    if voice_path:   # down in the .15 s before a phrase, back over the .35 s after it
        v = sound(voice_path)[:n]; g = np.zeros(n); rms = lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
        for a, b in split(voice_path, gap=.28 if over is None else .5):
            i, j = int(a*SR), min(int(b*SR), len(v)); d = duck if over is None else float(np.clip(rms(v[i:j])-rms(y[i:j].mean(1))-over, -12, -2)); g = np.minimum(g, np.interp(np.arange(n)/SR, [a-.15, a, b, b+.35], [0, d, d, 0]))
        y *= (10**(g/20))[:, None].astype(np.float32); y[:len(v)] += v[:, None]
    save(out, y)

def subtitle(text, path, w=1920, h=1080, size=30, line=3):
    """One short line, white with a black outline and nothing behind it, low in the picture. Keep the lowest 14% of every shot free of anything to be read."""
    from PIL import Image, ImageDraw, ImageFont
    k = 2; im = Image.new('RGBA', (w*k, h*k)); d = ImageDraw.Draw(im); u = h/720*k; p, i = next(q for q in FONTS if os.path.exists(q[0])); f = ImageFont.truetype(p, round(size*u), index=i); n = d.textlength(text, font=f)
    if n > w*k*.62: print(f'long subtitle, split it: {text}')
    d.text((w*k/2, h*k*.925), text, font=f, fill=(255,)*4, stroke_width=round(line*u), stroke_fill=(0, 0, 0, 255), anchor='mm'); im.resize((w, h), Image.LANCZOS).save(path)
def louder(path, lufs):
    """How many dB to add for the whole track to measure lufs. One gain for all of it: a loudness normaliser would lift the bar where the music holds its breath, and the drop after it would be gone."""
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return lufs-float([l for l in e.splitlines() if l.strip().startswith('I:')][-1].split()[1])
def film(frames, sound_path, out, subs=(), end=None, fps=30, w=1920, h=1080, lufs=-15):
    """frames: a folder of png. subs: [(from, to, text)]. end: (a whole picture, the second it has fully arrived); it dissolves in over half a second."""
    T = tempfile.mkdtemp(); F = sorted(glob.glob(frames+'/*.png')); [os.symlink(os.path.abspath(p), f'{T}/{i:05d}.png') for i, p in enumerate(F)]; dur = len(F)/fps; over = []
    if end: over.append((end[0], end[1]-.5, dur+1, .5))
    for i, (a, b, s) in enumerate(subs): subtitle(s, f'{T}/s{i}.png', w, h); over.append((f'{T}/s{i}.png', a, b, .12))
    # the limiter works at four times the rate: at 48 kHz it misses what rises between two samples, and a rustle came out 2 dB over full scale
    c = ['-framerate', fps, '-i', T+'/%05d.png', '-i', sound_path]; g = f'[0:v]scale={w}:{h}:flags=lanczos[v0];'
    for i, (p, a, b, d) in enumerate(over): c += ['-loop', 1, '-framerate', fps, '-t', dur, '-i', p]; g += f'[{i+2}:v]scale={w}:{h},format=rgba,fade=in:st={a:.3f}:d={d}:alpha=1'+(f',fade=out:st={b-d:.3f}:d={d}:alpha=1' if b < dur else '')+f'[s{i}];[v{i}][s{i}]overlay=eof_action=pass[v{i+1}];'
    ff(*c, '-filter_complex', g+f'[v{len(over)}]format=yuv420p[v];[1:a]volume={louder(sound_path, lufs):.2f}dB,aresample=192000,alimiter=limit=0.75:level=false:attack=2:release=60,aresample={SR}[a]', '-map', '[v]', '-map', '[a]', '-r', fps, '-c:v', 'libx264', '-crf', 16, '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-t', dur, '-movflags', '+faststart', out); check(out)

def check(path):
    w, h = 160, 90; a = np.frombuffer(ff('-i', path, '-vf', f'scale={w}:{h}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-', stdout=subprocess.PIPE).stdout, np.uint8).reshape(-1, h*w).astype(float)
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.split(); print('film', *r, 'frames', len(a))
    d = np.abs(np.diff(a, axis=0)).mean(1); j = np.abs(a[2:]-a[:-2]).mean(1); print('black frames', [i for i, x in enumerate(a) if x.max() < 30] or 'none'); fps = eval(r[0].strip(',').split(',')[2]); bad = [i+1 for i in range(len(j)) if min(d[i], d[i+1]) > 3 and j[i] < .5*min(d[i], d[i+1])]; print('flashes', ', '.join(f'frame {i} ({i/fps:.2f} s, {a[i].mean()-(a[i-1].mean()+a[i+1].mean())/2:+.0f})' for i in bad)+'  <- one frame unlike both its neighbours: look at all three side by side. Darker or lighter as a whole is a fault (a lamp or an angle that jumps), not motion blur: mend it and render it again' if bad else 'none')
    m, p, q = np.median(a), np.median(np.percentile(a, 95, 1)), np.percentile(a, 25, 1).mean()
    print(f'brightness: white paper {p:.0f} (240-248), middle {m:.0f} (195 or more), darker quarter {q:.0f} (170-212)', '<- dim: more light, or expose() in kit.py' if p < 239 or m < 190 else '<- flat: paper, window and table are all nearly white, so nothing stands out; a deeper table, stronger shadows' if q > 212 else '')
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines()[-14:]; print(*[l.strip() for l in e if 'I:' in l or 'Peak:' in l], '(-16 to -14 LUFS, peak under -1 dBFS)')
def lines(path, starts, out, after=1., cols=3, w=640):
    """One frame for each spoken phrase, a second after it starts, in reading order."""
    from PIL import Image
    T = tempfile.mkdtemp(); P = []
    for i, t in enumerate(starts): P.append(f'{T}/{i}.png'); ff('-ss', t+after, '-i', path, '-frames:v', 1, '-vf', f'scale={w}:-2', P[-1])
    I = [Image.open(p) for p in P]; h = I[0].height; s = Image.new('RGB', (cols*w, -(-len(I)//cols)*h), 'white'); [s.paste(im, (i % cols*w, i//cols*h)) for i, im in enumerate(I)]; s.save(out, quality=92); print(out, len(I), 'phrases')
if __name__ == '__main__':
    if '--at' in sys.argv: i = sys.argv.index('--at'); lines(sys.argv[1], [float(x) for x in sys.argv[i+1].split(',')], sys.argv[i+2])
    else: check(sys.argv[1])
