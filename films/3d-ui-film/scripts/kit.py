# -*- coding: utf-8 -*-
"""Small helpers for filming a real interface as an object, in Blender (5.x, Cycles). Read it, copy from it, change it: it is a start, not a framework.
1 unit = 100 pt of interface; x right, y UP, z towards the viewer; the screen's top-left is (0, 0), so a point (x, y) pt is at (x/100, -y/100)."""
import bpy, math, os, sys, time
from bisect import bisect_right
from mathutils import Vector, Matrix, Euler
S_ = lambda: bpy.context.scene
clamp = lambda x, a=0., b=1.: min(b, max(a, x)); lerp = lambda a, b, k: a+(b-a)*k
def smooth(a, b, t): x = clamp((t-a)/(b-a)); return x*x*(3-2*x)
def link(o): bpy.context.collection.objects.link(o); return o
def empty(name='e', at=(0, 0, 0), parent=None): o = link(bpy.data.objects.new(name, None)); o.location = at; o.parent = parent; return o

# ---- scene
def reset(w=1920, h=1080, samples=48, blur=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = S_(); p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP'):
        try: p.compute_device_type = kind; break
        except TypeError: pass
    p.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in p.devices]
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02 if w >= 1200 else .05
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 14; c.transmission_bounces = 12; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    c.filter_width = 1.0   # Blender's 1.5 spreads every thin stroke over its neighbours: body text turned grey (its darkest 33 instead of 14)
    r = s.render; r.resolution_x, r.resolution_y = w, h; r.fps = 60; r.use_persistent_data = True; r.use_motion_blur = blur; r.motion_blur_shutter = .625; r.motion_blur_position = 'START'   # 1/96 s, at any frame rate; opening ON the frame, so a cut at a whole output frame (t >= cut-1e-6) never blends its two sides
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20
    s.view_settings.view_transform = 'Khronos PBR Neutral'   # the interface's own colours, and a soft shoulder: light passing over white paper stays visible instead of clipping to a flat 255. AgX / Filmic wash colours out
    return s
def expose(at, t, to=244, w=320):
    """Set the exposure so the white page in view at second t comes out at `to` (0-255). Pick a moment when white paper fills most of the picture. With Studio() it lands near 0 by itself: use this to check, or after changing the lights.
    Past 248 the interface's pale greys and hairlines vanish. Prints the number: write it into the scene (S_().view_settings.exposure = …) and drop this call before the long render, so every part of the film has the same one."""
    import tempfile, numpy as np
    s = S_(); r = s.render; v = s.view_settings; keep = r.resolution_x, r.resolution_y, r.use_motion_blur, r.filepath; r.resolution_y = round(w*keep[1]/keep[0]); r.resolution_x = w; r.use_motion_blur = False; at(t); lin = lambda x: x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
    v.exposure = -1.   # dark enough that nothing is clipped while measuring
    r.filepath = os.path.join(tempfile.mkdtemp(), 'x.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); q = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(q); white = float(np.percentile(q.reshape(-1, 4)[:, :3].min(1), 90)); bpy.data.images.remove(im)
    p = lin(to/255); p = p if p < .76 else .0576/(1-p)-.24+.76; v.exposure = -1+math.log2((p+.04)/max(1e-4, lin(white)+.04)); r.resolution_x, r.resolution_y, r.use_motion_blur, r.filepath = keep; print('exposure', round(v.exposure, 3), flush=True); return v.exposure
def world(color=(.93, .945, .97), k=.62):
    w = bpy.data.worlds.new('w'); S_().world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = k; return b
def _aim(o, look): o.rotation_euler = (Vector(look)-o.location).to_track_quat('-Z', 'Y').to_euler('XYZ', o.rotation_euler)   # near the angle it had: a jump of 360° between two frames spins the lamp inside one shutter, and that frame goes dark
def area(at, look, size, power, color=(1, 1, 1), long=None):
    d = bpy.data.lights.new('area', 'AREA'); d.shape = 'RECTANGLE'; d.size = size; d.size_y = long or size; d.energy = power; d.color = color; o = link(bpy.data.objects.new('area', d)); o.location = at; o.visible_camera = False; _aim(o, look); return o   # lights the scene, never seen in a corner of it
def sun(direction=(.55, -.62, -1), k=2.1, soft=8, color=(1, .985, .965)):
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = k; d.angle = math.radians(soft); d.color = color; o = link(bpy.data.objects.new('sun', d)); o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler(); return o
class Studio:
    """The light of a film people praised for its light: a weak cool sky, a low warm sun that throws real shadows, a cool strip low behind the subject that draws its edges, and a long thin light that can pass over it.
    The two near lights belong to the subject: call set() in at(t) with what the camera looks at (or a steadier point near it). wide: the width in view at that moment (the lights grow with it, and fade out in a very wide shot). sweep 0 … 1 moves the thin light from the subject's left to its right: that is what makes a still page feel lit.
    Weak sky + strong direction is the point; making everything brighter from everywhere is what turned earlier films flat and grey."""
    def __init__(s, sky=.40, key=2.5, tint=(.86, .89, .96), warm=(1, .965, .915), direction=(.80, -.62, -.82), rim=1., strip=1.):
        s.world = world(tint, sky); s.sun = sun(direction, key, 5, warm); s.rim = area((0, 0, 1), (0, 0, 0), .9, 1, (.80, .88, 1), 4); s.strip = area((0, 0, 1), (0, 0, 0), .35, 1, (1, .97, .94), 5); s.k = rim, strip; s.sky = sky
    def set(s, x, y, z=.1, wide=6, sweep=.25):
        q = max(1, wide/3.4); far = 1-smooth(12, 24, wide)   # in a wide view the edge of a near light shows on the table: there the sun and more sky do it
        s.world.inputs[1].default_value = lerp(s.sky, s.sky*2.1, 1-far)
        for o, at, p, a, b in ((s.rim, (3.6, 3.6, 1.5), 95*s.k[0], .9, 4), (s.strip, (lerp(-4.5, 4.5, sweep), 3.4, 2.2), 95*s.k[1], .35, 5)): o.location = (x+at[0]*q, y+at[1]*q, z+at[2]*q); _aim(o, (x, y, z)); o.data.energy = p*q*q*far+.001; o.data.size = a*q; o.data.size_y = b*q
    def animated(s): return [(o, p) for o in (s.rim, s.strip) for p in ('location', 'rotation_euler')]+[(o.data, p) for o in (s.rim, s.strip) for p in ('energy', 'size', 'size_y')]+[(s.world.inputs[1], 'default_value')]
def floor(z=-.03, color=(.50, .55, .63), rough=.5, size=80):
    me = bpy.data.meshes.new('floor'); q = size; me.from_pydata([(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)], [], [(0, 1, 2, 3)]); me.materials.append(plain(color, rough)); return link(bpy.data.objects.new('floor', me))

# ---- shapes: an outline (list of (x, y)) made into a slab with a real, rounded edge that catches light
def rrect(w, h, r, n=10):   # its top-left at (0, 0)
    o = []
    for cx, cy, a in ((w-r, -r, 0), (r, -r, 90), (r, -h+r, 180), (w-r, -h+r, 270)): o += [(cx+r*math.cos(math.radians(a+90*k/n)), cy+r*math.sin(math.radians(a+90*k/n))) for k in range(n+1)]
    return o
def slab(outline, depth, bevel, material, parent=None, name='slab', smoothness=6):   # its middle at z = 0
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(0, depth/2-bevel); c.bevel_depth = bevel; c.bevel_resolution = smoothness; c.offset = -bevel
    s = c.splines.new('POLY'); s.points.add(len(outline)-1); s.use_cyclic_u = True; [setattr(p, 'co', (*q, 0, 1)) for p, q in zip(s.points, outline)]
    o = link(bpy.data.objects.new(name, c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); me.materials.append(material); [setattr(p, 'use_smooth', True) for p in me.polygons]; m = link(bpy.data.objects.new(name, me)); m.parent = parent; m.modifiers.new('n', 'WEIGHTED_NORMAL').keep_sharp = True; return m

# ---- materials
def _mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']
def plain(color, rough=.5, coat=0.): m, t, b = _mat('plain'); b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; return m
def _levels(path, data=False):   # the picture at full size, half, a quarter, an eighth
    out = []
    for i in range(4):
        name = f'{path}@{i}{"d" if data else ""}'; im = next((x for x in bpy.data.images if x.get('level') == name), None)
        if not im:
            im = bpy.data.images.load(path, check_existing=False); im['level'] = name; W, H = im.size
            if data: im.colorspace_settings.name = 'Non-Color'
            if i: im.scale(max(1, W >> i), max(1, H >> i)); im.pack()
        out.append(im)
    return out
def _pixel():   # how wide one pixel of the film is, in units, at the point being shaded; Camera.set keeps its number
    g = bpy.data.node_groups.get('pixel')
    if not g:
        g = bpy.data.node_groups.new('pixel', 'ShaderNodeTree'); g.interface.new_socket('width', in_out='OUTPUT', socket_type='NodeSocketFloat'); c = g.nodes.new('ShaderNodeCameraData'); v = g.nodes.new('ShaderNodeValue'); v.name = 'zoom'; v.outputs[0].default_value = 36/50/S_().render.resolution_x; m = g.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; o = g.nodes.new('NodeGroupOutput')
        g.links.new(c.outputs['View Distance'], m.inputs[0]); g.links.new(v.outputs[0], m.inputs[1]); g.links.new(m.outputs[0], o.inputs[0])
    return g
def picture(t, path, w, h, box=None, data=False):
    """An image (or its `box`, in pixels) laid over an object whose top-left is its origin. Returns the node whose first output is the colour.
    It is read at about the size it has in the film: a 4800-pixel screenshot shown 500 wide is hit by a few samples between the strokes, and the denoiser wipes away what they caught, so whole lines of small text came out pale. More samples hardly help; a smaller copy of the picture does."""
    n = t.nodes.new; L = t.links.new; ims = _levels(path, data); W, H = ims[0].size; x0, y0, x1, y1 = box or (0, 0, W, H)
    co = n('ShaderNodeTexCoord'); mp = n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = ((x1-x0)/W/w, (y1-y0)/H/h, 1); mp.inputs['Location'].default_value = (x0/W, 1-y0/H, 0); L(co.outputs['Object'], mp.inputs['Vector'])
    g = n('ShaderNodeGroup'); g.node_tree = _pixel(); m = n('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = (x1-x0)/w*.8; L(g.outputs[0], m.inputs[0]); lg = n('ShaderNodeMath'); lg.operation = 'LOGARITHM'; lg.inputs[1].default_value = 2; L(m.outputs[0], lg.inputs[0]); last = None
    for i, im in enumerate(ims):
        x = n('ShaderNodeTexImage'); x.image = im; x.extension = 'EXTEND'; x.interpolation = 'Cubic'; L(mp.outputs['Vector'], x.inputs['Vector'])
        if last: f = n('ShaderNodeMapRange'); f.inputs['From Min'].default_value = i-1; f.inputs['From Max'].default_value = i; L(lg.outputs[0], f.inputs['Value']); q = n('ShaderNodeMixRGB'); L(f.outputs[0], q.inputs[0]); L(last.outputs[0], q.inputs[1]); L(x.outputs[0], q.inputs[2]); x = q
        last = x
    return last
def _rim(path, box):   # the usual colour along the border of a picture
    import numpy as np
    im = bpy.data.images.load(path, check_existing=True); W, H = im.size; q = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(q); q = q.reshape(H, W, -1); x0, y0, x1, y1 = map(int, box or (0, 0, W, H)); q = q[max(0, H-y1):H-y0, x0:x1, :3]; i = min(6, len(q)//4)
    c = np.median(np.concatenate([q[i], q[-1-i], q[:, i], q[:, -1-i]]), 0); return tuple(float(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c)
def _face(t, b, colour, k, glow, rough, coat, edge):
    """Wire a colour in as the front of a slab. Its sides get one flat colour: a picture running over them is smeared into a barcode wherever the slab cuts through text."""
    n = t.nodes.new; L = t.links.new; q = n('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; q.inputs[7].default_value = (k, k, k, 1)
    e = n('ShaderNodeMix'); e.data_type = 'RGBA'; e.inputs[6].default_value = (*edge, 1); L(colour, e.inputs[7]); co = n('ShaderNodeTexCoord'); z = n('ShaderNodeSeparateXYZ'); L(co.outputs['Normal'], z.inputs[0]); a = n('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L(z.outputs['Z'], a.inputs[0])
    f = n('ShaderNodeMapRange'); f.inputs['From Min'].default_value = .6; f.inputs['From Max'].default_value = .9; L(a.outputs[0], f.inputs['Value']); L(f.outputs[0], e.inputs[0]); L(e.outputs[2], q.inputs[6])
    L(q.outputs[2], b.inputs['Base Color']); L(q.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .1
    g = n('ShaderNodeMapRange'); g.inputs['To Min'].default_value = .9; g.inputs['To Max'].default_value = 0; L(f.outputs[0], g.inputs['Value']); L(g.outputs[0], b.inputs['Specular IOR Level']); h = n('ShaderNodeMapRange'); h.inputs['To Min'].default_value = .16; h.inputs['To Max'].default_value = rough; L(f.outputs[0], h.inputs['Value']); L(h.outputs[0], b.inputs['Roughness'])   # the front reflects nothing: the sky in it is a grey veil over every black letter (black came out at 57 instead of 0). The edge is polished and catches the lights
def screen(path, w, h, box=None, k=1., glow=.06, rough=.55, coat=0., edge=None):
    """A face of the interface as matte paper, its own colours. A little glow keeps the text readable in shade; how white it comes out is the light's job (expose), not k's. edge: the colour of its sides."""
    m, t, b = _mat('screen'); _face(t, b, picture(t, path, w, h, box).outputs[0], k, glow, rough, coat, edge or _rim(path, box)); return m
def turning(before, after, w, h, box=None, soft=.04, order=None, k=1., glow=.06, rough=.55, coat=0., edge=None):
    """Two real screenshots of the same place, before and after: a selection, a highlight, a line typed. Returns (material, value): the value's default_value 0 … 1 brings the second in from left to right,
    or in the order of a grey picture (`order`, black first: a signature stroke by stroke, a selection line by line). Give the value in film()'s `animated` as (value, 'default_value')."""
    m, t, b = _mat('turning'); n = t.nodes.new; L = t.links.new; A, B = picture(t, before, w, h, box), picture(t, after, w, h, box); v = n('ShaderNodeValue')
    if order: o = picture(t, order, w, h, box, data=True).outputs[0]
    else: co = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ'); L(co.outputs['Object'], s.inputs[0]); o = n('ShaderNodeMath'); o.operation = 'DIVIDE'; L(s.outputs['X'], o.inputs[0]); o.inputs[1].default_value = w; o = o.outputs[0]
    u = n('ShaderNodeMath'); u.operation = 'MULTIPLY'; L(v.outputs[0], u.inputs[0]); u.inputs[1].default_value = 1+soft; d = n('ShaderNodeMath'); d.operation = 'SUBTRACT'; L(u.outputs[0], d.inputs[0]); L(o, d.inputs[1])
    f = n('ShaderNodeMapRange'); f.inputs['From Max'].default_value = soft; L(d.outputs[0], f.inputs['Value']); x = n('ShaderNodeMix'); x.data_type = 'RGBA'; L(f.outputs[0], x.inputs[0]); L(A.outputs[0], x.inputs[6]); L(B.outputs[0], x.inputs[7]); v.outputs[0].default_value = 0
    _face(t, b, x.outputs[2], k, glow, rough, coat, edge or _rim(before, box)); return m, v.outputs[0]
def frosted(rough=.22, milk=.3, tint=(.985, .99, 1), picture_path=None, w=1, h=1):
    """Real frosted glass: rough faces, polished edges, some milk in it. Clear glass goes grey over grey: give it a picture (blurred, more saturated than looks right) to hold colour."""
    m, t, b = _mat('frosted'); n = t.nodes.new; L = t.links.new; b.inputs['Base Color'].default_value = (*tint, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.46
    co = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ'); L(co.outputs['Normal'], s.inputs[0]); a = n('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L(s.outputs['Z'], a.inputs[0])
    r = n('ShaderNodeMapRange'); [setattr(r.inputs[i], 'default_value', v) for i, v in (('From Min', .8), ('From Max', .995), ('To Min', .04), ('To Max', rough))]; L(a.outputs[0], r.inputs['Value']); L(r.outputs[0], b.inputs['Roughness'])
    d = n('ShaderNodeBsdfDiffuse'); e = n('ShaderNodeEmission'); e.inputs[1].default_value = .5; ad = n('ShaderNodeAddShader'); L(d.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1])
    if picture_path: im = picture(t, picture_path, w, h); [L(im.outputs[0], x) for x in (d.inputs['Color'], e.inputs['Color'], b.inputs['Base Color'])]
    f = n('ShaderNodeMapRange'); [setattr(f.inputs[i], 'default_value', v) for i, v in (('From Min', .9), ('From Max', .995), ('To Max', milk))]; L(a.outputs[0], f.inputs['Value']); mx = n('ShaderNodeMixShader'); L(f.outputs[0], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.nodes['Material Output'].inputs['Surface']); return m
def without(path, boxes, out=None, pad=3):
    """The same screenshot with those boxes (pixels) filled from their own surroundings: the sheet under a part that is lifted, or it shows twice. Returns the new picture's path."""
    import tempfile, numpy as np
    im = bpy.data.images.load(path, check_existing=False); W, H = im.size; q = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(q); q = q.reshape(H, W, -1)
    for x0, y0, x1, y1 in boxes:
        x0, x1 = max(0, int(x0)-pad), min(W, int(x1)+pad); a, b = max(0, H-int(y1)-pad), min(H, H-int(y0)+pad); ring = np.concatenate([q[max(0, a-1), x0:x1], q[min(H-1, b), x0:x1], q[a:b, max(0, x0-1)], q[a:b, min(W-1, x1)]]); q[a:b, x0:x1] = np.median(ring, 0)
    im.pixels.foreach_set(q.ravel()); out = out or os.path.join(tempfile.mkdtemp(), os.path.basename(path)); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); return out
def layer(path, box, px=2, z=0., r=10, depth=.03, bevel=.01, parent=None, **k):
    """A part of a real screenshot, `box` in its pixels (`px` to a point), cut out as a slab lying where it is on screen, z above it."""
    x0, y0, x1, y1 = box; u = 100.*px; w, h = (x1-x0)/u, (y1-y0)/u; o = slab(rrect(w, h, max(r/100, bevel*1.01)), depth, bevel, screen(path, w, h, box, **k), parent); o.location = (x0/u, -y0/u, z); return o
def press(t, clicks, deep=.16):
    """The scale of a pointer at t: it dips as it presses and springs back a touch past its size. e.g. ptr.scale = (press(t, [3.2, 7]),)*3"""
    s = 1.
    for c in clicks:
        x = t-c
        if -.09 < x <= 0: s -= deep*smooth(-.09, 0, x)
        elif 0 < x < .6: s -= deep*math.exp(-x*11)*math.cos(x*17)
    return s
def pointer(size=.26, color=(.012, .012, .014)):
    P = [(0, 0), (0, -.98), (.255, -.755), (.40, -1.09), (.585, -1.01), (.44, -.685), (.76, -.66)]; o = []
    for i in range(7):
        a, b, c = Vector(P[i-1]), Vector(P[i]), Vector(P[(i+1) % 7]); r = min(.055, (a-b).length*.4, (c-b).length*.4); p, q = b+(a-b).normalized()*r, b+(c-b).normalized()*r; o += [tuple(((1-t)**2*p+2*(1-t)*t*b+t*t*q)*size) for t in [j/8 for j in range(9)]]
    e = empty('pointer'); white = plain((.95, .95, .95), .3); k = slab(o, .034, .012, plain(color, .22), e); k.location.z = .012; c = bpy.data.curves.new('rim', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = size*.05; c.bevel_resolution = 6; s = c.splines.new('POLY'); s.points.add(len(o)-1); s.use_cyclic_u = True
    [setattr(p, 'co', (*q, .012, 1)) for p, q in zip(s.points, o)]; c.materials.append(white); link(bpy.data.objects.new('rim', c)).parent = e; return e

# ---- motion: everything a function of the second
def path(keys):
    """keys: [(t, v, …)]; gives f(t) -> (v, …), smooth through every key, never past it (monotone cubic): what makes one camera move flow into the next."""
    ts = [k[0] for k in keys]
    def one(vs):
        n = len(ts); h = [ts[i+1]-ts[i] for i in range(n-1)]; d = [(vs[i+1]-vs[i])/h[i] for i in range(n-1)]; m = [0.]*n
        for i in range(1, n-1):
            if d[i-1]*d[i] > 0: a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
        def f(t):
            if t <= ts[0]: return vs[0]
            if t >= ts[-1]: return vs[-1]
            i = bisect_right(ts, t)-1; x = (t-ts[i])/h[i]; return (1+2*x)*(1-x)**2*vs[i]+x*(1-x)**2*h[i]*m[i]+x*x*(3-2*x)*vs[i+1]+x*x*(x-1)*h[i]*m[i+1]
        return f
    fs = [one([k[c] for k in keys]) for c in range(1, len(keys[0]))]; return lambda t: tuple(f(t) for f in fs)
def spring(k, c, events, end=120):
    """A stiffness/damping spring (the app's own numbers, if it has them); events [(t, to)]."""
    p = v = to = 0.; out = []; e = sorted(events)
    for n in range(int(end*960)):
        while e and n/960 >= e[0][0]: to = e.pop(0)[1]
        v += (k*(to-p)-c*v)/960; p += v/960
        if n % 8 == 0: out.append(p)
    def f(t): x = clamp(t*120, 0, len(out)-2); i = int(x); return lerp(out[i], out[i+1], x-i)
    return f
def hop(stops, height=.9):
    """A small character that jumps from place to place on the interface. stops: [(lands, leaves, (x, y, z)), …], z the top of whatever it stands on.
    Gives f(t) -> ((x, y, z), tall, hit). tall is its height scale: it crouches before a jump, stretches in the air, squashes as it lands and settles; keep its volume with scale = (tall**-.5, tall**-.5, tall), its origin at its feet.
    hit goes 1 -> 0 with a wobble after each landing: let what it landed on give way by it (z - .05*hit), and put the sound there."""
    def f(t):
        i = max([0]+[n for n, s in enumerate(stops) if t >= s[0]]); a, b, p = stops[i]; tall, hit = 1., 0.
        if i and t < a+.7: x = t-a; hit = math.exp(-x*8)*math.cos(x*21); tall -= .30*hit
        if i+1 == len(stops) or t <= b: return p, tall-(.22*smooth(b-.16, b, t) if i+1 < len(stops) else 0), hit
        c, _, q = stops[i+1]; u = (t-b)/(c-b); up = height*min(1.6, max(.5, math.dist(p[:2], q[:2])/2)); fast = abs(1-2*u)
        return (lerp(p[0], q[0], u), lerp(p[1], q[1], u), lerp(p[2], q[2], u)+4*up*u*(1-u)), 1+.22*fast*smooth(0, .12, u)-.22*(1-smooth(0, .12, u)), 0.
    return f
def beats(bpm, first=0.):
    """b = beats(120): b(8) is the second of beat 8, b(8.5) half a beat later; b.pulse(t) jumps to 1 on every beat and dies away, for a light or a scale that breathes (a few percent)."""
    b = lambda n: first+n*60/bpm; b.pulse = lambda t, every=1, fall=7: math.exp(-(((t-first)*bpm/60) % every)*60/bpm*fall) if t >= first else 0.; return b
def arrive(t, at, lasts, hard=3.):
    """0 -> 1, fast first and slowing down, there exactly at `at`: what a card, a menu or a camera does to land on a beat."""
    return 1-(1-clamp((t-at+lasts)/lasts))**hard
def shots(*list_):
    """Several cameras, cut together: (start, path([...])), … each path with its own keys in film seconds. Gives f(t) -> the values of the shot on screen. Cut on whole output frames."""
    ts = [round(a*30)/30 for a, _ in list_]; return lambda t: list_[max(0, bisect_right(ts, t+1e-6)-1)][1](t)
class Camera:
    """Placed by what it looks at, not where it stands: look x, y, z; azimuth and elevation (90 = straight down on the screen) in degrees; the width in view there; lens mm; roll; f-stop (at a 6-unit distance)."""
    def __init__(s): s.d = bpy.data.cameras.new('cam'); s.o = link(bpy.data.objects.new('cam', s.d)); S_().camera = s.o; s.d.clip_start = .01; s.d.clip_end = 900; s.d.sensor_width = 36; s.d.dof.use_dof = True; s.zoom = _pixel().nodes['zoom'].outputs[0]
    def set(s, x, y, z, az, el, wide, lens=50, roll=0, fstop=4):
        R = Euler((math.radians(90-el), 0, math.radians(az)), 'XYZ'); m = R.to_matrix(); d = wide*lens/36; s.o.location = Vector((x, y, z))+m @ Vector((0, 0, d)); s.o.rotation_euler = (m @ Euler((0, 0, math.radians(roll))).to_matrix()).to_euler('XYZ', R)
        s.d.lens = lens; s.d.dof.focus_distance = d; s.d.dof.aperture_fstop = fstop*d/6*(1 if wide > 3 else 1.6); s.zoom.default_value = 36/lens/S_().render.resolution_x
    def keys(s): return [(s.o, 'location'), (s.o, 'rotation_euler'), (s.d, 'lens'), (s.d.dof, 'focus_distance'), (s.d.dof, 'aperture_fstop'), (s.zoom, 'default_value')]

# ---- rendering
def film(at, animated, out, start, end, fps=30, still=None, only=None):
    """at(t) sets everything; `animated` [(object, property)] is keyed so it blurs; still(t) sets what doesn't (swapped pictures). Frames are numbered at 60 a second;
    those already there are skipped, so a stopped render goes on, and a 60 fps pass (PHASE=1) fills in a 30 fps one. only: just these seconds, to look at."""
    step = 60//fps; fr = [round(t*60) for t in only] if only else list(range(round(start*60)+int(os.environ.get('PHASE', 0)), round(end*60), step)); todo = [f for f in fr if not os.path.exists(f'{out}/{f:05d}.png')]
    if not todo: return
    os.makedirs(out, exist_ok=True); rows = {}
    for f in (sorted({g for f in todo for g in range(f-2, f+3)}) if only else range(min(todo)-2, max(todo)+3)):
        at(f/60)
        for o, p in animated: v = getattr(o, p); rows.setdefault((o, p), []).append((f, tuple(v) if hasattr(v, '__len__') else (v,)))
    for (o, p), ks in rows.items():   # in bulk: keyframe_insert by the thousand takes minutes
        o.keyframe_insert(p, frame=ks[0][0]); i = o.id_data; ad = i.animation_data; full = p if o == i else o.path_from_id(p)
        for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
            if fc.data_path == full: q = fc.keyframe_points; q.add(len(ks)-len(q)); q.foreach_set('co', [x for f, v in ks for x in (f, v[fc.array_index])]); q.foreach_set('interpolation', [1]*len(ks)); fc.update()
    for f in todo:
        a = time.time(); still and still(f/60); S_().frame_set(f); S_().render.filepath = f'{out}/{f:05d}.png'; bpy.ops.render.render(write_still=True); print('F', f, round(time.time()-a, 1), flush=True)
def args(): return sys.argv[sys.argv.index('--')+1:]
