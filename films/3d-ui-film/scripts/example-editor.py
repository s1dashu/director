# -*- coding: utf-8 -*-
"""A flat feature filmed the same way: the editor and its slash menu, cut out of two real screenshots.
blender -b --python example-editor.py -- <page.png> <menu.png> <out dir> [stills "1,3" | from to fps] [width] [samples]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '.'))
from kit import *
A = args(); PAGE, MENU, OUT, WHEN = A[:4]; only = [float(x) for x in WHEN.split(',')] if ',' in WHEN or len(A) < 8 else None; rest = A[4:] if only else A[6:]
W = int(rest[0]) if rest else 960; reset(W, W*9//16, int(rest[1]) if len(rest) > 1 else 24)
# four layers, each where it is on screen: window, sheet of paper, menu, pointer
MB = (740, 938, 1268, 1424); SIDE = 560
win = layer(PAGE, (0, 0, 2560, 1440), z=0, r=12, depth=.10, bevel=.03, k=.9)
sheet = layer(PAGE, (SIDE, 0, 2560, 1440), z=.085, r=12, depth=.03, bevel=.012)
menu = layer(MENU, MB, z=.2, r=10, depth=.075, bevel=.03, glow=.1); ptr = pointer(.2)
# white on white: everything stays as white as it is on screen; the menu is told apart by the shadow it throws towards us (a low sun from behind) and its lit far edge, over a floor of cooler grey; nothing glossy where there are words
floor(-.3, (.80, .82, .87)); studio = Studio()
MX, MY = MB[0]/200, -MB[1]/200; RISE = spring(170, 15.5, [(1.5, 1)])
cam = Camera(); move = path([(0, 6.4, -3.4, 0, -16, 48, 13.5, 50, 0, 6), (1.5, 5.6, -4.3, .1, -10, 42, 7.2, 50, 0, 4), (3.0, MX+1.25, MY-.75, .5, 14, 33, 3.6, 50, -2, 3), (4.6, MX+1.0, MY-1.0, .5, 26, 36, 3.2, 50, -3, 3)])
hand = path([(1.8, 8.5, -7.2), (3.1, MX+1.7, MY-1.3), (3.9, MX+.95, MY-1.02), (4.6, MX+.95, MY-1.02)])
def at(t): cam.set(*move(t)); studio.set(MX+.8, MY-.8, .1, 8, smooth(0, 4.8, t)); r = RISE(t); menu.location = (MX, MY-.12*(1-r), .02+.62*r); menu.rotation_euler = (math.radians(7*r), 0, 0); s = max(.001, clamp(r*1.6)); menu.scale = (s, s, s); x, y = hand(t); ptr.location = (x, y, 1.05); ptr.scale = (press(t, [4.1]),)*3
# expose(at, 1.6) checks how white the page comes out
film(at, cam.keys()+studio.animated()+[(menu, 'location'), (menu, 'rotation_euler'), (menu, 'scale'), (ptr, 'location'), (ptr, 'scale')], OUT, 0 if only else float(A[3]), 0 if only else float(A[4]), 30 if only else int(A[5]), only=only)
