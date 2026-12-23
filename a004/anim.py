"""a004 "PLEASE DON'T SCROLL". Renders frames f0..f1 (all inside ONE shot).
usage: blender -b --factory-startup -P anim.py -- anim <outdir> <scale%> <samples> <f0> <f1> [step]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from sets import *
from face import remake, say, fine_eyes
FPS = 24
SHOTS = [("beg", 0, 2.0), ("fall", 2.0, 3.75), ("last", 3.75, 5.5), ("family", 5.5, 8.75), ("slip", 8.75, 10.5), ("drop", 10.5, 12.25), ("bored", 12.25, 17.0), ("factory", 17.0, 20.25), ("again", 20.25, 22.25)]
a = S.args
OUTDIR, F0, F1 = a[1], int(a[4]), int(a[5])
STEP = int(a[6]) if len(a) > 6 else 1
shot, T0, T1 = next(s for s in SHOTS if s[1] <= F0 / FPS + 1e-6 < s[2])
MOUTH = json.load(open(os.path.join(HERE, "mouth.json")))
HIPZ = -0.4 - 0.8 - (UP + LO) * ARM * 0.985
SCARED = dict(brow=-0.95, browup=0.7, lid=0.0, eye=1.08)
TERROR = dict(brow=-0.85, browup=0.95, lid=0.0, eye=1.14)
BORED = dict(brow=0.1, browup=0.0, lid=0.34, eye=1.0)


def lips(H, t, base, low=0.35):
    """t = time in the reel; base = shape when silent"""
    m = MOUTH[max(0, min(len(MOUTH) - 1, int(round(t * FPS))))]
    if not m:
        return say(H, **{base: 1})
    k = max(0.25, m[1])
    d = {m[0]: k}
    d[base] = d.get(base, 0) + (1 - k) * (low if base != "flat" else 1)
    say(H, **d)


def guy(**eyes):
    H, G = office_guy(), [grip(1), grip(-1)]
    remake(H, "B")
    fine_eyes(H, **eyes)
    return H, G


def hold(H, G, sway=0.0, kick=0.0, L=None, R=None, drop=0.0, fing=(0, 0, 0, 0), twist=0.0, tuck=0.0, **kw):
    """hanging; L / R = where a free hand is (None = on the rail); drop = lower than the rail (m)"""
    hp = Vector((-0.1 + 0.1 * sway, 0.25 * sway - (0.2 if L else 0) + (0.2 if R else 0), HIPZ - drop))
    hands = []
    for (g, fs), s, free in zip(G, (1, -1), (L, R)):
        p = Vector((0, s * 0.62, 0))
        put(g, p if free is None else HIDE)
        hands.append(p + Vector((-0.1, 0, -0.34)) if free is None else Vector(free))
        for e, q in zip(fs, fing if s < 0 else (0,) * 4):
            put(e, None, (0, -1.15 * q, 0))
    c = math.cos
    feet = (hp + Vector((0.05 + 0.32 * kick, 0.17, -1.2 + 0.16 * abs(kick) + tuck)), hp + Vector((-0.02 - 0.32 * kick, -0.17, -1.2 + 0.1 * abs(kick) + tuck)))
    P(H, (0, 0, 0), 0.0, hp, (0.06 * sway + (0.1 if L else 0), 0.04 * kick, twist), hands, feet, arm=ARM, toes=(0.75, 0.75), **kw)
    for (_, _, hd, _), free in zip(H["arms"], (L, R)):
        put(hd, None, None, 0 if free is None else 1.15)
    put(H["badge"], None, (0.25 * sway, 0.1 * kick, 0))


LAMPS, SCR = [], []


def lights(k=1.0):
    for l, t, e, z, c, sh in (((4.2, -2.6, 2.6), (0, 0, -0.8), 520, 1.5, (1, 0.88, 0.76), False), ((-2.6, 2.6, 0.6), (0, 0, -0.9), 520, 1.4, (0.25, 0.5, 1), True),
                              ((-2.4, -2.8, -0.6), (0, 0, -1.2), 420, 1.4, (1, 0.16, 0.45), True), ((1.6, 1.2, -6.5), (0, 0, -1), 150, 2.5, (0.2, 0.35, 1), False)):
        LAMPS.append((lamp(l, t, e * k, z, c, sh).data, e * k))


def wallscreen(live=False, parent=None, dead=False):
    """the 'abyss' is only an LED wall one metre behind him"""
    r = random.Random(9)
    C = [((0.03, 0.22, 1), 0.7), ((1, 0.05, 0.25), 0.6), ((0.3, 0.08, 1), 0.6), ((0.02, 0.5, 0.6), 0.4)] + [((0.02, 0.06, 0.2), 0.4)] * 6
    box("wallb", (-1.3, 0, -2.4), (0.1, 3.9, 5.3), mat("wallb", (0.16, 0.17, 0.19), 0.6), parent, 0.02)
    ms = []
    for i, (c, e) in enumerate(C):
        m = mat("off%d" % i, (0.03, 0.03, 0.035), 0.5) if dead else mat("led%d" % i, c, 0.5, emit=e)
        ms.append(m)
        SCR.append((S.bsdf(m).inputs["Emission Strength"], e, S.bsdf(m).inputs["Base Color"], (*c, 1)))
    for i in range(7):
        for j in range(8):
            k = r.randrange(len(C))
            box("led", (-1.23, (i - 3) * 0.54, -0.1 - j * 0.65), (0.03, 0.44, 0.55), ms[k], parent, 0.01)
    if live:
        for s, _, b, _ in SCR:
            DATA.extend([(s, "default_value"), (b, "default_value")])


def power(on, work=None):
    """on(i) = 0..1 for LED group i; the drama lamps follow, the flat work light does the opposite"""
    for i, (s, e, b, c) in enumerate(SCR):
        q = on(i)
        s.default_value = e * q
        b.default_value = [lerp(g, v, q) for g, v in zip((0.03, 0.03, 0.035, 1), c)]
    for i, (d, e) in enumerate(LAMPS):
        d.energy = max(0.0, e * lerp(0.12, 1, on(i)))
    if work:
        for d, e in work:
            d.energy = e * (1 - on(1))


def walkie():
    g = track(empty("walkie"))
    box("wb", (0, 0, 0), (0.1, 0.17, 0.34), mat("wbk", (0.02, 0.021, 0.025), 0.45, coat=0.3), g, 0.025)
    tube("ant", [(0, 0.055, 0.16), (0, 0.055, 0.4)], 0.02, LEATHER, g)
    for i in range(4):
        box("gr", (0.052, -0.045, 0.085 - i * 0.03), (0.008, 0.06, 0.012), GREY, g, 0.002)
    fist(g, (0.105, 0.14), (-0.15, -0.085, -0.02, 0.045), 170, 28, (-0.1, 0.03, -0.08), (Vector((-0.11, 0.06, -0.3)), (0, -0.1, 1)), [(-0.1, -0.06, -0.12), (-0.03, -0.135, -0.04), (0.07, -0.1, 0.05)])
    sphere("led", (0.052, 0.055, 0.135), 0.016, mat("wled", (1, 0.05, 0.02), 0.3, emit=5), g, 16, 10)
    return g


def fish_photo():
    g = track(empty("fishp"))
    box("card", (0, 0, 0), (0.025, 0.62, 0.72), BADGE, g, 0.015)
    box("sky", (0.014, 0, 0.05), (0.01, 0.52, 0.5), mat("aqua", (0.08, 0.55, 0.85), 0.5), g, 0.006)
    OR, HT = mat("fisho", (1, 0.28, 0.01), 0.35, coat=0.5), mat("phat", (0.9, 0.05, 0.4), 0.4)
    sphere("body", (0.03, 0.03, 0.03), (0.03, 0.145, 0.1), OR, g, 32, 20)
    for s in (1, -1):
        q = sphere("tail", (0.03, -0.15, 0.03 + s * 0.045), (0.016, 0.075, 0.035), OR, g, 20, 12)
        q.rotation_euler = (s * -0.75, 0, 0)
    sphere("fin", (0.055, 0.0, 0.01), (0.012, 0.045, 0.025), mat("fino", (0.95, 0.5, 0.03), 0.4), g, 16, 10)
    sphere("ew", (0.052, 0.09, 0.055), (0.016, 0.034, 0.034), S.WHITE, g, 20, 14)
    sphere("ep", (0.064, 0.098, 0.052), (0.01, 0.016, 0.016), LEATHER, g, 16, 10)
    c = lathe("hat", [(0.05, 0), (0, 0.13)], HT, g, 24)
    c.location, c.rotation_euler = (0.035, 0.045, 0.115), (-0.15, 0, 0)
    sphere("pom", (0.035, 0.065, 0.25), 0.02, S.WHITE, g, 12, 8)
    words("GERALD", 0.075, LEATHER, g, (0.02, -0.07, -0.28), 0.002)
    pinch(g, (0, 0.17, -0.36))
    return g


def pinch(parent, loc):
    """left hand holding the bottom edge of a card: fingers behind it, thumb in front; wrist = WRIST below the edge"""
    g = empty("pinch", loc, parent)
    sphere("palm", (-0.035, 0, -0.13), (0.085, 0.125, 0.12), SKIN, g, 32, 20)
    for i in range(4):
        y = -0.095 + i * 0.063
        tube("f", [(-0.07, y, -0.12), (-0.085, y, -0.02), (-0.05, y, 0.12)], 0.036, SKIN, g, [1.2, 1.1, 0.95])
        sphere("tip", (-0.05, y, 0.12), 0.034, SKIN, g, 16, 10)
    tube("th", [(-0.0, -0.06, -0.15), (0.075, -0.03, -0.07), (0.06, 0.02, 0.05)], 0.044, SKIN, g, [1.25, 1.15, 0.95])
    sphere("tt", (0.06, 0.02, 0.05), 0.042, SKIN, g, 20, 14)
    sphere("nl", (0.093, 0.025, 0.062), (0.012, 0.027, 0.032), mat("nailO", (0.95, 0.66, 0.55), 0.2, coat=1), g, 16, 10)
    lathe("cuff", [(0.095, 0), (0.115, 0.01), (0.12, 0.09), (0.1, 0.1)], SHIRT, g, 32).location = (-0.04, 0, -0.33)
    return g


def fist(parent, r, zs, a0, a1, palm, cuff, thumb, cy=0.0):
    """a hand closed round something: fingers = arcs of radius r at heights zs, from angle a0 to a1 (0 = towards the camera)"""
    sphere("palm", palm, (0.09, 0.09, 0.13), SKIN, parent, 32, 20)
    for z in zs:
        A = [math.radians(lerp(a0, a1, k / 7)) for k in range(8)]
        tube("f", [(r[0] * math.cos(q), r[1] * math.sin(q) + cy, z) for q in A], 0.034, SKIN, parent, [1.15, 1.15, 1.1, 1.1, 1.05, 1, 1, 0.95])
        q = A[-1]
        sphere("tip", (r[0] * math.cos(q), r[1] * math.sin(q) + cy, z), 0.0325, SKIN, parent, 16, 10)
    tube("th", thumb, 0.04, SKIN, parent, [1.2, 1.1, 0.95])
    sphere("tt", thumb[-1], 0.038, SKIN, parent, 16, 10)
    c = lathe("cuff", [(0.095, 0), (0.115, 0.01), (0.12, 0.09), (0.1, 0.1)], SHIRT, parent, 32)
    c.location, c.rotation_mode = cuff[0], "QUATERNION"
    c.rotation_quaternion = zq(Vector(cuff[1]))
    c["keep"] = 1


def held(o, local):
    return o.location + o.rotation_euler.to_matrix() @ Vector(local)


def mug_hand(H, m):
    reach(H, 1, held(m, MUG_W), (-0.5, -0.8, -0.6), 1.1)


MUG_W = (-0.2, -0.2, 0.06)


def held_mug():
    g = track(mug(None, HIDE))
    d = Vector((0.75, 0.35, 0.3))
    fist(g, (0.165, 0.165), (0.05, 0.115, 0.18, 0.245), -95, 40, (-0.05, -0.165, 0.14), (Vector((-0.13, -0.2, 0.08)) - d.normalized() * 0.06, d), [(-0.1, -0.14, 0.18), (-0.16, -0.02, 0.24), (-0.1, 0.12, 0.25)])
    return g


def reach(H, i, wrist, pole, arm):
    """move one arm by hand after P(): wrist in world space, elbow towards pole"""
    u, l, hd, s = H["arms"][i]
    M = H["hip"].rotation_euler.to_matrix()
    q, p = M.transposed() @ (Vector(wrist) - H["hip"].location), Vector((0, s * 0.42, 0.8))
    j, q = two_bone(p, q, UP * arm, LO * arm, pole)
    put(u, p, zq(j - p), (1, 1, arm)); put(l, j, zq(q - j), (1, 1, arm)); put(hd, q, None, 0)


# ---------------------------------------------------------------- shots: each returns pose(t)
def begpose(H, G, t):
    """also the last frames of the reel, with t < 0: that is what makes it loop"""
    k = bump(t, 0.9, 1.9)
    hold(H, G, 0.22 * math.sin(2.4 * t + 0.5), 0.75 * math.sin(6.2 * t + 0.4), head=(0.05 * math.sin(9 * t), -0.22 - 0.1 * k, 0.05 + 0.13 * math.sin(11 * t) * (0.4 + k)), **SCARED)
    z = ease(t, 0, 1.9)
    j = 0.012 * math.sin(31 * t)
    cam((lerp(3.75, 3.1, z), 0.5 - 0.2 * z, 0.35 - 0.25 * z + j), (0, j, lerp(-0.86, -0.72, z)), 50, 0.6, (0.35, 0, -0.75))


def shot_beg():
    abyss(); lights(); phone()
    H, G = guy()

    def pose(t):
        begpose(H, G, t)
        lips(H, t, "scared")
    return pose


def shot_fall():  # from above: he looks up at us, the emptiness below; the left hand slips
    abyss(); lights(); phone()
    H, G = guy()
    LET = 0.88

    def pose(t):
        q = t - LET
        free = None
        if q > 0:
            w = math.exp(-1.6 * q)
            free = (0.3 + 0.35 * math.sin(9 * q) * w, 0.95 + 0.25 * math.cos(8 * q) * w, -0.75 - 0.5 * ease(q, 0, 0.18) + 0.45 * math.sin(10 * q) * w)
        s = 0.35 * math.sin(3 * t) + (1.5 * math.exp(-2.5 * q) * math.sin(7 * q) if q > 0 else 0)
        hold(H, G, s, 0.7 * math.sin(7 * t) + 0, L=free, head=(0.08 * s, -0.36 + 0.3 * bump(t, 1.2, 1.75), 0.05 + 0.1 * s), look=(0, -0.1), **TERROR)
        lips(H, T0 + t, "scared" if q < 0.05 else "scream", 0.8)
        z = ease(t, 0, 1.75)
        cam((lerp(3.5, 3.0, z), 0.45, lerp(1.6, 2.2, z)), (-0.35, 0, -1.25), 33, 0.6, (0.35, 0, -0.75))
    return pose


def shot_last():  # the last guy, going down
    abyss(1.6); lamp((-3, 2, 9), (-6, 0, -20), 3800, 5, (1, 0.9, 0.8), False); lamp((-10, -4, -12), (-7, 0, -25), 9000, 5, (0.3, 0.45, 1), False)
    H = office_guy()
    remake(H, "B")
    o = track(empty("faller"))
    H["root"].parent = o
    shoe = track(empty("sh"))
    sphere("sho", (0.1, 0, 0), (0.25, 0.125, 0.105), LEATHER, shoe, 32, 20)

    def pose(t):
        z = -4.6 - 2.2 * t - 15.5 * t * t
        put(o, (-7 + 0.3 * math.sin(2 * t), 0.2, z), (0.5 * math.sin(2.2 * t), 0.0, 1.3 * t))
        w = 14 * t
        P(H, (0, 0, 0), 0, (0, 0, 0), (0, -1.35, 0), ((0.7 + 0.35 * math.sin(w), 1.15, 0.5 + 0.4 * math.cos(w)), (0.7 + 0.35 * math.cos(w), -1.15, 0.5 + 0.4 * math.sin(w))),
          ((1.0 + 0.2 * math.sin(w), 0.4, 0.35 + 0.35 * math.cos(w)), (1.0 - 0.2 * math.sin(w), -0.4, 0.35 - 0.35 * math.cos(w))), head=(0, 0.1, 0.1 * math.sin(w)), arm=1.3, **TERROR)
        say(H, scream=1)
        put(shoe, (-6.2 + 0.2 * t, -0.9, -2.8 - 1.4 * t - 9 * t * t), (3 * t, 5 * t, 2 * t))
        cam((-6.9, 0.25, 1.2 - 0.5 * t), (-7, 0.2, -30), 30, 2.8, (-7, 0.2, z))
    return pose


def shot_family():
    abyss(); lights(); phone()
    H, G = guy()
    ph = fish_photo()

    def pose(t):
        up = back(t, 1.35, 1.7, 1.4)
        sh = 0.02 * math.sin(26 * t)
        aw = ease(t, 1.15, 1.5)
        L = vlerp((0.35, 0.95, -1.9 + 0.1 * math.sin(6 * t)), (0.62, 0.56, -1.66), up)
        hold(H, G, 0.2 * math.sin(2.3 * t), 0.5 * math.sin(5 * t) * (1 - 0.7 * aw), L=L + Vector((0, 0, sh)), head=(0.12 * aw, -0.16, 0.1 * math.sin(10 * t) * (1 - aw) + 0.24 * bump(t, 1.4, 2.35)), look=(0.45 * bump(t, 1.15, 2.4) - 0.3 * bump(t, 2.45, 3.3), 0),
             brow=-0.95, browup=lerp(0.8, 0.45, aw), lid=0.0 + 0.1 * aw, eye=lerp(1.12, 1.0, aw))
        lips(H, T0 + t, "scared" if t < 1.3 else "rest" if False else ("scared" if t < 1.35 else "ee"), lerp(0.8, 0.3, aw))
        put(ph, L + Vector((0.13, -0.02, 0.52)), (0.1 * math.sin(3 * t) - 0.06, 0.05, 0.08), 1.0 if t > 1.2 else 0)
        if t > 1.2:
            w = ph.location + ph.rotation_euler.to_matrix() @ Vector((-0.04, 0.17, -0.66))
            reach(H, 0, w, (0.1, 0.7, -1), 1.12)
        z = back(t, 0, 0.35, 0.8)
        cam((lerp(4.1, 3.6, z), 0.3, -0.35), (0, lerp(-0.2, 0.17, aw), lerp(-0.85, -1.0, aw)), lerp(54, 36, aw), 0.8, (0.4, 0.0, -0.85))
    return pose


POP = (0.35, 0.68, 1.0)
GONE = 1.6
NAIL = (0.6, 0.68, 0.7)  # small flat nails (owner 2026-12-23: "his nails are so big")


def openable(fs):
    """fingers that straighten up behind the bar when they let go (owner 2026-12-23: never slide under the bar). returns set(i, 0..1)"""
    R, out = RAIL_R + 0.035, []
    for n, e in enumerate(fs):
        old, tip, nail = (next(c for c in e.children if c.name.split(".")[0] == n_) for n_ in ("f", "tip", "nl"))
        A = [math.radians(x) for x in (205, 160, 115, 70, 25, -8 - 6 * (n in (1, 2)))]
        lean = (0.03, 0.0, -0.02, 0.02)[n]
        P1 = [(R * math.cos(q), 0, R * math.sin(q)) for q in A]
        P2 = [(-0.15, 0, -0.07), (-0.176, lean * 0.2, 0.03), (-0.17, lean * 0.6, 0.12), (-0.13, lean, 0.195), (-0.068, lean * 1.4, 0.245), (0.005, lean * 1.8, 0.262)]
        ms = []
        for p in (P1, P2):
            c = tube("f", p, 0.036, SKIN, e, [1.15, 1.1, 1.1, 1.05, 1, 0.9])
            dg = bpy.context.evaluated_depsgraph_get()
            ms.append(bpy.data.meshes.new_from_object(c.evaluated_get(dg)))
            bpy.data.objects.remove(c, do_unlink=True)
        assert len(ms[0].vertices) == len(ms[1].vertices)
        o = bpy.data.objects.new("fm", ms[0])
        S.COL.objects.link(o)
        o.parent = e
        o.shape_key_add(name="b")
        k = o.shape_key_add(name="open", from_mix=False)
        for d, v in zip(k.data, ms[1].vertices):
            d.co = v.co
        bpy.data.objects.remove(old, do_unlink=True)
        for f in o.data.polygons:
            f.use_smooth = True
        track(tip, nail)
        nail.scale = [v * m for v, m in zip(nail.scale, NAIL)]
        nail.data.materials.clear()
        nail.data.materials.append(mat("nailS", (0.95, 0.62, 0.52), 0.45))
        DATA.append((k, "value"))
        out.append((k, tip, nail, Vector(P1[-1]), Vector(P2[-1])))

    def put_(i, q):
        k, tip, nail, a_, b_ = out[i]
        k.slider_max = 1.5
        k.value = q
        t_ = a_.lerp(b_, q)
        put(tip, t_)
        w = math.radians(lerp(14, 78, cl(q)))  # the nail lies on the back of the finger and turns with it
        put(nail, t_ + 0.0305 * Vector((math.cos(w), 0, math.sin(w))), (0, -w, 0))
    return put_


def shot_slip():  # finger by finger
    abyss(); lights(); phone()
    H, G = guy()
    let = openable(G[1][1])

    def pose(t):
        # each one trembles, then opens
        f = [back(t, p, p + 0.17, 1.2) + 0.02 * math.sin(30 * t) * ease(t, p + 0.1, p + 0.2) if t > p else 0.07 * bump(t, p - 0.25, p + 0.05) for p in POP]
        last = 0.06 * ease(t, 1.1, 1.55) * (1 + 0.6 * math.sin(50 * t))
        off = ease(t, GONE, GONE + 0.12)
        hold(H, G, 0.75 + 0.05 * math.sin(20 * t), 0.4 * math.sin(8 * t), L=(0.3, 0.75 + 0.1 * math.sin(9 * t), -1.35 + 0.15 * math.sin(8 * t)), drop=0.03 * len([p for p in POP if t > p]) + 1.3 * off, fing=(0, 0, 0, 0),
             head=(-0.12, -0.42, -0.35), look=(-0.4, 0.35), **TERROR)
        for i, q in enumerate((last + 0.94 * off, f[2], f[1], f[0])):
            let(i, q)
        if off > 0:
            put(G[1][0], (0.15 * off, -0.62, -1.6 * off))
        elif t > POP[0]:
            put(G[1][0], (0, -0.62, -0.012 * len([p for p in POP if t > p])))
        say(H, scared=1 - ease(t, 1.0, 1.2), scream=ease(t, 1.0, 1.2))
        z = ease(t, 0, 1.6)
        cam((lerp(2.5, 2.05, z), -1.35, 0.42), (0, -0.42, lerp(-0.4, -0.32, z)), 39, 1.4, (0.1, -0.62, 0.05))
    return pose


def stand(H, t, hands, sink=0.0, arm=1.12, lean=0.0, wrist=None, **kw):
    P(H, (0, 0, 0), 0.0, (-0.12, 0, FLOOR + 1.24 - sink), (0, lean, 0), hands, ((0.02, 0.2, FLOOR + 0.1), (0.02, -0.2, FLOOR + 0.1)), arm=arm, wrist=wrist, **kw)
    for _, _, hd, _ in H["arms"]:
        put(hd, None, None, 1.15)


def booth(live=False, abyssal=False):
    phone(None, 3.0, 4.75); platform(None, 2.6); wallscreen(live)


WIDE = ((8.8, 1.0, -2.0), (0, 0, -2.25), 40)


def shot_drop():
    ambient((0.01, 0.015, 0.03), 1); booth(); lights()
    H, G = guy()
    HIT = 0.24

    def pose(t):
        d = 0.0 if t < 0.04 else min(1, ((t - 0.04) / (HIT - 0.04)) ** 2)
        q = t - HIT
        for g, _ in G:
            put(g, HIDE)
        if q < 0:
            up = [(0.1, s * 0.62, -0.35 - 0.24 * d) for s in (1, -1)]
            hold(H, G, 0, 0.5, L=up[0], R=up[1], drop=0.24 * d, head=(0, -0.2, 0), **TERROR)
        else:
            sq = 0.3 * math.exp(-7 * q) * math.cos(16 * q)
            dn = ease(t, 0.95, 1.5)
            hs = [vlerp((0.1 + 0.02 * math.sin(30 * t), s * 0.75, FLOOR + 3.6 - sq), (0.12, s * 0.62, FLOOR + 1.15), dn) for s in (1, -1)]
            c = ease(t, 0.75, 0.9)
            stand(H, t, hs, max(-0.05, sq), arm=lerp(1.45, 1.12, dn), head=(0, -0.12 * (1 - c), 0), brow=lerp(-0.85, 0.1, c), browup=lerp(0.95, 0, c), lid=lerp(0, 0.34, c) + 0.6 * bump(t, 0.7, 0.86), eye=lerp(1.14, 1, c))
        c = ease(t, 0.62, 0.76)
        say(H, scream=1 - c, flat=c)
        z = ease(t, HIT + 0.02, HIT + 0.42)
        k = 0.1 * math.exp(-9 * max(0, q)) * math.sin(60 * q) if q > 0 else 0
        cam(vlerp((3.7, 0.4, -0.2), WIDE[0], z) + Vector((0, 0, k)), vlerp((0, 0, -1.0), WIDE[1], z) + Vector((0, 0, k)), lerp(50, WIDE[2], z), 1.2, (0.3, 0, -1.2))
    return pose


def off_time(t, t0):
    """LED group i switches off with a flicker"""
    return lambda i: 1 if t < t0 + i * 0.045 else (0.5 if (t - t0 - i * 0.045) % 0.07 > 0.035 and t < t0 + 0.14 + i * 0.045 else 0)


def shot_bored():
    ambient((0.05, 0.055, 0.065), 1); booth(True); lights()
    for d, _ in LAMPS:
        DATA.append((d, "energy"))
    work = [(lamp((3.5, 1.5, 3), (0, 0, -1.6), 1, 2.4, (0.93, 1, 0.95), False).data, 420), (lamp((1.5, -4, 0), (0, 0, -1.6), 1, 2, (0.8, 0.9, 1), False).data, 160)]
    for d, _ in work:
        DATA.append((d, "energy"))
    H, _ = guy(glint=(-.05, .012))
    for g, _ in _:
        put(g, HIDE)
    m, w = held_mug(), walkie()

    def pose(t):
        power(off_time(t, 0.12), work)
        T = T0 + t
        talk_ = bump(t, 0.2, 3.5)
        up = ease(t, 0.05, 0.4) * (1 - ease(t, 4.35, 4.7))
        sip = ease(t, 3.45, 3.75) * (1 - ease(t, 4.3, 4.55))
        Lh = vlerp((0.3, 0.6, FLOOR + 1.3), (0.62, 0.34, FLOOR + 1.98), up)
        Rh = vlerp((0.52, -0.42, FLOOR + 1.6), (0.68, -0.14, FLOOR + 2.24), sip)
        look = (0.35 * bump(t, 1.2, 2.2) - 0.0, 0.0)
        bl = bump(t, 0.95, 1.1) + bump(t, 2.9, 3.05)
        stand(H, t, (Lh, Rh), 0.02 + 0.012 * math.sin(2.2 * t), arm=1.1, head=(0.09 * ease(t, 0.3, 0.8), 0.04 - 0.14 * sip, 0.14 * ease(t, 0.2, 0.5) - 0.22 * bump(t, 1.9, 3.3)), brow=0.1, browup=0.25 * bump(t, 1.7, 2.4), lid=min(1, 0.34 + 0.4 * bl + 0.12 * sip), look=look)
        lips(H, T, "flat")
        put(m, Rh + Vector((0.1, 0.05, -0.02)), (0, -0.85 * sip, -0.5), 1.05)
        put(w, Lh + Vector((0.12, -0.02, 0.1)), (0.12, -0.12, 0.25))
        mug_hand(H, m)
        reach(H, 0, held(w, (-0.12, 0.07, -0.29)), (-0.2, 0.8, -1), 1.1)
        z = ease(t, 0, 4.75)
        cam((lerp(4.6, 4.0, z), 0.75, FLOOR + 2.75), (0, 0.02, FLOOR + 2.45), 42, 0.9, (0.45, 0, FLOOR + 2.8))
    return pose


def shot_factory():
    ambient((0.02, 0.035, 0.09), 0.5)
    r = random.Random(2)
    U, PO = [], []
    for i in range(5):
        c = bpy.data.collections.new("unit")
        keep, S.COL = S.COL, c
        phone(None, 3.0, 4.75); platform(None, 2.6); wallscreen(dead=i == 4)
        PO.append(guy())
        if i == 4:
            mg = held_mug()
        S.COL = keep
        U.append(c)
    R, DZ, DA = 52.0, 7.9, 5.0
    STEEL, WALLM = mat("steel", (0.05, 0.055, 0.075), 0.45, metal=0.4), mat("wallm", (0.02, 0.024, 0.04), 0.6)
    v = [(R - (R + 1.5) * math.cos(k * 1.5 / R), (R + 1.5) * math.sin(k * 1.5 / R), z) for k in range(-75, 76) for z in (-80, 110)]
    obj("wall", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(150)], WALLM)
    for row in range(-8, 12):
        for k in range(-19, 20):
            a_ = k * DA / R
            o = bpy.data.objects.new("i", None)
            o.instance_type, o.instance_collection = "COLLECTION", U[4 if (row, k) == (0, 0) else r.randrange(4)]
            S.COL.objects.link(o)
            o.location, o.rotation_euler = (R - R * math.cos(a_), R * math.sin(a_), row * DZ), (0, 0, -a_)
        v = []
        for k in range(-75, 76):
            a_ = k * 1.5 / R
            for rr in (R + 1.4, R - 2.4):
                v.append((R - rr * math.cos(a_), rr * math.sin(a_), row * DZ + FLOOR - 0.45))
        obj("walk", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(150)], STEEL, None, False).modifiers.new("s", "SOLIDIFY").thickness = 0.35
        for side_z, rad in ((1.05, 0.05), (0.5, 0.035)):
            tube("rl", [(R - (R - 2.4) * math.cos(k * 6 / R), (R - 2.4) * math.sin(k * 6 / R), row * DZ + FLOOR - 0.35 + side_z) for k in range(-18, 19)], rad, mat("yel", (1, 0.55, 0.0), 0.4), None)
    SG = mat("sign", (1.0, 0.8, 0.45), 0.4, emit=2.2)
    box("board", (5.6, 0, 7.6), (0.4, 27, 6.0), mat("sboard", (0.02, 0.025, 0.05), 0.4, coat=0.5), None, 0.15)
    words("DEPARTMENT OF", 1.75, SG, None, (5.9, 0, 9.0), 0.05)
    words("KEEPING YOU HERE", 2.35, mat("sign2", (1, 0.03, 0.06), 0.4, emit=3.5), None, (5.9, 0, 6.4), 0.05)
    for y in (-10, 10):
        tube("chain", [(5.6, y, 10), (5.6, y, 14), (5.6, y, 90)], 0.06, STEEL)
    for y in (-24, -8, 8, 24):
        lamp((26, y, 34), (0, y * 0.8, -4), 8500, 5, (1, 0.86, 0.68), False)
    lamp((30, 0, -30), (0, 0, -10), 24000, 9, (0.95, 0.85, 0.8), False)
    lamp((7, -3, 1.5), (0, 0, -2), 500, 2, (1, 0.95, 0.9), False)

    def pose(t):
        for i, (H, G) in enumerate(PO):
            w = t * (5 + i) + i * 1.7
            if i == 4:
                for g, _ in G:
                    put(g, HIDE)
                Rh = Vector((0.55, -0.35, FLOOR + 1.65))
                stand(H, t, ((0.15, 0.62, FLOOR + 1.15), Rh), head=(0, 0, 0.5 * ease(t, 0.1, 0.5) - 0.9 * ease(t, 0.8, 1.2)), **BORED)
                put(mg, Rh + Vector((0.1, 0.05, -0.02)), (0, 0, -0.5))
                mug_hand(H, mg)
                say(H, flat=1)
            else:
                hold(H, G, 0.5 * math.sin(w * 0.5), 0.9 * math.sin(w), head=(0.1 * math.sin(w), -0.1, 0.25 * math.sin(w * 0.8 + i)), **TERROR)
                q = 0.5 + 0.5 * math.sin(w * 1.9)
                say(H, scream=q, scared=1 - q)
        z = ease(t, 0.25, 2.5)
        z2 = z ** 1.6
        d = 0.8 * max(0, t - 2.4)
        cam((lerp(8.8, 40, z2) + d, lerp(1.0, 4, z2), lerp(-2.0, -6, z2)), (0, 0, lerp(-2.25, 1.5, z)), lerp(40, 25, z), lerp(1.2, 8, z), (0, 0, 0))
    return pose


def shot_again():
    ambient((0.01, 0.015, 0.03), 1); booth(True); lights()
    for d, _ in LAMPS:
        DATA.append((d, "energy"))
    work = [(lamp((3.5, 1.5, 3), (0, 0, -1.6), 1, 2.4, (0.93, 1, 0.95), False).data, 420), (lamp((1.5, -4, 0), (0, 0, -1.6), 1, 2, (0.8, 0.9, 1), False).data, 160)]
    for d, _ in work:
        DATA.append((d, "energy"))
    H, G = guy()
    m = held_mug()
    JUMP, GRAB, SNAP = 0.92, 1.16, 1.34

    def pose(t):
        n = t - (T1 - T0)
        power(lambda i: 0 if t < 0.22 + i * 0.03 else 1, work)
        if t < GRAB:
            for g, _ in G:
                put(g, HIDE)
            cr = 0.22 * bump(t, 0.7, JUMP + 0.02)
            up = ease(t, 0.68, 0.98)
            j = 0.26 * ease(t, JUMP, GRAB)
            sigh = 0.05 * bump(t, 0.1, 0.45)
            Rh = vlerp((0.52, -0.42, FLOOR + 1.6), (0.25, -1.6, FLOOR + 1.5), ease(t, 0.3, 0.6))
            hs = [vlerp((0.12, 0.62, FLOOR + 1.15 - sigh), (0.0, 0.62, -0.34), up), vlerp(Rh, (0.0, -0.62, -0.34), up)]
            P(H, (0, 0, 0), 0, (-0.12, 0, FLOOR + 1.24 - cr + j - sigh), (0, 0.12 * cr, 0), hs, [(0.02, s * 0.2, FLOOR + 0.1 + j * 0.9) for s in (1, -1)], arm=lerp(1.12, ARM, up), head=(0, 0.1 * bump(t, 0.05, 0.5) - 0.2 * up, 0), brow=0.1, lid=0.34 + 0.25 * bump(t, 0.1, 0.35), toes=(0.6 * ease(t, JUMP, GRAB),) * 2)
            for _, _, hd, _ in H["arms"]:
                put(hd, None, None, 1.15)
            put(m, Rh + Vector((0.1, 0.05, -0.02)), (0, 0, -0.5), 1.05 if t < 0.62 else 0)
            if t < 0.62:
                mug_hand(H, m)
            lips(H, T0 + t, "flat")
        else:
            put(m, HIDE)
            begpose(H, G, n)
            c = ease(t, SNAP, SNAP + 0.1)
            for g, s in H["brows"]:
                bx, by, bz = H["bp"]
                put(g, (bx, s * by, bz + 0.07 * c), (s * lerp(0.1, -0.95, c) * 0.6, 0, 0))
            for e, g, l in H["eyes"]:
                put(e, scale=lerp(1, 1.08, c))
                put(l, rot=(0, -0.75 + 0.34 * (1 - c) * 2.1, 0))
            say(H, flat=1 - c, scared=c)
        o = CAM.get("o")
        begin = ((4.3, 0.75, FLOOR + 2.75), (0, 0.02, FLOOR + 2.45), 42)
        z = ease(t, 0.86, 1.5)
        cam(vlerp(begin[0], (3.75, 0.5, 0.35), z), vlerp(begin[1], (0, 0, -0.86), z), lerp(42, 50, z), 0.6, (0.35, 0, lerp(FLOOR + 2.8, -0.75, z)))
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
