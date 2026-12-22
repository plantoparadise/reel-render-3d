"""a003 "وين فلوسي؟": derja comedy. Renders frames f0..f1 (all inside ONE shot).
usage: blender -b --factory-startup -P anim.py -- anim <outdir> <scale%> <samples> <f0> <f1> [step]
Timed to voice.wav (24 fps). Uses the toolbox of ../a001/scene.py."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "a001"))
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

import scene as S

FPS = 24
SHOTS = [("loan", 0, 2.41), ("slipper", 2.41, 5.1), ("chair", 5.1, 10.9), ("office", 10.9, 16.0), ("dinner", 16.0, 20.2),
         ("car", 20.2, 22.4), ("door", 22.4, 24.6), ("sofa", 24.6, 26.9), ("empty", 26.9, 28.3), ("twist", 28.3, 32.0)]
a = S.args
OUTDIR, F0, F1 = a[1], int(a[4]), int(a[5])
STEP = int(a[6]) if len(a) > 6 else 1
shot, T0, T1 = next(s for s in SHOTS if s[1] <= F0 / FPS + 1e-6 < s[2])
ANIM, DATA = [], []  # objects keyed every frame; (datablock, path) keyed every frame
empty, sphere, tube, lathe, box, mat, obj = S.empty, S.sphere, S.tube, S.lathe, S.box, S.mat, S.obj


def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t, a, b):
    x = cl((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def back(t, a, b, k=1.9):
    x = cl((t - a) / (b - a)) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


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
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = rot
        else:
            o.rotation_euler = rot
    if scale is not None:
        k = scale if not isinstance(scale, (int, float)) else (scale,) * 3
        o.scale = [max(1e-4, v) for v in k]


HIDE = (0, 0, -40)
CAM = {}


def cam(loc, target, lens=50, f=0.25, focus=None):
    o = CAM.get("o")
    if not o:
        o = CAM["o"] = track(S.camera(loc, target, lens, f, target))
        DATA.extend([(o.data, "lens"), (o.data, "dof.focus_distance"), (o.data, "dof.aperture_fstop")])
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.data.lens = lens
    o.data.dof.aperture_fstop = f
    o.data.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(loc)).length


# ---------------------------------------------------------------- materials
SKINA, SKINB, SKINC = mat("skinA", (0.72, 0.36, 0.2), 0.45, sss=0.25), mat("skinB", (0.6, 0.29, 0.15), 0.45, sss=0.25), mat("skinC", (0.82, 0.5, 0.34), 0.45, sss=0.25)
HAIR, GREY = mat("hair", (0.012, 0.009, 0.008), 0.5, sheen=0.2), mat("grey", (0.6, 0.58, 0.55), 0.6, sheen=0.3)
GREEN, YELLOW = mat("green", (0.02, 0.32, 0.1), 0.65, sheen=0.4), mat("yellow", (0.95, 0.52, 0.02), 0.65, sheen=0.4)
JEANS, DARK = mat("jeans", (0.035, 0.1, 0.3), 0.75, sheen=0.3), mat("dark", (0.02, 0.022, 0.03), 0.7, sheen=0.2)
SHOE, BROWN = mat("shoe", (0.12, 0.045, 0.02), 0.35, coat=0.4), mat("brownp", (0.2, 0.09, 0.04), 0.6)
CHECHIA = mat("chechia", (0.62, 0.012, 0.02), 0.8, sheen=0.6)
WALL, TRIM = mat("wall", (0.9, 0.88, 0.83), 0.85), mat("trim", (0.86, 0.66, 0.38), 0.7)
BLUE, STUD = mat("doorblue", (0.015, 0.16, 0.6), 0.4, coat=0.3), mat("stud", (0.02, 0.02, 0.025), 0.35, metal=0.6)
DOORG = mat("doorgreen", (0.02, 0.33, 0.24), 0.4, coat=0.3)
VOID, WOOD = mat("void", (0.012, 0.01, 0.012), 0.95), mat("wood", (0.4, 0.19, 0.07), 0.5, coat=0.2)
PINK, PAPER = mat("boug", (0.9, 0.04, 0.32), 0.6, sheen=0.3), mat("paper", (0.95, 0.95, 0.93), 0.6)
RUBBER, METAL = mat("tyre", (0.015, 0.015, 0.016), 0.7), mat("metal", (0.8, 0.8, 0.83), 0.2, metal=1)
SLIP = mat("slip", (0.95, 0.12, 0.3), 0.4, coat=0.4)
BROWNI = mat("irisb", (0.16, 0.06, 0.015), 0.15, coat=1)
S.IRIS = BROWNI


def picture(name):
    m = mat(name, (1, 1, 1), 0.55)
    nt = m.node_tree
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(HERE, name + ".png"))
    nt.links.new(tx.outputs[0], S.bsdf(m).inputs["Base Color"])
    return m


def plate(name, w, h, parent, loc=(0, 0, 0)):
    """picture facing +X"""
    o = obj(name, [(0, -w / 2, -h / 2), (0, w / 2, -h / 2), (0, w / 2, h / 2), (0, -w / 2, h / 2)], [(0, 1, 2, 3)], picture(name), parent, False)
    uv = o.data.uv_layers.new()
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = c
    o.location = loc
    return o


def sign(name):
    """origin = where the hand holds the stick"""
    g = track(empty("sign"))
    tube("stick", [(0, 0, -0.35), (0, 0, 0.5), (0, 0, 1.3)], 0.035, WOOD, g)
    box("board", (0, 0, 1.55), (0.05, 1.7, 0.85), WOOD, g, 0.02)
    plate(name, 1.66, 0.81, g, (0.03, 0, 1.55))
    return g


def slipper(parent=None):
    g = track(empty("slip", (0, 0, 0), parent))
    s = sphere("sole", (0, 0, 0), (0.36, 0.145, 0.045), SLIP, g)
    st = tube("strap", [(0.08, -0.14, 0.0), (0.1, 0, 0.15), (0.08, 0.14, 0.0)], 0.05, S.WHITE, g)
    return g


# ---------------------------------------------------------------- people (face +X, feet on z=0, about 3 high)
UP, LO, TH, SH = 0.5, 0.5, 0.6, 0.62


def capsule(length, r0, r1, m, parent):
    p = [(0.0, -r0)] + [(r0 * math.cos(q), r0 * math.sin(q)) for q in (-1.1, -0.55, 0)]
    p += [(lerp(r0, r1, k / 6), length * k / 6) for k in range(1, 7)] + [(r1 * math.cos(q), length + r1 * math.sin(q)) for q in (0.55, 1.1)] + [(0.0, length + r1)]
    o = lathe("limb", p, m, parent, 24)
    o.rotation_mode = "QUATERNION"
    return track(o)


def man(skin, shirt, trousers, hair="short", face="", belly=0.0, short_sleeves=True):
    H = {"root": track(empty("man"))}
    root = H["root"]
    hip = H["hip"] = track(empty("hip", (0, 0, 1.24), root))
    b = lathe("torso", [(0, -0.16), (0.24, -0.15), (0.35, -0.06), (0.39 + belly * 0.4, 0.14), (0.4 + belly * 0.5, 0.38), (0.39 + belly * 0.1, 0.66), (0.33, 0.86), (0.2, 0.98), (0.12, 1.0), (0, 1.0)], shirt, hip, 48)
    b.scale = (0.92, 1.16, 1)
    pz = lathe("seat", [(0, -0.2), (0.22, -0.19), (0.345, -0.08), (0.375 + belly * 0.2, 0.06), (0.0, 0.07)], trousers, hip, 48)
    pz.scale = (0.94, 1.18, 1)
    lathe("neck", [(0.13, 0.9), (0.12, 1.16)], skin, hip, 24)
    head = H["head"] = track(empty("head", (0, 0, 1.1), hip))
    sphere("skull", (0, 0, 0.44), (0.46, 0.43, 0.5), skin, head)
    sphere("jaw", (0.05, 0, 0.17), (0.37, 0.35, 0.27), skin, head)
    sphere("nose", (0.5, 0, 0.36), (0.15, 0.115, 0.12), skin, head)
    for s in (1, -1):
        sphere("ear", (-0.02, s * 0.44, 0.4), (0.08, 0.06, 0.13), skin, head)
    lid = mat("lid_" + skin.name, S.bsdf(skin).inputs["Base Color"].default_value[:3], 0.45)
    S.LID, f = lid, empty("face", (0.13, 0, 0.36), head)
    f.scale = (0.8,) * 3
    S.HANDLES.pop("eyes", None)
    for s in (1, -1):
        S.eye(f, s)
    H["eyes"] = S.HANDLES.pop("eyes")
    for e in H["eyes"]:
        track(*e)
    H["brows"] = []
    for s in (1, -1):
        g = track(empty("brow", (0.42, s * 0.19, 0.82), head))
        tube("browt", [(0.0, -s * 0.13, 0), (0.04, 0, 0.035), (-0.03, s * 0.15, 0)], 0.042, GREY if hair in ("grey", "scarf", "bald") else HAIR, g, [1.1, 1.2, 0.6])
        H["brows"].append((g, s))
    m = H["mouth"] = track(empty("mouth", (0.385, 0, 0.13), head))
    sphere("mo", (0, 0, 0), (0.06, 0.16, 0.1), S.MOUTH, m)
    sphere("tongue", (0.03, 0, -0.045), (0.045, 0.1, 0.045), S.TONGUE, m)
    if hair in ("short", "grey"):
        h = sphere("hair", (-0.07, 0, 0.55), (0.455, 0.455, 0.455), HAIR if hair == "short" else GREY, head)
        H["hair"] = track(h)
        if "chechia" in face:  # stays under the hat
            put(h, (-0.07, 0, 0.47), None, (0.45, 0.45, 0.42))
    if hair == "bald":
        for s in (1, -1):
            sphere("side", (-0.12, s * 0.38, 0.36), (0.22, 0.1, 0.16), GREY, head)
    if "chechia" in face:
        H["hat"] = track(empty("hat", (-0.07, 0, 0.93), head))
        lathe("ch", [(0.4, -0.08), (0.405, 0.05), (0.38, 0.22), (0.34, 0.27), (0, 0.29)], CHECHIA, H["hat"], 48)
        tube("tas", [(0, 0, 0.29), (-0.16, 0.1, 0.33), (-0.4, 0.2, 0.18), (-0.42, 0.2, -0.05)], 0.02, HAIR, H["hat"])
        sphere("tasb", (-0.42, 0.2, -0.12), (0.045, 0.045, 0.1), HAIR, H["hat"])
    if "mous" in face:
        for s in (1, -1):
            q = sphere("mous", (0.475, s * 0.105, 0.235), (0.07, 0.15, 0.06), HAIR if hair != "grey" and hair != "bald" else GREY, head)
            q.rotation_euler = (s * -0.22, 0, 0)
    if "beard" in face:
        sphere("beard", (0.07, 0, 0.1), (0.385, 0.375, 0.27), HAIR, head)
        put(m, (0.45, 0, 0.13))
    if hair == "scarf":
        purple = shirt
        v, fc, n, k = [], [], 48, 24
        for i in range(k + 1):  # a hood open at the front
            t_ = math.pi * (0.27 + 0.73 * i / k)
            for j in range(n):
                q = 2 * math.pi * j / n
                v.append((0.53 * math.cos(t_), 0.5 * math.sin(t_) * math.cos(q), 0.57 * math.sin(t_) * math.sin(q)))
        for i in range(k):
            for j in range(n):
                c, d = i * n + j, i * n + (j + 1) % n
                fc.append((c, d, d + n, c + n))
        o = obj("hood", v, fc, purple, head)
        o.location = (0.0, 0, 0.39)
        o.modifiers.new("s", "SOLIDIFY").thickness = 0.05
        c = lathe("cape", [(0.34, 1.2), (0.42, 1.05), (0.56, 0.8), (0.62, 0.62)], purple, hip, 48)
        c.scale = (0.85, 1.05, 1)
        for s in (1, -1):
            sphere("ring", (0.34, s * 0.42, 0.14), 0.05, S.GOLD, head)
        sphere("mole", (0.44, -0.2, 0.17), 0.028, HAIR, head)
        sk = lathe("skirt", [(0.0, 0.1), (0.42, 0.1), (0.5, -0.3), (0.62, -1.1), (0.6, -1.12)], purple, hip, 48)
    H["arms"], H["legs"] = [], []
    for s in (1, -1):
        u, l = capsule(UP, 0.135, 0.115, shirt, hip), capsule(LO, 0.1, 0.082, skin if short_sleeves else shirt, hip)
        hd = track(empty("hand", (0, 0, 0), hip))
        hd.rotation_mode = "QUATERNION"
        sphere("palm", (0, 0, 0.08), (0.075, 0.115, 0.135), skin, hd, 28, 18)
        sphere("thumb", (0.06, -s * 0.09, 0.07), (0.045, 0.045, 0.09), skin, hd, 16, 10)
        for i in range(4):
            sphere("finger", (0.02, -0.078 + i * 0.052, 0.2), (0.034, 0.031, 0.085), skin, hd, 16, 10)
        H["arms"].append((u, l, hd, s))
        th, shn = capsule(TH, 0.175, 0.135, trousers, root), capsule(SH, 0.135, 0.11, trousers, root)
        ft = track(empty("foot", (0, 0, 0), root))
        sphere("shoe", (0.1, 0, -0.01), (0.25, 0.125, 0.105), SHOE, ft, 32, 20)
        H["legs"].append((th, shn, ft, s))
    return H


def two_bone(p, q, l1, l2, pole):
    """middle joint between p and q, bent towards pole; returns (joint, reachable end)"""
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


def P(H, loc=(0, 0, 0), yaw=0.0, hip=(0, 0, 1.24), lean=(0, 0, 0), hands=None, feet=None, head=(0, 0, 0), brow=0.0, browup=0.0, lid=0.12, look=(0, 0),
      mouth=(1, 0.25), eye=1.0, scale=1.0, toes=(0, 0), wrist=None, arm=1.0):
    """pose. hands / feet = (left, right) targets in the person's own space (x ahead, y left, z up)"""
    put(H["root"], loc, (0, 0, yaw), scale)
    hv, hr = Vector(hip), Euler(lean)
    put(H["hip"], hv, hr)
    R = hr.to_matrix()
    Ri = R.transposed()
    hands = hands or (None, None)
    for (u, l, hd, s), tg in zip(H["arms"], hands):
        if tg is None:
            tg = (0.12, s * 0.62, 0.98 + hv.z - 1.24)
        q = Ri @ (Vector(tg) - hv)
        p = Vector((0, s * 0.42, 0.8))
        j, q = two_bone(p, q, UP * arm, LO * arm, (-0.7, s * 0.8, -0.5))
        put(u, p, zq(j - p), (1, 1, arm))
        put(l, j, zq(q - j), (1, 1, arm))
        put(hd, q, (zq(q - j) if wrist is None else wrist))
    feet = feet or ((0.02, 0.22, 0.1), (0.02, -0.22, 0.1))
    for (th, sh, ft, s), tg, to in zip(H["legs"], feet, toes):
        p = hv + R @ Vector((0, s * 0.2, -0.02))
        j, q = two_bone(p, Vector(tg), TH, SH, (1, s * 0.12, 0.1))
        put(th, p, zq(j - p))
        put(sh, j, zq(q - j))
        put(ft, q, (0, to, 0))
    put(H["head"], rot=head)
    for g, s in H["brows"]:
        put(g, (0.42, s * 0.19, 0.82 + 0.1 * browup), (s * brow * 0.6, 0, 0))
    put(H["mouth"], scale=(1, mouth[0], mouth[1]))
    for i, (e, g, l) in enumerate(H["eyes"]):
        sd = 1 if i == 0 else -1
        put(e, scale=eye)
        put(g, rot=(0, -(look[1] - 0.95 * max(0, min(lid, 0.6) - 0.18)), look[0] - sd * 0.2))  # half-closed eyes look down a bit, so the pupil stays visible
        put(l, rot=(0, -0.75 + lid * 2.1, 0))


def step(ph, stride=0.42, lift=0.22, width=0.2):
    """feet of a walk cycle (phase in radians)"""
    out, toes = [], []
    for s, o in ((1, 0), (-1, math.pi)):
        c = ph + o
        out.append((stride * math.cos(c), s * width, 0.1 + lift * max(0, math.sin(c))))
        toes.append(0.45 * max(0, math.sin(c - 0.6)))
    return dict(feet=out, toes=toes)


def creditor():
    return man(SKINA, GREEN, DARK, "short", "chechia mous", belly=0.12)


def friend():
    return man(SKINB, YELLOW, JEANS, "short", "beard")


def hmat():
    return man(SKINC, mat("purple", (0.3, 0.04, 0.42), 0.7, sheen=0.5), DARK, "scarf", "", belly=0.25, short_sleeves=False)


def talk(t, k=1.0):
    return (1.0 - 0.15 * math.sin(t * 17), 0.35 + 0.75 * k * abs(math.sin(t * 13) * math.sin(t * 5.3 + 1)))


# ---------------------------------------------------------------- the street (house front on x=0, camera on +X)
def street(door=BLUE, number="n9", night=False):
    Y0, Y1, TOP = -9, 11, 5.4
    DW, DH, W0, W1, WZ0, WZ1 = 0.82, 3.45, 2.1, 3.5, 1.95, 3.6
    for y0, y1, z0, z1 in ((Y0, -DW, 0, TOP), (-DW, DW, DH, TOP), (DW, W0, 0, TOP), (W0, W1, 0, WZ0), (W0, W1, WZ1, TOP), (W1, Y1, 0, TOP)):
        box("wall", (-0.25, (y0 + y1) / 2, (z0 + z1) / 2), (0.5, y1 - y0, z1 - z0), WALL, None, 0.004)
    box("inside", (-1.6, 1, 2.7), (0.1, 9, 6), VOID)
    box("roofline", (-0.2, 1, TOP + 0.08), (0.75, 20.2, 0.2), TRIM, None, 0.04)
    base = mat("base", (0.05, 0.25, 0.62) if number == "n9" else (0.8, 0.5, 0.2), 0.8)
    for y0, y1 in ((Y0, -DW - 0.3), (DW + 0.3, Y1)):
        box("plinth", (0.02, (y0 + y1) / 2, 0.28), (0.06, y1 - y0, 0.56), base, None, 0.01)
    for s in (1, -1):
        box("jamb", (0.04, s * (DW + 0.16), DH / 2 + 0.05), (0.2, 0.32, DH + 0.1), TRIM, None, 0.03)
    box("lintel", (0.04, 0, DH + 0.18), (0.22, 2.4, 0.36), TRIM, None, 0.03)
    h = {}
    d = h["door"] = track(empty("doorh", (-0.08, -DW, 0)))
    leaf = h["leaf"] = track(empty("leaf", (0, 0, 0), d))
    box("leafb", (0, DW, DH / 2), (0.12, DW * 2 - 0.03, DH - 0.03), door, leaf, 0.02)
    for i in range(7):
        for j in range(4):
            sphere("stud", (0.07, 0.24 + j * 0.38, 0.35 + i * 0.46), 0.045, STUD, leaf, 16, 10)
    for s in (0.55, 1.1):
        r = lathe("knock", [(0.1, -0.02), (0.13, 0), (0.1, 0.02), (0.075, 0), (0.1, -0.02)], S.GOLD, leaf, 32)
        r.location, r.rotation_euler = (0.1, s, 1.85), (0, math.pi / 2, 0)
    box("sill", (0.1, (W0 + W1) / 2, WZ0 - 0.06), (0.36, W1 - W0 + 0.3, 0.12), TRIM, None, 0.02)
    h["shutters"] = []
    for s, y in ((1, W0), (-1, W1)):
        g = track(empty("sh", (0.02, y, 0)))
        box("shb", (0.02, s * 0.34, (WZ0 + WZ1) / 2), (0.07, 0.68, WZ1 - WZ0), door, g, 0.015)
        for i in range(7):
            box("slat", (0.065, s * 0.34, WZ0 + 0.22 + i * 0.2), (0.03, 0.54, 0.07), door, g, 0.008)
        h["shutters"].append((g, s))
    plate(number, 0.42, 0.42, None, (0.02, 1.45, 2.75))
    pave, road = mat("pave", (0.62, 0.53, 0.42), 0.85), mat("road", (0.1, 0.1, 0.11), 0.9)
    box("sidewalk", (1.9, 1, -0.1), (4.2, 40, 0.2), pave, None, 0.03)
    for i in range(-14, 16):
        box("joint", (1.9, i * 1.1, 0.002), (4.1, 0.025, 0.006), TRIM, None, 0.001)
    box("roadb", (14, 1, -0.32), (20, 60, 0.2), road, None, 0.01)
    r = random.Random(4)
    v, f = [], []
    for _ in range(2600):  # bougainvillea hanging over the wall
        y = r.uniform(-6.2, -2.0)
        k = math.sin(math.pi * (y + 6.2) / 4.2)
        c = Vector((r.uniform(0.02, 0.5) * (0.4 + k), y, TOP + 0.35 - abs(r.gauss(0, 0.75)) * (0.35 + k)))
        t_, u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        q, b0 = r.uniform(0.06, 0.11), len(v)
        v += [tuple(c - t_ * q), tuple(c + u * q * 0.8), tuple(c + t_ * q), tuple(c - u * q * 0.8)]
        f.append((b0, b0 + 1, b0 + 2, b0 + 3))
    o = obj("boug", v, f, PINK, None, False)
    leafm = mat("leafg", (0.05, 0.3, 0.04), 0.6)
    o.data.materials.append(leafm)
    for i, pl in enumerate(o.data.polygons):
        pl.material_index = 1 if i % 3 == 0 else 0
    clay = mat("clay", (0.65, 0.22, 0.08), 0.8)
    for y in (-1.75, 5.0):
        p = lathe("pot", [(0, 0), (0.26, 0), (0.36, 0.5), (0.4, 0.5), (0.4, 0.6), (0.33, 0.6), (0.3, 0.5), (0, 0.5)], clay, None, 32)
        p.location = (0.55, y, 0)
        for i in range(26):
            an, el = r.uniform(0, 6.28), r.uniform(0.5, 1.4)
            q = sphere("lf", (0.55 + 0.3 * math.cos(an) * math.cos(el), y + 0.3 * math.sin(an) * math.cos(el), 0.62 + 0.55 * math.sin(el)), (0.3, 0.06, 0.02), leafm, None, 12, 8)
            q.rotation_euler = (0, -el, an)
    if night:
        w = bpy.data.worlds.new("n")
        S.scene.world = w
        w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value, bg.inputs[1].default_value = (0.05, 0.09, 0.3, 1), 0.55
        for name, e, col, loc, tgt, size in (("moon", 900, (0.55, 0.7, 1), (9, -6, 9), (0, 0, 1.5), 3), ("lamp", 260, (1, 0.62, 0.25), (1.6, 4.4, 4.6), (1.0, 3.2, 0), 0.4)):
            d_ = bpy.data.lights.new(name, "AREA")
            d_.energy, d_.color, d_.size = e, col, size
            o = bpy.data.objects.new(name, d_)
            S.COL.objects.link(o)
            o.location = loc
            o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sphere("bulb", (1.6, 4.4, 4.7), 0.13, mat("glow", (1, 0.7, 0.3), 0.3, emit=9))
        tube("larm", [(0, 4.4, 4.9), (0.9, 4.4, 5.1), (1.6, 4.4, 4.85)], 0.04, STUD)
    else:
        S.world()
        S.sun()
    return h


def chair(loc, yaw):
    g = track(empty("chair", loc))
    g.rotation_euler = (0, 0, yaw)
    pl = mat("plastic", (0.75, 0.03, 0.03), 0.35, coat=0.3)
    box("seat", (0, 0, 0.78), (0.78, 0.78, 0.07), pl, g, 0.03)
    box("backr", (-0.38, 0, 1.4), (0.06, 0.76, 0.75), pl, g, 0.03)
    for x in (-0.33, 0.33):
        for y in (-0.33, 0.33):
            box("lg", (x, y, 0.39), (0.07, 0.07, 0.78), pl, g, 0.015)
        box("post", (-0.38, x, 1.1), (0.06, 0.07, 0.7), pl, g, 0.015)
    return g


SIT = dict(hip=(0, 0, 1.02), feet=((0.62, 0.24, 0.1), (0.62, -0.24, 0.1)))


# ---------------------------------------------------------------- soft smoke (same as a001)
def smoke_mat(name="smoke", col=(0.86, 0.86, 0.89), glow=(0.9, 0.92, 1, 1), k=0.2):
    """soft, see-through edges + noise, so the balls melt into one cloud"""
    m = mat(name, col, 1.0)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    lw, no, ma, ramp, tr, mx = (N.new("ShaderNode" + k) for k in ("LayerWeight", "TexNoise", "Math", "MapRange", "BsdfTransparent", "MixShader"))
    lw.inputs[0].default_value = 0.5
    S.bsdf(m).inputs["Emission Color"].default_value, S.bsdf(m).inputs["Emission Strength"].default_value = glow, k  # light goes through smoke
    tc = N.new("ShaderNodeNewGeometry")
    L.new(tc.outputs["Position"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.6, 4
    ma.operation, ma.inputs[1].default_value = "MULTIPLY_ADD", 0.75
    L.new(no.outputs[0], ma.inputs[0])
    L.new(lw.outputs["Facing"], ma.inputs[2])
    ramp.inputs[1].default_value, ramp.inputs[2].default_value, ramp.inputs[3].default_value, ramp.inputs[4].default_value = 0.3, 0.95, 0.12, 1.0
    L.new(ma.outputs[0], ramp.inputs[0])
    L.new(ramp.outputs[0], mx.inputs[0])
    L.new(S.bsdf(m).outputs[0], mx.inputs[1])
    L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return m


def puffs(n, m, seed=0):
    tex = bpy.data.textures.get("lump") or bpy.data.textures.new("lump", "CLOUDS")
    tex.noise_scale = 0.55
    out = []
    for i in range(n):
        o = track(sphere("puff", (0, 0, -5), 1, m, None, 28, 20))
        d = o.modifiers.new("d", "DISPLACE")  # lumpy, not a ball
        d.texture, d.strength, d.mid_level = tex, 0.75, 0.5
        o.rotation_euler = (i * 1.3, i * 2.1, i * 0.7)
        out.append((o, random.Random(seed * 1000 + i)))
    return out


# ---------------------------------------------------------------- shots
def shot_loan():
    """he takes the money, vanishes; the lender waits so long that his beard reaches the floor"""
    h = street()
    A, B = creditor(), friend()
    cash = [track(box("note", HIDE, (0.36, 0.17, 0.012), mat("cash", (0.12, 0.5, 0.2), 0.6), None, 0.003)) for _ in range(5)]
    beard = track(empty("bg", (0.33, 0, 0.14), A["head"]))
    lathe("long", [(0, 0.06), (0.24, 0.02), (0.3, -0.12), (0.27, -0.45), (0.17, -0.8), (0.0, -1.0)], HAIR, beard, 40)
    web = track(empty("cob", (0, 0, 0)))
    sun = bpy.data.objects["sun"]
    track(sun)
    spider = track(sphere("spider", HIDE, 0.07, HAIR))
    thread = track(sphere("thread", HIDE, 1, PAPER, None, 8, 6))

    def pose(t):
        give = ease(t, 0.0, 0.3)
        run = cl((t - 0.72) / 0.5)
        wait = ease(t, 1.05, 2.3)
        grab = Vector((0.62, 0, 1.75))
        hug = bump(t, 0.35, 0.75)
        ba = math.sin(t * 24) * 0.1
        P(A, (2.0, -0.95, 0), lerp(1.2, 0.32, ease(t, 0.8, 1.1)), hands=((0.72, 0.2, 1.7), None) if t < 0.72 else ((0.45, 0.35, 1.7 - 0.7 * wait), None),
          brow=-0.2 + 0.9 * wait, lid=0.12 + 0.35 * wait, mouth=(1.2, 0.5) if t < 0.9 else (0.7, 0.12), head=(0, 0.05 + 0.1 * wait, 0.25 * math.sin(t * 9) * bump(t, 0.9, 1.7)), look=(0.25 * (1 - wait), 0))
        k = run * run
        w = step(t * 34, 0.6, 0.35) if run > 0 else {}
        P(B, (2.0, 0.75 + 12 * k, 0), lerp(-1.75, 1.57, ease(t, 0.62, 0.78)), hip=(0, 0, 1.24 + 0.08 * abs(math.sin(t * 34)) * (run > 0)), lean=(0, 0.5 * (run > 0) - 0.15 * bump(t, 0.6, 0.75), 0),
          hands=(((0.55, 0.3, 1.8), (0.55, -0.12, 1.75))), brow=0.0, browup=0.6, lid=0.0, eye=1.12, mouth=(1.35, 0.9), look=(0, -0.1), **w)
        for i, c in enumerate(cash):
            q = Vector((2.0, -0.1 - 0.02 * i, 1.72 + 0.03 * i)) if t < 0.72 else Vector((2.0, 1.4 + 12 * k, 1.85 + 0.03 * i))
            if i > 2 and t > 0.72:  # two notes fly away
                q = Vector((2.3 + 0.4 * i * (t - 0.7), 0.6 + 2.2 * (t - 0.7), 2.0 + math.sin((t - 0.7) * 5) * 0.5 - (t - 0.7) * 0.8))
            put(c, q if q.z > 0.02 else HIDE, (0.3 * i + t * (3 if i > 2 else 0), 0.2, 0.2 * i))
        put(beard, scale=(0.3 + 0.7 * min(1, wait * 3), 0.3 + 0.7 * min(1, wait * 3) + 0.35 * wait, 0.02 + 2.28 * wait))
        ang = lerp(0, 25.0, ease(t, 1.05, 2.35))  # days fly by
        put(sun, rot=(Vector((-0.8, 0.75 * math.cos(ang) - 0.3 * math.sin(ang), -0.8)).to_track_quat("-Z", "Y").to_euler()))
        sun.data.energy = 4.2 * (0.42 + 0.58 * (0.5 + 0.5 * math.cos(ang)))
        dz = lerp(5.5, 3.45, ease(t, 1.7, 2.3))
        put(spider, (2.0 + 0.45, -0.35, dz) if t > 1.6 else HIDE)
        put(thread, (2.0 + 0.45, -0.35, (dz + 6) / 2) if t > 1.6 else HIDE, None, (0.006, 0.006, (6 - dz) / 2))
        z = ease(t, 0.95, 1.5)
        cam(vlerp((12.6, -0.1, 2.5), (10.2, -0.9, 2.3), z), vlerp((1.5, -0.05, 1.85), (1.6, -0.85, 1.75), z), 44, 0.3, (2.2, -0.6, 2))
    DATA.append((sun.data, "energy"))
    return pose


def shot_slipper():
    """'it's fine' … a slipper in the face"""
    street()
    A = creditor()
    sl = slipper()
    stars = [track(sphere("st", HIDE, 0.07, mat("star", (1, 0.75, 0.05), 0.3, emit=1.2), None, 5, 3)) for _ in range(6)]
    HIT = 1.96

    def pose(t):
        no = ease(t, 0.1, 0.35)
        h = cl((t - HIT) / 0.09)
        rec = ease(t, HIT, HIT + 0.08) * (1 - ease(t, HIT + 0.35, HIT + 0.7))
        sh = 0.13 * math.sin(t * 9) * (1 - h)
        shrug = 0.5 + 0.5 * math.sin(t * 5)
        P(A, (2.0, 0, 0), 0.12, lean=(-0.55 * rec, -0.25 * rec, 0), hands=((0.62, 0.62, 1.95 + 0.12 * shrug), (0.62, -0.62, 1.95 + 0.12 * shrug)) if h == 0 else ((0.2, 0.9, 1.5 + rec * 0.8), (0.2, -0.9, 1.5 + rec * 0.8)),
          head=(0.5 * rec + 0.4 * sh, -0.12 * no - 0.2 * rec, sh * 1.6 + 0.9 * rec), browup=0.8 * no * (1 - h), brow=-0.5 if h == 0 else 0.6, lid=0.36 if h == 0 else (0.95 if t < HIT + 0.3 else 0.05), eye=1 if t < HIT + 0.3 else 1.22,
          mouth=talk(t, 0.8) if t < 1.2 else ((1.25, 0.25) if h == 0 else (0.7, 1.3)), look=(0, 0.1) if t < HIT + 0.3 else (0.5, 0.0))
        put(A["hat"], (-0.07 - 0.5 * rec, 0.75 * rec, 0.93 + 0.7 * bump(t, HIT, HIT + 0.55)), (-1.2 * rec, 0, 0))
        face = Vector((2.62, 0.12, 2.75))
        k = (t - (HIT - 0.3)) / 0.3
        if k < 0:
            put(sl, HIDE)
        elif k < 1:
            put(sl, vlerp((9.0, -3.4, 3.4), face, k) + Vector((0, 0, 0.5 * math.sin(k * math.pi))), (t * 20, 0, t * 26))
        elif t < HIT + 0.22:
            put(sl, face + Vector((0.02, 0.1 * rec, 0)), (0.2, 1.5, 0.3))
        else:
            q = t - HIT - 0.22
            put(sl, face + Vector((0.4 * q, 0.5 * q, -4.5 * q * q)), (0.2 + 3 * q, 1.5, 0.3))
        for i, s in enumerate(stars):
            if t < HIT + 0.1:
                put(s, HIDE)
                continue
            an = t * 7 + i * 1.047
            put(s, (2.0 + 0.72 * math.cos(an), 0.72 * math.sin(an), 3.8), (t * 4, i, 0), 0.085)
        z = ease(t, 0, 1.8)
        k = bump(t, HIT, HIT + 0.16) * 0.12
        cam((lerp(9.4, 7.9, z), 0.1, 2.75 + k), (2.0, 0.05, 2.35 + k), 50, 0.3, (2.45, 0, 2.7))
    return pose


def shot_chair():
    """door: sign. window: sign. every single time"""
    h = street()
    A, B = creditor(), friend()
    sg = sign("flousi")
    CH = Vector((1.75, 1.75, 0))
    chair(CH, 0.0)
    ch = ANIM[-1]

    def pose(t):
        sit = ease(t, 0.75, 1.0)
        walk = cl(t / 0.75)
        # door opens 2.0-2.9, window 3.35-4.1, door again 4.6
        d1, w1, d2 = ease(t, 2.05, 2.25) - ease(t, 2.95, 3.1), ease(t, 3.4, 3.55) - ease(t, 4.15, 4.28), ease(t, 4.7, 5.3) * 0.28
        up1, up2, up3 = back(t, 2.35, 2.55) - ease(t, 3.0, 3.2), back(t, 3.62, 3.8) - ease(t, 4.25, 4.4), back(t, 4.95, 5.12)
        up = max(up1, up2, up3)
        p = vlerp(CH + Vector((0, 6.5, 0)), CH, walk)
        st = step(t * 17) if sit < 0.5 else {}
        base = dict(SIT) if sit >= 0.5 else {}
        base.update(st)
        yaw = lerp(-1.57, 0.0, ease(t, 0.65, 0.95))
        tw = 0.65 * (d1 + d2) - 0.75 * w1  # turns to the door (his right is -y) or up to the window
        hand = Vector((0.55, -0.5, 1.5)) + Vector((-0.1, -0.22, 0.55)) * up
        drop = -0.0
        if sit >= 0.5:
            base["hip"] = (0, 0, 1.02 + 0.06 * bump(t, 0.8, 1.1))
        P(A, p, yaw, hands=((0.4, 0.4, 1.35), tuple(hand)) if sit >= 0.5 else ((0.3, 0.55, 1.6), (0.35, -0.5, 1.5)), head=(0, -0.25 * w1, -tw * 1.1), brow=0.75 * up, lid=0.4 - 0.1 * up, mouth=(0.8, 0.15) if t < 4.1 else talk(t, 1.0),
          look=(-0.35 * (d1 + d2) + 0.3 * w1, 0.2 * w1), **base)
        put(ch, (CH + Vector((0.0, 0, 0))) if sit >= 0.5 else p + Vector((-0.1, 0.45, 0.75)), (0, 0, yaw) if sit < 0.5 else (0, 0, 0))
        w = p + Matrix.Rotation(yaw, 3, "Z") @ hand
        if sit < 0.5:
            w = p + Vector((0.4, -0.2, 1.4))
        put(sg, w, (0.05 * math.sin(t * 22) * up + (1 - up) * 0.9 * (-1 + 2 * (ease(t, 3.0, 3.25) - ease(t, 4.3, 4.6))), 0, 0))
        shock = max(ease(t, 2.5, 2.6) * (1 - ease(t, 3.2, 3.3)), ease(t, 3.75, 3.85))
        if t < 3.2:
            out = ease(t, 2.15, 2.4) - ease(t, 2.8, 2.98)
            P(B, (-0.75 + 1.0 * out, -0.05, 0), 0.25, hands=((0.35, 0.6, 1.2), (0.35, -0.6, 1.2)) if shock < 0.5 else ((0.45, 0.45, 2.4), (0.45, -0.45, 2.4)), head=(0, 0, 0.5 * shock), lid=0.0 if shock > 0.5 else 0.25, eye=1 + 0.25 * shock, browup=shock,
              mouth=(0.9, 0.2 + 1.2 * shock), look=(0.35 * shock, 0), **(step(t * 14, 0.25) if out < 0.99 else {}))
        elif t < 4.5:
            out = ease(t, 3.5, 3.65) - ease(t, 4.0, 4.18)
            s2 = ease(t, 3.78, 3.86)
            P(B, (-1.0 + 0.62 * out, 2.8, 0.75), 0.1, hands=((0.5, 0.5, 1.45), (0.5, -0.5, 1.45)), lean=(0, 0.25 * out, 0), head=(0, 0.35 * s2, -0.35 * s2), lid=0.0 if s2 > 0.5 else 0.3, eye=1 + 0.25 * s2, browup=s2, mouth=(0.9, 0.2 + 1.2 * s2), look=(-0.2 * s2, -0.35 * s2))
        else:
            P(B, (-0.85, 0.32, 0), 0.0, hands=((0.45, 0.35, 1.7), (0.45, -0.3, 1.9)), lean=(-0.12, 0.1, 0), lid=0.0, eye=1.15, browup=0.8, mouth=(0.6, 0.2), look=(0.3, 0))
        put(h["door"], rot=(0, 0, -1.75 * d1 - 1.4 * d2))
        for g, s in h["shutters"]:
            put(g, rot=(0, 0, -s * 2.5 * w1))
        z = ease(t, 1.0, 2.0)
        cam((12.6 - 0.9 * z, 1.05, 2.6), (0.8, 1.05, 2.0), 42, 0.35, (1.9, 1.4, 1.8))
    return pose


def room(wall, floor, w=16, d=9, h=6.2):
    box("rf", (0, 0, -0.1), (d * 2, w, 0.2), floor, None, 0.01)
    box("rb", (-d / 2, 0, h / 2), (0.3, w, h), wall, None, 0.01)
    for s in (1, -1):
        box("rs", (0, s * w / 2, h / 2), (d * 2, 0.3, h), wall, None, 0.01)


def area(name, loc, tgt, e, size, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = e, size, col
    o = bpy.data.objects.new(name, d)
    S.COL.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def ambient(col, k):
    w = bpy.data.worlds.new("amb")
    S.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*col, 1), k


def megaphone():
    """points along +X, origin = handle"""
    g = track(empty("mega"))
    wh, rd = mat("mw", (0.93, 0.93, 0.93), 0.3, coat=0.5), mat("mr", (0.85, 0.02, 0.03), 0.3, coat=0.5)
    b = lathe("horn", [(0.0, -0.35), (0.1, -0.35), (0.12, -0.1), (0.15, 0.1), (0.3, 0.55), (0.42, 0.72), (0.45, 0.74), (0.4, 0.7), (0.26, 0.5), (0.0, 0.1)], wh, g, 48)
    b.rotation_euler, b.location = (0, math.pi / 2, 0), (0, 0, 0.24)
    c = lathe("rim", [(0.415, 0.68), (0.47, 0.72), (0.46, 0.78), (0.42, 0.75)], rd, g, 48)
    c.rotation_euler, c.location = (0, math.pi / 2, 0), (0, 0, 0.24)
    box("handle", (0, 0, 0.02), (0.09, 0.08, 0.3), rd, g, 0.02)
    return g


def shot_office():
    ambient((0.75, 0.86, 1.0), 0.34)
    wallm, fl = mat("ow", (0.72, 0.78, 0.84), 0.8), mat("of", (0.22, 0.27, 0.36), 0.8)
    room(wallm, fl, 17)
    glass = mat("gl", (0.5, 0.78, 1.0), 0.3, emit=1.1)
    for y in (-5.2, -1.75, 1.75, 5.2):
        box("win", (-4.32, y, 3.6), (0.1, 2.7, 2.6), glass, None, 0.02)
        box("wf", (-4.27, y, 3.6), (0.08, 0.1, 2.6), PAPER, None, 0.01)
    area("top", (3.5, -2.5, 7.5), (0, 0, 1), 620, 5, (1, 0.96, 0.9))
    area("key", (8, 4, 5), (0, 0, 1.5), 380, 3, (1, 0.93, 0.85))
    desk, scr = mat("desk", (0.85, 0.82, 0.76), 0.5), mat("scr", (0.03, 0.035, 0.045), 0.3, coat=0.4)

    def station(x, y):
        box("dt", (x + 0.85, y, 1.42), (1.1, 1.9, 0.08), desk, None, 0.02)
        for s in (1, -1):
            box("dl", (x + 0.85, y + s * 0.88, 0.7), (0.95, 0.06, 1.4), desk, None, 0.01)

    B, A = friend(), creditor()
    station(0.0, -1.35)
    lap = box("lap", (1.02, -1.35, 1.73), (0.05, 0.9, 0.56), scr, None, 0.02)
    team = []
    cols = [(0.6, 0.06, 0.08), (0.05, 0.3, 0.6), (0.45, 0.2, 0.55), (0.8, 0.8, 0.78), (0.1, 0.4, 0.35)]
    for i, (x, y) in enumerate(((-2.4, -3.6), (-2.4, -0.4), (-2.4, 2.4), (-0.2, 4.2))):
        station(x, y)
        team.append((man([SKINC, SKINA, SKINB, SKINC][i], mat(f"sh{i}", cols[i], 0.7, sheen=0.3), DARK, ["short", "grey", "short", "short"][i], ["mous", "", "beard", ""][i]), Vector((x - 0.15, y, 0))))
        box("lp", (x + 0.98, y - 0.25, 1.7), (0.05, 0.75, 0.5), scr, None, 0.02)
    boss = man(SKINC, mat("suit", (0.05, 0.06, 0.12), 0.6), DARK, "bald", "mous", belly=0.35, short_sleeves=False)
    wig = track(empty("wig", (0, 0, 0)))
    sphere("w1", (0, 0, 0), (0.47, 0.46, 0.34), mat("wigm", (0.25, 0.1, 0.03), 0.6, sheen=0.4), wig)
    sphere("w2", (0.3, 0.1, 0.12), (0.24, 0.3, 0.13), bpy.data.materials["wigm"], wig)
    mg = megaphone()
    r = random.Random(2)
    papers = [(track(box("pp", HIDE, (0.42, 0.3, 0.006), PAPER, None, 0.001)), r.uniform(-1.6, 2.2), r.uniform(-3.4, 3.6), r.uniform(0, 6)) for _ in range(46)]
    rings = [track(lathe("ring", [(0.96, -0.02), (1.0, 0.0), (0.96, 0.02), (0.92, 0), (0.96, -0.02)], mat("rg", (1, 0.9, 0.4), 0.4, emit=1.5), None, 64)) for _ in range(5)]
    BLAST = 3.42

    def pose(t):
        bl = ease(t, BLAST, BLAST + 0.1) * (1 - ease(t, 4.68, 4.9))
        jit = math.sin(t * 75) * 0.03 * bl
        after = ease(t, 4.7, 4.9)
        P(B, (0, -1.35 - 0.0 * bl, 0), 0.0, lean=(0.5 * bl, 0, 0), hands=((0.75, 0.3, 1.52), (0.75, -0.3, 1.52)) if bl < 0.3 else ((0.35, 0.75, 2.6), (0.45, -0.95, 1.9)), head=(0.45 * bl + jit * 2, 0.12 * (1 - bl), 0.0 - 0.35 * bl),
          lid=0.45 if t < 1.7 else (0.0 if bl < 0.3 else 0.9), eye=1 + 0.2 * after, browup=0.7 * after + 0.6 * bl, mouth=(1.0, 0.15) if t < BLAST else (0.7 + 0.6 * bl, 0.6 + 0.8 * bl), look=(0.0, -0.35) if t < 2.2 else (0.4, 0.05), **SIT)
        put(B["hair"], (-0.07 , -0.22 * bl, 0.55 + 0.05 * bl), (0.45 * bl, 0, 0), (0.455, 0.455 * (1 + 0.35 * bl), 0.455))
        x = lerp(6.8, 1.62, ease(t, 0.55, 1.75))
        moving = 0.55 < t < 1.75
        rs = ease(t, 2.1, 2.6)
        inh = bump(t, 2.75, 3.42)
        hy = Vector((0.62, 0.05, 2.28 - 0.05))
        P(A, (0.35, x + 0.1 * bl, 0), -1.57, hip=(0, 0, 1.24 + 0.05 * inh), lean=(0, -0.22 * inh + 0.2 * bl, 0), hands=((0.55, 0.32, lerp(1.4, 2.1, rs)), tuple(vlerp((0.4, -0.4, 1.3), hy, rs))), head=(jit, -0.15 * inh, 0.35 * (1 - rs)), brow=0.8 * rs, lid=0.25 if bl < 0.3 else 0.55,
          mouth=(0.8, 0.2) if bl < 0.3 else (1.25, 1.5), **(step(t * 13, 0.38) if moving else {}))
        hw = Vector((0.35, x + 0.1 * bl, 0)) + Matrix.Rotation(-1.57, 3, "Z") @ vlerp((0.4, -0.4, 1.3), hy, rs)
        put(mg, hw + Vector((0, -0.05, jit)), (0, 0.6 * (1 - rs), -1.57), 1 + 0.12 * bl)
        for i, q in enumerate(rings):
            k = ((t - BLAST) * 2.6 - i * 0.42)
            k = k % 2.1 if k > 0 else -1
            put(q, Vector((0.35, hw.y - 0.8 - 2.4 * k, 2.5)) if 0 < k < 1 and bl > 0.5 else HIDE, (math.pi / 2, 0, 0), 0.42 + 1.0 * max(0, k))
        for i, (m, p) in enumerate(team):
            d = ease(t, BLAST + 0.03 * i, BLAST + 0.15 + 0.03 * i)
            duck = d * (1 - 0.35 * after)
            P(m, p, 0, lean=(0.2 * duck, 0.25 * duck, 0), hands=((0.7, 0.3, 1.52), (0.7, -0.3, 1.52)) if d < 0.4 else ((0.1, 0.56, 2.45 - 0.1 * duck), (0.1, -0.56, 2.45 - 0.1 * duck)), head=(0.15 * duck, 0.1, 0.4 * ease(t, 1.2, 2.0) * (1 - d) + jit), lid=0.35 if d < 0.4 else 0.85 * (1 - after), eye=1 + 0.2 * after, browup=d, mouth=(1, 0.15 + 1.0 * d), look=(0.3, 0), **SIT)
        bp = Vector((-2.9, 1.0, 0))
        P(boss, bp, 0.35, hands=((0.35, 0.6, 1.25), (0.35, -0.6, 1.25)) if t < BLAST + 0.5 else ((0.15, 0.5, 2.7), (0.15, -0.5, 2.7)), brow=0.5 if t < BLAST else -0.4, browup=1.0 * ease(t, BLAST, BLAST + 0.1), lid=0.3 if t < BLAST else 0.0, eye=1 + 0.25 * ease(t, BLAST, BLAST + 0.2), mouth=(0.8, 0.12 + 1.1 * ease(t, BLAST + 0.1, BLAST + 0.3)), look=(0.2, 0) if t < BLAST + 0.4 else (0, 0.4), scale=1.08)
        top = bp + Vector((-0.02, 0, (1.24 + 1.1 + 0.74) * 1.08))
        q = max(0, t - BLAST - 0.08)
        put(wig, top + Vector((1.2 * q, -2.6 * q, 3.2 * q - 2.6 * q * q)), (q * 5, 0, 0.35 + q * 4), 1.08)
        for o, px, py, ph in papers:
            q = t - BLAST - 0.03 * ph
            rest = Vector((px, py, 1.5)) if ph < 2 else HIDE
            if q < 0:
                put(o, rest, (0, 0, ph))
                continue
            up = 3.4 * (1 - math.exp(-3 * q))
            put(o, (px + 0.6 * math.sin(ph * 3 + q * 3) + q * 1.1, py - 1.7 * q + 0.4 * math.sin(q * 5 + ph), max(0.05, 1.4 + up - 0.85 * q * q)), (q * 5 + ph, q * 4 * math.sin(ph), ph + q * 3))
        z = ease(t, 1.9, 3.2)
        k = 0.05 * bl
        cam((lerp(11.6, 9.4, z), 0.5 + k * math.sin(t * 80), 3.2 + k * math.cos(t * 70)), (0, lerp(0.15, 0.1, z), lerp(1.95, 2.2, z)), 42, 0.35, (0.6, -0.6, 2.2))
    return pose


def shot_dinner():
    ambient((1.0, 0.82, 0.6), 0.45)
    room(mat("dw", (0.75, 0.42, 0.24), 0.8), mat("df", (0.42, 0.13, 0.08), 0.6), 15)
    tile = mat("tile", (0.02, 0.33, 0.42), 0.3, coat=0.5)
    box("dado", (-4.3, 0, 1.1), (0.08, 15, 2.2), tile, None, 0.01)
    for i in range(-9, 10):
        q = box("dia", (-4.24, i * 0.8, 1.35), (0.03, 0.38, 0.38), PAPER, None, 0.01)
        q.rotation_euler = (math.pi / 4, 0, 0)
    fr = box("frame", (-4.25, -2.6, 4.0), (0.1, 1.6, 1.2), S.GOLD, None, 0.05)
    box("pic", (-4.19, -2.6, 4.0), (0.03, 1.3, 0.9), tile, None, 0.01)
    area("lamp", (0.8, 0, 5.4), (0.6, 0, 1), 420, 1.2, (1, 0.8, 0.55))
    area("key", (8, -5, 5), (0, 0, 2), 480, 3, (1, 0.9, 0.78))
    tube("cord", [(0.4, 0, 6.2), (0.4, 0, 5.6), (0.4, 0, 5.1)], 0.02, STUD)
    l = lathe("shade", [(0.1, 0.45), (0.2, 0.42), (0.75, 0.0), (0.72, 0.0), (0.18, 0.38)], S.GOLD, None, 48)
    l.location = (0.4, 0, 4.75)
    cloth = mat("cloth", (0.93, 0.9, 0.84), 0.8, sheen=0.3)
    box("tab", (1.0, -0.3, 1.42), (1.7, 5.6, 0.1), cloth, None, 0.04)
    box("tabf", (1.84, -0.3, 1.0), (0.04, 5.6, 0.85), cloth, None, 0.01)
    red = mat("rd", (0.65, 0.03, 0.03), 0.8)
    for i in range(14):
        box("strp", (1.87, -2.95 + i * 0.41, 0.72), (0.02, 0.14, 0.18), red, None, 0.005)
    grain, sauce, meat = mat("grain", (0.9, 0.6, 0.18), 0.9), mat("pump", (0.95, 0.35, 0.03), 0.5), mat("meat", (0.3, 0.1, 0.04), 0.5)
    b = lathe("bowl", [(0.0, 0), (0.3, 0.0), (0.72, 0.22), (0.76, 0.24), (0.7, 0.24), (0.0, 0.1)], tile, None, 48)
    b.location = (1.15, -0.3, 1.47)
    sphere("cous", (1.15, -0.3, 1.66), (0.66, 0.66, 0.36), grain)
    r = random.Random(3)
    for i in range(9):
        an = i * 0.7
        sphere("veg", (1.15 + 0.35 * math.cos(an), -0.3 + 0.35 * math.sin(an), 1.93), (0.11, 0.11, 0.09), sauce if i % 2 else meat, None, 20, 12)
    for y in (-2.1, 1.5):
        p = lathe("plate", [(0, 0), (0.25, 0.0), (0.4, 0.07), (0, 0.03)], PAPER, None, 40)
        p.location = (1.25, y, 1.47)
        sphere("pc", (1.25, y, 1.5), (0.22, 0.22, 0.09), grain, None, 24, 14)
    A, M, D, B = creditor(), hmat(), man(SKINC, mat("jeb", (0.8, 0.76, 0.66), 0.8, sheen=0.3), BROWN, "bald", "mous", belly=0.3, short_sleeves=False), friend()
    sl = slipper()
    spoon = track(empty("spoon"))
    tube("sp", [(0, 0, 0), (0.18, 0, 0.03), (0.36, 0, 0.0)], 0.02, METAL, spoon)
    sphere("spb", (0.42, 0, 0.0), (0.09, 0.065, 0.03), METAL, spoon, 20, 12)

    def pose(t):
        tell = ease(t, 2.6, 2.8)
        turn = ease(t, 2.95, 3.55)  # she slowly turns towards him
        enter = ease(t, 0.9, 1.9)
        see = ease(t, 1.95, 2.1)
        g = math.sin(t * 8)
        ph = (-0.15, -0.3, 0)
        P(A, ph, 0.0, hands=((0.62, 0.62 + 0.15 * g * tell, 1.95 + 0.25 * g * tell), (0.62, -0.42, 1.85 + 0.12 * math.sin(t * 6))), head=(0.06 * g, 0.05 * math.sin(t * 7), 0.75 * bump(t, 1.4, 2.4) - 0.55 * tell * (1 - turn)), lid=0.2, browup=0.6 * tell, brow=-0.3 * tell,
          mouth=talk(t, 1.0) if tell > 0.3 else (0.9, 0.2 + 0.6 * abs(math.sin(t * 9))), look=(0.35 * bump(t, 1.4, 2.4) - 0.3 * tell, 0), **SIT)
        put(spoon, Vector(ph) + Vector((0.66, -0.42, 1.93 + 0.12 * math.sin(t * 6))), (0, -0.3, 2.6))
        mp = Vector((-0.1, -2.1, 0))
        rise = ease(t, 3.55, 3.85)
        hnd = Vector((0.3, 0.55, 1.5)) + Vector((-0.05, 0.12, 1.35)) * rise
        P(M, mp, 0.0, hands=(tuple(hnd), (0.6, -0.35, 1.6)), head=(0, 0.08, 0.35 * tell * (1 - turn) + 1.15 * turn), brow=0.2 + 0.9 * turn, lid=0.25 + 0.2 * turn, mouth=(0.7 , 0.15 + 0.6 * bump(t, 2.8, 3.2)), look=(0.25 * turn, 0), **SIT)
        put(sl, mp + hnd + Vector((0.1, 0.05, 0.22)) if rise > 0.02 else mp + Vector((0.4, 0.45, 1.2)), (0, -1.35, 0.4), 1.25)
        P(D, (-0.1, 1.5, 0), 0.0, hands=((0.55, 0.35, 1.6), (0.6, -0.3, 1.6)), head=(0, 0.05, -0.35 * tell * (1 - turn) + 0.9 * turn), brow=0.7 * turn, lid=0.3, mouth=(0.8, 0.15 + 0.4 * (t < 2) * abs(math.sin(t * 8))), look=(0.3 * turn, 0), **SIT)
        y = lerp(6.6, 2.75, enter)
        sweat = see * 0.02 * math.sin(t * 60)
        P(B, (2.3, y, 0), -2.2, hands=((0.35, 0.5, 1.3), (0.35, -0.5, 1.3)) if see < 0.4 else ((0.42, 0.28, 2.25), (0.42, -0.28, 2.25)), lean=(0, -0.12 * see, 0), head=(sweat, 0, 0.25), lid=0.25 * (1 - see), eye=1 + 0.28 * see, browup=see, mouth=(1.1, 0.3) if see < 0.4 else (0.8, 1.2), look=(0.1, 0),
          **(step(t * 13, 0.35) if 0.9 < t < 1.9 else {}))
        z = ease(t, 2.9, 3.9)
        cam(vlerp((12.4, 0.4, 3.2), (9.7, -0.6, 2.8), z), vlerp((0, 0.35, 1.75), (0, -0.6, 1.95), z), 42, 0.35, vlerp((0.4, 0, 2.2), (0.3, -1.5, 2.4), z))
    return pose


def old_car():
    """a small tired hatchback, drives towards +Y, origin on the ground"""
    g = track(empty("carr"))
    paint, glass, lampm = mat("cp", (0.7, 0.03, 0.02), 0.3, coat=0.8), mat("cg", (0.08, 0.13, 0.17), 0.08, coat=1), mat("cl", (1, 0.85, 0.5), 0.2, emit=1.2)
    prof = [(-1.95, 0.45), (-2.0, 0.8), (-1.9, 1.15), (-1.55, 1.25), (-1.25, 1.95), (-0.95, 2.08), (0.35, 2.08), (0.6, 1.98), (1.05, 1.3), (1.85, 1.15), (2.02, 0.9), (2.0, 0.45)]
    v, f, n = [], [], len(prof)
    for x in (-0.85, 0.85):
        for y, z in prof:
            v.append((x * (0.84 if z > 1.3 else 1), y, z))
    f += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = obj("bodyc", v, f, paint, g, False)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = 0.09, 4, "ANGLE"
    for y0, y1 in ((-1.1, -0.12), (0.0, 0.8)):
        q = obj("wd", [(0.0, y0 - 0.08, 1.38), (0.0, y1 + (0.12 if y1 > 0.5 else 0), 1.38), (-0.09, y1 - (0.25 if y1 > 0.5 else 0), 1.9), (-0.09, y0 + 0.1, 1.9)], [(0, 1, 2, 3)], glass, g, False)
        q.location = (0.852, 0, 0)
    box("bump", (0, 2.0, 0.55), (1.6, 0.16, 0.2), METAL, g, 0.05)
    box("bumpb", (0, -2.0, 0.55), (1.6, 0.16, 0.2), METAL, g, 0.05)
    sphere("hl", (0.6, 1.98, 0.92), (0.17, 0.08, 0.15), lampm, g)
    box("trimc", (0.86, 0, 0.78), (0.03, 3.4, 0.06), METAL, g, 0.01)
    ws = []
    for y in (-1.25, 1.25):
        w = track(empty("cw", (0.72, y, 0.42), g))
        t_ = lathe("ct", [(0.0, -0.1), (0.38, -0.12), (0.42, -0.06), (0.42, 0.06), (0.38, 0.12), (0.26, 0.13), (0.25, 0.09), (0, 0.11)], RUBBER, w, 40)
        t_.rotation_euler = (0, math.pi / 2, 0)
        for i in range(5):
            q = box("cs", (0.12, 0, 0), (0.03, 0.44, 0.07), METAL, w, 0.01)
            q.rotation_euler = (i * math.pi / 5, 0, 0)
        ws.append(w)
    return g, ws


def shot_car():
    h = street()
    B, A = friend(), creditor()
    car, ws = old_car()
    smk = [o for o, _ in puffs(34, smoke_mat("smk", (0.5, 0.5, 0.53), (0.6, 0.6, 0.65, 1), 0.12))]
    GO = 0.8

    def cy(t):
        q = max(0, t - GO)
        return 0.9 - 0.15 * ease(t, GO - 0.25, GO) + 1.2 * q + 5.2 * q * q

    def pose(t):
        y = cy(t)
        rv = ease(t, 0.2, 0.4)
        shk = 0.02 * math.sin(t * 90) * rv
        put(car, (3.9, y, -0.05 + abs(shk)), (0.05 * ease(t, GO, GO + 0.15), shk * 0.5, 0))
        for w in ws:
            put(w, rot=(-(y - 0.9) / 0.42, 0, 0))
        wave = ease(t, 0.5, 0.7)
        # driver: head and arm out of the sunroof
        P(A, (3.75, y + 0.1, 0.32), lerp(0.7, 0.35, wave), hands=((0.35, 0.85, 2.55 + 0.25 * math.sin(t * 16) * wave), (0.45, -0.3, 1.5)), head=(0.08 * math.sin(t * 16), 0, 0.2), lid=0.2, mouth=(1.35, 0.8), browup=0.7, brow=-0.3, look=(0, 0), hip=(0, 0, 1.0), feet=((0.1, 0.2, 0.2), (0.1, -0.2, 0.2)))
        op = ease(t, 0.75, 0.95)
        put(h["door"], rot=(0, 0, -1.75 * op))
        run = ease(t, 0.95, 1.1)
        q = max(0, t - 0.95)
        P(B, (-0.7 + 2.1 * ease(t, 0.95, 1.35), 0.0 + 3.4 * max(0, t - 1.3), 0), 1.45 * ease(t, 1.25, 1.45), lean=(0, 0.3 * run, 0), hands=((0.5, 0.6, 2.9 + 0.15 * math.sin(t * 30)), (0.5, -0.6, 2.9 + 0.15 * math.cos(t * 30))), lid=0, eye=1.25, browup=1, mouth=(0.95, 1.4), head=(0, -0.1, 0), **(step(t * 26, 0.5, 0.3) if t > 0.95 else {}))
        for i, o in enumerate(smk):
            born = 0.25 + i * 0.05
            k = (t - born) / 0.75
            if not 0 < k < 1:
                put(o, HIDE)
                continue
            rr = random.Random(i)
            put(o, (4.2 + rr.uniform(-0.2, 0.2), cy(born) - 2.1 - 1.0 * k, 0.45 + 0.9 * k), None, (0.2 + 0.6 * k) * (1 - k ** 3))
        cam((14.6, 1.4, 2.7), (1.5, 1.4 + 0.7 * ease(t, GO, 2.2), 1.9), 41, 0.4, (3.2, 1.0, 1.6))
    return pose


def shot_door():
    """he walks off with the front door; the owner tries to close a door that is no longer there"""
    h = street()
    A, B = creditor(), friend()

    def pose(t):
        x = -0.6 + 2.55 * t
        ph = t * 11
        bob = 0.05 * abs(math.sin(ph))
        tilt = 0.05 * math.sin(ph)
        P(A, (2.6, x, 0), 1.57, hip=(0, 0, 1.17 + bob), lean=(0, 0.06, 0), arm=1.45, hands=((0.72, 0.16, 3.3 + bob), (-0.66, -0.16, 3.3 + bob)), head=(0, 0.04, -0.7 - 0.25 * bump(t, 0.7, 1.9)), lid=0.2, mouth=(1.3, 0.35), browup=0.2, brow=-0.3, look=(-0.2, 0), **step(ph, 0.4, 0.2))
        put(h["door"], (2.6, x, 3.5 + bob), (tilt, 0, 0))
        put(h["leaf"], (0, 1.72, 0), (math.pi / 2, 0, 0))
        # owner: steps out, reaches for the handle, looks at the hole
        out = ease(t, 0.35, 0.75)
        grab = bump(t, 0.95, 1.25) + bump(t, 1.25, 1.55)
        see = ease(t, 1.6, 1.72)
        P(B, (-0.85 + 0.95 * out, 0.0, 0), 0.0 - 0.5 * ease(t, 0.8, 1.0) * (1 - see), hands=((0.35, 0.55, 1.25), (0.6 + 0.12 * grab, -0.55 - 0.15 * math.sin(t * 20) * grab, 1.85)) if see < 0.4 else ((0.25, 0.42, 2.72), (0.25, -0.42, 2.72)), head=(0, 0, -0.35 * grab + 0.7 * see), lid=0.4 * (1 - see), eye=1 + 0.28 * see, browup=see,
          mouth=(0.8, 0.2 + 1.2 * see), look=(0.35 * see, 0))
        cam((13.6, 1.5, 2.5), (0.8, 1.5, 1.95), 41, 0.4, (2.0, 1.2, 1.8))
    return pose


def shot_sofa():
    h = street(night=True)
    A, B = creditor(), friend()
    red = mat("sofa", (0.6, 0.03, 0.1), 0.75, sheen=0.5)
    so = track(empty("sofa"))
    box("s1", (0, 0, 0.22), (1.15, 3.3, 0.4), red, so, 0.12)
    box("s2", (-0.5, 0, 0.72), (0.32, 3.3, 0.95), red, so, 0.13)
    for s in (1, -1):
        box("s3", (0.02, s * 1.62, 0.5), (1.15, 0.32, 0.72), red, so, 0.13)
        for x in (-0.4, 0.4):
            box("s4", (x, s * 1.45, -0.05), (0.1, 0.1, 0.16), WOOD, so, 0.02)
    bub = track(sphere("bubble", HIDE, 1, mat("bubble", (0.6, 0.85, 1.0), 0.05, coat=1), None, 24, 16))
    holder = track(empty("hold"))
    B["root"].parent = holder
    cat = empty("cat", (0.0, -3.2, 5.52))
    sphere("cb", (0, 0, 0.3), (0.2, 0.3, 0.32), HAIR, cat)
    sphere("ch", (0.12, 0.05, 0.72), 0.23, HAIR, cat)
    glow = mat("cate", (0.7, 1.0, 0.15), 0.2, emit=3)
    for s in (1, -1):
        sphere("ce", (0.31, 0.05 + s * 0.09, 0.75), (0.04, 0.055, 0.06), glow, cat, 16, 10)
        e = lathe("cear", [(0.09, 0), (0, 0.17)], HAIR, cat, 12)
        e.location = (0.1, 0.05 + s * 0.13, 0.88)
    tube("tail", [(0, -0.2, 0.15), (0.12, -0.5, 0), (0.15, -0.55, -0.45)], 0.05, HAIR, cat)

    def pose(t):
        y = -1.6 + 1.75 * t
        ph = t * 7.5
        up = 0.09 * abs(math.sin(ph))
        P(A, (2.9, y, 0), 1.57, hip=(0, 0, 1.14 + up), lean=(0, 0.08, 0), arm=1.4, hands=((0.62, 0.3, 3.2 + up), (-0.6, -0.3, 3.2 + up)), head=(0, 0.05, -0.95 - 0.25 * math.sin(t * 2.4)), lid=0.15, eye=1.06, mouth=(0.55, 0.12), browup=0.5, look=(-0.35 * math.cos(t * 5), 0), **step(ph, 0.4, 0.42))
        tilt = 0.05 * math.sin(ph)
        put(so, (2.9, y + 0.05, 3.42 + up), (tilt, 0, 0))
        put(holder, (2.98, y - 1.15, 3.95 + up), (math.pi / 2 * -1 + tilt, 0, 0))
        br = math.sin(t * 4.2)
        P(B, (0, 0, 0), 0.0, hip=(0, 0, 1.05), hands=((0.42, 0.3, 1.75), (0.42, -0.2, 1.6)), feet=((0.05, 0.16, 0.05), (0.3, -0.16, 0.35)), head=(0.0, 0, 0.0), lid=0.98, mouth=(0.8, 0.5 + 0.4 * br), browup=0.2)
        hd = Vector((2.98 + 0.55, y - 1.15 + 2.75, 3.95 + up))
        put(bub, hd + Vector((0.18, -0.05, 0.05)), None, 0.1 + 0.13 * (0.5 + 0.5 * br))
        put(h["door"], rot=(0, 0, -1.75))
        cam((13.4, 1.0, 2.6), (1.5, 0.75, 2.6), 41, 0.4, (3.0, 0.6, 2.8))
    return pose


def shot_empty():
    ambient((0.3, 0.35, 0.6), 0.1)
    room(mat("ew", (0.72, 0.6, 0.42), 0.85), mat("ef", (0.4, 0.28, 0.18), 0.7), 9, 7, 6.4)
    faint = mat("faint", (0.8, 0.7, 0.53), 0.85)
    box("ghost", (-3.32, -1.7, 3.6), (0.02, 1.5, 1.1), faint, None, 0.001)
    box("ghost", (-3.32, 1.9, 1.4), (0.02, 2.2, 1.6), faint, None, 0.001)
    B = friend()
    glow = mat("bulbg", (1, 0.75, 0.4), 0.2, emit=14)
    bulb = track(empty("bulb"))
    sphere("bb", (0, 0, 0), (0.16, 0.16, 0.19), glow, bulb)
    lathe("bs", [(0.08, 0.14), (0.08, 0.32), (0, 0.32)], METAL, bulb, 24)
    tube("bc", [(0.3, 0.6, 6.4), (0.3, 0.6, 5.6), (0.3, 0.6, 4.72)], 0.018, STUD)
    L = bpy.data.lights.new("bl", "POINT")
    L.energy, L.color, L.shadow_soft_size = 420, (1, 0.78, 0.5), 0.12
    lo = bpy.data.objects.new("bl", L)
    S.COL.objects.link(lo)
    track(lo)
    em = S.bsdf(glow).inputs["Emission Strength"]
    fill = area("moonf", (7, -3, 4), (0, 0, 1), 26, 2, (0.5, 0.65, 1))
    hand = track(empty("thief"))
    arm = capsule(3.4, 0.17, 0.13, GREEN, hand)
    fore = capsule(1.0, 0.115, 0.09, SKINA, hand)
    pal = track(empty("thp", (0, 0, 0), hand))
    sphere("p", (0, 0, 0.1), (0.1, 0.15, 0.17), SKINA, pal)
    for i in range(4):
        sphere("f", (0.09, -0.1 + i * 0.066, 0.27), (0.05, 0.04, 0.12), SKINA, pal, 16, 10)
    sphere("th", (-0.08, 0.02, 0.24), (0.05, 0.05, 0.12), SKINA, pal, 16, 10)
    DATA.extend([(L, "energy"), (em, "default_value")])

    def pose(t):
        OFF = 0.88
        reach = ease(t, 0.3, 0.68)
        away = ease(t, OFF, OFF + 0.2)
        sock = Vector((0.3, 0.6, 4.35))
        tip = vlerp(sock + Vector((0, 4.4, 0.4)), sock + Vector((0.02, 0.28, 0.0)), reach - away)
        d = Vector((0, -1, -0.06)).normalized()
        put(hand, tip)
        put(fore, -d * 1.25, zq(d))
        put(arm, -d * 4.6, zq(d))
        put(pal, -d * 0.28, zq(d))
        tw = 9 * cl((t - 0.68) / 0.2)
        on = 1 if t < OFF else 0
        fl = 1 if t < 0.68 else (0.65 + 0.35 * math.sin(t * 70))
        put(bulb, sock if t < OFF else tip + d * 0.1, (0, 0, tw))
        put(lo, sock + Vector((0.05, -0.25, -0.35)))
        L.energy = 420 * on * fl
        em.default_value = 14 * on * fl
        look_up = ease(t, 0.42, 0.6)
        bl = bump(t, 1.12, 1.24)
        P(B, (0.2, -0.45, -0.93), 0.1, hip=(0, 0, 1.24), feet=((0.95, 0.42, 1.05), (0.95, -0.42, 1.05)), hands=((0.72, 0.42, 1.55), (0.72, -0.42, 1.55)), lean=(0, 0.12, 0), head=(0, 0.1 - 0.42 * look_up * (1 - away), 0.45 * look_up * (1 - away)), lid=max(0.35 * (1 - look_up), bl), eye=1 + 0.22 * look_up, brow=-0.7, browup=0.5, mouth=(0.6, 0.14), look=(0.15 * look_up * (1 - away), 0.3 * look_up * (1 - away)))
        cam((10.4, 0.1, 2.4), (0, 0.1, 2.35), 42, 0.35, (0.5, -0.4, 1.4))
    for e in B["eyes"]:
        pass
    return pose


def shot_twist():
    h = street(DOORG, "n7")
    A, B, M = creditor(), friend(), hmat()
    sg = sign("canape")
    CH = Vector((1.8, 1.55, 0))
    chair(CH, 0.0)
    sl, cup = slipper(), track(empty("cup"))
    lathe("cupb", [(0, 0), (0.1, 0), (0.13, 0.2), (0.115, 0.2), (0.09, 0.03), (0, 0.03)], PAPER, cup, 32)
    THROW, HIT = 2.7, 2.98

    def pose(t):
        op = ease(t, 0.05, 0.35)
        out = ease(t, 0.15, 0.55)
        see = ease(t, 1.18, 1.3)
        hit = 1 if t >= HIT else 0
        fall = ease(t, HIT, HIT + 0.35)
        put(h["door"], rot=(0, 0, -1.8 * op))
        P(A, (-0.75 + 0.95 * out - 0.75 * fall, 0, 0), 0.1, hip=(0, 0, 1.24 - 0.12 * fall), lean=(0, -1.15 * fall, 0), hands=((0.3, 0.65, 1.3) if see < 0.4 else (0.35, 0.6, 2.35), (0.6, -0.25, 1.9 + 0.08 * bump(t, 0.6, 1.1))) if not hit else ((0.5, 0.8, 2.6), (0.5, -0.8, 2.6)),
          head=(0, -0.12 * bump(t, 0.6, 1.1), 0.75 * see), lid=0.36 if see < 0.4 else 0.0, eye=1 + 0.3 * see, brow=-0.3, browup=0.4 + 0.6 * see, mouth=(1.35, 0.35) if see < 0.4 else (0.8, 1.25), look=(0.35 * see, 0), feet=((0.02 + 0.8 * fall, 0.22, 0.1 + 0.75 * fall), (0.02 + 0.6 * fall, -0.22, 0.1 + 0.5 * fall)))
        q = max(0, t - 1.25)
        cp = Vector((-0.75 + 0.95 * out + 0.68, -0.22, 1.98)) + Vector((0.6 * q, -0.15 * q, -4.6 * q * q))
        put(cup, cp if cp.z > 0.05 else (cp.x, cp.y, 0.06), (0, min(1.6, 5 * q), 0))
        up = back(t, 1.42, 1.62)
        hand = Vector((0.55, -0.5, 1.5)) + Vector((-0.1, -0.22, 0.55)) * up
        P(B, CH, 0.0, hands=((0.4, 0.42, 1.35), tuple(hand)), head=(0, 0, -0.6 * (1 - 0.6 * ease(t, 1.9, 2.2))), lid=0.42, brow=0.8, mouth=(0.8, 0.15) if t < 1.4 else talk(t, 0.8), look=(-0.25, 0), **SIT)
        put(sg, CH + hand, (0.05 * math.sin(t * 22) - 1.0 * (1 - up), 0, 0))
        mp = Vector((1.65, 3.15, 0))
        wind, thr = ease(t, 2.25, 2.6), ease(t, THROW, THROW + 0.08)
        hd = Vector((0.45, -0.3, 1.7)) + Vector((-0.55, -0.3, 1.1)) * wind * (1 - thr) + Vector((0.45, 0.2, 0.55)) * thr
        P(M, mp, -1.15, hands=((0.35, 0.5, 1.45), tuple(hd)), lean=(0, -0.15 * wind + 0.32 * thr, 0), head=(0, 0, -0.2), brow=1.0, lid=0.35, mouth=(0.8, 0.15 + 0.9 * thr), look=(0, 0))
        hw = mp + Matrix.Rotation(-1.15, 3, "Z") @ (hd + Vector((0.05, 0, 0.2)))
        face = Vector((0.55, 0.12, 2.72))
        k = (t - THROW) / (HIT - THROW)
        if k < 0:
            put(sl, hw, (0, -1.2, -1.15), 1.25)
        elif k < 1:
            put(sl, vlerp(hw, face, k) + Vector((0.9, 0, 0.35)) * math.sin(math.pi * k), (t * 22, 0, t * 26), 1.25)
        else:
            q = t - HIT
            put(sl, face + Vector((-0.75 * fall - 0.3 * fall, 0, -0.9 * fall)), (0.2, 1.5 - 1.1 * fall, 0.3), 1.25)
        put(A["hat"], (-0.07, 0, 0.93 + 1.3 * bump(t, HIT, HIT + 0.6)), (0, -2.5 * fall, 0))
        z = back(t, 1.12, 1.42, 0.8)
        kk = 0.1 * bump(t, HIT, HIT + 0.15)
        cam(vlerp((8.2, 0.0, 2.6), (14.2, 1.35, 2.55), z) + Vector((0, 0, kk)), vlerp((0, 0.0, 2.35), (0.8, 1.35, 2.05), z) + Vector((0, 0, kk)), lerp(48, 41, z), 0.35, vlerp((0.5, 0, 2.6), (1.7, 1.3, 1.9), z))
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
S.scene.cycles.adaptive_threshold = 0.05
os.makedirs(OUTDIR, exist_ok=True)
for f in range(F0, F1 + 1, STEP):
    S.scene.frame_set(f)
    r.filepath = os.path.join(OUTDIR, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, flush=True)
