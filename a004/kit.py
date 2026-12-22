"""a004 toolbox: people + camera helpers taken from ../a003/anim.py (which renders on import)"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "a001"))
import bpy
from mathutils import Euler, Matrix, Quaternion, Vector
import scene as S
ANIM, DATA = [], []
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
    sphere("nose", (0.5, 0, 0.32), (0.14, 0.105, 0.11), skin, head)
    for s in (1, -1):
        sphere("ear", (-0.02, s * 0.44, 0.4), (0.08, 0.06, 0.13), skin, head)
    lid = mat("lid_" + skin.name, S.bsdf(skin).inputs["Base Color"].default_value[:3], 0.45)
    S.LID, f = lid, empty("face", (0.16, 0, 0.33), head)
    f.scale = (0.7,) * 3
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
        bx, by, bz = H.get("bp", (0.47, 0.2, 0.6))
        put(g, (bx, s * by, bz + 0.1 * browup), (s * brow * 0.6, 0, 0))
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

def talk(t, k=1.0):
    return (1.0 - 0.15 * math.sin(t * 17), 0.35 + 0.75 * k * abs(math.sin(t * 13) * math.sin(t * 5.3 + 1)))
