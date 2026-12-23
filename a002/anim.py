"""a002 "domino": the 3D part. Renders frames f0..f1 (all inside ONE shot). Units = metres.
usage: blender -b --factory-startup -P anim.py -- anim <outdir> <scale%> <samples> <f0> <f1> [step]
Frames 377..685 are the black stickman part, drawn by assemble.py."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "a001"))
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

import scene as S

FPS = 30
SHOTS = [("chase", 0, 2.0), ("wide", 2.0, 142 / 30), ("sees", 142 / 30, 5.7), ("time", 5.7, 206 / 30), ("fall", 206 / 30, 8.2), ("one3", 22.7, 761 / 30), ("ride", 761 / 30, 877 / 30)]   # v3: one unbroken move from the fingernail to the tower, then the man; the last shot (choose2, 99 frames) is reused from the v2 render
a = S.args
OUTDIR, F0, F1 = a[1], int(a[4]), int(a[5])
STEP = int(a[6]) if len(a) > 6 else 1
shot, T0, T1 = next(s for s in SHOTS if s[1] <= F0 / FPS + 1e-6 < s[2])
ANIM, DATA = [], []
empty, sphere, tube, lathe, box, mat, obj = S.empty, S.sphere, S.tube, S.lathe, S.box, S.mat, S.obj
HIDE = (0, 0, -5000)


def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t, a, b):
    x = cl((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def vlerp(a, b, k):
    return Vector(a).lerp(Vector(b), k)


def bump(t, a, b):
    return math.sin(math.pi * cl((t - a) / (b - a)))


def track(*o):
    ANIM.extend(o)
    return o[0]


def put(o, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc
    if rot is not None:
        if isinstance(rot, Quaternion):
            o.rotation_mode, o.rotation_quaternion = "QUATERNION", rot
        else:
            o.rotation_euler = rot
    if scale is not None:
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale


CAM = {}


def cam(loc, target, lens=40, blur=0.004, focus=None, roll=0.0):
    """blur = aperture radius / focus distance, so a 5 mm world and a 400 m world look the same"""
    o = CAM.get("o")
    if not o:
        o = CAM["o"] = track(S.camera(loc, target, lens, 1, target))
        DATA.extend([(o.data, "lens"), (o.data, "dof.focus_distance"), (o.data, "dof.aperture_fstop"), (o.data, "clip_start"), (o.data, "clip_end")])
    d = (Vector(focus if focus is not None else target) - Vector(loc)).length
    q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    o.location, o.rotation_euler = loc, (q @ Quaternion((0, 0, 1), roll)).to_euler()
    o.data.lens, o.data.dof.focus_distance = lens, d
    o.data.dof.aperture_fstop = lens * 1e-3 / (2 * blur * d)
    o.data.clip_start, o.data.clip_end = d * 0.01, max(300, d * 60)


def area(loc, tgt, e, size, col=(1, 1, 1), shine=True):
    d = bpy.data.lights.new("l", "AREA")
    d.energy, d.size, d.color = e, size, col
    o = bpy.data.objects.new("l", d)
    S.COL.objects.link(o)
    o.visible_glossy = shine  # False = no square reflection on the floor and the slabs
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------------------------------------------------------------- the blue grid room
def grid_mat(name, base, line, levels, rough=0.25, emit=0.0):
    """levels = [(cell size, line strength)], lines are 1.6 % of a cell"""
    m = mat(name, base, rough, coat=0.2)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    last = None
    for size, k in levels:
        b = N.new("ShaderNodeTexBrick")
        b.offset, b.squash = 0.0, 1.0
        for i, v in (("Scale", 1 / size), ("Brick Width", 1.0), ("Row Height", 1.0), ("Mortar Size", 0.012), ("Mortar Smooth", 0.0), ("Bias", 0.0)):
            b.inputs[i].default_value = v
        b.inputs["Color1"].default_value = b.inputs["Color2"].default_value = (0, 0, 0, 1)
        b.inputs["Mortar"].default_value = (k, k, k, 1)
        L.new(tc.outputs["Object"], b.inputs["Vector"])
        if last is None:
            last = b.outputs["Color"]
        else:
            mx = N.new("ShaderNodeMix")
            mx.data_type, mx.blend_type = "RGBA", "LIGHTEN"
            mx.inputs[0].default_value = 1
            ins = [i for i in mx.inputs if i.type == "RGBA"]
            L.new(last, ins[0])
            L.new(b.outputs["Color"], ins[1])
            last = next(o for o in mx.outputs if o.type == "RGBA")
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    ins = [i for i in mx.inputs if i.type == "RGBA"]
    ins[0].default_value, ins[1].default_value = (*base, 1), (*line, 1)
    L.new(last, mx.inputs[0])
    out = next(o for o in mx.outputs if o.type == "RGBA")
    p = S.bsdf(m)
    L.new(out, p.inputs["Base Color"])
    if emit:
        L.new(out, p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emit
    return m


def world(col, k):
    w = bpy.data.worlds.new("w")
    S.scene.world = w
    w.use_nodes = True
    n = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    n.inputs[0].default_value, n.inputs[1].default_value = (*col, 1), k
    return n


def room(size=14.0, levels=((1.0, 1.0),), wall=True, floor=600.0, warm=False, shift=0.0):
    bg = world((0.05, 0.16, 0.34) if not warm else (0.5, 0.34, 0.2), 0.35)
    f = grid_mat("floor", (0.03, 0.17, 0.42), (0.75, 0.9, 1.0), levels, 0.22)
    obj("floorp", [(-floor, -floor, 0), (floor, -floor, 0), (floor, floor, 0), (-floor, floor, 0)], [(0, 1, 2, 3)], f, None, False).location = (shift, shift, 0)
    if wall:
        w = grid_mat("wallg", (0.0015, 0.008, 0.018), (0.08, 0.36, 0.55), ((1.0, 0.8),), 0.6, 0.35)
        for rot, loc in (((math.pi / 2, 0, 0), (0, size, 0)), ((math.pi / 2, 0, math.pi / 2), (size, 0, 0)), ((math.pi / 2, 0, 0), (0, -size, 0)), ((math.pi / 2, 0, math.pi / 2), (-size, 0, 0))):
            o = obj("wallp", [(-60, 0, 0), (60, 0, 0), (60, 260, 0), (-60, 260, 0)], [(0, 1, 2, 3)], w, None, False)
            o.location, o.rotation_euler = loc, rot
    return bg


# ---------------------------------------------------------------- dominoes. travel = +X, pivot = front bottom edge, height 1 × scale
DW, DD, GAP, R = 0.5, 0.13, 0.5, 1.5
PIPS = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}


def hgt(n):
    return 0.005 * R ** (n - 1)


def domino(n, parent=None):
    blk, wht = mat("ivory_black", (0.012, 0.013, 0.017), 0.16, coat=0.7), mat("pip", (0.92, 0.92, 0.9), 0.35)
    g = track(empty(f"dom{n}", (0, 0, 0), parent))
    box("body", (-DD / 2, 0, 0.5), (DD, DW, 1.0), blk, g, 0.022)
    for x in (0.0, -DD):
        box("line", (x, 0, 0.5), (0.008, DW * 0.8, 0.014), wht, g, 0.003)
        for half, v in ((0.75, n % 6 + 1), (0.25, (n * 5 + 2) % 6 + 1)):
            for py, pz in PIPS[v]:
                sphere("p", (x, py * 0.13, half + pz * 0.145), (0.008, 0.042, 0.042), wht, g, 24, 12)
    put(g, scale=hgt(n))
    return g


def _touch(phi):
    """largest angle of a domino (height 1) against the next one (height 1.5) leaning at phi"""
    h2, d2 = R, DD * R
    P = GAP + d2
    B = (P - d2 * math.cos(phi), d2 * math.sin(phi))
    best = 0.0
    for i in range(0, 361):
        th = i * math.pi / 720
        c = (math.sin(th), math.cos(th))
        s = (c[0] - B[0]) * math.cos(phi) - (c[1] - B[1]) * math.sin(phi)  # > 0 = inside the next one
        if s > 0:
            break
        best = th
    return best


TABLE = [_touch(i * math.pi / 180) for i in range(91)]


def touch(phi):
    x = cl(math.degrees(phi), 0, 89.99)
    i = int(x)
    return lerp(TABLE[i], TABLE[i + 1], x - i)


class Chain:
    """dominoes n0..n1 along +X, the first pivot at x0; the front moves on by one domino every `beat` seconds"""

    def __init__(self, n0, n1, x0=0.0, parent=None):
        self.n0, self.d, self.x, x = n0, [], [], x0
        for n in range(n0, n1 + 1):
            self.d.append(domino(n, parent))
            self.x.append(x)
            x += GAP * hgt(n) + DD * hgt(n + 1)

    def pose(self, t, t0, beat, slow_last=1.0, last=math.pi / 2):
        th = [0.0] * len(self.d)
        for i in reversed(range(len(self.d))):
            D = beat / 0.633 * (slow_last if i == len(self.d) - 1 else 1)
            q = cl((t - t0 - i * beat) / D, 0, 9)
            free = min(last if i == len(self.d) - 1 else math.pi / 2, q ** 2.4 * math.pi / 2)
            th[i] = free if i == len(self.d) - 1 else min(free, touch(th[i + 1]))
            put(self.d[i], (self.x[i], 0, 0), (0, th[i], 0))
        return th

    def at(self, f):
        """position and height at a fractional index"""
        f = cl(f, 0, len(self.x) - 1.001)
        i = int(f)
        return lerp(self.x[i], self.x[i + 1], f - i), hgt(self.n0 + f)


# ---------------------------------------------------------------- the white figure (faces +X, 1.8 m)
UP, LO, TH, SH = 0.29, 0.26, 0.45, 0.44


def two_bone(p, q, l1, l2, pole):
    d = q - p
    n = max(1e-4, d.length)
    if n > (l1 + l2) * 0.999:
        q = p + d * ((l1 + l2) * 0.999 / n)
        d = q - p
        n = d.length
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    u = d / n
    pl = Vector(pole) - u * Vector(pole).dot(u)
    pl = pl.normalized() if pl.length > 1e-4 else Vector((1, 0, 0))
    return p + u * x + pl * h, q


def zq(v):
    return v.to_track_quat("Z", "Y")


def limb(length, r0, r1, m, parent, belly=0.0):
    p = [(0.0, -r0)] + [(r0 * math.cos(q), r0 * math.sin(q)) for q in (-1.1, -0.55, 0)]
    p += [(lerp(r0, r1, k / 8) + belly * math.sin(math.pi * min(1, k / 8 * 1.4)) , length * k / 8) for k in range(1, 9)] + [(r1 * math.cos(q), length + r1 * math.sin(q)) for q in (0.55, 1.1)] + [(0.0, length + r1)]
    o = lathe("limb", p, m, parent, 28)
    o.rotation_mode = "QUATERNION"
    return track(o)


def figure():
    W = mat("figure", (0.86, 0.87, 0.9), 0.38, coat=0.25, sss=0.1)
    H = {"root": track(empty("fig"))}
    hip = H["hip"] = track(empty("fhip", (0, 0, 0.94), H["root"]))
    t = lathe("torso", [(0, -0.1), (0.09, -0.095), (0.15, -0.05), (0.165, 0.02), (0.15, 0.12), (0.14, 0.2), (0.155, 0.32), (0.185, 0.43), (0.18, 0.5), (0.13, 0.555), (0.06, 0.58), (0, 0.585)], W, hip, 48)
    t.scale = (0.68, 1.06, 1)
    lathe("neck", [(0.056, 0.54), (0.05, 0.68)], W, hip, 24)
    hd = H["head"] = track(empty("fhead", (0, 0, 0.64), hip))
    sphere("skull", (0.012, 0, 0.125), (0.098, 0.08, 0.122), W, hd)
    sphere("jaw", (0.035, 0, 0.055), (0.066, 0.058, 0.066), W, hd)
    sphere("nose", (0.108, 0, 0.1), (0.018, 0.013, 0.026), W, hd, 20, 12)
    H["arms"], H["legs"] = [], []
    for s in (1, -1):
        sphere("delt", (0, s * 0.182, 0.485), (0.062, 0.064, 0.068), W, hip)
        u, l = limb(UP, 0.05, 0.038, W, hip, 0.004), limb(LO, 0.038, 0.026, W, hip, 0.006)
        h = track(empty("fhand", (0, 0, 0), hip))
        h.rotation_mode = "QUATERNION"
        sphere("palm", (0, 0, 0.045), (0.018, 0.04, 0.052), W, h, 24, 16)
        for i in range(4):
            f = sphere("fing", (0.004, -0.028 + i * 0.0185, 0.115), (0.0095, 0.0092, 0.045 - 0.004 * abs(i - 1.5)), W, h, 14, 10)
        f = sphere("thumb", (0.012, -s * 0.045, 0.06), (0.011, 0.011, 0.036), W, h, 14, 10)
        f.rotation_euler = (s * 0.5, 0, 0)
        H["arms"].append((u, l, h, s))
        th, sh = limb(TH, 0.082, 0.056, W, H["root"], 0.004), limb(SH, 0.055, 0.036, W, H["root"], 0.012)
        ft = track(empty("ffoot", (0, 0, 0), H["root"]))
        sphere("shoe", (0.06, 0, -0.025), (0.135, 0.05, 0.05), W, ft, 28, 18)
        H["legs"].append((th, sh, ft, s))
    return H


def P(H, loc=(0, 0, 0), yaw=0.0, hip=(0, 0, 0.94), lean=(0, 0, 0), hands=(None, None), feet=None, head=(0, 0, 0), toes=(0, 0), wrist=None):
    put(H["root"], loc, (0, 0, yaw))
    hv, hr = Vector(hip), Euler(lean)
    put(H["hip"], hv, hr)
    Rm = hr.to_matrix()
    for (u, l, h, s), tg in zip(H["arms"], hands):
        q = Rm.transposed() @ (Vector(tg) - hv) if tg is not None else Vector((0.05, s * 0.235, -0.06))
        p = Vector((0, s * 0.185, 0.48))
        j, q = two_bone(p, q, UP, LO, (-0.8, s * 0.4, -0.2))
        put(u, p, zq(j - p))
        put(l, j, zq(q - j))
        put(h, q, zq(q - j) if wrist is None or s > 0 else wrist)
    for (th, sh, ft, s), tg, to in zip(H["legs"], feet or ((0, 0.09, 0.075), (0, -0.09, 0.075)), toes):
        p = hv + Rm @ Vector((0, s * 0.085, -0.03))
        j, q = two_bone(p, Vector(tg), TH, SH, (1, s * 0.1, 0.1))
        put(th, p, zq(j - p))
        put(sh, j, zq(q - j))
        put(ft, q, (0, to, 0))
    put(H["head"], rot=head)


def step(ph, stride=0.26, lift=0.1):
    out, toes = [], []
    for s, o in ((1, 0), (-1, math.pi)):
        c = ph + o
        out.append((stride * math.cos(c), s * 0.085, 0.075 + lift * max(0, math.sin(c))))
        toes.append(0.45 * max(0, math.sin(c - 0.6)))
    return dict(feet=out, toes=toes)


def finger(scale=1.0):
    """a pointing hand for the macro shots; tip at the origin, coming from -X"""
    W = mat("figure", (0.86, 0.87, 0.9), 0.38, coat=0.25, sss=0.1)
    g = track(empty("fgr"))
    q = lathe("ff", [(0.0076 * math.sin(i / 14 * math.pi / 2), 0.0092 * (1 - math.cos(i / 14 * math.pi / 2))) for i in range(15)] + [(0.0076, 0.02), (0.0085, 0.028), (0.0082, 0.046), (0.0098, 0.056), (0.011, 0.08), (0.0, 0.085)], W, g, 40)
    q.rotation_euler = (0, -math.pi / 2 + 0.32, 0)
    n = sphere("nail", (-0.0068, 0, 0.0082), (0.0052, 0.0044, 0.0012), mat("nail", (0.97, 0.9, 0.9), 0.15, coat=1), g, 24, 12)
    n.rotation_euler = (0, 0.36, 0)
    for i in range(3):
        k = sphere("kn", (-0.066 - 0.004 * i, 0.017 + 0.016 * i - 0.034 * (i == 9), 0.012), (0.02, 0.0095, 0.0125), W, g, 24, 16)
    sphere("back", (-0.1, 0.02, 0.034), (0.045, 0.036, 0.02), W, g)
    return g


# ---------------------------------------------------------------- shots
def shot_man():
    room()
    area((3, -3, 8), (0, 0, 0.5), 900, 2.5, (0.92, 0.97, 1), False)
    area((-5, 5, 5), (0, 0, 1), 260, 2, (0.35, 0.65, 1), False)
    H = figure()

    def pose(t):
        land = 0.34
        z = 7 * max(0, land - t) ** 1.6 / land ** 1.6
        sq = bump(t, land, land + 0.4) * 0.2
        air = 1 if t < land else 0
        P(H, (0, 0, z), 0.12, hip=(0, 0, 0.94 - sq), lean=(0, 0.45 * sq / 0.2 * 0.5, 0), hands=((0.12, 0.42, 1.15 + 0.5 * air + sq), (0.12, -0.42, 1.15 + 0.5 * air + sq)) if t < land + 0.42 else (None, None), head=(0, 0.25 * sq / 0.2 + 0.2 * ease(t, 0.95, 1.25), 0))
        k = ease(t, 0, 1.5)
        j = 0.03 * bump(t, land, land + 0.18)
        cam((5.4 - 0.9 * k, -2.7 + 0.8 * k, 1.8 - 0.35 * k + j), (0, 0, 1.0 + j), 42, 0.003)
    return pose


def shot_push():
    room(levels=((0.01, 0.35), (0.1, 0.55), (1.0, 1.0)), shift=0.545)
    area((0.25, -0.35, 0.6), (0.01, 0, 0), 2.6, 0.18, (0.95, 0.98, 1), False)
    area((-0.3, 0.5, 0.3), (0.01, 0, 0.01), 1.0, 0.2, (0.4, 0.7, 1), False)
    H = figure()
    c = Chain(1, 8)
    fg = finger()

    def pose(t):
        P(H, (-0.02, 0.42, 0), -1.2)
        hit = 1.62
        x = lerp(-0.045, -DD * 0.005 - 0.0002, ease(t, 0.55, 1.3)) + 0.0022 * ease(t, hit - 0.12, hit + 0.1) - 0.02 * ease(t, hit + 0.35, hit + 0.7)
        put(fg, (x, 0, 0.0036 + 0.012 * (1 - ease(t, 0.5, 1.25))))
        c.pose(t, hit - 0.06, 0.2)
        k = ease(t, 0.0, 1.5)
        z = ease(t, 1.6, 2.3)
        cam(vlerp(vlerp((0.1, -0.5, 0.2), (0.022, -0.062, 0.017), k), (0.034, -0.085, 0.024), z), vlerp((0.0, 0.05, 0.05), (0.002, 0, 0.0045), k) + Vector((0.006, 0, 0.002)) * z, 46, lerp(0.004, 0.012, k), (0.0, 0, 0.003))
    return pose


def travel(c, t, t0, beat, side=-1, flip=1, lo=0.0):
    """camera rides next to the falling front; its distance grows with the dominoes"""
    f = (t - t0) / beat
    x, h = c.at(f + 0.9)
    return x, h


def shot_grow():
    room(size=9, levels=((0.01, 0.3), (0.1, 0.6), (1.0, 1.0)), shift=0.545)
    area((3, -4, 6), (1, 0, 0), 700, 2.5, (0.95, 0.98, 1), False)
    area((-4, 4, 4), (1, 0, 0), 260, 2, (0.35, 0.65, 1), False)
    c = Chain(2, 17)

    def pose(t):
        beat = 0.262
        c.pose(t, -0.12, beat)
        x, h = travel(c, t, -0.12, beat)
        a_ = lerp(-1.15, -0.72, t / 3.3)
        d = h * 5.4
        cam((x + d * math.cos(a_), d * math.sin(a_), h * 2.1), (x + h * 0.55, 0, h * 0.62), 40, 0.0045)
    return pose


def shot_sixteen():
    room()
    area((4, -4, 8), (0, 0, 0.5), 1000, 2.5, (0.92, 0.97, 1), False)
    area((-5, 5, 5), (0, 0, 1), 320, 2, (0.35, 0.65, 1), False)
    c = Chain(12, 17)
    off = c.x[4]
    for i in range(len(c.x)):
        c.x[i] -= off
    H = figure()

    def pose(t):
        c.pose(t, -0.75, 0.42)  # number 16 goes at 0.93
        look = ease(t, 0.1, 0.5)
        flinch = ease(t, 1.05, 1.3) - 0.5 * ease(t, 1.6, 2.0)
        P(H, (0.35, -1.05, 0), 1.57 + 0.5 * (1 - look), lean=(0, -0.12 * flinch, 0), head=(0, -0.28 * look, 0), hip=(0, 0, 0.94 - 0.03 * flinch), hands=((0.22, 0.3, 1.1 + 0.25 * flinch), (0.22, -0.3, 1.1 + 0.25 * flinch)) if flinch > 0.05 else (None, None))
        k = ease(t, 0, 2.2)
        j = 0.03 * bump(t, 1.5, 1.7)
        cam((3.3 - 0.5 * k, -6.6 + 0.6 * k, 1.25 + j), (0.45, 0, 1.12 + j), 36, 0.0025, (0.3, -0.6, 1.2))
    return pose


def eiffel():
    """1 unit = 100 m"""
    iron = mat("iron", (0.5, 0.33, 0.2), 0.45, metal=0.3)
    prof = [(0.0, 0.625), (0.2, 0.5), (0.57, 0.33), (0.85, 0.235), (1.15, 0.17), (1.6, 0.11), (2.1, 0.072), (2.76, 0.042), (3.0, 0.03)]

    def w(z):
        for (z0, w0), (z1, w1) in zip(prof, prof[1:]):
            if z <= z1:
                return lerp(w0, w1, (z - z0) / (z1 - z0))
        return prof[-1][1]
    g = empty("eiffel")
    zs = [0, 0.1, 0.2, 0.32, 0.45, 0.57, 0.7, 0.85, 1.0, 1.15, 1.35, 1.55, 1.75, 1.95, 2.15, 2.35, 2.55, 2.76]
    for sx in (1, -1):
        for sy in (1, -1):
            for e in ((0, 0), (1, 0), (0, 1)):  # each leg is three rails
                pts = [(sx * (w(z) - e[0] * min(0.2, w(z) * 0.42)), sy * (w(z) - e[1] * min(0.2, w(z) * 0.42)), z) for z in zs]
                tube("rail", pts, 0.016, iron, g)
    for z0, z1 in zip(zs, zs[1:]):
        for ax in (0, 1):
            for s in (1, -1):
                def pt(u, z):
                    return (u, s * w(z), z) if ax == 0 else (s * w(z), u, z)
                if z0 >= 1.15:
                    segs = [(-w(z0), w(z1)), (w(z0), -w(z1))]
                else:
                    i0, i1 = w(z0) * 0.58, w(z1) * 0.58
                    segs = [(-w(z0), -i1), (-i0, -w(z1)), (w(z0), i1), (i0, w(z1))]
                for u0, u1 in segs:
                    tube("x", [pt(u0, z0), pt(u1, z1)], 0.0085, iron, g)
    for z, k, h in ((0.57, 1.14, 0.06), (1.15, 1.2, 0.05), (2.76, 1.9, 0.05)):
        box("deck", (0, 0, z), (2 * w(z) * k, 2 * w(z) * k, h), iron, g, 0.006)
    for ax in (0, 1):  # arches
        for s in (1, -1):
            pts = []
            for i in range(15):
                q = math.pi * i / 14
                u, z = -0.36 * math.cos(q), 0.18 + 0.33 * math.sin(q)
                pts.append((u, s * w(z), z) if ax == 0 else (s * w(z), u, z))
            tube("arch", pts, 0.016, iron, g)
    tube("mast", [(0, 0, 2.76), (0, 0, 3.0), (0, 0, 3.3)], 0.016, iron, g)
    return g


def shot_eiffel():
    room(size=26, levels=((0.5, 1.0),))
    area((5, -7, 9), (0, 0, 1.5), 2300, 3, (1, 0.96, 0.9), False)
    area((-6, 5, 5), (0, 0, 2), 900, 3, (0.35, 0.65, 1), False)
    e = eiffel()
    e.location = (1.05, -0.95, 0)
    e.rotation_euler = (0, 0, 0.35)
    ds = [domino(29), domino(28)]
    for d, n in zip(ds, (29, 28)):
        put(d, scale=hgt(n) / 100)

    def pose(t):
        go = 0.95
        q = cl((t - go) / 3.6)
        th = 1.35 * q ** 2.0
        put(ds[0], (-0.35, 0.75, 0), (0, th, 0))
        b = -0.35 - DD * 4.26 - GAP * 2.84
        free = cl((t - go + 1.15) / 1.9) ** 2.4 * math.pi / 2
        put(ds[1], (b, 0.75, 0), (0, min(free, touch(th)), 0))
        k = ease(t, 0, 2.8)
        cam((lerp(2.2, 3.4, k), lerp(-6.0, -9.6, k), lerp(0.22, 0.75, k)), (0.25, 0, lerp(1.25, 1.85, k)), 31, 0.0012, (0.5, -0.5, 1.5))
    return pose


G = 12.0  # height of the giant in the scenes with the man


def giant(pivot):
    d = domino(19)
    put(d, scale=G)

    def f(th):
        put(d, pivot, (0, th, 0))
    return f


def giant_room(warm=False):
    room(size=40, levels=((1.0, 1.0),), warm=warm)


def shot_sees():
    giant_room()
    area((-3, -9, 15), (2, 0, 1), 5200, 3, (0.95, 0.98, 1), False)
    area((14, 8, 7), (0, 0, 4), 1800, 3, (0.35, 0.65, 1), False)
    g = giant((-7.5, 0, 0))
    H = figure()

    def pose(t):
        g(0.05 + 0.2 * ease(t, 0, 1.6))
        P(H, (0, 0, 0), math.pi, head=(0, -0.42 * ease(t, 0.0, 0.5), 0))
        k = t / 1.2
        cam((3.6 - 0.3 * k, -0.85, 0.75), (-3.2, 0.05, 3.3 + 0.1 * k), 24, 0.0012, (0, 0, 1.2))
    return pose


def shot_time():
    giant_room()
    area((-3, -7, 12), (0, 0, 1), 3000, 1.2, (0.95, 0.98, 1))
    area((3, 5, 3), (0, 0, 1.4), 200, 1.5, (0.35, 0.65, 1))
    H = figure()
    sh = track(box("shade", (0, 0, 0), (6, 10, 0.1), mat("shade", (0.01, 0.01, 0.01), 0.9), None, 0.01))

    def pose(t):
        put(sh, (-1.9, lerp(-9.6, -2.4, ease(t, 0.1, 1.2)), 5.2))  # the shadow of the giant slides over him
        P(H, (0, 0, 0), math.pi, head=(0, -0.42 - 0.13 * ease(t, 0, 1.3), 0.0), hands=((0.1, 0.27, 0.9 + 0.05 * ease(t, 0.6, 1.0)), (0.1, -0.27, 0.9 + 0.05 * ease(t, 0.6, 1.0))))
        k = t / 1.4
        cam((-1.75 + 0.2 * k, -0.95 + 0.1 * k, 1.28), (0, 0, 1.45), 50, 0.006, (-0.05, -0.05, 1.68))
    return pose


def shot_fall():
    giant_room()
    area((-3, -11, 15), (-2, 0, 1), 5600, 3, (0.95, 0.98, 1), False)
    area((10, 8, 9), (0, 0, 4), 1800, 3, (0.35, 0.65, 1))
    g = giant((-7.5, 0, 0))
    H = figure()

    def pose(t):
        th = 0.45 + 0.83 * (max(0, t) / 1.32) ** 1.9  # stops just above his head: the cut to black
        g(th)
        P(H, (0, 0, 0), math.pi, head=(0, -0.55, 0), hands=((0.12, 0.29, 0.98), (0.12, -0.29, 0.98)))
        k = t / 1.32
        cam((3.0 - 0.6 * k, -9.2 + 1.8 * k, 1.1), (-2.2 + 0.7 * k, 0, 3.1 - 0.9 * k), 27, 0.0012, (0, 0, 1.2), 0.05 * k)
    return pose


def shot_both():
    """time has stopped; he turns his back to it"""
    giant_room()
    area((6, -7, 9), (0, 0, 1), 1500, 2, (1, 0.93, 0.85), False)
    area((-3, -11, 15), (-2, 0, 1), 1500, 3, (0.8, 0.9, 1), False)
    area((4.2, -2.2, 1.3), (0, 0, 1.2), 120, 0.8, (1, 0.93, 0.85), False)
    area((-1.6, 2.6, 1.6), (0, 0, 1.3), 60, 0.6, (0.4, 0.7, 1), False)
    g = giant((-7.5, 0, 0))
    H = figure()

    def pose(t):
        g(1.255)
        turn = ease(t, 0.35, 1.15)
        P(H, (0, 0, 0), math.pi * (1 - turn) , head=(0, -0.55 * (1 - ease(t, 0.1, 0.5)) + 0.3 * ease(t, 1.1, 1.5), 0.45 * bump(t, 0.2, 0.9)), **(step(t * 11, 0.08, 0.05) if 0.35 < t < 1.15 else {}))
        k = ease(t, 0, 1.75)
        cam((4.6 - 0.9 * k, -2.6 + 0.4 * k, 1.25), (-0.4, 0, 1.45), 32, 0.0025, (0, 0, 1.3))
    return pose


def shot_one():
    """the same tiny domino, pushed the other way (the world is turned, the light is warm)"""
    room(size=9, levels=((0.01, 0.3), (0.1, 0.6), (1.0, 1.0)), shift=0.545)
    area((0.3, 0.3, 0.6), (0.01, 0, 0), 1.5, 0.18, (1, 0.88, 0.7))
    area((3, 4, 6), (1, 0, 0), 700, 2.5, (1, 0.85, 0.65), False)
    area((5, -4, 3), (1, 0, 0), 260, 2, (0.5, 0.75, 1), False)
    c = Chain(1, 15)
    fg = finger()

    def pose(t):
        hit = 0.42
        x = lerp(-0.03, -DD * 0.005 - 0.0002, ease(t, -0.2, 0.3)) + 0.0022 * ease(t, hit - 0.12, hit + 0.1) - 0.03 * ease(t, hit + 0.3, hit + 0.6)
        put(fg, (x, 0, 0.0036 + 0.012 * (1 - ease(t, -0.2, 0.25))))
        beat = 0.225
        c.pose(t, hit - 0.05, beat)
        f = max(0, (t - hit - 0.1) / beat)
        x, h = c.at(f * 0.98)
        h = max(h, 0.0062)
        a_ = lerp(-1.95, -2.3, t / 3.05)  # seen from the other side: they run to the left-back, away from us
        d = h * 6.2
        cam((x + d * math.cos(a_), d * math.sin(a_), h * 2.5), (x + h * 0.6, 0, h * 0.6), 40, 0.006)
    return pose


def shot_choose():
    """the giant falls away from him, into the light"""
    bg = room(size=60, levels=((1.0, 1.0),), wall=False)
    sun = area((26, 0, 9), (0, 0, 2), 0, 7, (1, 0.72, 0.42), False)
    area((-6, -8, 10), (0, 0, 1), 1500, 2.5, (0.85, 0.93, 1))
    c = Chain(14, 18)
    for i in range(len(c.x)):
        c.x[i] += 1.4
    big = domino(19)
    put(big, scale=G)
    H = figure()
    nt = S.scene.world.node_tree
    N, L = nt.nodes, nt.links
    tc, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    L.new(sep.outputs["Z"], ramp.inputs[0])
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (1.0, 0.42, 0.13, 1)
    cr.elements[1].position, cr.elements[1].color = 0.55, (0.006, 0.03, 0.12, 1)
    for ps, co in ((0.1, (0.75, 0.22, 0.16, 1)), (0.26, (0.12, 0.09, 0.26, 1))):
        cr.elements.new(ps).color = co
    L.new(ramp.outputs[0], bg.inputs[0])
    sm = mat("sunm", (0, 0, 0), 1.0)  # a soft glowing ball: bright centre, edge melts into the sky
    nt = sm.node_tree
    N, L = nt.nodes, nt.links
    lw, rp, em, tr, mx = (N.new("ShaderNode" + k) for k in ("LayerWeight", "ValToRGB", "Emission", "BsdfTransparent", "MixShader"))
    lw.inputs[0].default_value = 0.5
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.0, (1, 1, 1, 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.85, (0, 0, 0, 1)
    rp.color_ramp.elements.new(0.22).color = (0.75, 0.75, 0.75, 1)
    rp.color_ramp.elements.new(0.32).color = (0.2, 0.2, 0.2, 1)
    em.inputs[0].default_value = (1, 0.72, 0.36, 1)
    L.new(lw.outputs["Facing"], rp.inputs[0])
    L.new(rp.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    track(sphere("sunb", (95, -4, 13), 24, sm, None, 64, 40))
    em = em.inputs[1]
    DATA.extend([(sun.data, "energy"), (em, "default_value"), (bg.inputs[1], "default_value")])

    def pose(t):
        px = c.x[-1] + GAP * hgt(18) + DD * G + 0.2
        c.pose(t, -0.55, 0.36)
        q = cl((t - 1.0) / 2.1)
        th = q ** 2.3 * math.pi / 2
        put(big, (px, 0, 0), (0, th, 0))
        open_ = ease(t, 1.5, 2.9)  # it no longer blocks the light
        sun.data.energy, em.default_value = 200 + 5200 * open_, 0.7 + 1.1 * open_
        bg.inputs[1].default_value = 0.28 + 0.75 * open_
        go = ease(t, 2.6, 3.0)
        w = max(0, t - 2.7)
        P(H, (0.55 * w * go, -1.25, 0), 0.0, head=(0, -0.3 * (1 - open_) - 0.05, 0), **(step(t * 6.2, 0.24, 0.08) if t > 2.7 else {}))
        k = ease(t, 0, 3.8)
        j = 0.06 * bump(t, 3.05, 3.3)
        cam((-5.4 - 1.2 * k, -2.7, 1.35 + 0.5 * k + j), (3.4, -0.5, 2.7 + j), 28, 0.0012, (0, -1.2, 1.2))
    return pose


# ---------------------------------------------------------------- v2: fast opening
def shot_push2():
    room(levels=((0.01, 0.35), (0.1, 0.55), (1.0, 1.0)), shift=0.545)
    area((0.25, -0.35, 0.6), (0.01, 0, 0), 4.6, 0.18, (0.95, 0.98, 1), False)
    area((-0.3, 0.5, 0.3), (0.01, 0, 0.01), 2.4, 0.2, (0.4, 0.7, 1), False)
    c, fg, hit, beat = Chain(1, 11), finger(), 0.3, 0.13

    def pose(t):
        x = lerp(-0.0085, -DD * 0.005 - 0.0002, ease(t, 0.0, hit - 0.02) ** 1.5) + 0.0024 * ease(t, hit - 0.08, hit + 0.08) - 0.03 * ease(t, hit + 0.16, hit + 0.42)
        put(fg, (x, 0, 0.0036 + 0.003 * (1 - ease(t, 0, 0.2))))
        c.pose(t, hit - 0.05, beat)
        f = max(0, (t - hit) / beat)
        x, h = c.at(f * 0.95)
        k = ease(t, 0, 0.3)
        d = max(0.04 - 0.008 * k, h * 4.2)
        a_ = lerp(-1.25, -0.95, t / 1.1)
        j = 0.0006 * bump(t, hit, hit + 0.12)
        cam((x + d * math.cos(a_), d * math.sin(a_), max(0.0135, h * 1.5) + j), (x + h * 0.6, 0, max(0.0042, h * 0.6)), 38, 0.008, (x + h * 0.3, 0, h * 0.5))
    return pose


def shot_grow2a():
    """flying over the wave"""
    room(size=9, levels=((0.01, 0.3), (0.1, 0.6), (1.0, 1.0)), shift=0.545)
    area((3, -4, 6), (1, 0, 0), 700, 2.5, (0.95, 0.98, 1), False)
    area((-4, 4, 4), (1, 0, 0), 420, 2, (0.35, 0.65, 1), False)
    c, beat = Chain(3, 17), 0.15

    def pose(t):
        c.pose(t, -0.3, beat)
        f = (t + 0.3) / beat
        x, h = c.at(f + 0.6)
        k = t / 1.2  # flying over the wave from behind: the fallen ones under us, the next ones rise in front
        cam((x - h * 5.2, -h * lerp(1.6, 0.5, k), h * lerp(6.4, 4.6, k)), (x + h * 1.6, 0, h * 0.3), 27, 0.004, (x, 0, h * 0.5), lerp(0.28, -0.06, k))
    return pose


def shot_grow2b():
    """from the ground, beside them: they become walls"""
    room(size=34, levels=((0.1, 0.35), (1.0, 1.0)), shift=0.545)
    area((6, -6, 9), (4, 0, 0), 2200, 3, (0.95, 0.98, 1), False)
    area((-4, 6, 6), (3, 0, 1), 1100, 2.5, (0.35, 0.65, 1), False)
    c, beat = Chain(8, 19), 0.15

    def pose(t):
        c.pose(t, -0.2, beat)
        f = (t + 0.2) / beat
        x, h = c.at(f + 0.9)
        a_ = lerp(-1.0, -0.62, t / 1.1)
        d = h * 3.6
        j = 0.012 * h * math.sin(t * 41)
        cam((x + d * math.cos(a_), d * math.sin(a_), h * 0.32 + j), (x + h * 0.2, 0, h * 0.72 + j), 24, 0.003, None, 0.05)
    return pose


def eif_set():
    room(size=26, levels=((0.5, 1.0),))
    area((5, -7, 9), (0, 0, 1.5), 2600, 3, (1, 0.96, 0.9), False)
    area((-6, 5, 5), (0, 0, 2), 1300, 3, (0.35, 0.65, 1), False)
    e = eiffel()
    e.location, e.rotation_euler = (1.05, -0.95, 0), (0, 0, 0.35)
    ds = [domino(29), domino(28)]
    for d, n in zip(ds, (29, 28)):
        put(d, scale=hgt(n) / 100)

    def fall(th, t28):
        put(ds[0], (-0.35, 0.75, 0), (0, th, 0))
        put(ds[1], (-0.35 - DD * 4.26 - GAP * 2.84, 0.75, 0), (0, min(t28, touch(th)), 0))
    return fall


def shot_eif2():
    fall = eif_set()

    def pose(t):
        fall(0.62 * cl((t - 0.45) / 0.95) ** 2.0, cl((t + 0.35) / 0.95) ** 2.4 * math.pi / 2)
        k = ease(t, -0.15, 0.75)
        j = 0.03 * bump(t, 0.45, 0.6)
        cam((lerp(1.9, 2.9, k), lerp(-3.4, -8.0, k), lerp(0.12, 0.35, k) + j), (lerp(0.8, 0.45, k), -0.2, lerp(2.4, 1.95, k) + j), 27, 0.0015, (0.5, -0.5, 1.5), 0.05 * (1 - k))
    return pose


def shot_slam():
    """under the giant: it comes down on the camera"""
    fall = eif_set()
    area((4.5, -2.5, 0.5), (0.6, 0.5, 2.2), 700, 1.5, (0.8, 0.9, 1), False)

    def pose(t):
        th = lerp(0.62, 1.53, cl(t / 0.68) ** 1.7)
        fall(th, 1.4)
        j = 0.02 * math.sin(t * 60) * t
        cam((3.0, -0.35 + j, 0.1), (0.2, 0.25 + j, lerp(2.0, 1.1, t / 0.7)), 20, 0.003, (1.0, 0, 1.5), 0.08 + 0.1 * t)
    return pose


def shot_one2():
    room(size=9, levels=((0.01, 0.3), (0.1, 0.6), (1.0, 1.0)), shift=0.545)
    area((0.3, 0.3, 0.6), (0.01, 0, 0), 1.5, 0.18, (1, 0.88, 0.7), False)
    area((3, 4, 6), (1, 0, 0), 1700, 2.5, (1, 0.8, 0.55), False)
    area((5, -4, 3), (1, 0, 0), 320, 2, (0.5, 0.75, 1), False)
    c, fg, hit, beat = Chain(1, 17), finger(), 0.24, 0.148

    def pose(t):
        x = lerp(-0.03, -DD * 0.005 - 0.0002, ease(t, -0.25, hit - 0.02)) + 0.0024 * ease(t, hit - 0.08, hit + 0.08) - 0.03 * ease(t, hit + 0.16, hit + 0.42)
        put(fg, (x, 0, 0.0036 + 0.01 * (1 - ease(t, -0.25, 0.2))))
        c.pose(t, hit - 0.05, beat)
        x, h = c.at(max(0, (t - hit - 0.05) / beat) * 0.98)
        h = max(h, 0.0062)
        a_ = lerp(-1.95, -2.35, t / 2.1)
        d = h * 5.6
        cam((x + d * math.cos(a_), d * math.sin(a_), h * 1.9), (x + h * 0.7, 0, h * 0.7), 36, 0.006)
    return pose


def shot_choose2():
    """the giant falls away from him, into the light"""
    bg = room(size=60, levels=((1.0, 1.0),), wall=False)
    sun = area((26, 0, 9), (0, 0, 2), 0, 7, (1, 0.72, 0.42), False)
    area((-6, -8, 10), (0, 0, 1), 1500, 2.5, (0.85, 0.93, 1))
    c = Chain(14, 18)
    for i in range(len(c.x)):
        c.x[i] += 1.4
    big = domino(19)
    put(big, scale=G)
    H = figure()
    nt = S.scene.world.node_tree
    N, L = nt.nodes, nt.links
    tc, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    L.new(sep.outputs["Z"], ramp.inputs[0])
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (1.0, 0.42, 0.13, 1)
    cr.elements[1].position, cr.elements[1].color = 0.55, (0.006, 0.03, 0.12, 1)
    for ps, co in ((0.1, (0.75, 0.22, 0.16, 1)), (0.26, (0.12, 0.09, 0.26, 1))):
        cr.elements.new(ps).color = co
    L.new(ramp.outputs[0], bg.inputs[0])
    sm = mat("sunm", (0, 0, 0), 1.0)  # a soft glowing ball: bright centre, edge melts into the sky
    nt = sm.node_tree
    N, L = nt.nodes, nt.links
    lw, rp, em, tr, mx = (N.new("ShaderNode" + k) for k in ("LayerWeight", "ValToRGB", "Emission", "BsdfTransparent", "MixShader"))
    lw.inputs[0].default_value = 0.5
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.0, (1, 1, 1, 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.85, (0, 0, 0, 1)
    rp.color_ramp.elements.new(0.22).color = (0.75, 0.75, 0.75, 1)
    rp.color_ramp.elements.new(0.32).color = (0.2, 0.2, 0.2, 1)
    em.inputs[0].default_value = (1, 0.72, 0.36, 1)
    L.new(lw.outputs["Facing"], rp.inputs[0])
    L.new(rp.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    track(sphere("sunb", (95, -4, 13), 24, sm, None, 64, 40))
    em = em.inputs[1]
    DATA.extend([(sun.data, "energy"), (em, "default_value"), (bg.inputs[1], "default_value")])

    def pose(t):
        px = c.x[-1] + GAP * hgt(18) + DD * G + 0.2
        c.pose(t, -0.95, 0.3)
        q = cl((t - 0.35) / 1.55)
        th = q ** 2.3 * math.pi / 2
        put(big, (px, 0, 0), (0, th, 0))
        open_ = ease(t, 0.7, 1.8)  # it no longer blocks the light
        sun.data.energy, em.default_value = 200 + 5200 * open_, 0.7 + 1.1 * open_
        bg.inputs[1].default_value = 0.28 + 0.75 * open_
        go = ease(t, 2.0, 2.4)
        w = max(0, t - 2.1)
        P(H, (0.55 * w * go, -1.25, 0), 0.0, head=(0, -0.3 * (1 - open_) - 0.05, 0), **(step(t * 6.2, 0.24, 0.08) if t > 2.1 else {}))
        k = ease(t, 0, 3.2)
        j = 0.06 * bump(t, 1.88, 2.15)
        cam((-5.4 - 1.2 * k, -2.7, 1.35 + 0.5 * k + j), (3.4, -0.5, 2.7 + j), 28, 0.0012, (0, -1.2, 1.2))
    return pose


# ---------------------------------------------------------------- v3: from a fingernail to the Eiffel tower in one move
def shot_rise():
    world((0.02, 0.09, 0.21), 0.16)
    f_ = grid_mat("floor", (0.03, 0.17, 0.42), (0.75, 0.9, 1.0), ((0.01, 0.3), (0.1, 0.5), (1.0, 0.75), (10.0, 0.9), (100.0, 1.0)), 0.22)
    obj("floorp", [(-15000, -15000, 0), (15000, -15000, 0), (15000, 15000, 0), (-15000, 15000, 0)], [(0, 1, 2, 3)], f_, None, False).location = (55.545, 55.545, 0)
    key, fill = area((0, 0, 1), (0, 0, 0), 1, 0.18, (0.95, 0.98, 1), False), area((0, 0, 1), (0, 0, 0), 1, 0.2, (0.4, 0.7, 1), False)
    track(key, fill)
    DATA.extend([(key.data, "energy"), (fill.data, "energy")])
    c, fg, hit, b = Chain(1, 29), finger(), 0.35, 0.2
    e = eiffel()
    e.scale, e.location, e.rotation_euler = (100,) * 3, (c.x[28] + 270, -70, 0), (0, 0, 0.35)

    def front(t):
        q = max(0, t - hit) / 3.7
        return 28 * (q ** 1.12 if q < 1 else 1 + 1.12 * (q - 1))

    def pose(t):
        x = lerp(-0.0125, -DD * 0.005 - 0.0002, ease(t, 0.0, hit - 0.02) ** 1.5) + 0.0024 * ease(t, hit - 0.08, hit + 0.08) - 0.03 * ease(t, hit + 0.2, hit + 0.5)
        put(fg, (x, 0, 0.0036 + 0.003 * (1 - ease(t, 0, 0.2))) if t < 1.6 else HIDE)
        i = front(t)
        c.pose(i * b if t > hit else -1, 0.0, b, 11, 1.2)
        x, h = c.at(i + 0.75 * ease(t, hit, 1.2))
        end, go = ease(t, 3.0, 4.35), ease(t, 0.1, 1.3)
        s = max(1, h / 0.25)
        for l, r_, e_ in ((key, (0.25, -0.35, 0.6), 4.6), (fill, (-0.3, 0.5, 0.3), 2.4)):
            put(l, Vector((x, 0, 0)) + Vector(r_) * s, None, s)
            l.rotation_euler = (-Vector(r_)).to_track_quat("-Z", "Y").to_euler()
            l.data.energy = e_ * s * s * 1.35 * (1 + 0.9 * end)
        d = h * lerp(lerp(6.6, 4.3, go), 1.74, end)
        a_ = lerp(lerp(-1.3, -0.86, ease(t, 0.2, 3.0)), -1.2, end)
        j = 0.1 * h * bump(t, hit, hit + 0.12) + 0.006 * h * math.sin(43 * t) * go
        cam((x + d * math.cos(a_), d * math.sin(a_), h * lerp(lerp(2.5, 1.25, go), 0.05, end) + j), (x + h * lerp(0.6, 0.27, end), -0.1 * h * end, h * lerp(0.72, 0.52, end) + j), lerp(38, 26, ease(t, 0.8, 4.0)), lerp(0.008, 0.0015, ease(t, 0.5, 3.5)), (x + h * 0.3, 0, h * 0.5), 0.05 * bump(t, 1.0, 4.2))
    return pose


def big_world(bright=1.0):
    world((0.02, 0.09, 0.21), 0.16)
    f_ = grid_mat("floor", (0.03, 0.17, 0.42), (0.75, 0.9, 1.0), ((0.01, 0.3), (0.1, 0.5), (1.0, 0.75), (10.0, 0.9), (100.0, 1.0)), 0.22)
    obj("floorp", [(-15000, -15000, 0), (15000, -15000, 0), (15000, 15000, 0), (-15000, 15000, 0)], [(0, 1, 2, 3)], f_, None, False).location = (55.545, 55.545, 0)


def shot_chase():
    """v4 shot 1: racing along with the wave, low and close, banking"""
    big_world()
    key, fill = area((0, 0, 1), (0, 0, 0), 1, 0.18, (0.95, 0.98, 1), False), area((0, 0, 1), (0, 0, 0), 1, 0.2, (0.4, 0.7, 1), False)
    track(key, fill)
    DATA.extend([(key.data, "energy"), (fill.data, "energy")])
    c, fg, hit, b = Chain(1, 24), finger(), 0.3, 0.2

    def pose(t):
        x = lerp(-0.0105, -DD * 0.005 - 0.0002, ease(t, 0.0, hit - 0.02) ** 1.5) + 0.0024 * ease(t, hit - 0.08, hit + 0.08) - 0.03 * ease(t, hit + 0.12, hit + 0.35)
        put(fg, (x, 0, 0.0036 + 0.003 * (1 - ease(t, 0, 0.2))) if t < 1.0 else HIDE)
        q = max(0, t - hit)
        i = 6.5 * q + 1.6 * q * q
        c.pose(i * b if q > 0 else -1, 0.0, b)
        go = ease(t, 0.25, 0.85)
        x, h = c.at(i + 0.9 * go)
        s = max(1, h / 0.25)
        for l, r_, e_ in ((key, (0.25, -0.35, 0.6), 6.2), (fill, (-0.3, 0.5, 0.3), 3.4)):
            put(l, Vector((x, 0, 0)) + Vector(r_) * s, None, s)
            l.rotation_euler = (-Vector(r_)).to_track_quat("-Z", "Y").to_euler()
            l.data.energy = e_ * s * s
        d = h * lerp(6.0, 2.5, go)
        a_ = lerp(-1.3, lerp(-2.0, -1.0, ease(t, 0.7, 2.0)), go)      # from behind the wave to beside it
        j = 0.02 * h * math.sin(47 * t) * go
        cam((x + d * math.cos(a_), d * math.sin(a_), h * lerp(2.2, lerp(1.7, 0.4, ease(t, 0.9, 1.9)), go) + j), (x + h * lerp(0.6, 1.0, go), 0, h * lerp(0.7, 0.85, go) + j), lerp(38, 19, go), lerp(0.008, 0.003, go), (x + h * 0.3, 0, h * 0.5), 0.2 * math.sin(3.2 * (t - 0.4)) * go)
    return pose


def shot_wide():
    """v4 shot 2: far away, the whole staircase comes towards us and ends next to the tower"""
    big_world()
    c = Chain(16, 29)
    p = c.x[-1]
    area((p + 500, -900, 1000), (p - 100, 0, 200), 4.6e7, 260, (1, 0.97, 0.92), False)
    area((p - 700, 700, 600), (p - 200, 0, 200), 1.9e7, 260, (0.35, 0.65, 1), False)
    e = eiffel()
    e.scale, e.location, e.rotation_euler = (100,) * 3, (p + 290, -60, 0), (0, 0, 0.35)
    HIT = 1.88      # number 29 starts to go as the tower is named

    def pose(t):
        beat = 0.15
        c.pose(t, HIT - 13 * beat, beat, 9, 1.15)
        k, z = ease(t, 0, 2.75), ease(t, 1.5, 2.72)
        j = 3 * bump(t, HIT, HIT + 0.2)
        cam((p + lerp(900, 800, k), lerp(-1500, -960, k), lerp(300, 40, k) + j), (p + lerp(-40, 95, k), 0, lerp(190, 232, k) + j), lerp(41, 33, k), 0.0004, (p, 0, 200), 0.04 * (1 - k))
    return pose


def shot_ride():
    """v4 ending: he goes with the dominoes, jumps from top to top and lands on the big one"""
    bg = room(size=60, levels=((1.0, 1.0),), wall=False)
    sun = area((34, 0, 9), (8, 0, 2), 0, 7, (1, 0.72, 0.42), False)
    area((-2, -10, 12), (9, 0, 1), 2600, 2.5, (0.85, 0.93, 1), False)
    c = Chain(14, 18)
    big = domino(19)
    H = figure()
    em = sky(bg)
    DATA.extend([(sun.data, "energy"), (em, "default_value"), (bg.inputs[1], "default_value")])
    px = c.x[-1] + GAP * hgt(18) + DD * G + 0.2
    LAND, LEAP = 1.95, 1.02
    HOP = [-0.2, 0.06, 0.32, 0.56, 0.79]       # when his foot is on top of 14, 15, 16, 17, 18
    top = lambda i, th: Vector((c.x[i] - 0.5 * DD * hgt(14 + i) * math.cos(th) + hgt(14 + i) * math.sin(th), 0, hgt(14 + i) * math.cos(th) + 0.5 * DD * hgt(14 + i) * math.sin(th)))
    END = Vector((px + 6.2, 0, DD * G))

    def pose(t):
        th = c.pose(t, -0.2, 0.25)
        q = cl((t - 0.85) / (LAND - 0.85))
        tb = q ** 2.4 * math.pi / 2
        put(big, (px, 0, 0), (0, tb, 0), G)
        air, run = 0.0, 1.0
        if t < LEAP:
            i = max([k for k, h_ in enumerate(HOP) if t >= h_] or [0])
            if i < 4 and t > HOP[i]:
                u = cl((t - HOP[i] - 0.05) / (HOP[i + 1] - HOP[i] - 0.05))
                m = top(i, th[i]).lerp(top(i + 1, th[i + 1]), u) + Vector((0, 0, 0.55 * hgt(14 + i) ** 0.6 * 4 * u * (1 - u)))
                air = math.sin(math.pi * u)
            else:
                m = top(i, th[i])
        elif t < LAND:                          # the big jump
            u = (t - LEAP) / (LAND - LEAP)
            a_ = top(4, th[4]) if t < LEAP + 0.02 else S0[0]
            m = Vector((lerp(a_.x, END.x, u ** 1.35), 0, lerp(a_.z, END.z, u) + 4.6 * 4 * u * (1 - u) * 0.8))
            air, run = 1.0, 0.0
            if tb > 0.05:                       # never through the falling giant
                s_ = (m.x - (px - DD * G * math.cos(tb))) / (G * math.sin(tb))
                if 0 < s_ < 1:
                    m.z = max(m.z, DD * G * math.sin(tb) + s_ * G * math.cos(tb))
        else:
            m, run = END.copy(), 0.0
        if t < LEAP + 0.02:
            S0[0] = top(4, th[4])
        lq = t - LAND
        if t < LEAP:
            ph = t * 13
            st = step(ph, 0.3, 0.16)
            cr = 0.1 * bump(t, LEAP - 0.2, LEAP + 0.05)
            P(H, m, 0.0, hip=(0, 0, 0.92 - cr), lean=(0, 0.22, 0), head=(0, -0.25, 0), hands=((0.3 * math.cos(ph + math.pi), 0.26, 1.08 + 0.1 * math.sin(ph)), (0.3 * math.cos(ph), -0.26, 1.08 - 0.1 * math.sin(ph))), **st)
        elif t < LAND:
            u = (t - LEAP) / (LAND - LEAP)
            w = 0.12 * math.sin(16 * t)
            tk = bump(u, 0.05, 0.95)
            P(H, m, 0.0, hip=(0, 0, 0.94), lean=(0, lerp(0.35, 0.1, u), 0), head=(0, -0.1 + 0.4 * u, 0), hands=((0.12 + w, 0.62, 1.5 + 0.12 * tk), (0.12 - w, -0.62, 1.5 + 0.12 * tk)),
              feet=((lerp(0.35, 0.1, u), 0.12, 0.1 + 0.42 * tk), (lerp(-0.4, 0.0, u), -0.12, 0.1 + 0.25 * tk)), toes=(0.3 * tk, 0.6 * tk))
        else:
            cr = 0.5 * (1 - ease(lq, 0.32, 0.95)) * ease(lq, -0.02, 0.07)
            up = ease(lq, 0.35, 1.0)
            P(H, m, 0.0, hip=(-0.12 * cr, 0, 0.94 - cr), lean=(0, 0.95 * cr, 0), head=(0, 0.35 * (1 - up) - 0.12 * up, 0), hands=(Vector((-0.25, 0.55, 0.95)).lerp(Vector((0.03, 0.3, 0.8)), up), Vector((0.3, -0.14, 0.12)).lerp(Vector((0.03, -0.3, 0.8)), up)),
              feet=((lerp(0.2, 0.0, up), 0.12, 0.075), (lerp(-0.22, 0.0, up), -0.12, 0.075)))
        o_ = ease(t, 0.95, 1.95)
        sun.data.energy, em.default_value = 250 + 5200 * o_, 0.7 + 1.1 * o_
        bg.inputs[1].default_value = 0.3 + 0.75 * o_
        e_ = ease(t, 1.1, 2.0)
        k = ease(t, 2.0, 3.9)
        j = 0.09 * math.exp(-8 * max(0, lq)) * math.sin(55 * lq) if lq > 0 else 0
        side = m + Vector((-5.6, -4.6, 0.7))
        end = END + Vector((-9.6 + 1.0 * k, -3.6 + 0.3 * k, 2.0 - 0.2 * k))
        loc = side.lerp(end, e_)
        loc.z = max(loc.z, 0.6) + j
        tg = (m + Vector((1.4, 0, 1.2))).lerp(END + Vector((0, -0.05, 1.25)), ease(t, 1.5, 2.0))
        tg.z += j
        cam(loc, tg, lerp(24, 33, e_), 0.0012, m + Vector((0, 0, 1)))
    S0 = [Vector((0, 0, 0))]
    return pose


def sky(bg):
    """sunset sky and the soft sun of shot_choose2; returns the sun's strength socket"""
    nt = S.scene.world.node_tree
    N, L = nt.nodes, nt.links
    tc, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    L.new(sep.outputs["Z"], ramp.inputs[0])
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (1.0, 0.42, 0.13, 1)
    cr.elements[1].position, cr.elements[1].color = 0.55, (0.006, 0.03, 0.12, 1)
    for ps, co in ((0.1, (0.75, 0.22, 0.16, 1)), (0.26, (0.12, 0.09, 0.26, 1))):
        cr.elements.new(ps).color = co
    L.new(ramp.outputs[0], bg.inputs[0])
    sm = mat("sunm", (0, 0, 0), 1.0)
    nt = sm.node_tree
    N, L = nt.nodes, nt.links
    lw, rp, em, tr, mx = (N.new("ShaderNode" + k) for k in ("LayerWeight", "ValToRGB", "Emission", "BsdfTransparent", "MixShader"))
    lw.inputs[0].default_value = 0.5
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.0, (1, 1, 1, 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.85, (0, 0, 0, 1)
    rp.color_ramp.elements.new(0.22).color = (0.75, 0.75, 0.75, 1)
    rp.color_ramp.elements.new(0.32).color = (0.2, 0.2, 0.2, 1)
    em.inputs[0].default_value = (1, 0.72, 0.36, 1)
    L.new(lw.outputs["Facing"], rp.inputs[0])
    L.new(rp.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    track(sphere("sunb", (110, 33, 13), 22, sm, None, 64, 40))
    return em.inputs[1]


def shot_one3():
    """like one2, slower"""
    room(size=9, levels=((0.01, 0.3), (0.1, 0.6), (1.0, 1.0)), shift=0.545)
    area((0.3, 0.3, 0.6), (0.01, 0, 0), 1.5, 0.18, (1, 0.88, 0.7), False)
    area((3, 4, 6), (1, 0, 0), 1700, 2.5, (1, 0.8, 0.55), False)
    area((5, -4, 3), (1, 0, 0), 320, 2, (0.5, 0.75, 1), False)
    c, fg, hit, beat = Chain(1, 17), finger(), 0.3, 0.19

    def pose(t):
        x = lerp(-0.03, -DD * 0.005 - 0.0002, ease(t, -0.2, hit - 0.02)) + 0.0024 * ease(t, hit - 0.08, hit + 0.08) - 0.03 * ease(t, hit + 0.16, hit + 0.42)
        put(fg, (x, 0, 0.0036 + 0.01 * (1 - ease(t, -0.2, 0.25))))
        c.pose(t, hit - 0.05, beat)
        x, h = c.at(max(0, (t - hit - 0.05) / beat) * 0.98)
        h = max(h, 0.0062)
        a_ = lerp(-1.95, -2.35, t / 2.6)
        d = h * 5.6
        cam((x + d * math.cos(a_), d * math.sin(a_), h * 1.9), (x + h * 0.7, 0, h * 0.7), 36, 0.006)
    return pose


# ---------------------------------------------------------------- run
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
pose = globals()["shot_" + shot]()
for f in range(F0 - 1, F1 + 2):
    pose(f / FPS - T0)
    for o in ANIM:
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
        o.keyframe_insert("scale", frame=f)
    for d, path in DATA:
        d.keyframe_insert(path, frame=f)
S.render_settings()
r = S.scene.render
r.fps = FPS
r.use_persistent_data = True
r.use_motion_blur = True
r.motion_blur_shutter = 0.4
S.scene.cycles.adaptive_threshold = 0.04
os.makedirs(OUTDIR, exist_ok=True)
for f in range(F0, F1 + 1, STEP):
    S.scene.frame_set(f)
    r.filepath = os.path.join(OUTDIR, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, flush=True)
