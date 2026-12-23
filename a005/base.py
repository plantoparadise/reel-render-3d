"""a005 toolbox: people, cameras, lights (taken from ../a003/anim.py)."""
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
SHOTS = [("drive", 0, 3.5), ("bath", 3.5, 7.75), ("honk", 7.75, 11.75), ("search", 11.75, 13.625), ("shoe", 13.625, 15.5),
         ("wait", 15.5, 21.125), ("waiter", 21.125, 24.125), ("both", 24.125, 26.75), ("poster", 100, 101)]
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

