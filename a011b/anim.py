"""a011 "they are STILL talking": derja comedy in the look of a003. Renders frames f0..f1 (all inside ONE shot), timed to voice.wav (24 fps).
usage: blender -b --factory-startup -P anim.py -- anim <outdir> <scale%> <samples> <f0> <f1> [step]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa
import base as K

sin, cos, pi = math.sin, math.cos, math.pi
RED, CASE = mat("red", (0.72, 0.02, 0.05), 0.7, sheen=0.5), mat("case", (0.015, 0.015, 0.02), 0.25, coat=0.8)
SCREEN = mat("screen", (0.25, 0.6, 1.0), 0.2, emit=1.2)
TEAL, PURPLE = mat("teal", (0.0, 0.36, 0.4), 0.7, sheen=0.5), mat("purple", (0.3, 0.04, 0.42), 0.7, sheen=0.5)
WHITEC, SUIT = mat("whitec", (0.95, 0.94, 0.92), 0.75, sheen=0.4), mat("suit", (0.03, 0.04, 0.1), 0.6, sheen=0.3)
TEA, DUCK = mat("tea", (0.42, 0.13, 0.015), 0.08, coat=1), mat("duck", (1.0, 0.7, 0.01), 0.35, coat=0.5)
BRICK, CONC = mat("brick", (0.72, 0.22, 0.08), 0.85), mat("conc", (0.6, 0.58, 0.54), 0.9)


def V(*a):
    return Vector(a)


def hand_q(H, i, finger, palm):
    """fingers along `finger`, palm looks towards `palm`; person space"""
    z = Vector(finger).normalized()
    x = Vector(palm)
    x = (x - z * x.dot(z)).normalized()
    H["arms"][i][2].rotation_quaternion = (H["hip"].rotation_euler.to_matrix().transposed() @ Matrix((x, z.cross(x), z)).transposed()).to_quaternion()


def phone():
    g = track(empty("phone"))
    box("ph", (0, 0, 0), (0.27, 0.05, 0.54), CASE, g, 0.03)
    box("scr", (0, -0.027, 0), (0.23, 0.006, 0.48), SCREEN, g, 0.004)
    sphere("cam", (0.06, 0.03, 0.19), (0.035, 0.012, 0.035), METAL, g, 16, 10)
    return g


def at_ear(H, ph, hip, lean=(0, 0, 0), head=(0, 0, 0)):
    """phone on the left ear (right side of the picture); returns the hand target"""
    R, Q = Euler(lean).to_matrix(), Euler(head).to_matrix()
    f = lambda p: Vector(hip) + R @ (V(0, 0, 1.1) + Q @ Vector(p))
    ph.parent = H["root"]
    put(ph, f((0.12, 0.56, 0.33)), (R @ Q @ Euler((0.1, 0.28, 0)).to_matrix()).to_euler())
    return tuple(f((0.04, 0.66, 0.1)))


def caller(H, ph, loc, yaw, t, free=None, hip=(0, 0, 1.02), head=(0, 0, 0), feet=((0.62, 0.24, 0.1), (0.62, -0.24, 0.1)), quiet=0.0, joy=0.0, **k):
    """the woman who never stops: phone on the ear, head and free hand always moving"""
    q = 1 - quiet
    hd = (0.07 * sin(t * 7.3) * q + head[0], 0.07 * sin(t * 9.1) * q - 0.12 * joy + head[1], 0.1 * sin(t * 4.1) * q + head[2])
    ln = (0.03 * sin(t * 5), 0.04 * sin(t * 6.3) - 0.06 * joy, 0)
    h = at_ear(H, ph, hip, ln, hd)
    fr = free or (0.75 + 0.1 * sin(t * 11), -0.62 - 0.18 * sin(t * 8.3), 1.95 + 0.28 * sin(t * 12.7))
    m = k.pop("mouth", talk(t, 1.1) if quiet < 0.5 else (0.6, 0.15))
    m = (m[0] * 1.1, max(0.5, m[1])) if quiet < 0.5 else m
    P(H, loc, yaw, hip=hip, lean=ln, hands=(h, fr), feet=feet, head=hd, mouth=m, browup=k.pop("browup", 0.5 + 0.4 * sin(t * 5.7)), lid=k.pop("lid", 0.16), look=k.pop("look", (0.25 * sin(t * 2.3), 0.05)), **k)
    hand_q(H, 0, (0.25, -0.1, 1), (0, -1, 0))


BLUSH = mat("blush", (0.95, 0.3, 0.25), 0.7)


def lady(skin, dress, belly=0.3, skirt=False, legs=None):
    H = man(skin, dress, legs or dress, "scarf", "", belly=belly, short_sleeves=False)
    H["bx"], H["bz"] = 0.45, 0.74
    for g, _ in H["brows"]:
        for o in g.children:
            o.data.materials[0] = HAIR
            o.scale = (0.8, 0.85, 0.8)
    for o in H["head"].children:
        if o.name.startswith("mole"):
            o.hide_render = True
    for o in H["hip"].children:
        if o.name.startswith("skirt") and not skirt:
            o.hide_render = True
    for s_ in (1, -1):
        sphere("blush", (0.385, s_ * 0.235, 0.215), (0.035, 0.075, 0.055), BLUSH, H["head"], 20, 12)
    for s_ in (1, -1):  # the corners of a smile
        tube("smile", [(0.43, s_ * 0.13, 0.14), (0.415, s_ * 0.19, 0.17), (0.375, s_ * 0.235, 0.235)], 0.014, S.MOUTH, H["head"])
    return H


def mum():
    return lady(SKINA, TEAL)


def aunt():
    return lady(SKINC, PURPLE, 0.35)


def old_son():
    return man(SKINA, GREEN, DARK, "grey", "chechia mous", belly=0.2)


def no_legs(H):
    for th, sn, ft, _ in H["legs"]:
        for o in (th, sn, *ft.children):
            o.hide_render = True


def confetti(n=44, seed=1):
    r = random.Random(seed)
    c = [mat(f"cf{i}", q, 0.5) for i, q in enumerate(((1, 0.1, 0.1), (1, 0.75, 0.02), (0.05, 0.45, 1), (0.1, 0.75, 0.2)))]
    return [(track(box("cf", HIDE, (0.1, 0.07, 0.008), c[i % 4], None, 0.001)), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.6, 1.4), r.uniform(0, 6)) for i in range(n)]


def burst(cf, t, t0, p, up=3.4):
    for o, a_, b_, c_, ph in cf:
        q = t - t0
        if q < 0:
            put(o, HIDE)
            continue
        z = up * c_ * (1 - math.exp(-5 * q)) * 0.75 - 1.1 * q * q
        k = 1 - math.exp(-4 * q)
        put(o, Vector(p) + V(1.0 * a_ * k, 1.9 * b_ * k + 0.12 * sin(q * 7 + ph), z), (q * 7 + ph, q * 5, ph))


def smoke(n, col=(0.75, 0.74, 0.72), k=0.14):
    return [o for o, _ in puffs(n, smoke_mat("smk", col, (*col, 1), k))]


def puff_at(o, t, born, p, v, life=0.7, r0=0.12, r1=0.4):
    q = (t - born) / life
    if not 0 < q < 1:
        return put(o, HIDE)
    put(o, Vector(p) + Vector(v) * q, None, (r0 + r1 * q) * (1 - q ** 3))


def duck(s=1.0):
    g = track(empty("duck"))
    b = empty("db", (0, 0, 0), g)
    b.scale = (s,) * 3
    sphere("dbody", (0, 0, 0.1), (0.3, 0.22, 0.19), DUCK, b)
    sphere("dhead", (0.18, 0, 0.36), 0.16, DUCK, b)
    sphere("dtail", (-0.28, 0, 0.2), (0.12, 0.1, 0.08), DUCK, b)
    sphere("beak", (0.35, 0, 0.33), (0.1, 0.08, 0.035), mat("beak", (1, 0.25, 0.01), 0.4), b)
    for s_ in (1, -1):
        sphere("deye", (0.29, s_ * 0.075, 0.41), 0.03, HAIR, b, 12, 8)
    return g


def paper_plate(name, w, h):
    g = track(empty(name))
    box("pb", (-0.012, 0, 0), (0.016, w + 0.03, h + 0.03), PAPER, g, 0.003)
    plate(name, w, h, g, (0, 0, 0))
    return g


# ---------------------------------------------------------------- mum's living room; the tea rises each time he comes back
MY = -0.95


def home(level, warm=1.0):
    ambient((1.0, 0.86, 0.68), 0.42)
    room(mat("hw", (0.95, 0.56, 0.14), 0.85), mat("hf", (0.5, 0.2, 0.1), 0.6), 13, 6.4)
    tile = mat("tile", (0.01, 0.3, 0.5), 0.3, coat=0.5)
    box("dado", (-3.02, 0, 0.95), (0.08, 13, 1.9), tile, None, 0.01)
    for i in range(-8, 9):
        q = box("dia", (-2.96, i * 0.8, 1.2), (0.03, 0.4, 0.4), PAPER if i % 2 else DUCK, None, 0.01)
        q.rotation_euler = (pi / 4, 0, 0)
    fr = box("frame", (-3.0, -1.2, 4.35), (0.1, 1.5, 1.15), S.GOLD, None, 0.05)
    box("pic", (-2.94, -1.2, 4.35), (0.03, 1.2, 0.85), mat("sea", (0.1, 0.55, 0.85), 0.5), None, 0.01)
    sphere("isl", (-2.92, -1.2, 4.12), (0.02, 0.45, 0.2), PAPER)
    box("dr", (-3.0, 2.15, 1.9), (0.1, 1.75, 3.8), VOID, None, 0.01)  # the door he comes from
    for y in (1.2, 3.1):
        box("jb", (-2.95, y, 1.95), (0.2, 0.2, 3.9), BLUE, None, 0.03)
    box("jt", (-2.95, 2.15, 3.92), (0.2, 2.1, 0.22), BLUE, None, 0.03)
    area("lamp", (1.2, -0.5, 5.6), (0, 0, 1), 330, 1.6, (1, 0.86, 0.66))
    area("key", (8, 4, 5.5), (0, 0, 1.6), 520, 3, (1, 0.94, 0.86))
    # sofa
    box("s1", (-0.1, MY, 0.5), (1.3, 2.7, 0.56), RED, None, 0.14)
    box("s2", (-0.75, MY, 1.15), (0.36, 2.7, 1.5), RED, None, 0.15)
    for s in (1, -1):
        box("s3", (-0.1, MY + s * 1.42, 0.72), (1.3, 0.34, 0.95), RED, None, 0.14)
    for s, c in ((1, DUCK), (-1, TEAL)):
        q = box("cush", (-0.42, MY + s * 0.92, 1.2), (0.25, 0.7, 0.7), c, None, 0.12)
        q.rotation_euler = (0, -0.25, 0.1 * s)
    # little table, glass, tea pot
    tb = V(1.35, MY - 1.02, 0)
    t_ = lathe("tbl", [(0, 0), (0.3, 0), (0.06, 0.08), (0.06, 0.86), (0.46, 0.9), (0.48, 0.95), (0, 0.95)], WOOD, None, 40)
    t_.location = tb
    gl = lathe("glass", [(0, 0), (0.1, 0), (0.13, 0.26), (0, 0.26)], TEA, None, 32)
    gl.location = tb + V(0, 0, 0.95)
    pot = track(empty("pot"))
    lathe("potb", [(0, -0.2), (0.2, -0.2), (0.27, -0.05), (0.22, 0.12), (0.1, 0.2), (0.12, 0.23), (0.03, 0.3), (0, 0.33)], mat("potm", (0.05, 0.35, 0.75), 0.25, coat=0.8), pot, 40)
    tube("spout", [(0.2, 0, -0.05), (0.36, 0, 0.06), (0.46, 0, 0.2)], 0.045, bpy.data.materials["potm"], pot)
    stream = track(lathe("stream", [(0, 0), (0.028, 0), (0.028, 1), (0, 1)], TEA, None, 16))
    fl = track(empty("flood"))
    n = 60
    vv = [(-3 + 12 * i / n, -6 + 12 * j / n, 0.03 * sin(i * 0.9 + 0.6 * sin(j * 0.5)) + 0.025 * sin(j * 1.1 + i * 0.35)) for i in range(n + 1) for j in range(n + 1)]
    ff = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]
    obj("fl", vv, ff, TEA, fl)
    pud = track(lathe("pud", [(0, 0.03), (0.9, 0.028), (1.0, 0.0)], TEA, None, 48))
    ducks = [duck(1.0) for _ in range(3 if level > 0.6 else (1 if level > 0.1 else 0))]

    def pose(t, pour=1.0):
        """returns mum's free hand (with the pot)"""
        tip = tb + V(0, 0, 1.22)
        pp = tb + V(-0.28, 0.3, 1.02 + 0.98 + 0.04 * sin(t * 9))
        dirn = math.atan2(-0.3, 0.28)
        put(pot, pp, (0, 0.62 * pour, dirn))
        sp = pp + Matrix.Rotation(dirn, 3, "Z") @ V(0.48, 0, -0.12)
        put(stream, (sp.x, sp.y, 1.18), None, (1 + 0.15 * sin(t * 40), 1, max(0.01, sp.z - 1.18)) if pour > 0.5 else 0)
        put(fl, (0.25 * sin(t * 1.6), 0.3 * sin(t * 1.3), level + 0.03 * sin(t * 4)) if level > 0.1 else HIDE)
        put(pud, tb + V(0, 0, 0), None, 0.7 + 0.5 * t) if level <= 0.1 else put(pud, HIDE)
        for i, d in enumerate(ducks):
            y = (0.35, -2.6, 2.9)[i] + (0.5 * t if i == 0 else 0.15 * sin(t + i))
            put(d, (1.9 + 0.5 * (i == 0), y, level - 0.02 + 0.05 * sin(t * 4 + i * 2)), (0.16 * sin(t * 5 + i), 0.1 * sin(t * 4), 0.7 + 0.3 * sin(t * 2 + i)))
        return pp + V(-0.24, 0.12, -0.03)

    return pose


def pspace(loc, yaw, w):
    return Matrix.Rotation(-yaw, 3, "Z") @ (Vector(w) - Vector(loc))


def shot_call():
    """aunt rings on HIS phone; mum's hand takes it; they start"""
    hp = home(0.0)
    A, M, ph = creditor(), mum(), phone()
    ring = [track(tube("rg", [(0.0, 0.32, -0.1), (0.0, 0.4, 0.0), (0.0, 0.32, 0.1)], 0.02, SCREEN)) for _ in range(2)]

    def pose(t):
        hp(t, 0)
        SN = 0.62
        p0 = V(0.45, 1.25, 0)
        m0 = V(-0.05, MY, 0)
        held = V(0.72, 1.0, 2.1)
        take = ease(t, SN - 0.22, SN)
        fly = ease(t, SN, SN + 0.22)
        shk = 0.06 * sin(t * 60) * (t < SN)
        see = ease(t, SN, SN + 0.12)
        P(A, p0, lerp(-0.3, -0.5, see), hands=((0.35, 0.6, 1.3) if see < 0.5 else (0.5, 0.5, 2.0), tuple(pspace(p0, -0.3, held + V(-0.05, 0.05, -0.15)))), head=(0, 0.2 * (1 - see), -0.15), lid=0.35 * (1 - see), eye=1 + 0.25 * see, browup=see, mouth=(1.2, 0.3) if see < 0.5 else (0.7, 1.0),
          look=(-0.3 * see, -0.3 * (1 - see)))
        ph.parent = M["root"]
        put(ph, tuple(pspace(m0, 0.2, held + V(0, 0, 0.1 + shk))), (0.3 * shk, 0, 1.3))
        for i, r in enumerate(ring):
            put(r, held + V(0, 0, 0.1) if t < SN and (int(t * 10) % 2) else HIDE, (pi * i, 0, 0), 1.25)
        reach = tuple(pspace(m0, 0.2, held + V(-0.03, -0.12, 0.0)))
        if t < SN:
            P(M, m0, 0.2, hands=(tuple(vlerp((0.4, 0.45, 1.5), reach, take)), (0.45, -0.4, 1.4)), head=(0, 0, 0.5), lid=0.2, mouth=(0.8, 0.2 + 0.6 * take), browup=take, look=(0.3, 0), arm=1 + 0.35 * take, **SIT)
        else:
            caller(M, ph, m0, 0.2, t, joy=1)
            if fly < 1:
                w = m0 + Matrix.Rotation(0.2, 3, "Z") @ ph.location
                e = ph.rotation_euler.copy()
                e.z -= 0.2 - 0.2
                put(ph, tuple(pspace(m0, 0.2, vlerp(held, w, fly))), (e.x, e.y, lerp(1.3, e.z, fly)))
                P(M, m0, 0.2, hands=(tuple(ph.location + V(-0.06, 0.1, -0.2)), (0.45, -0.5, 1.6)), head=(0, 0, 0.5 * (1 - fly)), lid=0.1, mouth=(1.2, 0.8), browup=1, arm=1 + 0.35 * (1 - fly), **SIT)
        z = ease(t, 0, 1.8)
        cam(vlerp((11.6, 0.35, 2.7), (10.2, 0.1, 2.6), z), (0, lerp(0.2, 0.05, z), 1.95), 42, 0.4, (0.5, 0.3, 2))
    return pose


def shot_wait():
    """he waits with his hand out... the aunt's slipper comes OUT of the phone"""
    hp = home(0.0)
    A, M, ph = creditor(), mum(), phone()
    arm = track(empty("auntarm"))
    sl_ = capsule(1.0, 0.13, 0.15, PURPLE, arm)
    fist = track(empty("fistg", (0, 0, 0), arm))
    sphere("fist", (0, 0, 0), (0.15, 0.13, 0.16), SKINC, fist)
    sl = slipper()
    stars = [track(sphere("st", HIDE, 0.07, mat("star", (1, 0.75, 0.05), 0.3, emit=1.2), None, 5, 3)) for _ in range(6)]
    HIT = 1.62

    def pose(t):
        hp(t, 0)
        m0, p0 = V(-0.05, MY, 0), V(0.35, 1.05, 0)
        h = cl((t - HIT) / 0.08)
        rec = ease(t, HIT, HIT + 0.09) * (1 - ease(t, HIT + 0.5, HIT + 0.9))
        dz = 1 if t > HIT + 0.45 else 0
        beg = 0.08 * sin(t * 12) * (t < HIT)
        P(A, p0, -0.62 + 0.3 * rec, lean=(0.5 * rec, -0.1 * rec, 0), hands=((0.35, 0.55, 1.5 + rec), (0.85, -0.05, 1.95 + beg)) if h == 0 else ((0.3, 0.8, 1.7 + 0.8 * rec), (0.3, -0.7, 1.5 + 0.8 * rec)), head=(-0.5 * rec + 0.1 * sin(t * 5) * dz, -0.1, 0.9 * rec), lid=0.3 if h == 0 else (0.95 if t < HIT + 0.3 else 0.1),
          eye=1 if h == 0 else 1.15, browup=0.6 if h == 0 else 0, brow=-0.4 if h == 0 else 0.6, mouth=(1.25, 0.3) if h == 0 else (0.75, 1.3), look=(-0.25, 0) if h == 0 else (0.3 * sin(t * 14), 0.3 * cos(t * 14)))
        if h == 0:
            hand_q(A, 1, (1, 0, 0.1), (0, 0, 1))
        put(A["hat"], (-0.07, 0.7 * rec, 0.93 + 0.9 * bump(t, HIT, HIT + 0.6)), (-1.3 * rec, 0, 0))
        put(A["root"], None, None, 1)
        qt = ease(t, HIT + 0.1, HIT + 0.2)
        caller(M, ph, m0, 0.2, t, joy=0.6 * qt)
        w = m0 + Matrix.Rotation(0.2, 3, "Z") @ (ph.location + V(0, 0.05, 0.02))
        face = p0 + V(0.12, -0.42, 2.72)
        out = ease(t, HIT - 0.42, HIT - 0.3) * 0.32 + ease(t, HIT - 0.1, HIT) * 0.68 - ease(t, HIT + 0.45, HIT + 0.7)
        wind = bump(t, HIT - 0.4, HIT - 0.02)
        tip = vlerp(w, face, max(0, out)) + V(0.25 * wind, -0.1 * wind, 0.75 * wind)
        d = tip - w
        if out > 0.02:
            put(arm, (0, 0, 0))
            put(sl_, w, zq(d), (min(1, out * 6), min(1, out * 6), d.length))
            put(fist, tip, None, min(1, out * 4))
            put(sl, tip + V(0.1, 0.12 + 0.1 * h, 0.12), (0.2 + 1.4 * wind, -1.45, 0.4), 1.3)
        else:
            put(arm, HIDE)
            put(sl, HIDE)
            put(sl_, (0, 0, 0), None, 0.01)
        for i, s in enumerate(stars):
            an = t * 7 + i * 1.047
            put(s, p0 + V(0.7 * cos(an), 0.7 * sin(an) + 0.2 * rec, 3.75) if t > HIT + 0.12 else HIDE, (t * 4, i, 0), 0.085)
        k = 0.1 * bump(t, HIT, HIT + 0.16)
        z = ease(t, 0, 1.5)
        cam((lerp(7.7, 6.9, z), 0.35, 2.75 + k), (0, lerp(0.2, 0.3, z), 2.42 + k), 42, 0.4, (0.6, 0.6, 2.6))
    return pose


def shot_bal():
    """town hall: the clerk sleeps, the queue grows old; the stamp lands on his forehead"""
    ambient((0.75, 0.86, 1.0), 0.42)
    room(mat("bw", (0.62, 0.8, 0.72), 0.85), mat("bf", (0.45, 0.42, 0.38), 0.7), 12, 6)
    box("dadob", (-2.8, 0, 0.8), (0.08, 12, 1.6), mat("bd", (0.05, 0.3, 0.28), 0.5, coat=0.3), None, 0.01)
    plate("baladia", 2.7, 0.9, None, (-2.8, 0.1, 4.7))
    area("top", (3, 1, 6.5), (0, 0, 1), 520, 3, (1, 0.97, 0.9))
    area("key", (8, -4, 5), (0, 0, 1.8), 420, 3, (1, 0.94, 0.86))
    desk = mat("dk", (0.5, 0.24, 0.09), 0.45, coat=0.3)
    box("ct", (0.1, -0.55, 1.62), (1.5, 0.95, 0.1), desk, None, 0.03)
    box("cb", (0.1, -0.55, 0.8), (1.3, 0.75, 1.56), desk, None, 0.03)
    r = random.Random(5)
    for i in range(9):
        q = box("file", (-0.35, -0.65, 1.72 + i * 0.085), (0.55, 0.42, 0.075), [PAPER, PINK, DUCK, TEAL][i % 4], None, 0.01)
        q.rotation_euler = (0, 0, r.uniform(-0.35, 0.35))
    C, A = man(SKINC, mat("shirtc", (0.75, 0.82, 0.9), 0.7), DARK, "bald", "mous", belly=0.4), creditor()
    O1, O2 = man(SKINB, mat("jeb", (0.75, 0.6, 0.4), 0.8, sheen=0.3), BROWN, "grey", "chechia"), man(SKINA, YELLOW, JEANS, "grey", "")
    for H, l in ((O1, 2.0), (O2, 1.6)):  # they have been waiting for years
        b = lathe("long", [(0, 0.06), (0.24, 0.02), (0.3, -0.12), (0.26, -0.45), (0.17, -0.8), (0.0, -1.0)], GREY, H["head"], 40)
        b.location, b.scale = (0.33, 0, 0.14), (1, 1, l)
    st = track(empty("stp"))
    lathe("stb", [(0, 0), (0.2, 0), (0.2, 0.08), (0.06, 0.13), (0.05, 0.3), (0.1, 0.38), (0.06, 0.46), (0, 0.47)], WOOD, st, 32)
    ink = track(sphere("inkpad", (0, 0, 0), (0.19, 0.19, 0.012), mat("ink", (0.85, 0.01, 0.03), 0.4), st))
    mark = plate("stamp", 0.56, 0.28, A["hat"], (0.42, 0.0, 0.08))
    mark.rotation_euler = (0.14, -0.06, 0)
    track(mark)
    pap = paper_plate("madhmoun", 0.62, 0.86)
    HIT = 1.5

    def pose(t):
        wake = ease(t, 0.98, 1.12)
        c0, a0 = V(-0.05, -1.75, 0), V(0.35, 0.62, 0)
        nod = 0.1 * sin(t * 5)
        w1, w2 = ease(t, 1.12, 1.36), ease(t, HIT - 0.1, HIT)
        bk = ease(t, HIT + 0.12, HIT + 0.35)
        fore = a0 + V(0.05, -0.42, 3.36)
        hnd = vlerp(vlerp((0.3, -0.95, 1.8), (0.2, -0.75, 3.3), w1), fore + V(-0.02, -0.32, 0.12), w2)
        hnd = vlerp(hnd, (0.3, -1.0, 2.2), bk)
        P(C, c0, 0.95, lean=(0, 0.28 * (1 - wake) + 0.18 * w2 * (1 - bk), 0), hands=(tuple(pspace(c0, 0.95, hnd)), (0.75, -0.25, 1.75)), arm=1 + 0.5 * w1 * (1 - bk), head=(0, 0.42 * (1 - wake) + nod * (1 - wake), 0.0), lid=1.0 if wake < 0.5 else 0.45, brow=0.6 * wake, mouth=(0.6, 0.45 + 0.25 * sin(t * 5)) if wake < 0.5 else (0.8, 0.2), **SIT)
        put(st, hnd + V(0.02, 0.13 * w1, 0.02), (lerp(0, pi / 2, w1) * (1 - bk), 0, 0), 1.1)
        rec = ease(t, HIT, HIT + 0.07) * (1 - ease(t, HIT + 0.25, HIT + 0.5))
        got = ease(t, HIT + 0.2, HIT + 0.36)
        P(A, a0, -0.85 + 0.45 * got, lean=(0, -0.28 * rec, 0), hands=((0.3, 0.6, 1.3), (0.55, -0.35, 1.65 + 0.1 * abs(sin(t * 14)))) if t < HIT else ((0.62, 0.5, 1.75 + 0.3 * got), (0.62, -0.44, 1.75 + 0.3 * got)), head=(0, -0.3 * rec, 0.2 * got), lid=0.5 if t < HIT else (0.95 if rec > 0.5 else 0.12), brow=0.5 if t < HIT else -0.2,
          browup=0 if t < HIT else 0.7, mouth=(0.8, 0.14) if t < HIT else (1.35, 0.7), look=(-0.1, 0), toes=(0.35 * max(0, sin(t * 16)), 0))
        put(mark, scale=1 if t >= HIT else 0)
        pw = a0 + Matrix.Rotation(-0.4, 3, "Z") @ V(0.78, 0.03, 2.05 + 0.15 * got)
        put(pap, pw if t > HIT + 0.2 else HIDE, (0, 0, -0.15), max(0.01, back(t, HIT + 0.2, HIT + 0.36)) if t > HIT + 0.2 else 1)
        for H, p, s_ in ((O1, V(-0.15, 2.0, 0), 0), (O2, V(-0.7, 3.15, 0), 2)):
            P(H, p, -0.75, lean=(0, 0.12, 0), hands=((0.35, 0.5, 1.35), (0.5, -0.3, 1.5)), head=(0.06 * sin(t * 2 + s_), 0.12, 0), lid=0.62, mouth=(0.7, 0.12), brow=-0.4)
        k = 0.09 * bump(t, HIT, HIT + 0.14)
        z = ease(t, 0.9, 1.6)
        cam((lerp(10.8, 8.6, z), lerp(0.1, 0.0, z), 2.9 + k), (0, lerp(0.15, -0.1, z), lerp(2.35, 2.5, z) + k), 42, 0.4, (0.3, 0.3, 2.4))
    return pose


def shot_home1():
    """back with his paper (and the stamp on his forehead): she is still talking and the glass is full"""
    hp = home(0.0)
    A, M, ph = creditor(), mum(), phone()
    mark = plate("stamp", 0.56, 0.28, A["hat"], (0.42, 0.0, 0.08))
    mark.rotation_euler = (0.14, -0.06, 0)
    pap = paper_plate("madhmoun", 0.62, 0.86)

    def pose(t):
        g = hp(t)
        m0 = V(-0.05, MY, 0)
        caller(M, ph, m0, 0.2, t, free=tuple(pspace(m0, 0.2, g)), joy=0.4)
        run = cl(t / 0.38)
        p = vlerp((-0.6, 3.6, 0), (0.45, 1.3, 0), run)
        see = ease(t, 0.52, 0.64)
        up = 0.35 * bump(t, 0.3, 0.55)
        P(A, p, lerp(-1.0, -0.35, ease(t, 0.25, 0.42)), hands=((0.55, 0.85, 2.35), (0.5, -0.55, 2.9)) if see < 0.5 else ((0.3, 0.6, 1.25), (0.35, -0.55, 1.35)), head=(0, 0.1 * see, -0.35 * see), lid=0.1 if see < 0.5 else 0.0, eye=1 + 0.28 * see, browup=1 - 0.3 * see, mouth=(1.35, 0.8) if see < 0.5 else (0.75, 1.5), look=(-0.35 * see, 0),
          **(step(t * 28, 0.5, 0.3) if run < 1 else {}))
        drop = max(0, t - 0.62)
        yw = lerp(-1.0, -0.35, ease(t, 0.25, 0.42))
        hd = p + Matrix.Rotation(yw, 3, "Z") @ V(0.68, 0.95, 2.6)
        put(pap, hd if drop == 0 else hd + V(0.5 * drop, 0.4 * sin(drop * 6), -2.4 * drop * drop - 0.8 * drop), (0.1 + drop * 2, 0.8 * drop, 0))
        z = ease(t, 0.55, 1.5)
        cam(vlerp((11.2, 0.3, 2.8), (9.0, 0.05, 2.65), z), (0, lerp(0.2, 0.05, z), lerp(1.95, 2.05, z)), 42, 0.4, (0.4, 0.2, 2))
    return pose


def shot_bac():
    """studies until the books bury him, then explodes out with the diploma"""
    ambient((0.4, 0.5, 0.95), 0.32)
    room(mat("cw", (0.16, 0.25, 0.6), 0.85), mat("cf_", (0.35, 0.18, 0.1), 0.7), 11, 6)
    win = mat("wn", (0.95, 0.75, 0.35), 0.3, emit=1.5)
    box("wn", (-2.82, -1.6, 4.0), (0.08, 1.5, 1.7), win, None, 0.02)
    for a_ in ((0.1, 1.7, 0.1), (0.1, 0.1, 1.9)):
        box("wx", (-2.76, -1.6, 4.0), a_, PAPER, None, 0.01)
    area("lamp", (1.5, 1.6, 4.4), (0.2, 0, 1.7), 300, 0.5, (1, 0.78, 0.45))
    area("key", (8, -3, 5), (0, 0, 2), 430, 3, (1, 0.95, 0.9))
    box("dt", (0.75, 0, 1.42), (1.3, 3.6, 0.1), WOOD, None, 0.03)
    for y in (-1.65, 1.65):
        box("dl", (0.75, y, 0.7), (1.1, 0.1, 1.4), WOOD, None, 0.02)
    A = creditor()
    cap = track(empty("mortar", (0, 0, 0), A["head"]))
    box("mb", (-0.05, 0, 1.22), (1.05, 1.05, 0.05), DARK, cap, 0.01)
    lathe("mc", [(0.42, 0.85), (0.43, 1.2), (0, 1.2)], DARK, cap, 40)
    tube("mt", [(0, 0, 1.26), (0.3, 0.5, 1.26), (0.32, 0.56, 0.85)], 0.025, DUCK, cap)
    r = random.Random(11)
    cols = [RED, TEAL, DUCK, PURPLE, GREEN, BLUE]
    books = []
    for i in range(26):
        s = -1 if i % 2 else 1
        k = i // 2
        o = track(empty("bk"))
        w, h = r.uniform(0.75, 0.95), 0.16
        box("bc", (0, 0, 0), (0.62, w, h), cols[i % 6], o, 0.015)
        box("bp", (0.02, 0, 0), (0.62, w - 0.06, h - 0.05), PAPER, o, 0.005)
        books.append((o, V(0.75 + r.uniform(-0.05, 0.05), s * (0.98 + r.uniform(-0.05, 0.05)), 1.47 + 0.08 + k * 0.163), 0.03 + k * 0.075, r.uniform(-0.2, 0.2), r))
    pen = track(tube("pen", [(0, 0, 0), (0.02, 0, 0.2), (0.05, 0, 0.42)], 0.022, BLUE))
    dip = paper_plate("bac", 1.6, 1.06)
    cf = confetti(50)
    WIN = 1.18

    def pose(t):
        go = ease(t, WIN, WIN + 0.16)
        jp = 0.45 * abs(sin(max(0, t - WIN) * 9))
        wr = 0.1 * sin(t * 55)
        P(A, (-0.15, 0, 0.75 * go), 0.0, hip=(0, 0, 1.02 + (0.22 + jp) * go), lean=(0.05 * sin(t * 9), 0.2 * (1 - go), 0), hands=((0.8, 0.35, 1.6), (0.85 + 0.05 * sin(t * 47), -0.2 + wr, 1.62)) if go < 0.4 else ((0.35, 0.55, 3.15 + jp), (0.35, -0.55, 3.15 + jp)), feet=SIT["feet"] if go < 0.4 else ((0.1, 0.28, 0.1 + jp), (0.1, -0.28, 0.1 + jp)),
          head=(0.08 * sin(t * 23), 0.18 * (1 - go), 0.15 * sin(t * 9) * (1 - go)), lid=0.42 * (1 - go), eye=1 + 0.18 * go, brow=0.7 * (1 - go), browup=go, mouth=(0.6, 0.2) if go < 0.4 else (1.4, 1.2), look=(0.0, -0.35 * (1 - go)))
        put(pen, (0.72 + 0.05 * sin(t * 47), -0.2 + wr, 1.55) if go < 0.4 else HIDE, (0, 0.3, 0))
        for o, p, b, a_, _ in books:
            q = cl((t - b) / 0.14)
            f = t - WIN
            if f > 0:  # they fly
                put(o, p + V(1.2 * f, (1 if p.y > 0 else -1) * (2.6 + 0.8 * p.z) * f, 2.2 * f - 5.5 * f * f), (f * (3 + a_ * 9), f * 5, a_ + f * 4))
            else:
                put(o, p + V(0, 0, 3.4 * (1 - q) ** 2) if q > 0 else HIDE, (0, 0, a_))
        put(dip, V(0.35, 0, 0.75 + 1.02 + 0.22 + jp + 2.42) if go > 0.4 else HIDE, (0.06 * sin(t * 13), 0, 0), max(0.01, back(t, WIN, WIN + 0.18)) if go > 0 else 1)
        put(cap, scale=1 if go > 0.3 else 0.001)
        put(A["hat"], scale=1 if go <= 0.3 else 0.001)
        burst(cf, t, WIN, (1.0, 0, 3.0))
        z = ease(t, WIN - 0.05, WIN + 0.25)
        cam((lerp(8.4, 11.2, z), 0, lerp(2.9, 3.2, z)), (0, 0, lerp(2.3, 2.95, z)), 42, 0.4, (0.2, 0, 2.5))
    return pose


def shot_home2():
    """back with the diploma: ankle-deep tea, a red-hot phone, still talking"""
    hp = home(0.38)
    A, M, ph = creditor(), mum(), phone()
    put(A["hat"], scale=0.001)
    cap = empty("mortar", (0, 0, 0), A["head"])
    box("mb", (-0.05, 0, 1.22), (1.05, 1.05, 0.05), DARK, cap, 0.01)
    lathe("mc", [(0.42, 0.85), (0.43, 1.2), (0, 1.2)], DARK, cap, 40)
    tube("mt", [(0, 0, 1.26), (0.3, 0.5, 1.26), (0.32, 0.56, 0.85)], 0.025, DUCK, cap)
    dip = paper_plate("bac", 1.15, 0.76)
    hot = mat("hot", (1, 0.03, 0.0), 0.4, emit=1.1)
    for o in ph.children:
        if o.name.startswith("ph"):
            o.data.materials[0] = hot
    smk = smoke(16, (0.35, 0.34, 0.36), 0.05)

    def pose(t):
        g = hp(t)
        m0 = V(-0.05, MY, 0)
        caller(M, ph, m0, 0.2, t, free=tuple(pspace(m0, 0.2, g)), joy=0.7)
        w = m0 + Matrix.Rotation(0.2, 3, "Z") @ ph.location
        for i, o in enumerate(smk):
            b = -0.6 + i * 0.16
            puff_at(o, t, b, w + V(-0.05, 0.05, 0.3), (0.1, 0.35 * sin(i * 2), 1.5), 0.8, 0.08, 0.26)
        run = cl(t / 0.42)
        p = vlerp((-0.6, 3.6, 0), (0.45, 1.35, 0), run)
        see = ease(t, 0.6, 0.72)
        fall = ease(t, 1.1, 1.3)
        yw = lerp(-1.0, -0.3, ease(t, 0.28, 0.45))
        P(A, p, yw, hip=(0, 0, 1.24 - 0.12 * see), lean=(0, 0.12 * see, 0), hands=((0.45, 0.62, 3.0), (0.45, -0.45, 3.0)) if see < 0.5 else ((0.55, 0.62, 1.5), (0.55, -0.5, 1.5)), head=(0, 0.1 * see, -0.38 * see), lid=0.1 if see < 0.5 else 0, eye=1 + 0.3 * see, browup=1, brow=-0.5 * see, mouth=(1.4, 1.0) if see < 0.5 else (0.7, 1.6), look=(-0.35 * see, 0),
          **(step(t * 28, 0.5, 0.35) if run < 1 else {}))
        put(dip, p + Matrix.Rotation(yw, 3, "Z") @ (V(0.6, 0.08, 3.25) if see < 0.5 else V(0.75, 0.08, 1.45)), (0, 0.25 * see, yw))
        z = ease(t, 0.65, 1.7)
        cam(vlerp((11.4, 0.35, 2.9), (9.3, 0.25, 2.75), z), (0, lerp(0.2, 0.22, z), lerp(2.0, 2.15, z)), 42, 0.4, (0.4, 0.0, 2))
    return pose


def shot_build():
    """a whole house under his feet, from the ground to the roof"""
    S.world()
    S.sun()
    box("ground", (0, 0, -0.1), (60, 60, 0.2), mat("sand", (0.75, 0.55, 0.32), 0.95), None, 0.01)
    leaf = mat("leafg", (0.05, 0.3, 0.04), 0.7)
    for y, s in ((-4.6, 1.3), (4.4, 1.1)):
        tube("trk", [(-3, y, 0), (-3.1, y + 0.1, 1.2), (-3, y, 2.4)], 0.2, BROWN)
        for i in range(9):
            sphere("ol", (-3 + 0.7 * cos(i * 2.4), y + 0.8 * sin(i * 2.4), 2.8 + 0.25 * (i % 4)), s * 0.75, leaf, None, 20, 12)
    A = creditor()
    lathe("helm", [(0.5, 0.0), (0.52, 0.03), (0.47, 0.06), (0.44, 0.24), (0.3, 0.42), (0, 0.5)], DUCK, A["head"], 48).location = (-0.05, 0, 0.72)
    put(A["hat"], scale=0.001)
    FL, HF, BW = [], 2.5, 3.6
    brickm = mat("bk2", (0.75, 0.25, 0.09), 0.9)
    N, L = brickm.node_tree.nodes, brickm.node_tree.links
    g_, sp, cb, tx = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ"), N.new("ShaderNodeTexBrick")
    L.new(g_.outputs["Object"], sp.inputs[0])
    L.new(sp.outputs[1], cb.inputs[0])
    L.new(sp.outputs[2], cb.inputs[1])
    L.new(cb.outputs[0], tx.inputs["Vector"])
    for k, c in (("Color1", (0.78, 0.25, 0.08, 1)), ("Color2", (0.62, 0.17, 0.05, 1)), ("Mortar", (0.75, 0.72, 0.66, 1))):
        tx.inputs[k].default_value = c
    tx.inputs["Scale"].default_value, tx.inputs["Brick Width"].default_value, tx.inputs["Row Height"].default_value, tx.inputs["Mortar Size"].default_value = 1, 0.5, 0.25, 0.018
    L.new(tx.outputs[0], S.bsdf(brickm).inputs["Base Color"])
    glass = mat("gls", (0.08, 0.25, 0.4), 0.08, coat=1)
    for i in range(3):
        f = track(empty("flr"))
        box("wl", (0, 0, HF / 2), (2.4, BW, HF - 0.16), brickm if i else WALL, f, 0.01)
        box("sl", (0, 0, HF - 0.08), (2.7, BW + 0.3, 0.18), CONC, f, 0.02)
        for y in ((-1.05, 1.05) if i else (1.05,)):
            box("wi", (1.2, y, 1.35), (0.06, 0.85, 1.05), glass, f, 0.01)
            box("ws", (1.24, y, 0.78), (0.2, 1.05, 0.1), TRIM, f, 0.01)
            for s in (1, -1):
                box("sh", (1.25, y + s * 0.62, 1.35), (0.06, 0.36, 1.1), BLUE, f, 0.01)
        if not i:
            box("dr", (1.2, -0.75, 0.95), (0.08, 1.05, 1.9), BLUE, f, 0.02)
            for a_ in range(5):
                for b_ in range(3):
                    sphere("sd", (1.26, -1.1 + b_ * 0.35, 0.3 + a_ * 0.35), 0.04, S.GOLD, f, 12, 8)
        FL.append(f)
    dish = track(empty("dish"))
    lathe("ds", [(0, 0), (0.3, 0.06), (0.5, 0.2), (0.48, 0.21), (0.0, 0.03)], PAPER, dish, 32)
    dust = smoke(18, (0.85, 0.75, 0.6))
    tro = track(empty("tro"))
    obj("tr", [(0, -0.14, 0.28), (0, 0.14, 0.28), (0, 0.0, 0.66)], [(0, 1, 2)], METAL, tro, False)
    tube("th", [(0, 0, 0), (0, 0, 0.16), (0, 0, 0.3)], 0.035, WOOD, tro)
    B = (0.3, 0.78, 1.26)

    def pose(t):
        z = 0
        for i, f in enumerate(FL):
            k = back(t, B[i] - 0.1, B[i] + 0.1, 1.4) if t > B[i] - 0.1 else 0
            sq = 1 + 0.12 * bump(t, B[i], B[i] + 0.2)
            put(f, (0, 0, i * HF) if k > 0 else HIDE, None, (sq, sq, max(0.001, k)))
            z += HF * k
        jump = 0.35 * sum(bump(t, b - 0.1, b + 0.22) for b in B)
        done = ease(t, 1.5, 1.62)
        wv = t * 30
        P(A, (0.35, 0.25, z + jump), 0.1, hip=(0, 0, 1.24 - 0.2 * abs(sin(t * 13)) * (1 - done)), lean=(0, 0.25 * (1 - done), 0), hands=((0.7, 0.4, 1.7 + 0.3 * sin(wv)), (0.7, -0.4, 1.7 - 0.3 * sin(wv))) if done < 0.5 else ((0.3, 0.9, 1.4), (0.3, -0.75, 3.05)), head=(0.05 * sin(wv), 0.15 * (1 - done), 0), lid=0.2, eye=1.05, brow=0.5 * (1 - done), browup=done, mouth=(1.0, 0.5) if done < 0.5 else (1.4, 0.7))
        hd = V(0.35, 0.25, z + jump) + Matrix.Rotation(0.1, 3, "Z") @ (V(0.75, -0.4, 1.75 - 0.3 * sin(wv)) if done < 0.5 else V(0.35, -0.78, 3.1))
        put(tro, hd, (0, 0.6 * (1 - done), 0))
        put(dish, (-0.2, -1.3, 3 * HF + 0.35), (0.5, 0.9, 0), max(0.001, back(t, 1.5, 1.66)) if t > 1.5 else 0.001)
        for i, o in enumerate(dust):
            q = random.Random(i)
            b = B[i % 3]
            puff_at(o, t, b + 0.04, (1.5, q.uniform(-2, 2), (i % 3) * HF + 0.2), (0.6, q.uniform(-1, 1), 0.3), 0.5, 0.1, 0.42)
        e = ease(t, 0.1, 1.5)
        sh = 0.08 * sum(bump(t, b + 0.02, b + 0.14) for b in B)
        cam((lerp(11.5, 17.5, e), 0, lerp(2.4, 6.4, e) + sh), (0, 0, lerp(2.1, 5.4, e) + sh), 38, 0.6, (0.5, 0, z + 2))
    return pose


def shot_home3():
    """'come on, I'll let you go!' ... his hands nearly touch the phone ... no"""
    hp = home(0.5)
    A, M, ph = creditor(), mum(), phone()
    lathe("helm", [(0.5, 0.0), (0.52, 0.03), (0.47, 0.06), (0.44, 0.24), (0.3, 0.42), (0, 0.5)], DUCK, A["head"], 48).location = (-0.05, 0, 0.72)
    put(A["hat"], scale=0.001)
    r = random.Random(3)
    for i in range(9):  # cement on his face and shirt
        sphere("cem", (0.36 + 0.06 * r.random(), r.uniform(-0.3, 0.3), r.uniform(0.0, 0.75)), (0.05, r.uniform(0.04, 0.08), r.uniform(0.03, 0.07)), CONC, A["head"], 12, 8)
    key = track(empty("key"))
    lathe("kr", [(0.1, -0.02), (0.15, 0), (0.1, 0.02), (0.07, 0), (0.1, -0.02)], S.GOLD, key, 24).rotation_euler = (0, pi / 2, 0)
    box("ks", (0, 0, -0.3), (0.035, 0.05, 0.36), S.GOLD, key, 0.005)
    box("kt", (0, 0.06, -0.42), (0.035, 0.1, 0.05), S.GOLD, key, 0.005)
    cf = confetti(50, 4)
    HAY, OFF, BACK = 1.22, 1.55, 2.2  # "hayya nkhallik", phone leaves the ear, goes back

    def pose(t):
        g = hp(t, 1 if t < HAY - 0.1 else 0)
        m0 = V(-0.05, MY, 0)
        run = cl((t + 0.05) / 0.42)
        p = vlerp((-0.6, 3.4, 0), (0.4, 1.3, 0), run)
        hope = ease(t, HAY + 0.05, HAY + 0.25)
        no = ease(t, BACK, BACK + 0.14)
        off = ease(t, OFF - 0.12, OFF + 0.12) * (1 - ease(t, BACK - 0.1, BACK + 0.06))
        caller(M, ph, m0, 0.2, t, free=tuple(pspace(m0, 0.2, g)) if t < HAY - 0.1 else None, joy=0.5 * no, head=(0, 0, 0.45 * off), look=(0.3 * off, 0), quiet=0)
        if off > 0.01:  # she holds it out... just out of reach
            q0, e0 = ph.location.copy(), ph.rotation_euler.copy()
            tgt = V(0.95, 0.85, 2.0)
            q = q0.lerp(tgt, off)
            hh = tuple(q + V(-0.06, -0.02 + 0.1 * (1 - off), -0.2))
            P(M, m0, 0.2, hip=(0, 0, 1.02), hands=(hh, (0.45, -0.4, 1.45)), feet=SIT["feet"], head=(0, 0, 0.5 * off), mouth=talk(t, 0.9), browup=0.6, lid=0.2, look=(0.2 * off, 0), lean=(0, 0.08 * off, 0))
            put(ph, q, (e0.x * (1 - off), e0.y * (1 - off), lerp(e0.z, 0.9, off)))
        reach = ease(t, OFF, OFF + 0.35) * (1 - no)
        jp = 0.28 * abs(sin(max(0, t - HAY - 0.1) * 10)) * hope * (1 - ease(t, OFF, OFF + 0.2))
        yw = lerp(-1.0, -0.45, ease(t, 0.2, 0.4))
        knee = ease(t, 2.55, 2.85)
        drop = ease(t, 3.0, 3.3)
        phw = m0 + Matrix.Rotation(0.2, 3, "Z") @ V(0.95, 0.85, 1.95)
        rh = pspace(p, yw, phw + V(0.05, 0.42, 0.02))
        h1 = vlerp((0.4, 0.62, 3.0), rh + V(0, 0.22, 0), reach) if hope > 0.5 else V(0.35, 0.6, 1.4)
        h2 = vlerp((0.4, -0.5, 3.0), rh + V(0, -0.12, 0), reach) if hope > 0.5 else V(0.62, -0.3, 2.2)
        if no > 0.5:
            h1, h2 = V(0.35, 0.55, 1.5 + 1.15 * (1 - knee)), V(0.35, -0.5, 1.5 + 1.15 * (1 - knee))
        P(A, p + V(0, 0, jp), yw, hip=(0, 0, 1.24 - 0.55 * knee), lean=(0, 0.2 * reach + 0.12 * knee, 0), hands=(tuple(h1), tuple(h2)), feet=((0.05, 0.22, 0.1), (0.05, -0.22, 0.1)) if knee < 0.05 else ((-0.25 * knee, 0.22, 0.1), (-0.25 * knee, -0.22, 0.1)), head=(0.1 * sin(t * 9) * no * (1 - knee), -0.12 * hope * (1 - no) + 0.1 * knee, -0.2),
          lid=(0.3 if hope < 0.5 else 0.05) if no < 0.5 else 0.0, eye=1 + 0.2 * hope * (1 - no) + 0.3 * no, browup=hope if no < 0.5 else 1, brow=-0.7 * no, mouth=((1.0, 0.25) if hope < 0.5 else (1.45, 0.9)) if no < 0.5 else (0.8, 1.6 - 0.9 * knee), look=(-0.3, 0), **(dict(step(t * 28, 0.5, 0.35)) if run < 1 and False else {}))
        kp = p + Matrix.Rotation(yw, 3, "Z") @ V(0.68, -0.3, 2.35)
        put(key, kp if t < HAY + 0.1 else HIDE, (0, 0, 0.3), 1.1)
        burst(cf, t, HAY + 0.08, (0.9, 0.9, 2.6), 3.0) if t < BACK + 0.5 else burst(cf, t, HAY + 0.08, (0.9, 0.9, 2.6), 3.0)
        z1, z2 = ease(t, HAY - 0.05, OFF + 0.4), ease(t, BACK + 0.05, BACK + 0.2)
        cp, ct = vlerp((11.0, 0.3, 2.8), (7.4, 0.35, 2.7), z1), vlerp((0, 0.2, 2.0), (0.2, 0.35, 2.35), z1)
        cam(vlerp(cp, (9.6, 0.15, 2.75), z2), vlerp(ct, (0, 0.15, 2.05), z2), 42, 0.4, (0.6, 0.4, 2.2))
    return pose


def kid(i):
    if i == 0:
        H = man(SKINA, mat("kr", (0.9, 0.08, 0.06), 0.7, sheen=0.3), JEANS, "short", "chechia mous", belly=0.1)
    elif i == 1:
        H = lady(SKINC, PINK, 0.1, True)
    else:
        H = man(SKINB, DUCK, DARK, "none", "", belly=0.35)
        sphere("dum", (0.52, 0, 0.13), (0.05, 0.13, 0.11), BLUE, H["head"])
        sphere("dum2", (0.6, 0, 0.13), (0.05, 0.05, 0.05), RED, H["head"])
        tube("curl", [(0, 0, 0.92), (0.05, 0.06, 1.1), (0.12, -0.02, 1.02)], 0.025, HAIR, H["head"])
    return H


def shot_wed():
    """marries; three kids pop out; they grow; he turns grey"""
    ambient((1.0, 0.8, 0.85), 0.42)
    room(mat("ww", (0.85, 0.3, 0.42), 0.85), mat("wf", (0.75, 0.6, 0.45), 0.6), 12, 6)
    area("top", (3, 0, 6.5), (0, 0, 1), 560, 3, (1, 0.92, 0.82))
    area("key", (9, -3, 5), (0, 0, 1.8), 520, 3, (1, 0.95, 0.9))
    r = random.Random(8)
    for i in range(70):  # an arch of flowers
        an = pi * i / 69
        sphere("fl", (-1.7 + r.uniform(-0.15, 0.15), 2.5 * cos(an) + r.uniform(-0.18, 0.18), 1.2 + 3.7 * sin(an) + r.uniform(-0.18, 0.18)), r.uniform(0.16, 0.27), [PINK, WHITEC, DUCK, RED][i % 4], None, 16, 10)
    gl = mat("bulbs", (1, 0.75, 0.3), 0.3, emit=6)
    for j in range(2):
        for i in range(15):
            sphere("bl", (-2.6, -4 + i * 0.58, 5.6 - 0.5 * sin(pi * i / 14) - j * 0.5), 0.06, gl, None, 12, 8)
    A, B, OA = man(SKINA, SUIT, SUIT, "short", "chechia mous", belly=0.12, short_sleeves=False), lady(SKINC, WHITEC, 0.0, True), man(SKINA, SUIT, SUIT, "grey", "chechia mous", belly=0.3, short_sleeves=False)
    box("sh", (0.36, 0, 0.62), (0.06, 0.24, 0.55), WHITEC, A["hip"], 0.03)
    sphere("bow", (0.4, 0, 0.88), (0.05, 0.13, 0.06), RED, A["hip"], 20, 12)
    bq = track(empty("bq"))
    for i in range(12):
        sphere("bf", (0.12 * cos(i * 2.4) * (i / 12) ** .5 * 1.6, 0.2 * sin(i * 2.4) * (i / 12) ** .5 * 1.3, 0.05 + 0.06 * (i % 3)), 0.1, [PINK, RED, WHITEC][i % 3], bq, 14, 10)
    KS = [kid(i) for i in range(3)]
    cf = confetti(50, 6)
    dust = smoke(18, (0.95, 0.92, 0.95), 0.25)
    POP, GROW = (0.92, 1.12, 1.32), 1.72
    KP = (V(1.55, -1.15, 0), V(1.55, 1.2, 0), V(1.9, 0.03, 0))

    def pose(t):
        old = t > GROW + 0.1
        gr = back(t, GROW, GROW + 0.2)if t > GROW else 0
        b = 0.12 * abs(sin(t * 9)) * (t < 0.9)
        shock = ease(t, 0.95, 1.1)
        kw = dict(hands=((0.35, 0.62, 1.3), (0.42, -0.45, 1.5)), head=(0, 0.12 * shock, 0.1 * sin(t * 8)), lid=0.12, eye=1 + 0.15 * shock, browup=0.5 + 0.5 * shock, mouth=(1.35, 0.6) if t < 0.95 else (0.9, 0.9 + 0.3 * sin(t * 9)), look=(0, -0.35 * shock))
        P(A, (0, -0.72, b) if not old else HIDE, 0.1, **kw)
        kw.update(lean=(0, 0.12, 0), lid=0.22, brow=-0.6, mouth=(0.8, 0.3))
        P(OA, (0, -0.72, 0) if old else HIDE, 0.1, **kw)
        P(B, (0, 0.75, b), -0.1, hands=((0.62, 0.12, 1.75), (0.62, -0.12, 1.75)), head=(0, 0.08 * shock, 0.12 * sin(t * 8 + 1)), lid=0.12, eye=1 + 0.12 * shock, browup=0.5, mouth=(1.3, 0.5) if t < 0.95 else (0.9, 0.8), look=(0, -0.35 * shock))
        put(bq, V(0.72, 0.68, 1.85 + b) if t < 0.95 else V(0.72 + 0.6 * (t - 0.95), 0.68, 1.85 + 3.0 * (t - 0.95) - 6 * (t - 0.95) ** 2))
        for i, H in enumerate(KS):
            k = back(t, POP[i] - 0.04, POP[i] + 0.12) if t > POP[i] - 0.04 else 0
            s = (0.44 + 0.24 * gr) * k
            j = 0.14 * abs(sin(t * 12 + i))
            P(H, KP[i] + V(0, 0, j) if k > 0 else HIDE, (0.25, -0.25, 0)[i], hands=((0.4, 0.75, 2.4 + 0.3 * sin(t * 19 + i)), (0.4, -0.75, 2.4 - 0.3 * sin(t * 19 + i))), lid=0.08, eye=1.1, browup=0.7, mouth=(1.3, 1.0) if i < 2 else (0.01, 0.01), scale=max(0.001, s), head=(0.12 * sin(t * 11 + i), 0, 0))
        for i, o in enumerate(dust):
            k = i % 3
            an = i * 1.05
            puff_at(o, t, (POP[k] if i < 9 else GROW) - 0.03, KP[k] + V(0.3, 0, 0.6), (0.5, 0.9 * cos(an), 0.8 * sin(an)), 0.4, 0.15, 0.4)
        burst(cf, t, 0.12, (0.8, 0, 2.9), 3.2)
        z = ease(t, 0.8, 1.2)
        cam((lerp(10.4, 11.2, z), 0, lerp(2.9, 2.8, z)), (0, 0, lerp(2.35, 2.05, z)), 42, 0.4, (0.8, 0, 2))
    return pose


def shot_home4():
    """the whole family comes back, he is old, the tea is at the sofa: they have only started"""
    hp = home(0.82)
    A, M, ph = old_son(), mum(), phone()
    KS = [kid(i) for i in range(3)]
    cane = track(empty("cane"))
    tube("cn", [(0, 0, 0), (0, 0, 0.8), (0, 0, 1.45)], 0.04, WOOD, cane)
    tube("cn2", [(0, 0, 1.45), (0.1, 0, 1.56), (0.22, 0, 1.45)], 0.04, WOOD, cane)
    ring = track(lathe("ringk", [(0.5 + 0.17 * cos(q * pi / 8), 0.17 * sin(q * pi / 8)) for q in range(17)], PINK, None, 40))
    MZ, TB = 0.75, 1.65

    def pose(t):
        g = hp(t)
        m0 = V(-0.05, MY, 0)
        laugh = ease(t, TB - 0.05, TB + 0.1)
        caller(M, ph, m0, 0.2, t, free=tuple(pspace(m0, 0.2, g)) if laugh < 0.5 else None, joy=0.6 + 0.6 * laugh, feet=tuple((0.62 + 0.55 * laugh, s * 0.24, 0.1 + 1.0 * laugh) for s in (1, -1)), mouth=talk(t, 1.2) if laugh < 0.5 else (1.4, 0.9 + 0.35 * sin(t * 26)), lid=0.16 if laugh < 0.5 else 0.75)
        run = cl(t / 0.5)
        see = ease(t, MZ, MZ + 0.12)
        p = vlerp((-0.6, 3.3, 0), (-0.1, 1.15, 0), run)
        P(A, p, -0.4, hip=(0, 0, 1.2), lean=(0, 0.16, 0), hands=((0.4, 0.55, 1.5), (0.55, -0.4, 1.6)) if see < 0.5 else ((0.35, 0.5, 2.72), (0.35, -0.5, 2.72)), head=(0.12 * sin(t * 13) * see, -0.1 * see, -0.25), lid=0.45 * (1 - see), eye=1 + 0.3 * see, browup=see, brow=-0.6 * see, mouth=(0.9, 0.3) if see < 0.5 else (0.8, 1.6), look=(-0.3 * see, 0), **(step(t * 22, 0.35, 0.2) if run < 1 else {}))
        cw = p + Matrix.Rotation(-0.4, 3, "Z") @ V(0.62, -0.42, 0.15)
        q = max(0, t - MZ)
        put(cane, cw + V(0.3 * q, 0, 0), (0.0, min(1.35, 5 * q), 0))
        for i, H in enumerate(KS):
            kp = (V(1.35, 0.7, 0.55), V(0.95, 2.0, 0.35), V(2.15, 1.55, 0.72))[i]
            st = kp + V(-0.5, 3.0, 0) * (1 - cl((t - 0.05 * i) / 0.55))
            bob = 0.06 * sin(t * 6 + i * 2)
            P(H, st + V(0, 0, bob), (-0.35, -0.5, -0.2)[i], scale=(0.62, 0.62, 0.5)[i], hands=((0.35, 0.8, 1.9), (0.35, -0.8, 1.9)) if see < 0.5 else ((0.3, 0.52, 2.72), (0.3, -0.52, 2.72)), head=(0.1 * sin(t * 9 + i), -0.05, -0.2), lid=0.0 if see > 0.5 else 0.15, eye=1 + 0.25 * see, browup=0.4 + 0.6 * see, mouth=((1.2, 0.6) if see < 0.5 else (0.75, 1.5)) if i < 2 else (0.01, 0.01), look=(-0.3 * see, 0.1))
        put(ring, V(2.15, 1.55, 0.98 + 0.06 * sin(t * 6 + 4)) + V(-0.5, 3.0, 0) * (1 - cl((t - 0.1) / 0.55)))
        z1, z2 = ease(t, MZ - 0.05, MZ + 0.25), ease(t, TB - 0.12, TB + 0.12)
        c1, t1 = vlerp((11.4, 0.4, 3.0), (10.2, 0.35, 2.9), z1), V(0, 0.3, 2.0)
        cam(vlerp(c1, (6.6, MY + 0.35, 2.75), z2), vlerp(t1, (0, MY + 0.2, 2.25), z2), 42, 0.4, vlerp((0.5, 0.4, 2), (0.2, MY, 2.3), z2))
    return pose


# ---------------------------------------------------------------- the street seen from the first floor: two windows
WZ0, WZ1 = 1.55, 4.3


def facade(paint, shut, ys, plinth=None):
    """wall on x = 0 looking at +X, open windows at each y"""
    HW = 0.88
    edges = [-9] + [v for y in ys for v in (y - HW, y + HW)] + [9]
    for i in range(0, len(edges), 2):
        box("w", (-0.25, (edges[i] + edges[i + 1]) / 2, 1), (0.5, edges[i + 1] - edges[i], 16), paint, None, 0.004)
    out = []
    for y in ys:
        box("wu", (-0.25, y, (WZ1 + 9) / 2), (0.5, 2 * HW, 9 - WZ1), paint, None, 0.004)
        box("wd", (-0.25, y, (WZ0 - 7) / 2), (0.5, 2 * HW, WZ0 + 7), paint, None, 0.004)
        box("sill", (0.12, y, WZ0 - 0.06), (0.5, 2 * HW + 0.35, 0.14), TRIM, None, 0.03)
        box("lint", (0.05, y, WZ1 + 0.12), (0.25, 2 * HW + 0.35, 0.24), TRIM, None, 0.03)
        g = []
        for s in (1, -1):
            h = track(empty("shh", (0.03, y + s * HW, 0)))
            box("shb", (0.02, -s * HW / 2, (WZ0 + WZ1) / 2), (0.08, HW - 0.02, WZ1 - WZ0), shut, h, 0.015)
            for i in range(9):
                box("slat", (0.07, -s * HW / 2, WZ0 + 0.22 + i * 0.25), (0.03, HW - 0.2, 0.08), shut, h, 0.008)
            g.append((h, s))
        out.append(g)
    for z in (-3.6, 6.9):  # the other floors, closed
        for y in (-1.6, 1.6):
            box("cl", (0.0, y, z), (0.1, 1.5, 2.3), shut, None, 0.02)
            box("cs", (0.1, y, z - 1.25), (0.4, 1.9, 0.12), TRIM, None, 0.03)
            for i in range(9):
                box("slat", (0.07, y, z - 0.95 + i * 0.23), (0.04, 1.3, 0.08), shut, None, 0.008)
    r = random.Random(4)
    leafm, v, f = mat("leafb", (0.05, 0.3, 0.04), 0.6), [], []
    for _ in range(2400):  # bougainvillea along the top
        y = r.uniform(-3.6, 3.6)
        c = V(r.uniform(0.03, 0.4), y, 5.62 - abs(r.gauss(0, 0.33)) * (0.35 + 1.1 * abs(y) / 3))
        a_, u = V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)).normalized(), V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)).normalized()
        q, b0 = r.uniform(0.06, 0.12), len(v)
        v += [tuple(c - a_ * q), tuple(c + u * q * 0.8), tuple(c + a_ * q), tuple(c - u * q * 0.8)]
        f.append((b0, b0 + 1, b0 + 2, b0 + 3))
    bo = obj("boug", v, f, PINK, None, False)
    bo.data.materials.append(leafm)
    for i, pl in enumerate(bo.data.polygons):
        pl.material_index = 1 if i % 3 == 0 else 0
    box("dark", (-2.4, 0, 1), (0.1, 18, 16), mat("inroom", (0.5, 0.26, 0.07), 0.9))
    return out


def geranium(y, z, x=0.28):
    clay, leaf = mat("clay", (0.65, 0.22, 0.08), 0.8), mat("leafg", (0.05, 0.3, 0.04), 0.7)
    p = lathe("pot", [(0, 0), (0.11, 0), (0.15, 0.22), (0.17, 0.22), (0.17, 0.27), (0, 0.25)], clay, None, 24)
    p.location = (x, y, z)
    r = random.Random(int(y * 10))
    for i in range(16):
        a_ = r.uniform(0, 6.28)
        sphere("ge", (x + 0.16 * cos(a_), y + 0.17 * sin(a_), z + 0.32 + r.uniform(0, 0.2)), 0.07, leaf if i % 2 else RED, None, 12, 8)


def shutters(pair, k):
    for h, s in pair:
        put(h, rot=(0, 0, s * 2.75 * k))


def shot_win():
    """he throws the window open and finally breathes"""
    S.world()
    S.sun()
    sh = facade(mat("ochre", (0.72, 0.44, 0.14), 0.88), BLUE, (0,))
    for y in (-1.45, 1.5):
        geranium(y, 0.9, 0.2)
        box("shelf", (0.2, y, 0.86), (0.4, 0.5, 0.07), WOOD, None, 0.01)
    A = old_son()
    smk = smoke(18, (0.95, 0.95, 0.97), 0.3)

    def pose(t):
        op = back(t, 0.12, 0.34, 1.2) if t > 0.12 else 0
        shutters(sh[0], cl(op, 0, 1.08))
        lean = ease(t, 0.2, 0.42)
        br = ease(t, 0.65, 1.12)
        ex = ease(t, 1.3, 1.5)
        P(A, (lerp(-1.1, -0.42, lean), 0, 0.55), 0.0, hip=(0, 0, 1.24 + 0.06 * br * (1 - ex)), lean=(0, 0.12 - 0.22 * br * (1 - ex), 0), hands=((0.55, 0.66, 1.5), (0.55, -0.66, 1.5)) if br < 0.1 else ((0.55, 0.66, 1.55 + 0.5 * br * (1 - ex)), (0.55, -0.66, 1.55 + 0.5 * br * (1 - ex))), head=(0, 0.05 - 0.35 * br * (1 - ex), 0), lid=0.3 + 0.65 * br * (1 - ex) - 0.15 * ex, browup=br, mouth=(0.7, 0.2) if ex < 0.3 else (1.45, 0.35),
          scale=1 + 0.04 * br * (1 - ex))
        put(A["hip"], None, None, (1 + 0.16 * br * (1 - ex), 1 + 0.16 * br * (1 - ex), 1))
        for i, o in enumerate(smk):  # the hot air of the room goes out first
            q = random.Random(i)
            puff_at(o, t, 0.16 + 0.025 * i, (0.1, q.uniform(-0.7, 0.7), q.uniform(1.9, 3.6)), (2.0, q.uniform(-0.9, 0.9), 0.5), 0.5, 0.15, 0.4)
        z = ease(t, 0.4, 1.7)
        cam((lerp(10.5, 7.6, z), 0, 3.0), (0, 0, lerp(2.75, 2.95, z)), 42, 0.4, (0.2, 0, 3))
    return pose


def shot_opp():
    """right in front of him: the aunt, on the phone. 'Shhhh!'"""
    S.world()
    S.sun()
    sh = facade(mat("pinkw", (0.72, 0.3, 0.24), 0.88), DOORG, (0.25,))
    for y in (-1.25, 1.75):
        geranium(y, 0.9, 0.2)
        box("shelf", (0.2, y, 0.86), (0.4, 0.5, 0.07), WOOD, None, 0.01)
    U, ph, A = aunt(), phone(), old_son()
    no_legs(U)
    smk = smoke(10, (1, 1, 1), 0.3)
    SH = 1.6

    def pose(t):
        shutters(sh[0], 1)
        see = ease(t, SH - 0.22, SH - 0.08)
        lean = ease(t, SH - 0.05, SH + 0.1)
        u0 = V(-0.45 + 0.3 * lean, 0.25, 0.5)
        jig = 0.02 * sin(t * 50) * lean
        fing = (0.62, -0.06, 2.42)
        caller(U, ph, u0, -0.05, t, hip=(0, 0, 1.24), feet=((0.02, 0.22, 0.1), (0.02, -0.22, 0.1)), free=None if see < 0.5 else fing, joy=0.5 * (1 - see), quiet=see, mouth=talk(t, 1.2) if see < 0.5 else (0.55, 0.3), brow=0.95 * see, browup=0.6 * (1 - see), lid=0.16 if see < 0.5 else 0.22, eye=1 + 0.12 * lean, look=(0.25 * sin(t * 3) * (1 - see), 0), head=(jig, 0.05 * lean, 0))
        if see >= 0.5:
            hand_q(U, 1, (0.05, 0.25, 1), (0, 1, 0))
        for i, o in enumerate(smk):
            q = random.Random(i)
            puff_at(o, t, SH + 0.03 * i, (1.5, 0.3 + (0.75 if i % 2 else -0.75), 2.95), (3.2, q.uniform(-1.0, 1.0), q.uniform(-0.4, 0.5)), 0.4, 0.06, 0.24)
        pt = bump(t, 0.0, 0.5)
        P(A, (6.0 + 0.12 * lean, -1.0, 0.1), pi - 0.12, hands=((0.35, 0.6, 1.4), (0.35, -0.6, 1.4)) if t < 0.4 else ((0.3, 0.55, 2.7), (0.3, -0.55, 2.7)), head=(0.06 * sin(t * 15) * (t > 0.4), 0.05 - 0.2 * lean, 0), lid=0, eye=1.2)
        z, z2 = ease(t, 0.1, 1.1), ease(t, SH - 0.1, SH + 0.1)
        cam(vlerp(vlerp((12.6, 0.0, 3.3), (10.8, 0.1, 3.2), z), (8.4, 0.5, 3.1), z2), vlerp(vlerp((0, 0.0, 2.75), (0, 0.15, 2.8), z), (0, 0.3, 3.0), z2), 42, 0.7, (0.1, 0.25, 3))
    return pose


def shot_fall():
    """mum too: 'Shhhh!'. He gives up, falls out of the window, the tea follows"""
    S.world()
    S.sun()
    sh = facade(mat("ochre", (0.72, 0.44, 0.14), 0.88), BLUE, (-1.32, 1.32))
    A, M, ph = old_son(), mum(), phone()
    no_legs(M)
    holder = track(empty("hold"))
    A["root"].parent = holder
    tea = track(empty("fallt"))
    n, m = 16, 40
    vv, ff = [], []
    for i in range(m + 1):
        for j in range(n + 1):
            q, y = i / m, (j / n - 0.5)
            vv.append((0.4 + 0.75 * min(1, q * 5) ** 0.6 + 0.05 * sin(j * 1.1 + i * 0.35), y * (1.6 + 0.5 * q) + 0.06 * sin(i * 0.5), WZ0 + 0.35 - 0.3 * min(1, q * 6) - 9 * q * q - 0.4 * q))
    for i in range(m):
        for j in range(n):
            ff.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))
    TEAF = mat("teaf", (0.62, 0.2, 0.02), 0.12, coat=1, emit=0.12)
    o = obj("wf", vv, ff, TEAF, tea)
    o.location = (0, 1.32, 0)
    lip = track(sphere("lip", HIDE, (0.6, 0.8, 0.22), TEAF))
    ducks = [duck(1.1) for _ in range(3)]
    drops = [track(empty("drop")) for _ in range(34)]
    for i, d_ in enumerate(drops):
        sphere("dr", (0, 0, 0), (0.07, 0.07 + 0.02 * (i % 3), 0.16 + 0.05 * (i % 4)), TEAL if False else TEAF, d_, 14, 10)
    dust = smoke(16, (0.85, 0.75, 0.6))
    SHH, FALL, BUM, FLOW = 0.12, 0.72, 1.12, 1.18

    def pose(t):
        for p in sh:
            shutters(p, 1)
        s = ease(t, SHH, SHH + 0.12) * (1 - ease(t, 0.95, 1.1))
        m0 = V(-0.4 + 0.25 * s, -1.32, 0.5)
        caller(M, ph, m0, 0.1, t, hip=(0, 0, 1.24), feet=((0.02, 0.22, 0.1), (0.02, -0.22, 0.1)), free=(0.62, -0.06, 2.42) if s > 0.4 else None, quiet=1 if s > 0.4 else 0, mouth=(0.55, 0.3) if s > 0.4 else talk(t, 1.25), brow=0.9 * s, lid=0.2, joy=0.6 * (1 - s), head=(0, 0, 0.45 * s), look=(0.3 * s, 0), browup=0.6 * (1 - s))
        if s > 0.4:
            hand_q(M, 1, (0.05, 0.25, 1), (0, 1, 0))
        f = cl((t - FALL) / (BUM - FALL + 0.1))
        tw = ease(t, 0.35, FALL)
        piv = V(-0.1, 1.32, 1.6)
        put(holder, piv + V(0.75 * f, 0, -9.5 * f * f), (0, 1.35 * ease(t, FALL - 0.1, FALL + 0.12) + 1.6 * f, 0))
        P(A, V(-0.35, 0, 0.5 - 1.6), -0.12 * (1 - tw), hands=((0.3, 0.55, 2.7), (0.3, -0.55, 2.7)) if tw < 0.6 else ((0.4, 0.95, 2.6 + 0.4 * sin(t * 30) * (f > 0)), (0.4, -0.95, 2.6 - 0.4 * sin(t * 30) * (f > 0))), head=(0.2 * sin(t * 12) * tw, 0.1 - 0.3 * tw, -0.3 * (1 - tw)), lid=0.0 if tw < 0.7 else 0.55, eye=1.25, browup=1, brow=-0.6, mouth=(0.8, 1.2) if tw < 0.7 else (1.0, 0.4),
          look=(-0.3, 0) if tw < 0.3 else (0.35 * sin(t * 16), 0.35 * cos(t * 16)))
        hq = max(0, t - FALL - 0.12)  # the chechia stays in the air a moment
        put(A["hat"], scale=1)
        k = ease(t, FLOW, FLOW + 0.25)
        put(tea, (0, 0, 7.5 * (1 - k)) if False else (0, 0, 0) if k > 0 else HIDE, None, (1, 1, 1))
        o.scale = (1, 1, 1)
        put(lip, (0.0, 1.32, WZ0 + 0.12) if k > 0 else HIDE, None, (0.6, 0.82 + 0.03 * sin(t * 20), 0.05 + 0.24 * k))
        put(tea, (0.02 * sin(t * 25), 0, (1 - k) * WZ0 * 0.9) if k > 0 else HIDE, None, (max(0.05, k), 1, max(0.02, k)))
        for i, d in enumerate(ducks):
            q = t - FLOW - 0.18 - 0.24 * i
            if q < 0:
                put(d, HIDE)
                continue
            r_ = cl(q / 0.3)
            g = max(0, q - 0.3)
            put(d, (lerp(-0.6, 1.0, r_) + 0.6 * g, 1.32 + (0.35, -0.3, 0.1)[i], WZ0 + 0.35 - 6.5 * g * g), (0.2 * sin(q * 9), 1.1 * cl(g * 4), 0.3 * (i - 1)))
        for i, d in enumerate(drops):
            q = random.Random(i + 50)
            ph_ = t - FLOW - 0.1 - 0.5 * q.random()
            g = ph_ % 0.62 if ph_ > 0 else 0
            put(d, (1.15 + 0.6 * g + 0.3 * q.random(), 1.32 + q.uniform(-1.05, 1.05), WZ0 + 0.25 - 1.2 * g - 9 * g * g) if ph_ > 0 else HIDE)
        for i, p in enumerate(dust):
            q = random.Random(i)
            puff_at(p, t, BUM + 0.02 * (i % 5), (1.2, 1.32 + q.uniform(-0.5, 0.5), -2.2), (0.5, q.uniform(-1.6, 1.6), q.uniform(0.6, 2.4)), 0.6, 0.2, 0.55)
        k2 = 0.12 * bump(t, BUM, BUM + 0.16)
        z = ease(t, 1.0, 1.6)
        cam((lerp(12.4, 12.8, z), 0, 3.0 + k2), (0, 0, lerp(2.55, 2.0, z) + k2), 42, 0.5, (0.2, 0, 3))
    return pose


# ---------------------------------------------------------------- run
if __name__ == "__main__":
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    pose = globals()["shot_" + K.shot]()
    for f in sorted({g + d for g in range(F0, F1 + 1, STEP) for d in (-1, 0, 1)}):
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
    os.makedirs(K.OUTDIR, exist_ok=True)
    for f in range(F0, F1 + 1, STEP):
        S.scene.frame_set(f)
        r.filepath = os.path.join(K.OUTDIR, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, flush=True)
