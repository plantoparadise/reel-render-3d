"""a005 "I'm on my way": derja comedy. Renders frames f0..f1 (all inside ONE shot), timed to voice.wav (24 fps).
usage: blender -b --factory-startup -P anim.py -- anim <outdir> <scale%> <samples> <f0> <f1> [step]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa
import base as K

BEAR = mat("tee", (0.95, 0.52, 0.02), 0.65, sheen=0.4)
CLOTH, RED = mat("cloth", (0.95, 0.93, 0.88), 0.8, sheen=0.3), mat("red", (0.78, 0.03, 0.04), 0.5, coat=0.2)
SCREEN, CASE = mat("screen", (0.25, 0.6, 1.0), 0.2, emit=1.2), mat("case", (0.015, 0.015, 0.02), 0.25, coat=0.8)
SEAB = mat("chairblue", (0.02, 0.2, 0.72), 0.45, coat=0.3)
TOP = 0.95  # height of the mattress


def grid(name, f, nx, ny, m, parent=None):
    v = [f(i / nx, j / ny) for i in range(nx + 1) for j in range(ny + 1)]
    q = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
    return obj(name, v, q, m, parent)


def checks(name, c1, c2, sc, axes="xy", grout=None, rough=0.7, sheen=0.0):
    """squares painted in space: checked cloth, or wall tiles with joints"""
    m = mat(name, c1, rough, sheen=sheen)
    N, L = m.node_tree.nodes, m.node_tree.links
    g, s, c = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeCombineXYZ")
    L.new(g.outputs["Object"], s.inputs[0])
    for i, ax in enumerate(axes):
        L.new(s.outputs["xyz".index(ax)], c.inputs[i])
    if grout:
        t = N.new("ShaderNodeTexBrick")
        t.offset = 0
        for k, col in (("Color1", c1), ("Color2", c2), ("Mortar", grout)):
            t.inputs[k].default_value = (*col, 1)
        t.inputs["Scale"].default_value, t.inputs["Mortar Size"].default_value = 1, 0.012
        t.inputs["Brick Width"].default_value = t.inputs["Row Height"].default_value = sc
    else:
        t = N.new("ShaderNodeTexChecker")
        t.inputs["Color1"].default_value, t.inputs["Color2"].default_value = (*c1, 1), (*c2, 1)
        t.inputs["Scale"].default_value = 1 / sc
    L.new(c.outputs[0], t.inputs["Vector"])
    L.new(t.outputs[0], S.bsdf(m).inputs["Base Color"])
    return m


def phone(parent=None):
    """screen towards -Y (the ear side when it is on the left ear)"""
    g = track(empty("phone", (0, 0, 0), parent))
    box("ph", (0, 0, 0), (0.25, 0.045, 0.5), CASE, g, 0.03)
    box("scr", (0, -0.024, 0), (0.21, 0.006, 0.44), SCREEN, g, 0.004)
    return g


def hand_q(H, i, finger, thumbside):
    """turn hand i (0 = left, on the right of the picture): fingers along `finger`, palm face along `thumbside`; person space"""
    z = Vector(finger).normalized()
    x = Vector(thumbside)
    x = (x - z * x.dot(z)).normalized()
    R = Matrix((x, z.cross(x), z)).transposed()
    H["arms"][i][2].rotation_mode = "QUATERNION"
    H["arms"][i][2].rotation_quaternion = (H["hip"].rotation_euler.to_matrix().transposed() @ R).to_quaternion()


def at_ear(H, ph, hip, lean=(0, 0, 0), head=(0, 0, 0)):
    """phone on the left ear; returns the hand target"""
    R, Q = Euler(lean).to_matrix(), Euler(head).to_matrix()
    f = lambda p: Vector(hip) + R @ (Vector((0, 0, 1.1)) + Q @ Vector(p))
    ph.parent = H["root"]
    put(ph, f((0.1, 0.545, 0.33)), (R @ Q @ Euler((0.1, 0.28, 0)).to_matrix()).to_euler())
    return tuple(f((0.02, 0.64, 0.12)))


def ear_hand(H):
    hand_q(H, 0, (0.22, -0.06, 1), (0, -1, 0))


def bed(m, wood=WOOD, parent=None, knees=0.24, half=1.35, pulled=0.0):
    """length along X (head at -X), the person sits at x = -1"""
    g = track(empty("bed", (0, 0, 0), parent))
    box("frame", (0.35, 0, 0.42), (4.1, half * 2, 0.4), wood, g, 0.05)
    box("matt", (0.35, 0, 0.75), (4.0, half * 2 - 0.12, 0.4), CLOTH, g, 0.12)
    box("headb", (-1.8, 0, 1.15), (0.2, half * 2 + 0.2, 2.3), wood, g, 0.1)
    for s in (1, -1):
        sphere("knob", (-1.8, s * (half + 0.02), 2.38), 0.16, wood, g, 24, 16)
        for x in (-1.7, 2.3):
            box("bl", (x, s * (half - 0.15), 0.12), (0.16, 0.16, 0.26), wood, g, 0.03)
    p = sphere("pillow", (-1.5, 0, TOP + 0.36), (0.26, 0.68, 0.44), CLOTH, g)
    p.rotation_euler = (0, -0.25, 0)

    def f(u, v):
        x, a = -0.72 + pulled + (3.18 - pulled) * u, (v - 0.5) * 2 * (half + 0.55)
        y = max(-half - 0.07, min(half + 0.07, a))
        over = max(0, abs(a) - half - 0.02)
        z = TOP + 0.09 - over * 1.0 + 0.03 * math.sin(a * 5 + x * 2.3) + 0.02 * math.sin(x * 7 + a * 3)
        for s in (1, -1):
            z += (0.33 + knees * math.exp(-((x - 0.0) / 0.5) ** 2)) * math.exp(-((a - s * 0.24) / 0.25) ** 2) * (1 - ease(x, 0.35, 0.75)) * (1 if x > -9 else 0)
        z += 0.07 * math.exp(-((u) / 0.05) ** 2)
        if u > 0.96:
            z -= (u - 0.96) * 14
        return (x, y + (0.03 * math.sin(x * 6) if over else 0), z)
    d = grid("duvet", f, 90, 70, m, g)
    d.modifiers.new("t", "SOLIDIFY").thickness = 0.07
    return g


BIN = dict(hip=(0, 0, 1.02), feet=((1.02, 0.24, 0.98), (1.02, -0.24, 0.98)), toes=(-1.2, -1.2))
SEAT = Vector((-1.02, 0, TOP + 0.24 - 1.02))


def bedroom(wall, floor=None, w=9.0):
    room(mat("wallb", wall, 0.85), floor or mat("floorb", (0.42, 0.24, 0.13), 0.55, coat=0.15), w, 5.2, 7.5)
    box("skirt", (-2.42, 0, 0.14), (0.06, w, 0.28), S.WHITE, None, 0.01)


def window(y, z, w=1.5, h=1.9, col=(0.45, 0.75, 1.0), k=1.5):
    box("wg", (-2.43, y, z), (0.03, w, h), mat("pane", col, 0.3, emit=k), None, 0.005)
    for dy, dz, a_, b_ in ((-w / 2, 0, 0.12, h + 0.12), (w / 2, 0, 0.12, h + 0.12), (0, 0, 0.07, h), (0, -h / 2, w + 0.12, 0.12), (0, h / 2, w + 0.12, 0.12), (0, 0, w, 0.07)):
        box("wf", (-2.38, y + dy, z + dz), (0.12, a_, b_), S.WHITE, None, 0.02)


def clock(y, z, hh, mm):
    g = empty("clock", (-2.36, y, z))
    o = lathe("cl", [(0, 0), (0.42, 0), (0.45, 0.06), (0.4, 0.09), (0.38, 0.05), (0, 0.05)], S.WHITE, g, 48)
    r = lathe("clr", [(0.39, 0.0), (0.47, 0.02), (0.46, 0.11), (0.39, 0.11)], RED, g, 48)
    for q in (o, r):
        q.rotation_euler = (0, math.pi / 2, 0)
    for an, ln, wd in (((hh + mm / 60) / 12, 0.2, 0.05), (mm / 60, 0.31, 0.035)):
        t_ = an * 2 * math.pi
        h = box("hnd", (0.08, math.sin(t_) * ln / 2, math.cos(t_) * ln / 2), (0.02, wd, ln), CASE, g, 0.005)
        h.rotation_euler = (-t_, 0, 0)


def soft_room(k=1.0, col=(1, 0.95, 0.86)):
    ambient((0.62, 0.74, 1.0), 0.34 * k)
    area("key", (6.5, -4.5, 7.5), (-0.6, 0, 1.6), 620 * k, 2.6, col)
    area("fill", (7, 5, 3.5), (-0.6, 0, 1.6), 150 * k, 4, (0.7, 0.82, 1))
    area("rim", (-1.9, 3.4, 6.5), (-0.6, 0, 2), 170 * k, 1.6, (1, 0.8, 0.6))


def cat(loc, parent=None):
    c = track(empty("cat", loc, parent))
    fur = mat("fur", (0.95, 0.42, 0.08), 0.8, sheen=0.6)
    sphere("cb", (0, 0, 0.28), (0.24, 0.3, 0.32), fur, c)
    sphere("ch", (0.14, 0, 0.72), (0.27, 0.3, 0.25), fur, c)
    sphere("snout", (0.38, 0, 0.65), (0.08, 0.12, 0.07), S.WHITE, c)
    sphere("nz", (0.45, 0, 0.69), 0.03, S.TONGUE, c, 12, 8)
    for s in (1, -1):
        sphere("ce", (0.35, s * 0.12, 0.79), (0.06, 0.08, 0.09), S.WHITE, c, 20, 14)
        sphere("cp", (0.405, s * 0.115, 0.79), (0.025, 0.035, 0.055), S.PUPIL, c, 16, 10)
        e = lathe("cear", [(0.1, 0), (0, 0.2)], fur, c, 16)
        e.location = (0.1, s * 0.17, 0.9)
        sphere("paw", (0.2, s * 0.13, 0.05), (0.12, 0.08, 0.07), S.WHITE, c, 16, 10)
    tube("tail", [(-0.1, -0.2, 0.12), (-0.15, -0.5, 0.2), (-0.15, -0.55, 0.65)], 0.06, fur, c)
    return c


# ---------------------------------------------------------------- 1. he "drives"
def shot_drive():
    bedroom((0.2, 0.52, 0.85))
    soft_room()
    window(-2.35, 4.0)
    clock(1.95, 4.35, 11, 10)
    B = friend()
    bed(checks("duv", (0.85, 0.06, 0.08), (0.93, 0.9, 0.84), 0.3, sheen=0.4), knees=0.05)
    ph = phone()
    w = track(empty("wheel"))
    ring = tube("rim", [(0.46 * math.cos(q * math.pi / 8), 0.46 * math.sin(q * math.pi / 8), 0) for q in range(17)], 0.055, CASE, w)
    lathe("hub", [(0, -0.05), (0.15, -0.05), (0.17, 0), (0.12, 0.07), (0, 0.08)], CASE, w, 32)
    lathe("logo", [(0, 0.082), (0.06, 0.082), (0.065, 0.075)], METAL, w, 32)
    for q in (0, 2.4, 3.9):
        box("spoke", (0.24 * math.cos(q), 0.24 * math.sin(q), 0), (0.34, 0.07, 0.03), CASE, w, 0.01).rotation_euler = (0, 0, q)
    for q in range(4):  # fingers closed around the rim
        an = -math.pi / 2 - 0.3 + (q - 1.5) * 0.13
        o = sphere("grip", (0.485 * math.cos(an), 0.485 * math.sin(an), 0.05), (0.075, 0.034, 0.045), SKINB, w, 16, 10)
        o.rotation_euler = (0, 0, an)
    fan = empty("fan", (0.6, 1.95, 0))
    pale = mat("fanw", (0.75, 0.88, 0.92), 0.35, coat=0.4)
    lathe("fb", [(0, 0), (0.42, 0), (0.4, 0.08), (0.05, 0.13), (0.045, 2.2), (0, 2.2)], pale, fan, 32)
    fh = empty("fh", (0, 0, 2.45), fan)
    fh.rotation_euler = (0, 0, -2.0 + 0.5)
    sphere("mot", (-0.2, 0, 0), (0.26, 0.2, 0.2), pale, fh)
    for r_ in (0.2, 0.38, 0.55):
        for x in (0.02, 0.26):
            tube("cage", [(x, r_ * math.cos(q * math.pi / 8), r_ * math.sin(q * math.pi / 8)) for q in range(17)], 0.012, METAL, fh)
    for i in range(10):
        an = i * math.pi / 5
        tube("cw", [(0.02, 0.55 * math.cos(an), 0.55 * math.sin(an)), (0.26, 0.55 * math.cos(an), 0.55 * math.sin(an)), (0.29, 0, 0)], 0.01, METAL, fh)
    bl = track(empty("bl", (0.13, 0, 0), fh))
    for i in range(3):
        an = i * 2 * math.pi / 3
        sphere("blade", (0, 0.27 * math.cos(an), 0.27 * math.sin(an)), (0.03, 0.23, 0.13), SEAB, bl, 24, 14).rotation_euler = (an, 0, 0)
    ribs = []
    for i in range(3):
        for j in range(7):
            ribs.append((track(sphere("rib", (0, 0, 0), (0.075, 0.03, 0.012), RED if i % 2 else YELLOW, fh, 12, 8)), i, j))
    TELL = 2.22

    def pose(t):
        go = 1 - ease(t, TELL, TELL + 0.25)
        turn = (0.55 * math.sin(t * 3.1) + 0.1 * math.sin(t * 11)) * go
        jolt = (0.03 * abs(math.sin(t * 12)) + 0.02 * math.sin(t * 23)) * go
        lean = (0.16 * math.sin(t * 3.1) * go, 0.04, 0)
        see = ease(t, TELL + 0.12, TELL + 0.3)
        hp = (0, 0, 1.02 + jolt)
        hd = (0.1 * math.sin(t * 3.1 + 0.4) * go, 0.05, 0.22 * math.sin(t * 1.9) * go)
        W = Vector((0.82, -0.05, 1.68 + jolt * 0.5))
        an = math.pi + 0.25
        rel = Euler((0, 1.05, 0)).to_matrix() @ Matrix.Rotation(turn, 3, "Z")
        put(w, SEAT + W, rel.to_euler())
        hw = W + rel @ Vector((0.46 * math.cos(-math.pi / 2 - 0.3), 0.46 * math.sin(-math.pi / 2 - 0.3), 0))
        he = at_ear(B, ph, hp, lean, hd)
        talking = 0.45 < t < 1.95
        P(B, SEAT, 0, hip=hp, lean=lean, feet=BIN["feet"], toes=BIN["toes"], hands=(he, tuple(hw + rel @ Vector((0.03, -0.02, -0.1)) + Vector((-0.02, -0.02, -0.08)))), head=hd,
          lid=0.3 if t < TELL else lerp(0.3, 0.02, see), eye=1 + 0.22 * see, brow=-0.35 - 0.3 * see, browup=0.35 + 0.6 * see, look=(0.25 * math.sin(t * 2.2) * go, 0), mouth=talk(t, 0.9) if talking else ((1.35, 0.2) if t < TELL else (0.55 + 0.6 * ease(t, 2.95, 3.15), 0.16)))
        ear_hand(B)
        hand_q(B, 1, (0.25, 0.1, 1), (1, 0, 0.1))
        put(bl, rot=(t * 31, 0, 0))
        for o, i, j in ribs:
            put(o, (0.34 + j * 0.105, (i - 1) * 0.2 + 0.05 * math.sin(t * 24 - j * 1.1 + i), (i - 1) * 0.13 + 0.03 * j * math.sin(t * 19 - j * 0.9 + i * 2)), (0, 0, 0.5 * math.cos(t * 24 - j * 1.1 + i)))
        z = back(t, TELL, TELL + 0.42, 1.0)
        c = SEAT.z + 1.02
        cam(vlerp((3.0, 0.05, c + 1.66), (10.6, -0.5, 4.5), z) + Vector((0, 0, jolt * 0.4)), vlerp((-0.6, 0.02, c + 1.47), (0, 0.2, 1.95), z), lerp(50, 52, z), 0.4, SEAT + Vector((0.4, 0, 2.5)))
    return pose


# ---------------------------------------------------------------- 2. "five minutes"
def shot_bath():
    room(checks("tiles", (0.35, 0.78, 0.8), (0.42, 0.84, 0.85), 0.62, "yz", (0.93, 0.95, 0.95), 0.2), checks("ftile", (0.93, 0.93, 0.9), (0.1, 0.28, 0.42), 0.7), 9, 5.2, 7.5)
    soft_room(1.0, (1, 0.97, 0.92))
    B = man(SKINB, SKINB, SKINB, "short", "beard")
    ph = phone()
    en = mat("enamel", (0.95, 0.95, 0.95), 0.12, coat=1)
    tub = empty("tub", (0, 0, 0.16))
    t_ = lathe("tb", [(0, 0), (0.75, 0.0), (0.98, 0.3), (1.08, 1.05), (1.2, 1.13), (1.2, 1.2), (1.08, 1.22), (0.98, 1.1), (0.9, 0.4), (0, 0.35)], en, tub, 64)
    t_.scale = (0.95, 1.5, 1)
    for x in (0.5, -0.5):
        for s in (1, -1):
            sphere("claw", (x, s * 0.85, -0.05), (0.14, 0.14, 0.14), S.GOLD, tub, 20, 14)
    foam = mat("foam", (0.96, 0.97, 1.0), 0.6, sss=0.3)
    r = random.Random(3)
    for i in range(150):
        an, q = r.uniform(0, 6.28), math.sqrt(r.random())
        sphere("fo", (0.9 * q * math.cos(an), 1.42 * q * math.sin(an), 1.3 + 0.2 * (1 - q) + r.uniform(-0.05, 0.12)), r.uniform(0.1, 0.24), foam, None, 18, 12)
    for i in range(16):
        an = r.uniform(-1.2, 1.2)
        sphere("dr", (1.12 * math.cos(an), 1.72 * math.sin(an), 1.3 - r.random() ** 2 * 0.7), r.uniform(0.07, 0.14), foam, None, 18, 12)
    hat = track(empty("fhat", (0, 0, 0), B["head"]))
    for i in range(26):
        an, q = r.uniform(0, 6.28), math.sqrt(r.random()) * 0.36
        sphere("fh", (-0.05 + q * math.cos(an), q * math.sin(an), 0.92 + 0.38 * (1 - q / 0.36) + r.uniform(-0.04, 0.04)), r.uniform(0.11, 0.2), foam, hat, 18, 12)
    duck = track(empty("duck"))
    yel = mat("duckm", (1.0, 0.65, 0.02), 0.3, coat=0.6)
    sphere("d1", (0, 0, 0.1), (0.24, 0.18, 0.15), yel, duck)
    sphere("d2", (0.13, 0, 0.33), 0.14, yel, duck)
    sphere("d3", (0.29, 0, 0.31), (0.09, 0.07, 0.03), mat("beak", (0.95, 0.2, 0.01), 0.4), duck, 20, 12)
    for s in (1, -1):
        sphere("d4", (0.23, s * 0.075, 0.38), 0.027, S.PUPIL, duck, 12, 8)
    tube("pipe", [(-2.4, 0, 4.9), (-1.5, 0, 5.15), (-0.55, 0, 5.15), (-0.32, 0, 4.95)], 0.06, METAL)
    lathe("rose", [(0.0, 0.2), (0.08, 0.18), (0.34, 0.02), (0.35, -0.03), (0, -0.03)], METAL).location = (-0.3, 0, 4.72)
    water = mat("drop", (0.55, 0.85, 1.0), 0.08, coat=1, emit=0.25)
    drops = [(track(sphere("w", HIDE, (0.022, 0.022, 0.12), water, None, 10, 8)), random.Random(i)) for i in range(110)]
    dd = [(o, q.uniform(0, 1), q.uniform(0, 6.28), math.sqrt(q.random())) for o, q in drops]
    brush = track(empty("brush"))
    tube("bst", [(0, 0, -0.1), (0, 0, 0.45), (0, 0, 0.95)], 0.035, WOOD, brush)
    sphere("bbr", (0.0, 0, 1.1), (0.1, 0.13, 0.22), PINK, brush)
    TELL = 2.3

    def pose(t):
        on = ease(t, TELL, TELL + 0.2)
        sc = math.sin(t * 15) * on
        hp = (0, 0, 1.24)
        lean = (0.05 * math.sin(t * 7.5) * on, 0, 0)
        hd = (0.08 * math.sin(t * 2.6) - 0.1 * on, 0.06, 0.12 * math.sin(t * 1.8))
        base = Vector((-0.2, 0, -0.1))
        he = at_ear(B, ph, hp, lean, hd)
        five = back(t, 0.85, 1.05) * (1 - ease(t, 1.95, 2.2))
        hr = Vector((0.45, -0.5, 1.9)).lerp(Vector((0.5, -0.62, 2.62)), cl(five, 0, 1.1)).lerp(Vector((0.1, -0.62, 2.75 + 0.1 * sc)), on)
        P(B, base, 0, hip=hp, lean=lean, hands=(he, tuple(hr)), head=hd, lid=0.16 if t < TELL else 0.55, brow=-0.6, browup=0.7, eye=1.05, look=(0, 0.05),
          mouth=talk(t, 0.9) if t < 2.1 else (1.25, 0.3 + 0.55 * abs(math.sin(t * 5))), feet=((0.1, 0.22, 0.5), (0.1, -0.22, 0.5)))
        ear_hand(B)
        hand_q(B, 1, (0.1, 0.0, 1), (0.2, 1, 0)) if on > 0.5 else hand_q(B, 1, (0.1, -0.05, 1), (1, 0, 0))
        put(brush, base + hr + Vector((-0.02, 0.02, 0.05)) if on > 0.02 else HIDE, (-0.9 + 0.1 * sc, 0, 0), 0.8)
        put(hat, scale=max(0.01, back(t, TELL, TELL + 0.3)))
        put(duck, (0.72, -0.8 + 0.12 * math.sin(t * 2.2), 1.55 + 0.05 * math.sin(t * 5)), (0.1 * math.sin(t * 5), 0, -0.3 + 0.4 * math.sin(t * 1.7)))
        for o, ph0, an, q in dd:
            u = (ph0 + t * 1.9) % 1
            z = 4.65 - u * 3.2
            ok = t > TELL + 0.05 and (t - TELL) * 6.1 > (4.65 - z)
            rad = 0.27 * q * (1 + u * 1.1)
            p = Vector((-0.3 + rad * math.cos(an), rad * math.sin(an), z))
            if z < 3.0 and p.y ** 2 + (p.x + 0.2) ** 2 < 0.3:  # bounces off the head
                p += Vector((math.cos(an), math.sin(an), 0)) * 0.45
            put(o, p if ok else HIDE)
        z = back(t, TELL - 0.05, TELL + 0.4, 1.0)
        cam(vlerp((3.6, 0.1, 3.0), (10.6, -0.4, 3.5), z), vlerp((-0.2, 0.06, 2.92), (0, 0.0, 2.3), z), lerp(52, 55, z), 0.4, (0.2, 0, 2.6))
    return pose


# ---------------------------------------------------------------- 3. the horn
def shot_honk():
    bedroom((0.93, 0.62, 0.22), mat("fl", (0.36, 0.2, 0.12), 0.55))
    soft_room()
    rug = lathe("rug", [(0, 0.02), (2.6, 0.02), (2.65, 0.0)], checks("rugm", (0.6, 0.04, 0.08), (0.9, 0.75, 0.5), 0.45), None, 64)
    rug.location = (1.2, 0, 0)
    plate_ = empty("frame", (-2.38, 1.3, 4.55))
    box("fr", (0, 0, 0), (0.08, 1.7, 1.2), S.GOLD, plate_, 0.03)
    box("fi", (0.05, 0, 0), (0.02, 1.5, 1.0), mat("sea", (0.05, 0.4, 0.7), 0.4), plate_, 0.005)
    box("fi", (0.06, 0, -0.32), (0.02, 1.5, 0.36), mat("sand", (0.9, 0.7, 0.35), 0.6), plate_, 0.005)
    teal = mat("sofa", (0.02, 0.32, 0.36), 0.75, sheen=0.5)
    box("s1", (-0.35, 0, 0.45), (1.6, 3.9, 0.55), teal, None, 0.14)
    box("s2", (-1.15, 0, 1.2), (0.5, 3.9, 1.6), teal, None, 0.18)
    for s in (1, -1):
        box("s3", (-0.3, s * 1.95, 0.8), (1.7, 0.42, 1.0), teal, None, 0.17)
    cu = box("cush", (-0.62, 1.15, 1.2), (0.3, 0.9, 0.8), RED, None, 0.14)
    cu.rotation_euler = (0.25, -0.25, 0)
    B, c, ph = friend(), cat((-1.1, -1.25, 1.98)), phone()
    lines = [streak((0.03, 0.17, 0.03), S.WHITE) for _ in range(6)]
    HK = ((0.98, 1.3), (1.42, 1.74), (2.75, 3.0), (3.1, 3.38), (3.46, 3.72))  # beeps
    TELL = 1.78

    def pose(t):
        k = max((bump(t, a_, b_) ** 0.35 if a_ < t < b_ else 0) for a_, b_ in HK)
        pre = max(ease(t, a_ - 0.12, a_ - 0.02) * (1 if t < a_ else 0) for a_, b_ in HK)
        shake = 0.03 * math.sin(t * 90) * k
        hp = (0, 0, 1.02)
        lean = (0, 0.12 - 0.12 * pre + 0.14 * k, 0)
        hd = (shake, 0.02 - 0.1 * k + 0.08 * pre, 0.1)
        seat = Vector((0.1, 0, -0.05))
        ph.parent = B["root"]
        M = Euler(lean).to_matrix() @ Euler(hd).to_matrix()
        mth = Vector(hp) + Euler(lean).to_matrix() @ (Vector((0, 0, 1.1)) + Euler(hd).to_matrix() @ Vector((0.5, 0, 0.13)))
        phl = mth + Vector((0.12, 0.42, -0.2))
        put(ph, phl, (0.5, 0.5, 0.5))
        P(B, seat, 0, hip=hp, lean=lean, feet=((0.8, 0.3, 0.16), (0.72, -0.34, 0.16)), hands=(tuple(phl + Vector((-0.02, 0.1, -0.22))), tuple(mth + Vector((0.0, -0.42, -0.2)))), head=hd,
          lid=lerp(0.18, 0.75, k), brow=0.5 * k - 0.2, browup=0.3 + 0.4 * pre, eye=1.04, look=(0.35 * (1 - k), -0.05), mouth=(lerp(1.0, 0.55, k), lerp(0.2, 1.0, k)) if k or pre else (talk(t, 0.8) if t < 0.9 else (1.1, 0.18)))
        hand_q(B, 0, (0.2, -0.35, 1), (0.1, -1, 0))
        hand_q(B, 1, (0.45, 0.5, 1), (0, 1, 0))
        fr = max((ease(t, a_, a_ + 0.06) * (1 - ease(t, a_ + 0.18, b_ + 0.05))) for a_, b_ in HK)
        put(c, (-1.1, -1.25, 1.98 + 0.62 * fr), (0, 0, 0.12 + 0.25 * math.sin(t * 60) * fr), (1, 1 - 0.12 * fr, 1 + 0.25 * fr))
        for i, o in enumerate(lines):
            an = (i - 2.5) * 0.42
            r0 = 0.72 + 0.2 * k
            w_ = seat + mth + Vector((-0.4, math.sin(an) * r0, 0.36 + math.cos(an) * r0))
            put(o, w_ if k > 0.1 else HIDE, (math.pi / 2 - an, 0, 0), k)
        z = back(t, TELL, TELL + 0.4, 0.9)
        z2 = ease(t, 3.05, 3.2)
        cam(vlerp(vlerp((3.4, 0.05, 2.55), (10.4, -0.4, 3.5), z), (6.4, -0.2, 2.8), z2), vlerp(vlerp((-0.4, 0.05, 2.35), (0, 0.0, 2.05), z), (-0.3, -0.1, 2.05), z2), lerp(48, 46, z), 0.4, (0.0, 0, 2.3))
    return pose


# ---------------------------------------------------------------- 4. "looking for a parking spot"
def mess():
    bedroom((0.2, 0.52, 0.85))
    soft_room()
    window(-2.35, 4.0)
    clock(1.95, 4.35, 12, 25)
    g = bed(checks("duv", (0.85, 0.06, 0.08), (0.93, 0.9, 0.84), 0.3, sheen=0.4), knees=0.0)
    g.location, g.rotation_euler = (-1.25, 0.2, 0), (0, 0, math.pi / 2)


def shot_search():
    mess()
    B, ph = friend(), phone()

    def pose(t):
        q = math.sin(t * 4.6)
        hp, lean, hd = (0, 0, 1.24), (0.05 * q, 0.1, 0.12 * q), (0, 0.06, 0.62 * q)
        L = Vector((1.4, 0, 0))
        he = at_ear(B, ph, hp, lean, hd)
        M = Euler(lean).to_matrix()
        br = Vector(hp) + M @ (Vector((0, 0, 1.1)) + Euler(hd).to_matrix() @ Vector((0.56, -0.4, 0.84)))
        P(B, L, 0, hip=hp, lean=lean, hands=(he, tuple(br)), arm=1.28, head=hd, lid=0.34, brow=0.45, browup=0.0, look=(0.45 * q, 0), mouth=talk(t, 0.9) if 0.5 < t < 1.6 else (0.9, 0.2))
        hand_q(B, 0, M @ Euler(hd).to_matrix() @ Vector((0.22, -0.06, 1)), M @ Euler(hd).to_matrix() @ Vector((0, -1, 0)))
        hand_q(B, 1, M @ Euler(hd).to_matrix() @ Vector((0.1, 1, 0.05)), (0.25, 0, -1))
        cam((5.4, 0.05, 3.0), (1.4, 0.02, 2.82), 52, 0.3, (1.9, 0, 2.7))
    return pose


def streak(size, m):
    g = track(empty("st"))
    sphere("ln", (0, 0, 0), size, m, g, 12, 8)
    return g


def shoe(m, parent=None):
    g = track(empty("shoe", (0, 0, 0), parent))
    sphere("s", (0.1, 0, 0.1), (0.3, 0.14, 0.12), m, g)
    lathe("sc", [(0.13, 0.08), (0.14, 0.26), (0.11, 0.26), (0.1, 0.1)], m, g, 24).location = (-0.06, 0, 0)
    box("so", (0.08, 0, 0.0), (0.6, 0.27, 0.06), S.WHITE, g, 0.025)
    for i in range(3):
        box("la", (0.1 + i * 0.06, 0, 0.215 - i * 0.012), (0.025, 0.16, 0.02), S.WHITE, g, 0.006)
    return g


def shot_shoe():
    mess()
    B = friend()
    card = mat("card", (0.55, 0.33, 0.15), 0.8)
    bx = track(empty("box"))
    for s in (1, -1):
        box("b1", (0, s * 0.95, 0.5), (1.3, 0.06, 1.0), card, bx, 0.01)
        box("b2", (s * 0.65, 0, 0.5), (0.06, 1.9, 1.0), card, bx, 0.01)
        f = box("fl", (0, s * 1.17, 0.88), (1.3, 0.5, 0.05), card, bx, 0.01)
        f.rotation_euler = (s * -0.6, 0, 0)
    box("b0", (0, 0, 0.05), (1.3, 1.9, 0.06), card, bx, 0.01)
    r = random.Random(11)
    cols = [mat(f"c{i}", c, 0.5, coat=0.2, sheen=0.2) for i, c in enumerate(((0.85, 0.05, 0.06), (0.03, 0.3, 0.8), (0.95, 0.9, 0.85), (0.02, 0.45, 0.3), (0.5, 0.08, 0.5), (0.9, 0.35, 0.02)))]
    th = []
    for i in range(16):
        g = shoe(cols[i % 6]) if i % 3 == 0 else track(empty("thing"))
        if i % 3 == 1:
            sphere("ball", (0, 0, 0), 0.24, cols[(i + 1) % 6], g)
        elif i % 3 == 2:  # a sock
            tube("sock", [(0, 0, 0.36), (0, 0, 0.05), (0.08, 0, -0.08), (0.3, 0, -0.1)], 0.1, cols[(i + 2) % 6], g)
        th.append((g, i * 0.062 - 0.25, Vector((r.uniform(-1.4, 2.4), r.uniform(-2.3, 2.3), r.uniform(7.5, 9.8))), Vector((r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-9, 9)))))
    win = shoe(cols[0])
    spk = mat("spk", (1, 0.85, 0.3), 0.3, emit=3)
    sparks = [streak((0.03, 0.03, 0.17), spk) for _ in range(9)]
    UPT = 0.98

    def pose(t):
        up = back(t, UPT, UPT + 0.28, 1.6)
        k = cl(up, 0, 1.2)
        dig = t * 21
        L = Vector((-0.35, 0, 0))
        hp = (0, 0, 1.24 + 0.05 * bump(t, UPT, UPT + 0.3))
        dh = lambda s: Vector((0.95, s * 0.35, 1.05 + 0.32 * math.sin(dig + s * 1.57)))
        hold = Vector((0.4, -0.62, 3.15 + 0.03 * math.sin(t * 20)))
        P(B, L, 0, hip=hp, lean=(0.06 * math.sin(dig) * (1 - k), lerp(0.95, -0.08, k), 0), hands=(tuple(dh(1).lerp(Vector((0.35, 0.75, 1.5)), min(1, k))), tuple(dh(-1).lerp(hold, min(1, k)))), arm=1.18,
          head=(0, lerp(0.1, -0.12, k), lerp(0.25 * math.sin(dig * 0.5), -0.25, min(1, k))), lid=lerp(0.3, 0.02, min(1, k)), eye=1.05 + 0.15 * min(1, k), brow=-0.6, browup=0.9, look=(-0.3 * min(1, k), 0.3 * min(1, k)), mouth=(1.35, 0.95) if k > 0.5 else (0.8, 0.3))
        hand_q(B, 1, (0.1, 0.1, 1), (1, 0, 0)) if k > 0.5 else None
        put(win, L + hold + Vector((0.12, 0.05, 0.22)) if k > 0.35 else HIDE, (0, -0.35, 0.5 + 0.15 * math.sin(t * 9)), 1.35)
        c0 = L + hold + Vector((0.1, 0, 0.35))
        for i, o in enumerate(sparks):
            an = i * 2 * math.pi / 9
            q = cl((t - UPT - 0.18) / 0.35)
            put(o, c0 + Vector((-0.2, math.sin(an), math.cos(an))) * (0.45 + 0.4 * q) if 0 < q < 1 else HIDE, (-an, 0, 0), 1 - q)
        for g, t0, v, w in th:
            q = t - t0
            p = Vector((0.55, 0, 0.8)) + v * q + Vector((0, 0, -9.5)) * q * q
            if q < 0:
                p = Vector(HIDE)
            elif p.z < 0.16 and q > 0.2:
                qe = (v.z + math.sqrt(v.z ** 2 + 4 * 9.5 * 0.64)) / 19
                p = Vector((0.55, 0, 0)) + v * qe
                p.z = 0.16
                q = qe
            put(g, p, w * q)
        put(bx, (0.62, 0, 0), (0.02 * math.sin(dig) * (1 - min(1, k)), 0, 0.03 * math.sin(dig * 0.5) * (1 - min(1, k))))
        z = ease(t, UPT, UPT + 0.35)
        cam(vlerp((10.6, -0.3, 3.7), (9.4, -0.3, 3.3), z), vlerp((0, 0, 1.95), (0, -0.05, 2.35), z), 46, 0.4, (0.2, 0, 2.2))
    return pose


# ---------------------------------------------------------------- the café by the sea
def sky(low, high, k):
    w = bpy.data.worlds.new("sky")
    S.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc, sp, rp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sp.inputs[0])
    L.new(sp.outputs[2], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (*low, 1), 0.45, (*high, 1)
    L.new(rp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = k


def cafe(sunset=False):
    if sunset:
        sky((1.0, 0.36, 0.1), (0.16, 0.1, 0.42), 0.75)
        area("key", (7, -6, 5), (0, 0, 1.8), 620, 3, (1, 0.72, 0.5))
        area("rim", (-6, 4, 5), (0, 0, 2), 900, 2.5, (1, 0.45, 0.15))
        sphere("sun", (-60, 11, 7.5), 4.2, mat("sunm", (1, 0.62, 0.15), 0.5, emit=4.5))
    else:
        S.world()
        S.sun()
    sea = mat("seaw", (0.02, 0.25, 0.42) if not sunset else (0.12, 0.12, 0.25), 0.18, coat=0.4)
    nt = sea.node_tree
    no, bp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
    no.inputs["Scale"].default_value, bp.inputs["Strength"].default_value = 60, 0.35
    nt.links.new(no.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], S.bsdf(sea).inputs["Normal"])
    box("sea", (-90, 0, -2.2), (172, 260, 0.2), sea, None, 0.01)
    hill = mat("hill", (0.16, 0.3, 0.45) if not sunset else (0.2, 0.1, 0.22), 0.95)
    for y, w_, h_ in ((-20, 13, 10), (-7, 12, 8.6), (-36, 18, 5)):  # Boukornine, the two horns
        lathe("mt", [(w_, 0), (w_ * 0.62, h_ * 0.3), (w_ * 0.3, h_ * 0.72), (w_ * 0.1, h_ * 0.97), (0, h_)], hill, None, 40).location = (-95, y, -2.2)
    box("terr", (2.5, 0, -0.1), (10, 14, 0.2), checks("terrm", (0.86, 0.8, 0.7), (0.7, 0.42, 0.25), 0.8, "xy", (0.6, 0.55, 0.48)), None, 0.01)
    box("rail", (-2.3, 0, 1.5), (0.4, 14, 0.18), WALL, None, 0.04)
    box("railb", (-2.3, 0, 0.12), (0.4, 14, 0.24), WALL, None, 0.03)
    for i in range(-12, 13):
        lathe("bal", [(0.1, 0.2), (0.17, 0.5), (0.09, 0.95), (0.13, 1.2), (0.13, 1.45)], WALL, None, 20).location = (-2.3, i * 0.52, 0)
    for s, y in ((1, 3.3), (-1, -3.3)):
        box("post", (-2.0, y, 2.6), (0.3, 0.3, 5.2), SEAB, None, 0.03)
    st = checks("awnm", (0.02, 0.2, 0.72), (0.95, 0.95, 0.93), 0.5, "y")
    grid("awn", lambda u, v: (-2.4 + 3.4 * u, -4 + 8 * v, 5.85 - 0.75 * u), 8, 60, st)
    can = grid("val", lambda u, v: (1.0 + 0.03 * math.sin(v * 60), -4 + 8 * v, 5.1 - u * (0.42 + 0.16 * abs(math.sin(math.pi * 16 * v)))), 6, 320, st)
    can.modifiers.new("s", "SOLIDIFY").thickness = 0.04
    clay = mat("clay", (0.65, 0.22, 0.08), 0.8)
    r = random.Random(5)
    lf = mat("leafg", (0.05, 0.3, 0.04), 0.6)
    p = lathe("pot", [(0, 0), (0.3, 0), (0.42, 0.6), (0.46, 0.6), (0.46, 0.72), (0, 0.6)], clay, None, 32)
    p.location = (-1.5, 2.3, 0)
    for i in range(110):
        c = Vector((-1.5 + r.gauss(0, 0.3), 2.3 + r.gauss(0, 0.38), 1.25 + r.gauss(0, 0.36)))
        sphere("lv", c, (0.13, 0.1, 0.04), PINK if i % 3 else lf, None, 8, 6).rotation_euler = (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3))


def table(loc, r=0.8, h=1.35):
    g = empty("table", loc)
    lathe("tt", [(0, h - 0.06), (r, h - 0.06), (r + 0.03, h - 0.03), (r, h), (0, h)], SEAB, g, 48)
    lathe("tl", [(0.4, 0), (0.42, 0.05), (0.06, 0.1), (0.055, h - 0.06)], METAL, g, 32)
    return g


def bchair(loc, yaw):
    g = empty("ch", loc)
    g.rotation_euler = (0, 0, yaw)
    box("se", (0, 0, 0.85), (0.8, 0.8, 0.08), SEAB, g, 0.03)
    for i in range(3):
        box("ba", (-0.38, 0, 1.25 + i * 0.25), (0.05, 0.8, 0.13), SEAB, g, 0.02)
    for s in (1, -1):
        box("po", (-0.38, s * 0.36, 0.95), (0.07, 0.07, 1.9), SEAB, g, 0.015)
        box("lg", (0.35, s * 0.36, 0.42), (0.07, 0.07, 0.84), SEAB, g, 0.015)
    return g


def coffee(parent=None):
    g = track(empty("cup", (0, 0, 0), parent))
    lathe("sau", [(0, 0), (0.12, 0), (0.24, 0.05), (0.23, 0.06), (0.1, 0.025), (0, 0.025)], S.WHITE, g, 32)
    lathe("cu", [(0, 0.03), (0.09, 0.03), (0.15, 0.24), (0.135, 0.24), (0.12, 0.2), (0, 0.2)], S.WHITE, g, 32)
    lathe("cof", [(0, 0.205), (0.125, 0.205)], mat("cofm", (0.09, 0.035, 0.012), 0.15, coat=0.6), g, 32)
    tube("han", [(0, 0.13, 0.19), (0, 0.23, 0.17), (0, 0.2, 0.09), (0, 0.11, 0.08)], 0.018, S.WHITE, g)
    return g


def shot_poster():
    """still for the fake background (cafe.png)"""
    cafe()
    table((-0.9, -1.7, 0))
    bchair((-1.2, -0.75, 0), -1.2)

    def pose(t):
        cam((8.5, 0, 3.0), (0, 0, 3.0), 42, 8, (-1, 0, 2.5))
    return pose


# ---------------------------------------------------------------- 5. and you
def green_bed(parent=None, knees=0.1, pulled=0.0):
    return bed(checks("duvg", (0.03, 0.36, 0.2), (0.85, 0.82, 0.6), 0.3, sheen=0.4), mat("woodd", (0.2, 0.08, 0.04), 0.45, coat=0.3), parent, knees, pulled=pulled)


def shot_wait():
    bedroom((0.82, 0.42, 0.34))
    soft_room(1.0)
    window(-2.75, 3.7, 1.3, 1.9)
    lamp = empty("lamp", (-1.7, 2.25, 0))
    box("ns", (0, 0, 0.6), (0.9, 0.9, 1.2), WOOD, lamp, 0.04)
    lathe("lb", [(0.18, 1.2), (0.05, 1.3), (0.04, 1.75)], S.GOLD, lamp, 24)
    lathe("ls", [(0.4, 1.65), (0.25, 2.2)], mat("shade", (1, 0.8, 0.45), 0.6, emit=1.0), lamp, 32)
    green_bed(None, 0.0, 0.3)
    A, ph = creditor(), phone()
    arm_ = A["arms"][1][1]
    lathe("band", [(0.088, 0.36), (0.1, 0.37), (0.1, 0.43), (0.088, 0.44)], CASE, arm_, 32)
    for q in range(2):  # the dial, on the back of the wrist
        d_ = lathe("dial", [(0, 0), (0.085 - 0.018 * q, 0), (0.085 - 0.018 * q, 0.03 + 0.006 * q), (0, 0.03 + 0.006 * q)], S.WHITE if q else S.GOLD, arm_, 32)
        d_.location, d_.rotation_euler = (-0.09, 0, 0.4), (0, -math.pi / 2, 0)
    im = track(empty("poster"))
    pw, phh = 3.0, 3.9
    pic = grid("pic", lambda u, v: (0.04 * math.sin(u * 9) * (1 - u), (v - 0.5) * pw, -phh * u), 30, 12, K.picture("cafe"), im)
    uv = pic.data.uv_layers.new()
    for l in pic.data.loops:
        q = pic.data.vertices[l.vertex_index].co
        uv.data[l.index].uv = (q.y / pw + 0.5, 1 + q.z / phh)
    S.bsdf(pic.data.materials[0]).inputs["Emission Strength"].default_value = 0
    rod = tube("rodp", [(0, -pw / 2 - 0.1, 0), (0, 0, 0.0), (0, pw / 2 + 0.1, 0)], 0.045, WOOD, im)
    for s in (1, -1):
        box("tape", (0.05, s * (pw / 2 - 0.1), 0.0), (0.02, 0.42, 0.16), mat("tape", (0.9, 0.82, 0.5), 0.5), im, 0.004).rotation_euler = (s * 0.5, 0, 0)
    tr = empty("tray", (0.36, 0, TOP + 0.62))
    box("tt", (0, 0, 0), (0.8, 1.9, 0.07), SEAB, tr, 0.03)
    for s in (1, -1):
        box("tl", (0, s * 0.88, -0.28), (0.6, 0.06, 0.52), WOOD, tr, 0.02)
    cup = coffee()
    REV, FALL = 3.62, 4.72

    def pose(t):
        rev = ease(t, REV, REV + 0.5)
        fall = cl((t - FALL) / 0.42) ** 2
        see = ease(t, FALL + 0.1, FALL + 0.28)
        L = SEAT + Vector((0.32, 0, 0))
        hp, tap = (0, 0, 1.02), abs(math.sin(t * 9)) if t < 3.3 else 0
        lean = (0, 0.06, 0)
        w1 = ease(t, 0.75, 1.0) * (1 - ease(t, 1.7, 1.95))  # looks at the watch
        huff = bump(t, 2.3, 3.0)
        hd = (0, 0.04 - 0.1 * huff + 0.18 * w1, 0.3 * math.sin(t * 1.7) * (1 - w1) * (1 - rev) - 0.3 * w1 - 0.0)
        he = at_ear(A, ph, hp, lean, hd)
        rest = Vector((0.78, -0.42, 1.55 + 0.07 * tap))
        watch = Vector((0.6, -0.12, 1.98))
        hr = rest.lerp(watch, w1)
        P(A, L, 0, hip=hp, lean=lean, feet=BIN["feet"], toes=BIN["toes"], hands=(he, tuple(hr)), head=hd, lid=lerp(0.42, 0.0, see), brow=lerp(0.9, -0.5, see), browup=lerp(0, 1, see), eye=1 + 0.25 * see,
          look=(lerp(-0.1 * w1, 0.0, see), -0.25 * w1 + 0.0 * see), mouth=(0.7, 0.55) if huff > 0.4 else ((1.0, 0.14) if see < 0.5 else (0.5, 0.2)))
        hand_q(A, 0, (0.22, -0.06, 1), (0, -1, 0))
        hand_q(A, 1, Vector((1, 0.35, -0.05 + 0.3 * tap)).lerp(Vector((0.1, 1, 0.1)), w1), Vector((0, 0.1, -1)).lerp(Vector((-0.6, 0, -1)), w1))
        put(cup, (0.4, 0.5, TOP + 0.66))
        put(im, (-1.16 - 0.35 * fall, 0.05 + 0.5 * fall, 4.95 - 4.6 * fall), (0.45 * fall, -0.01, 0))
        c = L.z + 1.02
        cam(vlerp((4.0, 0.05, c + 1.75), (11.2, -0.4, 4.6), rev), vlerp((-0.3, 0.05, c + 1.56), (0, 0.05, 2.25), rev), lerp(53, 54, rev), 0.4 if t < 3.6 else 0.6, L + Vector((0.4, 0, 2.5)))
    return pose


# ---------------------------------------------------------------- 6. the waiter
def shot_waiter():
    cafe(True)
    W = man(SKINA, mat("vest", (0.03, 0.045, 0.1), 0.7, sheen=0.3), DARK, "grey", "mous", belly=0.18, short_sleeves=False)
    hair = mat("oldw", (0.82, 0.8, 0.77), 0.7, sheen=0.4)
    beard = track(empty("bd", (0.2, 0, 0.12), W["head"]))
    for k in range(11):  # long strands down to the belt
        y = (k - 5) / 5
        q = 1 - abs(y) ** 1.6
        tube("str", [(0.1, y * 0.36, 0.1), (0.24 + 0.1 * q, y * 0.36, -0.2), (0.26 + 0.12 * q, y * 0.27, -0.55 - 0.1 * q), (0.24 + 0.12 * q, y * 0.12 + 0.03 * (-1) ** k, -0.75 - 0.75 * q)], 0.1, hair, beard, [0.9, 1.1, 0.85, 0.15])
    put(W["mouth"], (0.5, 0, 0.13))
    ap = grid("apron", lambda u, v: (0.5 + 0.13 * math.cos((v - 0.5) * 2.4) + 0.02 * math.sin(v * 14), (v - 0.5) * 1.05, 0.1 - 1.0 * u), 12, 24, mat("apr", (0.35, 0.02, 0.05), 0.7, sheen=0.3), W["hip"])
    for s in (1, -1):
        sphere("bow", (0.3, s * 0.1, 0.97), (0.05, 0.1, 0.07), RED, W["hip"], 16, 10)
    tray = track(empty("tray"))
    lathe("tr", [(0, 0), (0.62, 0), (0.68, 0.07), (0.65, 0.07), (0.6, 0.025), (0, 0.025)], METAL, tray, 48)
    cups = [coffee(tray), coffee(tray)]
    put(cups[0], (0.12, 0.27, 0.03))
    put(cups[1], (0.12, -0.27, 0.03))
    web = mat("web", (0.95, 0.95, 1.0), 0.6, emit=0.25)

    def cobweb(c, u, v, r, par, n=7):
        """fan of threads from corner c between directions u and v"""
        c, u, v = Vector(c), Vector(u).normalized(), Vector(v).normalized()
        ds = [(u * math.cos(q * math.pi / 2 / (n - 1)) + v * math.sin(q * math.pi / 2 / (n - 1))) for q in range(n)]
        for d_ in ds:
            tube("wb", [c, c + d_ * r * 0.5, c + d_ * r], 0.007, web, par)
        for k in (0.3, 0.52, 0.74, 0.95):
            for d1, d2 in zip(ds, ds[1:]):
                a_, b2 = c + d1 * r * k, c + d2 * r * k
                tube("wb", [a_, (a_ + b2) / 2 - (d1 + d2) * 0.03 * r, b2], 0.006, web, par)
    cobweb((0.05, 0.28, 0.03), (0, 1, 0), (0, 0, -1), 0.45, tray)
    cobweb((0.05, 0.02, 0.03), (0, 1, 0), (0, 0, 1), 0.26, tray, 5)
    cobweb((0.05, -0.62, 0.02), (0, 1, 0), (0, 0, -1), 0.75, tray)
    cobweb((0.02, 0.42, 1.1), (0, 1, -0.25), (0, 0.25, 1), 0.62, W["hip"])
    nest = track(empty("nest", (-0.06, 0, 0.98), W["head"]))
    r = random.Random(2)
    tw = mat("twig", (0.28, 0.15, 0.06), 0.85)
    for i in range(46):
        an = r.uniform(0, 6.28)
        rr, h = r.uniform(0.24, 0.36), r.uniform(-0.05, 0.13)
        p = Vector((rr * math.cos(an), rr * math.sin(an), h))
        d_ = Vector((-math.sin(an), math.cos(an), r.uniform(-0.25, 0.25))) * 0.2
        tube("tw", [p - d_, p + Vector((0.03 * math.cos(an), 0.03 * math.sin(an), 0)), p + d_], 0.017, tw, nest)
    bird = track(empty("bird", (0, 0, 0.12), nest))
    bl = mat("birdm", (0.1, 0.45, 0.9), 0.6, sheen=0.4)
    sphere("b1", (0, 0, 0.08), (0.2, 0.17, 0.17), bl, bird)
    sphere("b2", (0.08, 0, 0.29), 0.14, bl, bird)
    lathe("b3", [(0.045, 0), (0, 0.12)], S.YELLOW, bird, 14).rotation_euler = (0, math.pi / 2, 0)
    bird.children[-1].location = (0.2, 0, 0.29)
    for s in (1, -1):
        sphere("b4", (0.185, s * 0.06, 0.33), (0.025, 0.03, 0.035), S.PUPIL, bird, 12, 8)
    table((-0.6, 1.75, 0), 0.65)
    bchair((-1.35, 1.75, 0), 0)
    bchair((-0.6, 2.75, 0), -1.57)
    dust = [(track(sphere("du", HIDE, 0.025, hair, None, 8, 6)), random.Random(i)) for i in range(26)]
    dd = [(o, q.uniform(-0.6, 0.6), q.uniform(0, 1), q.uniform(-0.2, 0.3)) for o, q in dust]

    def pose(t):
        sigh = bump(t, 1.55, 2.5)
        br = 0.012 * math.sin(t * 3)
        bk = bump(t, 0.62, 0.78)
        hr = Vector((0.55, -0.78, 1.98 + br + 0.02 * math.sin(t * 17)))
        L = Vector((0.4, 0, 0))
        P(W, L, 0, hip=(0, 0, 1.24 + br + 0.04 * sigh), hands=((0.3, 0.5, 1.2), tuple(hr)), head=(0, 0.02 + 0.12 * sigh, -0.12 + 0.5 * ease(t, 0.95, 1.25) * (1 - ease(t, 1.45, 1.7))), lid=max(0.56, bk), brow=-0.7, browup=0.15, look=(0.3 * ease(t, 0.9, 1.1) * (1 - ease(t, 1.4, 1.6)), 0), mouth=(0.7, 0.12 + 0.5 * sigh))
        hand_q(W, 1, (0.5, 0, 0.6), (-0.2, 0, 1))
        put(tray, L + hr + Vector((0.12, 0, 0.19)), (0.02 * math.sin(t * 17), 0, 0))
        put(beard, rot=(0.05 * math.sin(t * 2.4), 0.05, 0))
        put(bird, (0, 0, 0.12 + 0.1 * bump(t % 0.9, 0, 0.18)), (0, 0, 0.7 * math.sin(t * 2.7)))
        for o, y, p0, x in dd:
            q = (t - 1.9 - p0 * 0.4)
            put(o, L + Vector((0.45 + x, y, 2.05 - 1.4 * q * q + 0.0)) if 0 < q < 0.9 else HIDE)
        z = ease(t, 0, 3.0)
        cam(vlerp((11.4, -0.5, 2.7), (8.8, -0.35, 2.75), z), vlerp((0, 0.12, 2.35), (0, 0.02, 2.5), z), 45, 0.4, (0.8, 0, 2.6))
    return pose


# ---------------------------------------------------------------- 7. both of you
def shot_both():
    FL = 4.1
    ambient((0.62, 0.74, 1.0), 0.32)
    wa, wb = mat("wa", (0.2, 0.52, 0.85), 0.85), mat("wb", (0.82, 0.42, 0.34), 0.85)
    fl = mat("floorb", (0.42, 0.24, 0.13), 0.55)
    H = {}
    for i, (z0, m) in enumerate(((0, wb), (FL, wa))):
        box("bw", (-2.6, 0, z0 + 2.05), (0.3, 7, 4.1), m, None, 0.01)
        for s in (1, -1):
            box("sw", (0.4, s * 2.25, z0 + 2.05), (6.0, 0.3, 4.1), m, None, 0.01)
        box("fw", (0.4, 0, z0 - 0.17), (6.0, 7, 0.34), fl if i == 0 else WALL, None, 0.02)
        if i:
            box("fw2", (0.35, 0, z0 + 0.01), (5.9, 4.3, 0.03), fl, None, 0.005)
        g = empty("lv", (0, 0, z0))
        area("k", (3.2, -1.6, z0 + 3.7), (-0.6, 0, z0 + 1.4), 210, 1.6, (1, 0.92, 0.8))
        area("f", (8, 2, z0 + 2.5), (-0.6, 0, z0 + 1.4), 170, 3, (0.8, 0.88, 1))
        (green_bed(g, 0.08) if i == 0 else bed(checks("duv", (0.85, 0.06, 0.08), (0.93, 0.9, 0.84), 0.3, sheen=0.4), WOOD, g, 0.08))
        o = creditor() if i == 0 else friend()
        o["root"].parent = track(empty("h", (0, 0, z0)))
        H[i] = (o, phone())
    box("roof", (0.4, 0, FL * 2 - 0.15), (6, 7, 0.34), WALL, None, 0.02)
    for s in (1, -1):
        box("edge", (3.45, s * 2.85, FL), (0.2, 1.4, FL * 2 + 0.6), WALL, None, 0.02)

    def pose(t):
        for i, (o, ph) in H.items():
            d = 0.05 * i
            sh = ease(t, 0.12 + d, 0.22 + d)
            off = ease(t, 1.12 + d, 1.25 + d)
            fl_ = ease(t, 1.32 + d, 1.55 + d)
            bou = 0.1 * bump(t, 1.52 + d, 1.75 + d)
            tk = 0.17 < t < 1.05
            lean = (0.1 * fl_ * (1 if i else -1), 0.12 * sh - 0.12 * off - 0.06 * fl_ + 0.4 * bou, 0)
            hp, hd = (0, 0, 1.02), (0.12 * math.sin(t * 9 + i) * (1 - off) + (0.42 * fl_ + 1.2 * bou) * (1 if i else -1), -0.1 * sh * (1 - off) + (0.1 + 0.05 * math.sin((t - 1.6) * 5.5 + i * 1.5)) * fl_, 0)
            he = at_ear(o, ph, hp, lean, hd)
            sn = 0.5 + 0.5 * math.sin((t - 1.6) * 5.5 + i * 1.5)
            wv = Vector((0.75, -0.62, 1.6)).lerp(Vector((0.62, -0.75, 2.35 + 0.12 * math.sin(t * 18))), sh * (1 - off)).lerp(Vector((0.3, -0.62, 1.42)), fl_)
            ear = Vector(he).lerp(Vector((0.3, 0.62, 1.42)), fl_)
            if fl_ > 0.02:
                put(ph, Vector(ph.location).lerp(Vector((0.34, 0.66, 1.56)), fl_), (1.4 * fl_, 0.28, 0))
            P(o, SEAT, 0, hip=hp, lean=lean, feet=BIN["feet"], toes=BIN["toes"], hands=(tuple(ear), tuple(wv)), head=hd, lid=lerp(0.04, 0.98, ease(t, 1.22 + d, 1.4 + d)), eye=1.12, brow=-0.5, browup=0.8 - 0.6 * fl_,
              mouth=(1.25, 0.35 + 0.9 * abs(math.sin(t * 12))) if tk else ((1.3, 0.25) if fl_ < 0.5 else (0.75, 0.3 + 0.6 * sn)))
            if fl_ < 0.3:
                ear_hand(o)
                hand_q(o, 1, (0.1, 0, 1), (1, 0, 0))
        z = back(t, 0, 0.2, 0.5)
        cam(vlerp((16.5, 0, 4.6), (17.6, 0, 4.6), z), (0, 0, FL - 0.15), 68, 0.8, (-0.5, 0, 3))
    return pose


# ---------------------------------------------------------------- run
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
r.use_motion_blur = K.shot != "poster"
r.motion_blur_shutter = 0.4
if K.shot == "poster":
    r.resolution_y = 1404
S.scene.cycles.adaptive_threshold = 0.05
os.makedirs(K.OUTDIR, exist_ok=True)
for f in range(F0, F1 + 1, STEP):
    S.scene.frame_set(f)
    r.filepath = os.path.join(K.OUTDIR, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, flush=True)
