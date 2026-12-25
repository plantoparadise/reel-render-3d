"""a007 "the neighbour's car": derja comedy. Renders frames f0..f1 (all inside ONE shot), timed to voice.wav (24 fps).
usage: blender -b --factory-startup -P anim.py -- anim <outdir> <scale%> <samples> <f0> <f1> [step]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa
import base as K

RED, CASE = mat("red", (0.78, 0.03, 0.04), 0.5, coat=0.2), mat("case", (0.015, 0.015, 0.02), 0.25, coat=0.8)
CLOTH, SEAB = mat("cloth", (0.95, 0.93, 0.88), 0.8, sheen=0.3), mat("chairblue", (0.02, 0.2, 0.72), 0.45, coat=0.3)
CONC = mat("conc", (0.55, 0.54, 0.51), 0.9)
CX = 2.05  # the car stands here, parallel to the wall
sin, cos, pi = math.sin, math.cos, math.pi


def V(*a):
    return Vector(a)


def grid(name, f, nx, ny, m, parent=None):
    v = [f(i / nx, j / ny) for i in range(nx + 1) for j in range(ny + 1)]
    q = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
    return obj(name, v, q, m, parent)


def stripes(name, c1, c2, sc, axis="y"):
    m = mat(name, c1, 0.75, sheen=0.3)
    N, L = m.node_tree.nodes, m.node_tree.links
    g, s, c, t = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ"), N.new("ShaderNodeTexChecker")
    L.new(g.outputs["Object"], s.inputs[0])
    L.new(s.outputs["xyz".index(axis)], c.inputs[0])
    t.inputs["Color1"].default_value, t.inputs["Color2"].default_value, t.inputs["Scale"].default_value = (*c1, 1), (*c2, 1), 1 / sc
    c.inputs[1].default_value = c.inputs[2].default_value = sc * 0.5
    L.new(c.outputs[0], t.inputs["Vector"])
    L.new(t.outputs[0], S.bsdf(m).inputs["Base Color"])
    return m


# ---------------------------------------------------------------- the car (drives towards +Y, origin on the ground)
def old_car(paint=(0.7, 0.03, 0.02), hatch=False, tag="a"):
    g = track(empty("carr"))
    paint, glass, lampm = mat("cp" + tag, paint, 0.3, coat=0.8), mat("cg" + tag, (0.08, 0.13, 0.17), 0.08, coat=1), mat("cl" + tag, (1, 0.85, 0.5), 0.2, emit=1.2)
    prof = [(-1.95, 0.45), (-2.0, 0.8), (-1.9, 1.15), (-1.55, 1.25), (-1.25, 1.95), (-0.95, 2.08), (0.35, 2.08), (0.6, 1.98), (1.05, 1.3), (1.85, 1.15), (2.02, 0.9), (2.0, 0.45)]
    if hatch:  # open boot: a step in the back of the body
        prof = [(-1.95, 0.45), (-2.0, 0.8), (-1.96, 0.95), (-1.0, 0.95), (-1.0, 2.06), (-0.9, 2.08)] + prof[6:]
    v, f, n = [], [], len(prof)
    for x in (-0.85, 0.85):
        for y, z in prof:
            v.append((x * (0.84 if z > 1.3 else 1), y, z))
    f += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = obj("bodyc", v, f, paint, g, False)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = 0.09, 4, "ANGLE"
    for s in (1, -1):
        for y0, y1 in ((-0.92 if hatch else -1.1, -0.12), (0.0, 0.8)):
            q = obj("wd", [(0.0, y0 - 0.08, 1.38), (0.0, y1 + (0.12 if y1 > 0.5 else 0), 1.38), (-0.09, y1 - (0.25 if y1 > 0.5 else 0), 1.9), (-0.09, y0 + 0.1, 1.9)], [(0, 1, 2, 3)], glass, g, False)
            q.location, q.scale = (s * 0.852, 0, 0), (s, 1, 1)
        sphere("hl", (s * 0.6, 1.98, 0.92), (0.17, 0.08, 0.15), lampm, g)
        sphere("tl", (s * 0.66, -1.97, 0.86), (0.12, 0.06, 0.09), RED, g)
        box("trimc", (s * 0.86, 0, 0.78), (0.03, 3.4, 0.06), METAL, g, 0.01)
        sphere("mir", (s * 0.98, 0.72, 1.45), (0.12, 0.06, 0.09), paint, g, 20, 14)
        box("hdl", (s * 0.865, -0.02, 1.2), (0.03, 0.2, 0.05), METAL, g, 0.01)
    w = obj("wshield", [(-0.62, 0.68, 1.92), (0.62, 0.68, 1.92), (0.7, 1.03, 1.38), (-0.7, 1.03, 1.38)], [(0, 1, 2, 3)], glass, g, False)
    w.location = (0, 0.03, 0.015)
    for x in (-0.28, 0.28):
        tube("wip", [(x + 0.2, 1.1, 1.36), (x, 1.02, 1.45), (x - 0.2, 0.92, 1.6)], 0.014, CASE, g)
    box("grille", (0, 2.03, 0.88), (0.75, 0.05, 0.2), CASE, g, 0.02)
    box("numb", (0, 2.09, 0.55), (0.62, 0.03, 0.15), CASE, g, 0.01)
    if hatch:
        box("bt", (0, -1.48, 0.98), (1.5, 0.9, 0.04), CASE, g, 0.01)
        for s in (1, -1):
            box("bs", (s * 0.77, -1.45, 1.2), (0.09, 0.98, 0.5), paint, g, 0.04)
        h = track(empty("hatchd", (0, -1.0, 2.06), g))
        box("hd", (0, -0.62, 0.0), (1.42, 1.2, 0.08), paint, h, 0.04)
        box("hg", (0, -0.55, -0.045), (1.15, 0.7, 0.02), glass, h, 0.01)
        g["hatch"] = 1
        put(h, rot=(-0.42, 0, 0))
    else:
        q = obj("rw", [(-0.6, -1.27, 1.88), (0.6, -1.27, 1.88), (0.66, -1.5, 1.38), (-0.66, -1.5, 1.38)], [(0, 1, 2, 3)], glass, g, False)
        q.location = (0, -0.035, 0.01)
    box("bump", (0, 2.0, 0.55), (1.6, 0.16, 0.2), METAL, g, 0.05)
    box("bumpb", (0, -2.0, 0.55), (1.6, 0.16, 0.2), METAL, g, 0.05)
    ws = []
    for x in (0.72, -0.72):
        for y in (-1.25, 1.25):
            w = track(empty("cw", (x, y, 0.42), g))
            t_ = lathe("ct", [(0.0, -0.1), (0.38, -0.12), (0.42, -0.06), (0.42, 0.06), (0.38, 0.12), (0.26, 0.13), (0.25, 0.09), (0, 0.11)], RUBBER, w, 40)
            t_.rotation_euler = (0, pi / 2 * (1 if x > 0 else -1), 0)
            for i in range(5):
                q = box("cs", (0.12 if x > 0 else -0.12, 0, 0), (0.03, 0.44, 0.07), METAL, w, 0.01)
                q.rotation_euler = (i * pi / 5, 0, 0)
            ws.append(w)
    return g, ws


def boot(t, a):
    return ease(t, a, a + 0.12)


def five(H, i=1):
    """open hand, palm to the camera, five fingers clearly apart"""
    hd = H["arms"][i][2]
    s = H["arms"][i][3]
    for k, q in enumerate(o for o in hd.children if o.name.startswith("finger")):
        a_ = (k - 1.5) * 0.3
        q.location, q.rotation_euler, q.scale = (0.02, (k - 1.5) * 0.062 + sin(a_) * 0.06, 0.225), (-a_, 0, 0), (0.034, 0.031, 0.105)
    for q in hd.children:
        if q.name.startswith("thumb"):
            q.location, q.rotation_euler, q.scale = (0.03, -s * 0.155, 0.11), (s * 0.9, 0, 0), (0.04, 0.04, 0.1)


def hand_q(H, i, finger, palm):
    """fingers along `finger`, palm looks towards `palm`; person space"""
    z = Vector(finger).normalized()
    x = Vector(palm)
    x = (x - z * x.dot(z)).normalized()
    R = Matrix((x, z.cross(x), z)).transposed()
    H["arms"][i][2].rotation_quaternion = (H["hip"].rotation_euler.to_matrix().transposed() @ R).to_quaternion()


def no_legs(H):
    for th, sn, ft, _ in H["legs"]:
        for o in (th, sn, *ft.children):
            o.hide_render = True


UPF = ((0, 0, 1), (1, 0, 0))  # fingers up, palm to the front


def smoke(n, col=(0.75, 0.74, 0.72), k=0.14):
    return [o for o, _ in puffs(n, smoke_mat("smk", col, (*col, 1), k))]


def puff_at(o, i, t, born, p, v, life=0.7, r0=0.15, r1=0.55):
    q = (t - born) / life
    if not 0 < q < 1:
        return put(o, HIDE)
    put(o, Vector(p) + Vector(v) * q, None, (r0 + r1 * q) * (1 - q ** 3))


# ---------------------------------------------------------------- the étage on the roof (bricks, like every unfinished house)
FW, FD, FH = 4.2, 1.9, 3.45  # width (y), depth (x), wall height
DY0, DY1, DZ = -1.5, -0.1, 3.05  # its door
WY0, WY1, WZA, WZB = 0.65, 1.65, 1.2, 2.4


def flat(car):
    """returns dict: root + pieces with their building order"""
    H = {"root": track(empty("flat", (0, -0.1, 2.1), car)), "bricks": []}
    g = H["root"]
    r = random.Random(8)
    bm = [mat(f"brick{i}", c, 0.85) for i, c in enumerate(((0.62, 0.2, 0.09), (0.7, 0.26, 0.12), (0.55, 0.16, 0.07)))]
    H["slab"] = track(empty("slab", (0, 0, 0), g))
    box("sl", (0.35, 0, 0.09), (FD + 1.0, FW + 0.3, 0.18), CONC, H["slab"], 0.02)
    ch = 0.345
    for k in range(10):
        z = 0.18 + ch * (k + 0.5)
        row = []
        off = 0.26 if k % 2 else 0
        y = -FW / 2 - off
        while y < FW / 2 - 0.02:
            a_, b_ = max(-FW / 2, y), min(FW / 2, y + 0.525)
            y += 0.525
            for h0, h1, z0, z1 in ((DY0, DY1, 0, DZ + 0.18), (WY0, WY1, WZA, WZB + 0.1)):
                if z0 < z < z1:
                    if a_ < h0 < b_:
                        b_ = h0
                    elif a_ < h1 < b_:
                        a_ = h1
                    elif a_ >= h0 and b_ <= h1:
                        a_ = b_
            if b_ - a_ > 0.05:
                row.append((FD / 2, (a_ + b_) / 2, 0.16, b_ - a_ - 0.018))
        for s in (1, -1):
            for q in range(4):
                row.append((FD / 2 - 0.3 - q * 0.44 - (0.1 if k % 2 else 0), s * (FW / 2 - 0.08), 0.42, 0.16))
        for x, y_, sx, sy in row:
            o = track(empty("bk", (x, y_, z), g))
            box("b", (0, 0, 0), (sx, sy, ch - 0.02), bm[r.randrange(3)], o, 0.012)
            H["bricks"].append((o, Vector((x, y_, z)), k + (y_ + FW / 2) / FW * 0.9 + (0.2 if abs(sx - 0.16) > 0.1 else 0)))
    H["back"] = track(empty("bkw", (0, 0, 0), g))
    box("bw", (-FD / 2 + 0.05, 0, 0.18 + FH / 2), (0.1, FW - 0.1, FH), VOID, H["back"], 0.005)
    box("fl", (0, 0, 0.2), (FD - 0.2, FW - 0.3, 0.03), VOID, H["back"], 0.005)
    H["roof"] = track(empty("roof", (0, 0, 0.18 + FH), g))
    box("rf", (0.1, 0, 0.1), (FD + 0.5, FW + 0.4, 0.2), CONC, H["roof"], 0.02)
    for y in (-1.8, -0.6, 0.6, 1.8):  # iron waiting for the next floor
        for dy in (-0.08, 0.08):
            tube("iron", [(0.7, y + dy, 0.1), (0.7, y + dy, 0.5), (0.7 + dy * 0.6, y + dy * 1.6, 0.95)], 0.017, BROWN, H["roof"])
    H["dish"] = track(empty("dish", (0.1, 1.2, 0.2), H["roof"]))
    d = lathe("ds", [(0, 0), (0.25, 0.04), (0.5, 0.16), (0.52, 0.18), (0.5, 0.19), (0.25, 0.07), (0, 0.03)], S.WHITE, H["dish"], 40)
    d.location, d.rotation_euler = (0.1, 0, 0.75), (0, 0.95, 0.25)
    tube("dp", [(0, 0, 0), (0, 0, 0.4), (0.05, 0, 0.75)], 0.035, METAL, H["dish"])
    tube("da", [(0.15, 0, 0.6), (0.4, 0.05, 0.75), (0.62, 0.12, 1.1)], 0.018, METAL, H["dish"])
    H["door"] = track(empty("fdoor", (FD / 2, DY0, 0.18), g))
    dg = mat("doorflat", (0.02, 0.33, 0.24), 0.4, coat=0.3)
    box("fd", (0, (DY1 - DY0) / 2, DZ / 2), (0.1, DY1 - DY0 - 0.03, DZ - 0.02), dg, H["door"], 0.02)
    for z in (0.85, 2.15):
        box("fdp", (0.055, (DY1 - DY0) / 2, z), (0.03, 0.85, 0.95), dg, H["door"], 0.03)
    sphere("fdk", (0.1, 1.18, 1.45), 0.065, S.GOLD, H["door"], 20, 14)
    H["win"] = track(empty("fw", (FD / 2, (WY0 + WY1) / 2, 0.18 + (WZA + WZB) / 2), g))
    w_, h_ = WY1 - WY0, WZB - WZA
    box("pane", (-0.02, 0, 0), (0.03, w_, h_), mat("panef", (1, 0.75, 0.4), 0.3, emit=0.5), H["win"], 0.005)
    for dy, dz, a_, b_ in ((-w_ / 2, 0, 0.1, h_ + 0.1), (w_ / 2, 0, 0.1, h_ + 0.1), (0, 0, 0.06, h_), (0, -h_ / 2, w_ + 0.25, 0.12), (0, h_ / 2, w_ + 0.1, 0.1)):
        box("wf", (0.06, dy, dz), (0.1, a_, b_), S.WHITE, H["win"], 0.02)
    H["pot"] = track(empty("fp", (FD / 2 + 0.5, 1.98, 0.18), g))
    lathe("p", [(0, 0), (0.17, 0), (0.24, 0.36), (0.27, 0.36), (0.27, 0.44), (0, 0.4)], mat("clayf", (0.65, 0.22, 0.08), 0.8), H["pot"], 32)
    lf = mat("leaff", (0.05, 0.3, 0.04), 0.6)
    for i in range(24):
        an, el = r.uniform(0, 6.28), r.uniform(0.4, 1.4)
        q = sphere("l", (0.2 * cos(an) * cos(el), 0.2 * sin(an) * cos(el), 0.45 + 0.4 * sin(el)), (0.22, 0.05, 0.02), lf if i % 4 else PINK, H["pot"], 12, 8)
        q.rotation_euler = (0, -el, an)
    H["kira"] = track(empty("ks", (FD / 2 + 0.12, 0.92, 0.72), g))
    plate("kira", 1.5, 0.7, H["kira"], (0.03, 0, 0))
    box("kb", (0, 0, 0), (0.05, 1.54, 0.74), WOOD, H["kira"], 0.01)
    return H


def ladder(h, m=WOOD):
    g = track(empty("lad"))
    for s in (1, -1):
        box("lr", (0, s * 0.3, h / 2), (0.09, 0.09, h), m, g, 0.02)
    for i in range(int(h / 0.36)):
        box("ls", (0, 0, 0.3 + i * 0.36), (0.06, 0.6, 0.07), m, g, 0.015)
    return g


def nopark():
    g = track(empty("np", (0.06, 0, 4.42)))
    plate("nopark", 2.5, 0.9, g, (0.045, 0, 0))
    box("npb", (0, 0, 0), (0.08, 2.54, 0.94), METAL, g, 0.02)
    return g


# ---------------------------------------------------------------- 1. "five minutes"
def shot_park():
    street()
    nopark()
    car, ws = old_car()
    A, B = creditor(), friend()
    five(B)
    no_legs(B)
    smk = smoke(46)
    STOP = 0.62

    def cy(t):
        q = cl(t / STOP)
        return -3.5 * (1 - q) ** 2

    def pose(t):
        y = cy(t)
        jolt = math.exp(-5 * max(0, t - STOP)) * sin(17 * max(0, t - STOP)) * (t > STOP)
        br = ease(t, 0.2, STOP) * (1 - ease(t, STOP, STOP + 0.15))
        put(car, (CX, y, 0), (-0.06 * br + 0.07 * jolt, 0, 0))
        for w in ws:
            put(w, rot=(-y / 0.42, 0, 0))
        up = back(t, 0.95, 1.2, 1.4)
        jump = cl((t - 3.42) / 0.45)
        w5 = back(t, 2.62, 2.85, 2.2)
        sh = ease(t, 2.0, 2.2)
        hp = V(0.1, 0, 0) if False else (0, 0, 1.24)
        hr = V(0.4, -0.62, 2.0).lerp(V(0.55, -0.72, 2.75), cl(w5, 0, 1.2))
        P(B, (CX + 0.1, y - 0.25 + 7.5 * jump, 0.62 - 1.3 * (1 - up) + 3.0 * jump - 3.6 * jump ** 2), lerp(0.1, 1.5, ease(t, 3.4, 3.5)), hip=hp, lean=(0, 0.07 * sh, 0), hands=((0.45, 0.62, 1.75 + 0.05 * sin(t * 9)), tuple(hr)) if t < 3.42 else ((0.6, 0.5, 2.6), (0.6, -0.5, 2.6)),
          head=(0.12 * sin(t * 5) * sh, -0.08 * w5, -0.12), lid=0.22, brow=-0.35, browup=0.4 + 0.4 * w5, eye=1.05, look=(-0.1, 0), mouth=talk(t, 1.0) if 2.45 < t < 3.45 else (1.4, 0.4),
          feet=((0.02, 0.22, 0.1), (0.02, -0.22, 0.1)) if not jump else ((0.5, 0.2, 0.5), (-0.4, -0.2, 0.6)))
        if t < 3.42:
            hand_q(B, 1, *UPF)
        see = ease(t, 0.35, 0.5)
        an = ease(t, 1.5, 1.8)
        P(A, (3.9, 1.75, 0), lerp(-1.9, -2.35, see) + 1.35 * an + 0.0, lean=(0, -0.12 * bump(t, 0.4, 1.0), 0), hands=((0.45, 0.55, 2.5), (0.45, -0.55, 2.5)) if t < 1.45 else ((0.7, 0.5, 1.85 + 0.1 * sin(t * 13)), (0.5, -0.55, 1.35)),
          head=(0, -0.12, -0.35 * an), lid=0.0 if t < 1.6 else 0.3, eye=1.2 - 0.15 * an, brow=0.7 * an, browup=1 - an, mouth=(0.9, 1.1) if t < 1.4 else (1.0, 0.2 + 0.5 * abs(sin(t * 9)) * (1.7 < t < 2.4)), look=(-0.3 * an, 0.05))
        for i, o in enumerate(smk):
            r = random.Random(i)
            if i < 34:
                b = -0.25 + i * 0.024
                puff_at(o, i, t, b, (CX + r.choice((-0.7, 0.8)), cy(b) - 1.3, 0.2), (0.3 + r.random() * 0.4, -0.7, 0.5 + 0.5 * r.random()), 0.9)
            else:
                puff_at(o, i, t, 3.42 + r.random() * 0.1, (CX + 0.2 + r.uniform(-0.4, 0.4), -0.2, 2.2), (r.uniform(-0.3, 0.6), r.uniform(-1, 0.3), 0.7), 0.5, 0.12, 0.4)
        z = ease(t, 2.25, 2.7)
        k = 0.12 * jolt
        cam(vlerp((16.6, 0.3, 2.9), (9.3, 0.1, 3.7), z) + V(0, 0, k), vlerp((0.8, 0.2, 2.45), (1.6, 0.0, 2.95), z) + V(0, 0, k), lerp(45, 45, z), 0.4, (CX + 0.8, 0, 2.6))
    return pose


# ---------------------------------------------------------------- 2. "take your time"... the no-parking sign falls on him
def shot_sign():
    street()
    A = creditor()
    np = nopark()
    stars = [track(sphere("st", HIDE, 0.07, mat("star", (1, 0.75, 0.05), 0.3, emit=1.2), None, 5, 3)) for _ in range(6)]
    HIT = 1.68  # "غلطة"
    AX = 1.35

    def pose(t):
        rec = ease(t, HIT, HIT + 0.07)
        sq = bump(t, HIT, HIT + 0.3)
        polite = ease(t, 0.15, 0.4)
        bow = 0.12 * bump(t, 0.6, 1.5)
        P(A, (AX, 0, 0), 0.05, hip=(0, 0, 1.24 - 0.42 * sq - 0.05 * rec), lean=(0.05 * sin(t * 6) * rec, bow, 0), hands=((0.5, 0.75, 1.75 + 0.1 * sin(t * 7)), (0.47, -0.16, 1.88)) if not rec else ((0.25, 0.85, 1.45), (0.25, -0.85, 1.45)),
          head=(0.1 * sin(t * 4) * (1 - rec) + 0.3 * sin((t - HIT) * 7) * rec, 0.06 + 0.12 * rec, 0.1), lid=0.32 if not rec else 0.05, eye=1 + 0.22 * rec, brow=-0.6, browup=0.7, mouth=talk(t, 0.9) if 0.15 < t < 1.45 else ((1.35, 0.25) if not rec else (0.8, 1.0)), look=(0, 0) if not rec else (0.6 * sin(t * 11), 0.35 * cos(t * 11)))
        put(A["hat"], (-0.07, 0, 0.93 - 0.22 * rec), None, (1.06, 1.06, 1 - 0.55 * rec))
        w = ease(t, 0.75, 1.0)
        top = 3.42 - 0.42 * sq - 0.18 * rec
        z0 = 4.42
        if t < 1.3:
            put(np, (0.06, 0, z0), (0.06 * sin(t * 26) * w, 0, 0))
        elif t < HIT:
            q = (t - 1.3) / (HIT - 1.3)
            put(np, (0.06 + (AX - 0.06) * min(1, q * 1.5), 0, z0 + 0.35 * sin(pi * min(1, q * 1.3)) * (q < 0.77) - (z0 - 3.45) * q ** 3), (0.25 * sin(q * 3), 0.0 + 1.0 * q, 0))
        else:  # split in two on his head
            put(np, (AX + 0.1, 0.0, top + 0.1 + 0.1 * bump(t, HIT + 0.05, HIT + 0.3)), (0.1 * sin((t - HIT) * 7) * 1.2, 1.35, 0.1))
        for i, s in enumerate(stars):
            an = t * 7 + i * 1.047
            put(s, (AX + 0.95 * cos(an), 0.95 * sin(an), 3.75 + 0.06 * sin(t * 9 + i)) if t > HIT + 0.08 else HIDE, (t * 4, i, 0), 0.085)
        z = ease(t, 0, 1.4)
        k = 0.16 * bump(t, HIT, HIT + 0.16)
        cam((lerp(8.9, 8.3, z), 0.1, 2.95 - k), (1.2, 0.03, 2.78 - k), 46, 0.3, (AX + 0.5, 0, 2.6))
    return pose


# ---------------------------------------------------------------- 3. the washing
def shirt(m, parent=None):
    g = track(empty("shirt", HIDE, parent))
    pts = [(-0.38, -0.95), (0.38, -0.95), (0.36, -0.36), (0.62, -0.46), (0.72, -0.2), (0.3, 0), (0.12, -0.07), (-0.12, -0.07), (-0.3, 0), (-0.72, -0.2), (-0.62, -0.46), (-0.36, -0.36)]
    n = len(pts)
    v = [(0.03, y, z) for y, z in pts] + [(-0.03, y, z) for y, z in pts]
    o = obj("sh", v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m, g, False)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.025, 3
    for s in (1, -1):
        box("peg", (0, s * 0.27, 0.02), (0.09, 0.045, 0.17), WOOD, g, 0.01)
    return g


def boxers(k=1.0, parent=None):
    """huge white boxers with red hearts; hang from the waist (origin = middle of the waist)"""
    g = track(empty("boxers", HIDE, parent))
    ny, nz = 60, 40

    m = mat("boxw", (0.93, 0.93, 0.95), 0.7, sheen=0.4)
    fold = lambda a_: 1 + 0.035 * sin(a_ * 9)

    def seat(u, v):
        a_ = v * 2 * pi
        w = 0.62 + 0.13 * u
        return (0.24 * fold(a_) * cos(a_), w * sin(a_), -0.62 * u)
    grid("seat", seat, 16, 64, m, g).modifiers.new("t", "SOLIDIFY").thickness = 0.02
    for s in (1, -1):
        def leg(u, v, s=s):
            a_ = v * 2 * pi
            w = 0.375 + 0.05 * u
            return ((0.24 + 0.02 * u) * fold(a_ + s) * cos(a_), s * (0.385 + 0.12 * u) + w * sin(a_), -0.55 - 0.72 * u)
        grid("leg", leg, 16, 64, m, g).modifiers.new("t", "SOLIDIFY").thickness = 0.02
        lathe("hem", [(0.415, -0.04), (0.44, -0.03), (0.44, 0.03), (0.415, 0.04)], RED, g, 48).location = (0, s * 0.505, -1.27)
        g.children[-1].scale = (0.62, 1, 1)
    lathe("wb", [(0.62, -0.12), (0.64, -0.1), (0.64, 0.02), (0.61, 0.04)], RED, g, 48).scale = (0.41, 1, 1)
    pts = [(0.062 * 16 * sin(q) ** 3 / 16, 0.062 * (13 * cos(q) - 5 * cos(2 * q) - 2 * cos(3 * q) - cos(4 * q)) / 16) for q in (k * 2 * pi / 36 for k in range(36))]
    for i, (y, z) in enumerate(((-0.4, -0.3), (0.0, -0.27), (0.4, -0.3), (-0.2, -0.52), (0.22, -0.52), (-0.6, -0.75), (-0.36, -0.93), (-0.62, -1.1), (0.6, -0.75), (0.36, -0.93), (0.62, -1.1))):
        c = 0.0 if z > -0.6 else (0.5 if y > 0 else -0.5)
        w = 0.7 if z > -0.6 else 0.42
        x = 0.25 * math.sqrt(max(0.1, 1 - ((y - c) / w) ** 2)) + 0.02
        v = [(0.02, a_ * 1.7, b_ * 1.7) for a_, b_ in pts] + [(-0.05, a_ * 1.7, b_ * 1.7) for a_, b_ in pts]
        n = len(pts)
        h = obj("heart", v, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(q, (q + 1) % n, (q + 1) % n + n, q + n) for q in range(n)], RED, g, False)
        h.location, h.rotation_euler = (x, y, z), (0.25 * sin(i * 2.4), 0, 0.5 * (y - c) / w)
    g.scale = (k,) * 3
    return g


def shot_wash():
    street()
    car, ws = old_car()
    put(car, (CX, 0, 0))
    A = creditor()
    cols = [mat(f"w{i}", c, 0.75, sheen=0.4) for i, c in enumerate(((0.95, 0.75, 0.08), (0.05, 0.45, 0.8), (0.95, 0.94, 0.9), (0.9, 0.25, 0.4), (0.15, 0.6, 0.4)))]
    for y in (-1.6, 1.75):  # two sticks and a line over the roof
        tube("stk", [(CX + 0.5, y, 1.0), (CX + 0.5, y, 2.6), (CX + 0.5, y, 4.05)], 0.045, WOOD)
    zl = lambda y: 3.95 - 0.2 * cos(y / 1.75 * pi / 2)
    tube("rope", [(CX + 0.5, y, zl(y)) for y in (-1.6, -0.8, 0, 0.8, 1.75)], 0.018, PAPER)
    clothes = [(shirt(cols[i]), y, 0.45 + i * 0.27) for i, y in enumerate((-1.15, -0.32, 0.5, 1.28))]
    sheet = track(empty("sheet"))  # a sheet over the bonnet side
    st = stripes("sheetm", (0.1, 0.45, 0.8), (0.95, 0.95, 0.93), 0.22)
    grid("she", lambda u, v: (0.94 + 0.03 * sin(v * 22) * u, -1.05 + 1.95 * v, 2.12 - 1.28 * u) if u > 0.12 else (0.94 * (u / 0.12), -1.05 + 1.95 * v, 2.14), 40, 50, st, sheet).modifiers.new("t", "SOLIDIFY").thickness = 0.03
    socks = []
    for i in range(3):
        g = track(empty("sock"))
        tube("so", [(0, 0, 0.0), (0, 0, -0.3), (0.0, 0.08, -0.45), (0, 0.27, -0.47)], 0.085, cols[(i * 2) % 5], g)
        socks.append(g)
    bx = boxers(1.0)
    foam = mat("foam", (0.96, 0.97, 1.0), 0.15, coat=1, sss=0.2)
    bub = [track(sphere("bu", HIDE, 1, foam, None, 16, 12)) for _ in range(26)]
    basin = track(empty("basin"))
    lathe("ba", [(0, 0), (0.42, 0), (0.56, 0.32), (0.6, 0.32), (0.6, 0.36), (0.52, 0.36), (0.4, 0.06), (0, 0.06)], SEAB, basin, 48)
    r = random.Random(5)
    for i in range(16):
        sphere("f", (r.uniform(-0.35, 0.35), r.uniform(-0.35, 0.35), 0.3 + r.uniform(0, 0.1)), r.uniform(0.09, 0.18), foam, basin, 16, 12)
    CUT = 1.72  # "و الكالسونات"
    SLAP = 2.76  # "القدّام!"

    def pose(t):
        put(sheet, (CX, 0, 0), None, (1, 1, 1) if t > 0.2 else 0)
        for i, (g, y, a_) in enumerate(clothes):
            k = back(t, a_, a_ + 0.2, 2.5)
            put(g, (CX + 0.5, y, zl(y) - 0.03) if t > a_ else HIDE, (0, 0.16 * sin(t * 4 + i) + 0.35 * (1 - k), 0.06 * sin(t * 3 + i)), max(0.01, k))
        for i, g in enumerate(socks):  # on the mirror and the bumper
            put(g, (CX + 0.98, 0.72 + 0.0 * i, 1.4) if i == 0 else (CX + 0.35 * (i * 2 - 3), 2.12, 0.62), (0, 0.1 * sin(t * 5 + i), -1.57 if i else 0), 1.0)
        put(basin, (4.3, -1.95, 0))
        pin = bump(t % 0.5, 0, 0.5) if t < CUT else 0
        ax = lerp(-1.95, -1.0, ease(t, 0.2, 1.5))
        if t < CUT:
            wk = step(t * 13, 0.2, 0.12)
            P(A, (3.65, ax, 0), 2.2, hands=((0.62, 0.3, 2.75 + 0.18 * pin), (0.62, -0.2, 2.6 + 0.25 * bump((t + 0.25) % 0.5, 0, 0.5))), head=(0.08 * sin(t * 8), -0.18, -0.95), lid=0.25, brow=-0.3, browup=0.5, mouth=(1.35, 0.4 + 0.15 * sin(t * 12)), look=(-0.3, 0.1), **wk)
        else:  # in front of the bonnet, stretches the elastic and lets go
            pull = ease(t, CUT + 0.25, SLAP - 0.1) * (1 - ease(t, SLAP - 0.06, SLAP))
            done = ease(t, SLAP + 0.15, SLAP + 0.4)
            P(A, (CX + 1.75, 2.3, 0), lerp(-2.5, 0.75, done), hands=((0.65, 0.2 - 0.25 * pull, 2.3), (0.65, -0.3, 2.35)) if done < 0.3 else ((0.45, 0.62, 1.45), (0.45, -0.62, 1.45)), lean=(0, -0.2 * pull, 0), head=(0, -0.05, 0.3 * done), lid=0.2 + 0.2 * done, brow=0.4 - 0.6 * done, browup=0.2 + 0.7 * done, mouth=(1.0, 0.2) if done < 0.5 else (1.5, 0.45))
        if t < CUT:
            put(bx, HIDE)
        else:
            k = ease(t, SLAP - 0.05, SLAP + 0.02)
            sp = math.exp(-7 * max(0, t - SLAP)) * sin(40 * max(0, t - SLAP))
            a0, b0 = V(CX + 0.95, 2.35, 2.75), V(CX, 0.78, 2.3)
            put(bx, a0.lerp(b0, k) + V(0, 0, 0.05 * sp), (Matrix.Rotation(lerp(0.05, 0.8, k), 3, "X") @ Matrix.Rotation(pi / 2, 3, "Z")).to_euler(), (1 + 0.3 * sp, 1.12 - 0.12 * sp + 0.12 * (1 - k), 1.0 - 0.15 * sp))
        for i, o in enumerate(bub):
            q = random.Random(i)
            u = (t * 0.55 + q.random()) % 1
            put(o, (3.4 + q.uniform(-1, 1.1), -1.9 + 4.4 * q.random() + 0.2 * sin(t * 3 + i), 0.7 + 3.8 * u), None, q.uniform(0.03, 0.09) * bump(u, 0, 1) ** 0.4)
        if t < CUT:
            z = ease(t, 0, CUT)
            cam((13.4, -0.2 + 0.5 * z, 3.0), (1.6, -0.3 + 0.3 * z, 2.25), 43, 0.4, (3.0, 0, 2.6))
        else:
            z = ease(t, CUT, SLAP)
            k = 0.12 * bump(t, SLAP, SLAP + 0.16)
            cam(vlerp((5.6, 10.4, 3.5), (5.0, 9.2, 3.3), z) + V(0, 0, k), V(CX + 0.35, 0.9, 1.85 + k), 47, 0.4, (CX, 1.6, 1.9))
    return pose


# ---------------------------------------------------------------- 4/6/8. his window, always "five"
def window_shot(i):
    street(number="n7")
    for o in list(S.COL.objects):
        if o.name.startswith("plate") or o.name.startswith("n7"):
            pass
    h = None
    B = friend()
    five(B)
    cup = track(empty("cup"))
    lathe("cu", [(0, 0), (0.09, 0), (0.14, 0.22), (0.125, 0.22), (0.1, 0.03), (0, 0.03)], S.WHITE, cup, 32)
    lathe("cof", [(0, 0.17), (0.115, 0.17)], mat("cofm", (0.09, 0.035, 0.012), 0.15, coat=0.6), cup, 32)
    tube("han", [(0, 0.12, 0.17), (0, 0.21, 0.15), (0, 0.18, 0.07), (0, 0.1, 0.06)], 0.018, S.WHITE, cup)
    if i == 2:  # curlers + face mask
        clay = mat("maskm", (0.25, 0.75, 0.5), 0.5)
        cu = [mat(f"cr{k}", c, 0.4, coat=0.3) for k, c in enumerate(((0.95, 0.3, 0.55), (0.3, 0.6, 0.95)))]
        for k in range(11):
            an = -1.45 + 2.9 * k / 10
            for row in (0, 1):
                rr = 0.47 - 0.05 * row
                q = lathe("curl", [(0, -0.11), (0.075, -0.11), (0.075, 0.11), (0, 0.11)], cu[(k + row) % 2], B["head"], 16)
                q.location = (-0.05 + (0.3 if row == 0 else 0.02), rr * sin(an) * 0.98, 0.55 + rr * cos(an) * 0.95)
                q.rotation_euler = (an + pi / 2, 0, 0)
        for s in (1, -1):
            sphere("mk", (0.33, s * 0.24, 0.27), (0.14, 0.15, 0.1), clay, B["head"], 24, 16)
        sphere("mk", (0.36, 0, 0.74), (0.13, 0.28, 0.09), clay, B["head"], 24, 16)
        bath = mat("robe", (0.95, 0.75, 0.82), 0.85, sheen=0.6)
        lathe("collar", [(0.24, 0.8), (0.34, 0.86), (0.3, 1.02), (0.2, 1.04)], bath, B["hip"], 40).scale = (1, 1.2, 1)
    if i == 3:
        cap = mat("ncap", (0.2, 0.35, 0.75), 0.8, sheen=0.5)
        lathe("nc", [(0.47, 0.62), (0.48, 0.7), (0.42, 0.85), (0.25, 1.1), (0.08, 1.3), (0, 1.32)], cap, B["head"], 40).location = (-0.07, 0, 0)
        lathe("nr", [(0.46, 0.6), (0.52, 0.64), (0.52, 0.72), (0.46, 0.76)], CLOTH, B["head"], 40).location = (-0.07, 0, 0)
        sphere("np", (-0.07, 0, 1.36), 0.11, CLOTH, B["head"], 20, 14)
        ft = bpy.data.fonts.load(os.path.join(HERE, "Lalezar.ttf"))
        zs = []
        for k in range(3):
            c = bpy.data.curves.new("z", "FONT")
            c.body, c.size, c.extrude, c.bevel_depth, c.font = "Z", 0.62, 0.03, 0.012, ft
            c.align_x = c.align_y = "CENTER"
            c.materials.append(SEAB)
            g = track(empty("zz"))
            o = bpy.data.objects.new("z", c)
            S.COL.objects.link(o)
            o.parent, o.rotation_euler = g, (pi / 2, 0, pi / 2)
            zs.append(g)
    sh = [o for o in ANIM if o.name.startswith("sh") and o.type == "EMPTY"][:2]
    WY = 4.0

    def pose(t):
        op = back(t, 0.02, 0.2, 1.2)
        for g, s in zip(sh, (1, -1)):
            put(g, rot=(0, 0, -s * 2.6 * op))
        w5 = back(t, 0.3, 0.5, 2.2) if i < 3 else 1
        rise = back(t, 0.08, 0.28, 1.0) if i < 3 else 1
        br = 0.03 * sin(t * 4.5)
        hr = V(0.62, -0.38, 2.0 - 0.2).lerp(V(0.76, -0.56, 2.62), cl(w5, 0, 1.15))
        if i == 3:
            hr = V(0.76, -0.56, 2.58 + 0.02 * sin(t * 4.5))
        sip = 0.12 * bump(t, 0.6, 1.1) if i == 1 else 0
        P(B, (-0.62, WY + 0.1, 0.14 - 0.7 * (1 - rise)), 0.0, lean=(-0.12 if i == 3 else 0, 0.12 + (0.12 + br if i == 3 else 0), 0), hands=((0.7, 0.36, 1.96 + sip) if i < 3 else (0.55, 0.62, 1.8), tuple(hr)),
          head=(-0.4, 0.2 + br, 0) if i == 3 else (0.06 * sin(t * 6), 0.04, 0.0), lid=0.98 if i == 3 else 0.34, brow=-0.3, browup=0.3 + 0.3 * w5 * (i < 3), mouth=(0.7, 0.25 + 0.55 * (0.5 + 0.5 * sin(t * 4.5))) if i == 3 else (1.35, 0.3), look=(0, 0))
        hand_q(B, 1, (0.05, 0.05 * sin(t * 14) * (i < 3), 1), (1, 0, 0))
        put(cup, V(-0.62, WY + 0.1, 0.14 - 0.7 * (1 - rise)) + V(0.8, 0.36, 2.0 + sip) if i < 3 else HIDE)
        if i == 3:
            for k, g in enumerate(zs):
                u = (t * 0.7 + k / 3) % 1
                put(g, (0.45, WY + 0.4 + 0.6 * u, 3.0 + 1.2 * u), (0.3 * sin(t * 3 + k), 0, 0), (0.35 + 0.8 * u) * bump(u, -0.1, 1.05))
        z = ease(t, 0, 1.2)
        cam((lerp(7.6, 7.1, z), WY - 0.1, 2.8), (0, WY, 2.78), 41, 0.35, (0.2, WY, 2.8))
    return pose


shot_win1, shot_win2, shot_win3 = (lambda i: (lambda: window_shot(i)))(1), (lambda: window_shot(2)), (lambda: window_shot(3))


# ---------------------------------------------------------------- 5. watermelons
def melon_mat():
    m = mat("melon", (0.05, 0.28, 0.06), 0.3, coat=0.5)
    N, L = m.node_tree.nodes, m.node_tree.links
    tc, w, cr = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB")
    sp, at, ad, si = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    L.new(tc.outputs["Object"], sp.inputs[0])
    at.operation = "ARCTAN2"
    L.new(sp.outputs[0], at.inputs[0])
    L.new(sp.outputs[1], at.inputs[1])
    L.new(tc.outputs["Object"], w.inputs["Vector"])
    w.inputs["Scale"].default_value = 5
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 9
    L.new(at.outputs[0], ad.inputs[0])
    mu = N.new("ShaderNodeMath")
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", 5
    L.new(w.outputs[0], mu.inputs[0])
    L.new(mu.outputs[0], ad.inputs[2])
    si.operation = "SINE"
    L.new(ad.outputs[0], si.inputs[0])
    e = cr.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.35, (0.01, 0.1, 0.02, 1), 0.6, (0.16, 0.48, 0.1, 1)
    L.new(si.outputs[0], cr.inputs[0])
    L.new(cr.outputs[0], S.bsdf(m).inputs["Base Color"])
    return m


def shot_melon():
    street()
    car, ws = old_car(hatch=True)
    put(car, (CX, 0, 0))
    A, M, O = creditor(), hmat(), man(SKINC, mat("shB", (0.1, 0.35, 0.62), 0.7, sheen=0.3), BROWN, "grey", "mous", belly=0.2)
    mm = melon_mat()
    flesh, rind, seed = mat("flesh", (0.9, 0.04, 0.05), 0.35, sss=0.2, coat=0.3), mat("rind", (0.75, 0.9, 0.6), 0.5), CASE
    r = random.Random(2)

    def melon(p, s=0.33, parent=None):
        g = track(empty("mel", p, parent))
        sphere("m", (0, 0, 0), (s, s, s * 0.92), mm, g, 40, 26)
        g.rotation_euler = (r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2), r.uniform(0, 6))
        return g
    pile = [melon((CX + x, y, z)) for x, y, z in ((-0.5, -1.35, 1.3), (0.02, -1.4, 1.3), (0.5, -1.36, 1.3), (-0.26, -1.42, 1.78), (0.28, -1.42, 1.78), (0.0, -1.35, 2.2) if False else (0.0, -1.75, 1.3))]
    for x, y in ((4.95, -1.75), (5.05, -2.4), (4.9, -3.05), (4.5, -1.15), (3.85, -1.2)):
        melon((x, y, 0.31))
    melon((4.72, -1.45, 0.84))
    stand = empty("std", (4.15, -2.35, 0))
    box("crate", (0, 0, 0.5), (0.9, 1.5, 1.0), WOOD, stand, 0.03)
    for s in (-0.42, 0, 0.42):  # slices, red side to the camera
        g = empty("slice", (0.1, s, 1.02), stand)
        for rad, m_, d in ((0.33, mm, 0.05), (0.31, rind, 0.056), (0.275, flesh, 0.062)):
            n = 20
            pts = [(rad * cos(pi * k / n), rad * sin(pi * k / n)) for k in range(n + 1)]
            v = [(d, y, z) for y, z in pts] + [(-d, y, z) for y, z in pts]
            obj("sl", v, [tuple(range(n + 1)), tuple(range(2 * n + 1, n, -1))] + [(k, k + n + 1, k + n + 2, k + 1) for k in range(n)], m_, g, False)
        for k in range(5):
            an = pi * (k + 0.5) / 5
            sphere("sd", (0.066, 0.17 * cos(an), 0.17 * sin(an)), (0.008, 0.014, 0.026), seed, g, 10, 8)
    sg = track(empty("dsg", (CX + 0.35, -0.42, 0.5)))
    tube("p", [(0, 0, 1.6), (0, 0, 1.8), (0, 0, 2.0)], 0.04, WOOD, sg)
    box("pb", (0, 0, 2.35), (0.05, 1.5, 1.05), WOOD, sg, 0.02)
    plate("della", 1.46, 1.01, sg, (0.03, 0, 2.35))
    knife = track(empty("knife"))
    box("bl", (0, 0, 0.35), (0.025, 0.12, 0.55), METAL, knife, 0.01)
    box("hd", (0, 0, 0.0), (0.05, 0.07, 0.22), WOOD, knife, 0.015)
    fly = [melon(HIDE, 0.31) for _ in range(3)]
    notes = [track(box("note", HIDE, (0.34, 0.17, 0.012), mat("cash", (0.12, 0.5, 0.2), 0.6), None, 0.003)) for _ in range(3)]
    A_, M_, O_ = V(3.1, -2.55, 0), V(4.3, -4.45, 0), V(2.7, -5.3, 0)
    GRAB = (0.95, 1.45, 1.95)
    YA = -0.62

    def pose(t):
        th = max(bump(t, g - 0.45, g - 0.2) for g in GRAB)
        P(A, A_, YA, hands=((0.62, 0.42, 2.2 + 0.65 * th), (0.6, -0.45, 1.95 + 0.1 * sin(t * 10))), lean=(0, 0.05 + 0.1 * th, 0), head=(0.1 * sin(t * 8), -0.05, 0.42), lid=0.15, brow=-0.4, browup=0.6, mouth=talk(t, 1.1), look=(0.15, 0))
        hk = A_ + Matrix.Rotation(YA, 3, "Z") @ V(0.66, -0.45, 2.1 + 0.1 * sin(t * 10))
        put(knife, hk, (0.3 * sin(t * 10), 0.25, YA))
        cm, co = GRAB[1], GRAB[0]
        for H_, p, c, yaw, wv in ((M, M_, cm, 1.35, 0), (O, O_, co, 1.25, 1)):
            k = ease(t, c - 0.02, c + 0.1)
            P(H_, p, yaw, hands=((0.62, 0.3, lerp(2.5, 1.75, k)), (0.62, -0.3, lerp(2.5, 1.75, k))), hip=(0, 0, 1.24 - 0.12 * bump(t, c, c + 0.25)), head=(0, -0.1 * (1 - k), -0.65), lid=0.05, eye=1.1, browup=0.7, mouth=(1.2, 0.7))
        for i, (g, (H_, p, c, yaw)) in enumerate(zip(fly, ((O, O_, GRAB[0], 1.25), (M, M_, GRAB[1], 1.35), (O, O_, GRAB[2], 1.25)))):
            q = (t - (c - 0.42)) / 0.42
            a0 = A_ + Matrix.Rotation(YA, 3, "Z") @ V(0.7, 0.4, 2.7)
            b0 = p + Matrix.Rotation(yaw, 3, "Z") @ V(0.72, 0, 1.95 + (0.5 if i == 2 else 0))
            if q < 0:
                put(g, HIDE)
            else:
                q = min(1, q)
                put(g, a0.lerp(b0, q) + V(0, 0, 0.9 * sin(pi * q)), (9 * q, 5 * q, i))
        for i, n in enumerate(notes):
            q = (t - GRAB[i] - 0.05) / 0.5
            put(n, O_.lerp(A_, cl(q)) + V(0.9, 0.2, 2.2 + 1.3 * sin(pi * cl(q))) if 0 < q < 1 else HIDE, (t * 7, t * 9 + i, 0))
        for i, g in enumerate(pile):
            put(g, (g.location.x, g.location.y, g.location.z))
        z = ease(t, 0, 2.2)
        cam(vlerp((15.6, -5.6, 3.5), (14.6, -5.1, 3.4), z), (2.9, -2.55, 2.05), 43, 0.5, (3.6, -2.4, 2.0))
    return pose


# ---------------------------------------------------------------- 7. the wedding
def shot_wed():
    street()
    car, ws = old_car()
    A, G, M = creditor(), man(SKINC, CASE, CASE, "short", "mous", short_sleeves=False), hmat()
    Bd = man(SKINC, mat("dress", (0.96, 0.95, 0.93), 0.6, sheen=0.6), CLOTH, "short", "", short_sleeves=False)
    white = mat("veil", (0.98, 0.97, 0.95), 0.7, sheen=0.8)
    for s in (1, -1):
        sphere("bow", (0.38, s * 0.1, 0.9), (0.05, 0.1, 0.075), RED, G["hip"], 16, 10)
    box("shf", (0.35, 0, 0.62), (0.06, 0.22, 0.5), S.WHITE, G["hip"], 0.03)
    sk = lathe("skirt", [(0.36, 0.1), (0.5, -0.12), (0.8, -0.5), (1.02, -0.9), (1.0, -0.92), (0, -0.85)], white, Bd["hip"], 64)
    v_ = grid("vl", lambda u, v: (-0.18 - 0.42 * sin(u * 1.6) + 0.44 * (1 - u) * cos((v - 0.5) * 3.0) * 0.55, (v - 0.5) * (1.0 + 0.8 * u), 1.0 - 1.75 * u + 0.02 * sin(v * 30) * u), 24, 40, white, Bd["head"])
    v_.modifiers.new("t", "SOLIDIFY").thickness = 0.02
    sphere("hb", (-0.12, 0, 0.5), (0.5, 0.52, 0.5), HAIR, Bd["head"])
    for k in range(9):
        an = -1.3 + 2.6 * k / 8
        sphere("tia", (0.12 + 0.24 * cos(an), 0.43 * sin(an), 0.93 - 0.05 * abs(an)), 0.055, S.GOLD if k % 2 else S.WHITE, Bd["head"], 16, 10)
    for s in (1, -1):
        sphere("blush", (0.4, s * 0.23, 0.27), (0.05, 0.075, 0.05), mat("bl", (0.95, 0.3, 0.35), 0.6), Bd["head"], 16, 10)
    fl = [mat(f"fl{i}", c, 0.6, sheen=0.4) for i, c in enumerate(((0.95, 0.12, 0.3), (0.98, 0.95, 0.92), (1.0, 0.55, 0.65), (0.98, 0.75, 0.1)))]
    r = random.Random(9)

    def flowers(pts, k=0.09):
        for p in pts:
            m = fl[r.randrange(4)]
            for q in range(5):
                an = q * 1.257
                sphere("pt", V(*p) + V(r.uniform(0, 0.03), k * cos(an), k * sin(an)), k * 0.75, m, car, 12, 8)
            sphere("pc", V(*p) + V(0.06, 0, 0), k * 0.5, fl[3], car, 10, 8)
    flowers([(0.92, -1.85 + i * 0.285, 1.2 + 0.09 * sin(i * 1.05)) for i in range(14)])
    flowers([(r.uniform(-0.45, 0.45), 1.5 + r.uniform(-0.25, 0.25), 1.35 + r.uniform(0, 0.12)) for _ in range(13)], 0.1)
    rib = mat("rib", (0.95, 0.35, 0.5), 0.4, sheen=0.5)
    for s in (1, -1):
        tube("rb", [(s * 0.72, 1.05, 1.42), (s * 0.4, 1.6, 1.36), (0, 2.05, 1.05)], 0.035, rib, car)
    drum = track(empty("darb"))
    lathe("dr", [(0.2, -0.45), (0.12, -0.4), (0.12, -0.12), (0.27, 0.12), (0.28, 0.2), (0.0, 0.2)], mat("drm", (0.05, 0.35, 0.6), 0.3, coat=0.7), drum, 40)
    lathe("dt", [(0.0, 0.215), (0.25, 0.215), (0.285, 0.18)], S.WHITE, drum, 40)
    conf = [(track(box("cf", HIDE, (0.075, 0.075, 0.006), fl[i % 4] if i % 5 else SEAB, None, 0.001)), random.Random(i)) for i in range(150)]
    cd = [(o, q.uniform(0.5, 6), q.uniform(-3.2, 3.6), q.random(), q.uniform(3, 9), q.uniform(3, 9)) for o, q in conf]

    def pose(t):
        bt = t * 2 * pi * 2.2
        hop = abs(sin(bt / 2))
        jig = 0.04 * hop
        put(car, (CX, 0, jig), (0.012 * sin(bt / 2), 0.02 * sin(bt / 2), 0))
        for H_, y, s in ((G, 0.42, 1), (Bd, -0.72, -1)):
            up = hop if s > 0 else abs(cos(bt / 2))
            P(H_, (CX + 0.1, y, 1.98 + jig), 0.12 * -s, hip=(0, 0, 0.32 + 0.05 * up), feet=((0.95, 0.2, 0.02), (0.95, -0.2, 0.02)), lean=(0.08 * sin(bt / 2 + s), 0, 0),
              hands=((0.35, 0.7, 1.5 + 0.35 * up), (0.35, -0.7, 1.5 + 0.35 * (1 - up))) if s > 0 else ((0.5, 0.25, 0.85), (0.35, -0.72, 1.5 + 0.35 * up)), head=(0.14 * sin(bt / 2 + s), 0, 0.12 * s), lid=0.1, browup=0.6, eye=1.06, brow=-0.3, mouth=(1.45, 0.65) if s > 0 else (1.35, 0.4))
        a0 = V(4.3, 1.6, 0)
        kk = [abs(sin(bt)), abs(cos(bt))]
        P(A, a0 + V(0, 0, 0.12 * hop), -0.55, hip=(0, 0, 1.2), lean=(0.1 * sin(bt / 2), 0.05, 0), hands=((0.5, 0.42, 1.75 + 0.16 * kk[0]), (0.55, 0.05, 1.8 + 0.16 * kk[1])), head=(0.2 * sin(bt / 2), -0.1, 0.35), lid=0.6 if (t * 2.2) % 2 < 1 else 0.2, brow=-0.5, browup=0.7, mouth=(1.3, 0.75), feet=((0.1, 0.24, 0.1 + 0.2 * max(0, sin(bt / 2))), (0.02, -0.24, 0.1 + 0.2 * max(0, -sin(bt / 2)))))
        put(drum, a0 + V(0, 0, 0.12 * hop) + Matrix.Rotation(-0.55, 3, "Z") @ V(0.52, 0.28, 1.42), (0.35, 0.35, -0.55))
        m0 = V(4.0, -1.75, 0)
        P(M, m0 + V(0, 0, 0.1 * abs(cos(bt / 2))), 0.45, lean=(0.14 * sin(bt / 2), 0, 0), hands=((0.4, 0.75, 2.5 + 0.12 * sin(bt)), (0.62, -0.1, 2.35)), head=(0.15 * sin(bt / 2), -0.15, 0.1), lid=0.75, brow=-0.3, browup=0.5, mouth=(0.55 + 0.25 * sin(t * 70), 0.8))
        for o, x, y, p0, w1, w2 in cd:
            u = (t * 0.42 + p0) % 1
            put(o, (x, y + 0.25 * sin(t * 2 + p0 * 9), 6.6 - 6.8 * u), (t * w1, t * w2, p0 * 6))
        z = ease(t, 0, 2.7)
        cam(vlerp((16.4, 1.6, 3.7), (15.0, 0.4, 3.5), z), (2.2, -0.05, 2.75), 45, 0.45, (3.2, 0, 2.7))
    return pose


# ---------------------------------------------------------------- 9. the étage
def shot_build():
    street()
    car, ws = old_car()
    F = flat(car)
    A = creditor()
    lathe("helm", [(0.5, 0.0), (0.52, 0.03), (0.47, 0.06), (0.44, 0.24), (0.3, 0.42), (0, 0.5)], mat("helmet", (1.0, 0.6, 0.02), 0.35, coat=0.6), A["head"], 48).location = (-0.05, 0, 0.72)
    for o in A["hat"].children:
        o.hide_render = True
    lad = ladder(3.0)
    dust = smoke(16, (0.8, 0.74, 0.66))
    tro = track(empty("tro"))
    obj("tr", [(0, -0.12, 0.28), (0, 0.12, 0.28), (0, 0.0, 0.6), (0.015, -0.12, 0.28), (0.015, 0.12, 0.28), (0.015, 0, 0.6)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], METAL, tro, False)
    tube("th", [(0, 0, 0), (0, 0, 0.16), (0.0, 0, 0.3)], 0.03, WOOD, tro)
    B0, B1 = 0.12, 1.3
    KI = 1.52  # "و اكريه"

    def pose(t):
        n = 11.0
        sq = 0
        for o, p, k in F["bricks"]:
            a_ = B0 + (B1 - B0 - 0.15) * k / n
            q = cl((t - a_) / 0.15)
            put(o, p + V(0, 0, 2.6 * (1 - q) ** 2) if q > 0 else HIDE, (0.5 * (1 - q), 0, 0))
        put(F["slab"], (0, 0, 0), None, max(0.001, back(t, 0.0, 0.14)))
        put(F["back"], scale=(1, 1, 1) if t > B0 + 0.75 else 0)
        rf = cl((t - B1 + 0.05) / 0.16)
        put(F["roof"], (0, 0, 0.18 + FH + 2.5 * (1 - rf) ** 2) if rf > 0 else HIDE)
        put(F["door"], scale=max(0.001, back(t, 0.95, 1.12)) if t > 0.95 else 0)
        put(F["win"], scale=max(0.001, back(t, 1.05, 1.2)) if t > 1.05 else 0)
        put(F["dish"], scale=max(0.001, back(t, B1 + 0.06, B1 + 0.24)) if t > B1 + 0.06 else 0)
        put(F["pot"], scale=max(0.001, back(t, B1 + 0.1, B1 + 0.26)) if t > B1 + 0.1 else 0)
        ks = cl((t - KI) / 0.12)
        put(F["kira"], (FD / 2 + 0.12 + 5 * (1 - ks), 0.92, 0.72) if ks > 0 else HIDE, (-0.08, 0, 0))
        load = ease(t, B0, B1)  # the car sinks under the weight
        jj = 0.05 * sum(math.exp(-14 * (t - c)) * sin(60 * (t - c)) for c in (B1 + 0.11, KI + 0.12) if t > c)
        put(car, (CX, 0, -0.1 * load + jj))
        for w in ws:
            put(w, (w.location.x, w.location.y, 0.42 + 0.1 * load - 0.0), scale=(1 + 0.12 * load, 1, 1 - 0.0 * load))
        put(lad, (4.0, -2.0, 0), (0, -0.18, 0))
        wv = t * 24
        sl = ease(t, KI - 0.2, KI) * (1 - ease(t, KI + 0.5, KI + 0.7))
        a0 = V(4.3, 2.75, 0)
        P(A, a0, lerp(2.4, 0.15, ease(t, KI + 0.35, KI + 0.6)), hands=((0.6, 0.45, 2.0 + 0.4 * sin(wv)), (0.6, -0.4, 2.0 - 0.4 * sin(wv))) if t < KI - 0.1 else ((0.35, 0.72, 1.5), (0.3, -0.95, 2.45)), lean=(0, 0.1 * abs(sin(wv)) * (t < B1), 0), head=(0, -0.2 if t < KI + 0.35 else -0.03, -0.4 * (1 - ease(t, KI + 0.35, KI + 0.6))), lid=0.2, brow=0.2, browup=0.4, mouth=(1.2, 0.3) if t < KI + 0.3 else (1.5, 0.5))
        hk = a0 + Matrix.Rotation(2.4, 3, "Z") @ V(0.6, -0.4, 2.05 - 0.4 * sin(wv))
        put(tro, hk if t < KI - 0.1 else HIDE, (0, 0.5, 2.4))
        for i, o in enumerate(dust):
            q = random.Random(i)
            puff_at(o, i, t, B1 + 0.08 + 0.04 * q.random(), (CX + 0.9, q.uniform(-2.2, 2.2), 2.1 if i % 2 else 5.8), (0.6, q.uniform(-0.5, 0.5), 0.3), 0.55, 0.1, 0.4)
        z = ease(t, 0, 1.3)
        cam(vlerp((15.4, 0.4, 3.0), (18.2, 0.2, 3.7), z) + V(0, 0, jj), vlerp((1.4, 0.5, 2.4), (1.4, 0.45, 3.05), z) + V(0, 0, jj), 43, 0.5, (3.2, 0, 3))
    return pose


def bather():
    return man(SKINB, SKINB, SKINB, "short", "beard")


def built(car, sink=0.1):
    F = flat(car)
    put(F["kira"], rot=(-0.08, 0, 0))
    return F


# ---------------------------------------------------------------- 10. the rent
def shot_rent():
    street()
    car, ws = old_car()
    F = built(car)
    A, B = creditor(), bather()
    lad = ladder(2.35)
    robe = stripes("pyj", (0.12, 0.3, 0.7), (0.85, 0.88, 0.95), 0.09)
    cup = track(empty("cup"))
    lathe("cu", [(0, 0), (0.09, 0), (0.14, 0.22), (0.125, 0.22), (0.1, 0.03), (0, 0.03)], S.WHITE, cup, 32)
    towel = lathe("towel", [(0.4, 0.55), (0.45, 0.5), (0.47, 0.2), (0.45, -0.45), (0.43, -0.46)], CLOTH, B["hip"], 48)
    towel.scale = (0.95, 1.18, 1)
    turban = track(empty("turb", (-0.05, 0, 0.72), B["head"]))
    for k, (rr, z) in enumerate(((0.46, 0.0), (0.42, 0.14), (0.3, 0.27))):
        q = lathe("tb", [(rr, -0.1), (rr + 0.09, 0), (rr, 0.1), (0, 0.12), (0, -0.1)], CLOTH, turban, 40)
        q.location, q.rotation_euler = (0, 0, z), (0.12 * (-1) ** k, 0.1, 0)
    FZ = 2.0 + 0.18  # floor of the étage in the world
    DYC = (DY0 + DY1) / 2 - 0.1
    KNOCK, OPEN = 1.55, 2.02

    def pose(t):
        put(car, (CX, 0, -0.1))
        for w in ws:
            put(w, (w.location.x, w.location.y, 0.52), scale=(1.12, 1, 1))
        put(lad, (CX + 1.72, -2.55, 0), (0.0, -0.0, 1.3))
        cl_ = cl(t / 0.8)  # climbs
        stp = ease(t, 0.72, 1.05)
        kn = bump((t - 1.1) % 0.17, 0, 0.17) if 1.1 < t < KNOCK + 0.1 else 0
        see = ease(t, OPEN + 0.32, OPEN + 0.42)
        p = V(CX + 1.5, -2.95, -0.3 + (FZ + 0.3) * cl_).lerp(V(CX + 1.3, -2.2, FZ - 0.02), stp)
        yaw = lerp(1.35, 2.2, stp)
        yaw = lerp(yaw, 1.75, see)
        ph = t * 15
        if stp < 0.5:
            P(A, p, yaw, hands=((0.5, 0.26, 2.3 + 0.35 * sin(ph)), (0.5, -0.26, 2.3 - 0.35 * sin(ph))), feet=((0.25, 0.18, 0.25 + 0.22 * sin(ph)), (0.25, -0.18, 0.25 - 0.22 * sin(ph))), head=(0, -0.15, -0.5), lid=0.25, browup=0.4, mouth=(1.35, 0.4))
        else:
            P(A, p, yaw, hands=((0.45, 0.6, 1.5), (0.72 + 0.12 * kn, -0.1, 2.15)) if see < 0.3 else ((0.35, 0.75, 1.75), (0.35, -0.75, 1.75)), lean=(0, 0.05 * kn - 0.16 * see, 0), head=(0, 0, -0.35 - 0.3 * see), lid=0.3 * (1 - see), eye=1 + 0.28 * see, brow=-0.3, browup=0.4 + 0.6 * see, mouth=(1.3, 0.35) if see < 0.5 else (0.85, 1.3), look=(-0.2, 0))
        op = back(t, OPEN, OPEN + 0.24, 0.8)
        put(F["door"], rot=(0, 0, 1.75 * op))  # opens inwards
        hi = back(t, OPEN + 0.12, OPEN + 0.35, 1.0)
        b0 = V(CX + 0.12 + 0.42 * hi, DYC, FZ)
        w5 = ease(t, 2.6, 2.8)
        P(B, b0, -0.12, lean=(0.05 * sin(t * 3), 0, 0), hands=((0.35, 0.6, 1.35), (0.62, -0.3, 2.1 + 0.08 * bump(t, 2.75, 3.2))), head=(0.05 * sin(t * 4), 0.02, -0.28), lid=0.36, brow=-0.3, browup=0.3 + 0.4 * w5, mouth=(1.4, 0.35), look=(-0.15, 0), feet=((0.05, 0.18, 0.1), (0.05, -0.18, 0.1)))
        put(cup, b0 + Matrix.Rotation(-0.12, 3, "Z") @ V(0.72, -0.3, 2.13 + 0.08 * bump(t, 2.75, 3.2)))
        z = ease(t, OPEN - 0.1, OPEN + 0.45)
        cam(vlerp((17.6, -1.6, 3.9), (12.2, -1.0, 4.7), z), vlerp((1.6, -0.7, 3.0), (2.2, -1.25, 4.05), z), lerp(45, 45, z), 0.45, (CX + 1.2, -1.2, 4.3))
    return pose


# ---------------------------------------------------------------- 11. "where is my money?" ... "five minutes!"
def shot_money():
    street()
    car, ws = old_car()
    F = built(car)
    A, B = creditor(), bather()
    five(B)
    turban = empty("turb", (-0.05, 0, 0.72), B["head"])
    for k, (rr, z) in enumerate(((0.46, 0.0), (0.42, 0.14), (0.3, 0.27))):
        q = lathe("tb", [(rr, -0.1), (rr + 0.09, 0), (rr, 0.1), (0, 0.12), (0, -0.1)], CLOTH, turban, 40)
        q.location, q.rotation_euler = (0, 0, z), (0.12 * (-1) ** k, 0.1, 0)
    towel = lathe("towel", [(0.4, 0.55), (0.45, 0.5), (0.47, 0.2), (0.45, -0.45), (0.43, -0.46)], CLOTH, B["hip"], 48)
    towel.scale = (0.95, 1.18, 1)
    sg = sign("flousi")
    sg.scale = (0.8,) * 3
    FZ, DYC = 2.18, (DY0 + DY1) / 2 - 0.05
    F5, SLAM = 1.68, 2.45
    puffsl = smoke(8, (0.85, 0.8, 0.72))

    def pose(t):
        put(car, (CX, 0, -0.1 + 0.03 * bump(t, SLAM + 0.05, SLAM + 0.2)))
        for w in ws:
            put(w, (w.location.x, w.location.y, 0.52), scale=(1.12, 1, 1))
        up = back(t, 0.12, 0.34, 1.8)
        fce = back(t, F5, F5 + 0.16, 2.0)
        rec = ease(t, F5, F5 + 0.14)
        sl = ease(t, SLAM - 0.12, SLAM)
        ay = -2.28
        a0 = V(CX + 1.32, ay, FZ)
        hr = V(0.3, -0.75, 1.8).lerp(V(0.25, -0.85, 2.42), cl(up, 0, 1.1))
        P(A, a0, 0.75, lean=(0, -0.05 - 0.2 * rec * (1 - ease(t, F5 + 0.4, F5 + 0.6)), 0), hands=((0.5, 0.62, 1.25 + 0.1 * sin(t * 14) * (t < 1.3)), tuple(hr)), head=(0.06 * sin(t * 12) * (t < 1.3), -0.08 * rec, 0.45 - 0.3 * ease(t, SLAM + 0.05, SLAM + 0.2)), lid=0.3 * (1 - rec), eye=1 + 0.18 * rec, brow=0.9 * (1 - rec), browup=0.7 * rec, mouth=talk(t, 1.15) if t < 1.25 else (0.9, 0.18), look=(0.3 * (1 - ease(t, SLAM, SLAM + 0.15)), 0))
        put(sg, a0 + Matrix.Rotation(0.75, 3, "Z") @ hr, (0.12 * sin(t * 24) * (t < 1.3) - 0.8 * (1 - up), 0, 0.25))
        b0 = V(CX + 0.5 - 0.75 * sl, DYC, FZ)
        h5 = V(0.55, -0.55, 1.6).lerp(V(0.78, -0.55, 2.62), cl(fce, 0, 1.15))
        P(B, b0, -0.3, hands=((0.35, 0.6, 1.35), tuple(h5)), head=(0.08 * sin(t * 5), 0, -0.2 + 0.1 * rec), lid=0.36 if t < F5 else 0.12, brow=-0.4, browup=0.4 + 0.4 * rec, mouth=(1.3, 0.25) if t < F5 - 0.35 else talk(t, 1.1), look=(-0.25 * (1 - rec), 0), feet=((0.05, 0.18, 0.1), (0.05, -0.18, 0.1)))
        hand_q(B, 1, (0, 0.06 * sin(t * 15), 1), (1, 0.1, 0))
        put(F["door"], rot=(0, 0, 1.75 * (1 - sl)))
        for i, o in enumerate(puffsl):
            q = random.Random(i)
            puff_at(o, i, t, SLAM, (CX + 1.05, q.choice((DY0, DY1)) + q.uniform(-0.1, 0.1), FZ + q.uniform(0.2, 3)), (0.4, q.uniform(-0.3, 0.3), 0.1), 0.35, 0.05, 0.22)
        z = back(t, F5 - 0.08, F5 + 0.2, 0.8)
        k = 0.08 * bump(t, SLAM, SLAM + 0.14)
        cam(vlerp((11.6, -1.95, 4.95), (11.3, -1.9, 4.97), z) + V(0, 0, k), vlerp((2.4, -1.98, 4.5), (2.4, -1.94, 4.52), z) + V(0, 0, k), 45, 0.4, (CX + 1.1, -1.2, 4.6))
    return pose


# ---------------------------------------------------------------- 12. he drives off with the house
def shot_drive():
    h = street()
    car, ws = old_car()
    F = built(car)
    A, B = creditor(), bather()
    five(B)
    turban = empty("turb", (-0.05, 0, 0.72), B["head"])
    for k, (rr, z) in enumerate(((0.46, 0.0), (0.42, 0.14), (0.3, 0.27))):
        q = lathe("tb", [(rr, -0.1), (rr + 0.09, 0), (rr, 0.1), (0, 0.12), (0, -0.1)], CLOTH, turban, 40)
        q.location, q.rotation_euler = (0, 0, z), (0.12 * (-1) ** k, 0.1, 0)
    for o in F["win"].children:
        if o.name.startswith("pane") or (o.name.startswith("wf") and abs(o.location.y) < 0.01 and abs(o.location.z) < 0.01):
            o.hide_render = True
    for th, sn, ft, _ in B["legs"]:  # he stands inside the house
        for o in (th, sn, *ft.children):
            o.hide_render = True
    smk = smoke(60, (0.42, 0.42, 0.45), 0.1)
    cl2 = [shirt(mat(f"dw{i}", c, 0.75, sheen=0.4)) for i, c in enumerate(((0.95, 0.75, 0.08), (0.05, 0.45, 0.8), (0.9, 0.25, 0.4)))]
    bx = boxers()
    GO = 0.86

    def cy(t):
        q = max(0, t - GO)
        return -0.12 * ease(t, GO - 0.2, GO) + 0.6 * q + 3.5 * q * q

    def pose(t):
        y = cy(t)
        rv = ease(t, 0.05, 0.2)
        sh = 0.025 * sin(t * 95) * rv
        tilt = 0.06 * ease(t, GO, GO + 0.2) + 0.02 * sin(t * 13) * (t > GO)
        put(car, (CX, y, -0.1 + abs(sh)), (tilt, sh * 0.6, 0))
        for w in ws:
            put(w, (w.location.x, w.location.y, 0.52), (-y / 0.42, 0, 0), (1.12, 1, 1))
        put(F["door"], rot=(0, 0, 0))
        R = Euler((tilt, 0, 0)).to_matrix()
        at = lambda p: V(CX, y, -0.1) + R @ V(*p)
        # the neighbour, at his window, showing five
        wv = 0.12 * sin(t * 13)
        P(B, at((0.42, 1.2, 1.42)), 0.1, hands=((0.7, 0.3, 2.1), (1.12, -0.72 + wv, 2.72)), arm=1.25, lean=(0, 0.16, 0), head=(0, -0.12, -0.1), lid=0.2, browup=0.6, brow=-0.3, mouth=(1.5, 0.7))
        hand_q(B, 1, (0, wv * 2, 1), (1, 0, 0))
        # him: hangs on to the door knob, flat in the wind
        fly_ = ease(t, GO + 0.1, GO + 0.55)
        kn = at((FD / 2 + 0.12, DY0 + 1.18 - 0.1, 2.1 + 0.18 + 1.45))
        if fly_ < 0.02:
            P(A, V(CX + 1.32, -1.72, 2.18), 2.0, hands=((0.62, 0.2, 1.5), (0.62, -0.1, 1.5)), head=(0, 0, -0.9), lid=0.0, eye=1.2, browup=1, mouth=(0.8, 0.5 + 0.4 * rv))
        else:
            an = -lerp(0.1, 1.42, fly_) + 0.1 * sin(t * 17) * fly_
            hold = V(0.35, 0.0, 3.35)
            M_ = Euler((an, 0, 0)).to_matrix()  # turned about X: his feet go backwards (-y)
            root = kn + V(0.42 * fly_ + 0.1, 0, 0) - M_ @ hold
            P(A, root, 0, hands=((0.35, 0.08, 3.35), (0.35, -0.08, 3.35)), arm=1.3, head=(0.0, -0.25, 0.1), lid=0.0, eye=1.28, browup=1, brow=-0.5, mouth=(0.95, 1.4), feet=((0.02, 0.2 + 0.1 * sin(t * 21), 0.12), (0.05, -0.2 + 0.1 * sin(t * 21 + 2), 0.2)))
            put(A["root"], root, Euler((an, 0, 0)))
        put(A["hat"], (-0.07, 0, 0.93) if t < GO + 0.35 else None)
        for i, g in enumerate(cl2 + [bx]):  # his washing flies away
            q = t - GO - 0.1 - i * 0.12
            p0 = V(CX + 0.6, -0.8 + i * 0.5, 6.5)
            put(g, p0 + V(0.9 * q + 0.3 * sin(q * 5 + i), 0.9 * q - 0.8 * i * q, 1.1 * q - 1.6 * q * q) if q > 0 else HIDE, (q * (3 + i), q * 2.5, q * 2))
        for i, o in enumerate(smk):
            q = random.Random(i)
            b = 0.05 + i * 0.044
            puff_at(o, i, t, b, (CX + q.uniform(-0.6, 0.9), cy(b) - 2.15, 0.4), (q.uniform(-0.2, 0.7), -1.0 - q.random(), 0.9), 0.95, 0.18, 0.75)
        z = ease(t, GO, 2.6)
        fo = min(4.2, 0.72 * max(0, y)) - 0.25
        cam(V(18.6, 0.2 + 0.8 * fo, 3.6 + sh * 0.5), V(1.4, fo, 3.1), 45, 0.5, (3.2, 1, 3))
    return pose


# ---------------------------------------------------------------- 13. free at last... for one second
def shot_free():
    h = street()
    nopark()
    car, ws = old_car((0.45, 0.06, 0.6), tag="m")
    A, M = creditor(), hmat()
    five(M)
    no_legs(M)
    smk = smoke(34)
    IN, STOP = 1.35, 1.85  # she arrives; the brakes
    POP, FIVE = 2.2, 2.62
    tear = [mat(f"dirt{i}", (0.1, 0.09, 0.08), 0.95) for i in range(1)]
    for x, y, z, s in ((0.42, 0.2, 0.22, 0.07), (0.38, -0.27, 0.55, 0.06), (0.45, -0.12, 0.62, 0.05)):
        sphere("dirt", (x, y, z), (0.03, s, s), tear[0], A["head"], 16, 10)

    def cy(t):
        q = cl((t - IN) / (STOP - IN))
        return 0.0 - 11.0 * (1 - q) ** 2

    def pose(t):
        y = cy(t)
        jo = math.exp(-5 * max(0, t - STOP)) * sin(17 * max(0, t - STOP)) * (t > STOP)
        put(car, (CX, y, 0), (-0.05 * ease(t, IN + 0.2, STOP) * (t < STOP) + 0.07 * jo, 0, 0))
        for w in ws:
            put(w, rot=(-y / 0.42, 0, 0))
        joy = ease(t, 0.1, 0.35) * (1 - ease(t, IN + 0.05, IN + 0.25))
        see = ease(t, STOP - 0.1, STOP + 0.05)
        flat_ = ease(t, FIVE + 0.35, FIVE + 0.65)
        hop = abs(sin(t * 9)) * joy
        P(A, (4.15, 1.6, 0.18 * hop), lerp(lerp(0.0, -0.9, see), 0.0, flat_), hands=vh(joy, see, flat_, t), head=(0.1 * sin(t * 9) * joy, -0.12 * joy, -0.5 * see * (1 - flat_)), lid=lerp(0.25 * (1 - see), 0.5, flat_), eye=1 + 0.25 * see * (1 - flat_), brow=0.5 * flat_ - 0.3, browup=lerp(0.6, 0.1, flat_), mouth=(1.45, 0.8) if joy > 0.3 else ((0.8, 1.1) if flat_ < 0.4 else (0.7, 0.12)), look=(0, 0))
        put(A["hat"], (-0.07, 0, 0.93), (0.25, 0, 0))
        up = back(t, POP, POP + 0.24, 1.4)
        w5 = back(t, FIVE - 0.1, FIVE + 0.1, 2.0)
        hr = V(0.4, -0.6, 2.0).lerp(V(0.55, -0.72, 2.75), cl(w5, 0, 1.2))
        P(M, (CX + 0.1, y - 0.25, 0.62 - 2.4 * (1 - up)), 0.12, hands=((0.45, 0.62, 1.75), tuple(hr)), head=(0.08 * sin(t * 6), -0.05, 0.05), lid=0.2, brow=-0.2, browup=0.5, mouth=talk(t, 1.2) if t > FIVE - 0.05 and t < FIVE + 0.75 else (1.4, 0.3))
        put(M["root"], None, None, 1.0 if t > POP else 0)
        hand_q(M, 1, (0, 0.06 * sin(t * 15), 1), (1, 0, 0))
        for i, o in enumerate(smk):
            r = random.Random(i)
            b = IN + 0.1 + i * 0.014
            puff_at(o, i, t, b, (CX + r.choice((-0.7, 0.8)), cy(b) - 1.3, 0.2), (0.3 + r.random() * 0.4, -0.7, 0.5 + 0.5 * r.random()), 0.9)
        z = ease(t, FIVE - 0.25, FIVE + 0.05)
        k = 0.12 * jo
        cam(vlerp((16.6, 0.3, 2.9), (12.6, 0.6, 3.3), z) + V(0, 0, k), vlerp((0.8, 0.2, 2.45), (1.6, 0.5, 2.65), z) + V(0, 0, k), 45, 0.45, (CX + 1.2, 0.5, 2.6))
    return pose


def vh(joy, see, fl, t):
    a, b = V(0.3, 0.62, 1.2), V(0.3, -0.62, 1.2)
    a, b = a.lerp(V(0.25, 0.8, 2.95), joy), b.lerp(V(0.25, -0.8, 2.95), joy)
    s = see * (1 - fl)
    return tuple(a.lerp(V(0.25, 0.46, 2.62), s)), tuple(b.lerp(V(0.25, -0.46, 2.62), s))


# ---------------------------------------------------------------- run
if __name__ == "__main__":
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    F0, F1, STEP, T0 = K.F0, K.F1, K.STEP, K.T0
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
