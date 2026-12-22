"""a004 "PLEASE DON'T SCROLL": the office guy, the phone he hangs from, the factory."""
import math
import random
from kit import *
import kit as K

NAVY, NAVY2 = mat("suit", (0.018, 0.035, 0.12), 0.62, sheen=0.5), mat("lapel", (0.012, 0.024, 0.085), 0.4, sheen=0.3)
SHIRT, TIE = mat("shirt", (0.92, 0.93, 0.95), 0.6, sheen=0.2), mat("tie", (0.85, 0.02, 0.03), 0.35, coat=0.3, sheen=0.3)
SKIN = mat("skinO", (0.86, 0.47, 0.3), 0.42, sss=0.3)
HAIRO = mat("hairO", (0.06, 0.022, 0.01), 0.32, coat=0.5)
LEATHER = mat("leather", (0.012, 0.01, 0.01), 0.2, coat=0.8)
TITAN = mat("titan", (0.62, 0.64, 0.68), 0.3, metal=0.55, coat=0.5)
GLASS = mat("bezel", (0.004, 0.004, 0.006), 0.08, coat=1)
BADGE = mat("badge", (0.95, 0.95, 0.97), 0.3, coat=0.6)
SWEAT = mat("sweat", (0.6, 0.85, 1.0), 0.03, coat=1)
K.SHOE = LEATHER
RAIL_R, ARM = 0.13, 1.5
TORSO = [(0.36, -0.3), (0.375, -0.06), (0.385, 0.14), (0.39, 0.38), (0.39, 0.66), (0.33, 0.86), (0.2, 0.98), (0.12, 1.0)]


def tx(y, z, lift=0.0):
    """front of the torso (x) at y, z"""
    r = next((lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(TORSO, TORSO[1:]) if a[1] <= z <= b[1]), 0.12)
    return 0.92 * math.sqrt(max(0.0009, r * r - (y / 1.16) ** 2)) + lift


def cloth(name, rows, m, parent, lift, n=8, thick=0.014):
    """rows = [(z, y_left, y_right)]: a piece of cloth lying on the chest"""
    fine = []
    for a_, b_ in zip(rows, rows[1:]):
        fine += [tuple(lerp(p, q, k / 6) for p, q in zip(a_, b_)) for k in range(6)]
    fine.append(rows[-1])
    v = [(tx(lerp(l, r, j / n), z, lift), lerp(l, r, j / n), z) for z, l, r in fine for j in range(n + 1)]
    f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(len(fine) - 1) for j in range(n)]
    o = obj(name, v, f, m, parent)
    o.modifiers.new("s", "SOLIDIFY").thickness = thick
    return o


def words(s, size, m, parent=None, loc=(0, 0, 0), extrude=0.01, align="CENTER"):
    """text facing +X"""
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, extrude, align, "CENTER"
    f = os.path.join(HERE, "MontserratXB.ttf")
    if os.path.exists(f):
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    cu.materials.append(m)
    o = bpy.data.objects.new("txt", cu)
    S.COL.objects.link(o)
    o.parent, o.location, o.rotation_euler = parent, loc, (math.pi / 2, 0, math.pi / 2)
    return o


def office_guy():
    H = man(SKIN, NAVY, NAVY, "none", "", 0.0, short_sleeves=False)
    hip, head = H["hip"], H["head"]
    head.scale = (1.2,) * 3
    hem = lathe("hem", [(0.3, -0.02), (0.385, 0.1), (0.38, -0.1), (0.42, -0.31), (0.4, -0.315), (0.3, -0.1)], NAVY, hip, 48)
    hem.scale = (0.94, 1.17, 1)
    cloth("shirtf", [(0.955, -0.1, 0.1), (0.86, -0.15, 0.15), (0.6, -0.1, 0.1), (0.36, -0.01, 0.01)], SHIRT, hip, 0.006)
    for s in (1, -1):  # lapels, collar
        cloth("lap", [(0.93, s * 0.1, s * 0.2), (0.74, s * 0.125, s * 0.25), (0.7, s * 0.115, s * 0.2), (0.68, s * 0.11, s * 0.235), (0.34, s * -0.01, s * 0.05)], NAVY2, hip, 0.02)
        c = box("collar", (0.17, s * 0.085, 0.985), (0.025, 0.15, 0.085), SHIRT, hip, 0.012)
        c.rotation_euler = (s * 0.62, -0.5, s * 0.35)
        cloth("pocket", [(0.12, s * 0.17, s * 0.33), (0.07, s * 0.17, s * 0.33)], NAVY2, hip, 0.014)
    k = sphere("knot", (0.24, 0, 0.93), (0.04, 0.06, 0.055), TIE, hip)
    cloth("tie", [(0.92, -0.035, 0.035), (0.6, -0.06, 0.06), (0.42, -0.065, 0.065), (0.35, -0.005, 0.005)], TIE, hip, 0.045, 4, 0.02)
    for z in (0.26, 0.1):
        sphere("btn", (tx(0, z, 0.012), 0, z), (0.012, 0.03, 0.03), LEATHER, hip, 20, 12)
    # office badge on a cord
    g = H["badge"] = track(empty("badge", (tx(-0.21, 0.6, 0.03), -0.21, 0.62), hip))
    b = box("card", (0.01, 0, -0.13), (0.014, 0.17, 0.22), BADGE, g, 0.012)
    box("photo", (0.02, 0.035, -0.105), (0.008, 0.075, 0.09), mat("blueb", (0.1, 0.45, 0.95), 0.4), g, 0.004)
    sphere("ph", (0.026, 0.035, -0.115), (0.004, 0.024, 0.03), SKIN, g, 16, 10)
    for i, w_ in enumerate((0.12, 0.12, 0.07)):
        box("ln", (0.02, 0, -0.17 - 0.022 * i), (0.006, w_, 0.008), LEATHER, g, 0.001)
    sphere("clip", (0.012, 0, -0.01), (0.014, 0.02, 0.025), TITAN, g, 16, 10)
    for g_, s_ in H["brows"]:
        g_.children[0].data.materials.clear()
        g_.children[0].data.materials.append(HAIRO)
    # hair: neat side parting
    sphere("hb", (-0.1, 0, 0.55), (0.42, 0.45, 0.45), HAIRO, head)
    h = sphere("top", (-0.03, -0.09, 0.93), (0.37, 0.36, 0.13), HAIRO, head)
    h.rotation_euler = (0.16, 0.1, 0.1)
    h = sphere("side", (-0.03, 0.27, 0.86), (0.32, 0.15, 0.14), HAIRO, head)
    h.rotation_euler = (-0.75, 0.1, 0)
    tube("curl", [(0.24, 0.02, 1.0), (0.38, 0.06, 1.02), (0.42, 0.1, 0.94)], 0.028, HAIRO, head, [1.4, 1.1, 0.3])
    for s in (1, -1):
        q = sphere("burn", (0.05, s * 0.41, 0.42), (0.07, 0.035, 0.13), HAIRO, head)
        q = sphere("mous", (0.485, s * 0.075, 0.24), (0.04, 0.1, 0.032), HAIRO, head, 24, 14)
        q.rotation_euler = (s * -0.2, 0, 0)
    for _, _, hd, _ in H["arms"]:
        lathe("cuff", [(0.09, -0.07), (0.105, -0.06), (0.108, 0.0), (0.09, 0.005)], SHIRT, hd, 32)
        hd["keep"] = 1
    H["sweat"] = [track(sphere("sw", p, (0.028, 0.026, 0.04), SWEAT, head, 20, 14)) for p in ((0.4, 0.27, 0.66), (0.34, -0.33, 0.58), (0.45, -0.2, 0.74))]
    return H


def grip(side, slip=0):
    """a hand hooked over the rail (rail along Y through the origin); slip = fingers that let go"""
    g = track(empty("grip"))
    sphere("palm", (-0.12, 0, -0.17), (0.075, 0.125, 0.15), SKIN, g, 32, 20)
    lathe("cuff", [(0.095, 0), (0.115, 0.01), (0.12, 0.09), (0.1, 0.1)], SHIRT, g, 32).location = (-0.1, 0, -0.4)
    R = RAIL_R + 0.035
    fs = []
    for i in range(4):
        y = -0.1 + i * 0.066
        e = track(empty("fg", (0, y, 0), g))
        A = [math.radians(x) for x in (205, 160, 115, 70, 25, -8 - 6 * (i in (1, 2)))]
        tube("f", [(R * math.cos(q), 0, R * math.sin(q)) for q in A], 0.036, SKIN, e, [1.15, 1.1, 1.1, 1.05, 1, 0.9])
        q = A[-1]
        sphere("tip", (R * math.cos(q), 0, R * math.sin(q)), (0.034, 0.033, 0.036), SKIN, e, 20, 14)
        sphere("nl", (R * math.cos(q) + 0.028, 0, R * math.sin(q) + 0.02), (0.01, 0.022, 0.026), mat("nailO", (0.95, 0.66, 0.55), 0.2, coat=1), e, 16, 10)
        fs.append(e)
    t = tube("th", [(-0.12, -side * 0.1, -0.2), (0.02, -side * 0.17, -0.2), (0.11, -side * 0.17, -0.12)], 0.042, SKIN, g, [1.2, 1.1, 0.9])
    sphere("tt", (0.11, -side * 0.17, -0.12), 0.039, SKIN, g, 20, 14)
    return g, fs


PW, PH = 4.3, 7.4  # opening of the giant phone (centre lines of the rail)


def rounded(w, h, r, n=10):
    out = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cz + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out


def ring(name, m, x0, x1, inner, outer, parent=None):
    """flat rounded frame between two outlines, from x0 to x1"""
    n = len(inner)
    v = [(x0, *p) for p in inner] + [(x0, *p) for p in outer] + [(x1, *p) for p in inner] + [(x1, *p) for p in outer]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    o = obj(name, v, f, m, parent, False)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.03, 3
    return o


def phone(parent=None, PW=PW, PH=PH):
    """origin = middle of the top rail; the opening goes down from there, facing +X"""
    g = empty("phone", (0, 0, 0), parent)
    c = empty("pc", (0, 0, -PH / 2), g)
    p = rounded(PW, PH, 0.55)
    v, f, k = [], [], 20
    n = len(p)
    for i in range(n):  # round titanium rail
        a_, b_ = Vector(p[i - 1]), Vector(p[(i + 1) % n])
        d = (b_ - a_).normalized()
        nr = Vector((d.y, -d.x))
        for j in range(k):
            q = 2 * math.pi * j / k
            v.append((RAIL_R * math.cos(q), p[i][0] + nr.x * RAIL_R * math.sin(q), p[i][1] + nr.y * RAIL_R * math.sin(q)))
    for i in range(n):
        for j in range(k):
            f.append((i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j))
    obj("rail", v, f, TITAN, c)
    ring("bez", GLASS, -0.62, -0.3, rounded(PW + 0.1, PH + 0.1, 0.6), rounded(PW + 1.0, PH + 1.5, 0.95), c)
    ring("edge", TITAN, -0.7, -0.26, rounded(PW + 1.0, PH + 1.5, 0.95), rounded(PW + 1.16, PH + 1.66, 1.03), c)
    # front camera and speaker in the top bezel
    ln = lathe("lens", [(0, 0.03), (0.05, 0.028), (0.075, 0.0)], mat("lens", (0.02, 0.05, 0.16), 0.05, coat=1), g, 32)
    ln.location, ln.rotation_euler = (-0.3, 0.62, 0.42), (0, math.pi / 2, 0)
    box("spk", (-0.29, 0, 0.42), (0.03, 0.8, 0.07), mat("spk", (0.03, 0.03, 0.035), 0.5), g, 0.03)
    return g


def lamp(loc, tgt, e, size, col=(1, 1, 1), shine=True):
    d = bpy.data.lights.new("l", "AREA")
    d.energy, d.size, d.color = e, size, col
    o = bpy.data.objects.new("l", d)
    S.COL.objects.link(o)
    o.location, o.visible_glossy = loc, shine
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def void_world(low=(0.0, 0.1, 0.3), high=(0.004, 0.004, 0.014), k=1.0):
    """dark above, a deep glow far below"""
    w = bpy.data.worlds.new("v")
    S.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    b = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs[1].default_value, mp.inputs[2].default_value = -1, 1
    nt.links.new(sx.outputs[2], mp.inputs[0])
    nt.links.new(mp.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.2, (*low, 1)
    e[1].position, e[1].color = 0.53, (*high, 1)
    nt.links.new(rp.outputs[0], b.inputs[0])
    b.inputs[1].default_value = k


def ambient(col, k):
    w = bpy.data.worlds.new("w")
    S.scene.world = w
    w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value, b.inputs[1].default_value = (*col, 1), k


def hang(H, grips, rail=(0, 0, 0), sway=0.0, one=0.0, kick=0.0, **kw):
    """he hangs from the rail; one = 0..1 the left hand has let go"""
    r = Vector(rail)
    hipz = r.z - 0.4 - 0.8 - (UP + LO) * ARM * 0.985
    pts = []
    for (g, fs), s in zip(grips, (1, -1)):
        pts.append(Vector((r.x, r.y + s * 0.62, r.z)))
        put(g, pts[-1])
    hp = Vector((r.x - 0.1 + 0.1 * sway, r.y + 0.25 * sway, hipz))
    hands = tuple(p + Vector((-0.1, 0, -0.34)) for p in pts)
    feet = (hp + Vector((0.05 + 0.3 * kick, 0.17, -1.2)), hp + Vector((-0.02 - 0.3 * kick, -0.17, -1.2)))
    P(H, (0, 0, 0), 0.0, hp, (0.06 * sway, 0, 0), hands, feet, arm=ARM, toes=(0.75, 0.75), **kw)
    for _, _, hd, _ in H["arms"]:
        put(hd, None, None, 0)  # the gripping hands replace them
    return hp
