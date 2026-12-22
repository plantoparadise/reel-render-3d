"""a001 "BUG-ATTI": ladybug scene, built fully in code.
usage: blender -b --factory-startup -P scene.py -- <shot> <out.png> [scale%] [samples]
shots: hero (ladybug + oil can), car (the transformation)"""
import math
import random
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT = args[0], args[1]
SCALE = int(args[2]) if len(args) > 2 else 50
SAMPLES = int(args[3]) if len(args) > 3 else 40
CAR = SHOT == "car"
rnd = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
COL = scene.collection


# ---------------------------------------------------------------- helpers
def mat(name, color, rough=0.5, metal=0.0, coat=0.0, sss=0.0, emit=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.2, 0.12, 0.05)
    b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    m["bsdf"] = b.name
    return m


def bsdf(m):
    return m.node_tree.nodes[m["bsdf"]]


def obj(name, verts, faces, m=None, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if m:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    COL.objects.link(o)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    COL.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def sphere(name, loc, scale, m, parent=None, seg=48, ring=32):
    v, f = [], []
    for i in range(ring + 1):
        t = math.pi * i / ring
        for j in range(seg):
            p = 2 * math.pi * j / seg
            v.append((math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)))
    for i in range(ring):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f.append((a, a + seg, b + seg, b))
    o = obj(name, v, f, m, parent)
    o.location = loc
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


def lathe(name, prof, m, parent=None, seg=64):
    """prof = [(radius, height)], turned around Z"""
    v, f, n = [], [], len(prof)
    for r, z in prof:
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n - 1):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f.append((a, b, b + seg, a + seg))
    return obj(name, v, f, m, parent)


def tube(name, pts, r, m, parent=None, taper=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 6
    cu.resolution_u = 16
    cu.use_fill_caps = True
    s = cu.splines.new("BEZIER")
    s.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(s.bezier_points, pts)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = taper[i] if taper else 1
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    COL.objects.link(o)
    if parent:
        o.parent = parent
    return o


def box(name, loc, size, m, parent=None, bevel=0.03):
    x, y, z = (s / 2 for s in size)
    v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(name, v, f, m, parent, smooth=True)
    o.location = loc
    b = o.modifiers.new("b", "BEVEL")
    b.width = bevel
    b.segments = 4
    o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o


# ---------------------------------------------------------------- materials
BLACK = mat("shell_black", (0.012, 0.012, 0.016), 0.28, coat=0.8)
SKIN = mat("body_black", (0.022, 0.022, 0.03), 0.42, coat=0.35)
WHITE = mat("eye_white", (0.93, 0.93, 0.9), 0.12, coat=1.0)
CREAM = mat("cheek", (0.9, 0.86, 0.74), 0.3, coat=0.7)
PUPIL = mat("pupil", (0.004, 0.004, 0.004), 0.06, coat=1.0)
IRIS = mat("iris", (0.03, 0.42, 0.2), 0.15, coat=1.0)
GLINT = mat("glint", (1, 1, 1), 0.2, emit=3.0)
LID = mat("lid", (0.035, 0.035, 0.045), 0.35, coat=0.5)
MOUTH = mat("mouth", (0.28, 0.015, 0.02), 0.5)
TONGUE = mat("tongue", (0.85, 0.18, 0.2), 0.35, sss=0.3)
RUBBER = mat("rubber", (0.012, 0.012, 0.013), 0.62)
CHROME = mat("chrome", (0.85, 0.86, 0.9), 0.1, metal=1)
GOLD = mat("gold", (1.0, 0.62, 0.12), 0.2, metal=1)
CARBON = mat("carbon", (0.02, 0.02, 0.024), 0.3, coat=1)
LIGHT = mat("headlight", (0.75, 0.9, 1.0), 0.1, emit=1.3)
STEM = mat("stem", (0.12, 0.42, 0.05), 0.5, sss=0.2)
PETAL = mat("petal", (0.95, 0.95, 0.97), 0.5, sss=0.25, sheen=0.3)
PINK = mat("petal_pink", (0.95, 0.22, 0.42), 0.5, sss=0.25, sheen=0.3)
YELLOW = mat("pollen", (1.0, 0.58, 0.03), 0.7, sheen=0.4)
FENCE = mat("fence", (0.92, 0.9, 0.86), 0.55)
CANRED = mat("can", (0.04, 0.16, 0.75), 0.28, coat=1.0)
CANCAP = mat("cancap", (1.0, 0.72, 0.03), 0.3, coat=0.8)


def shell_material():
    """car-paint red with 7 black spots painted in object space"""
    m = mat("shell_red", (0.78, 0.012, 0.012), 0.24, coat=1.0)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    geo = N.new("ShaderNodeTexCoord")
    last = None
    spots = []
    for x, a, r in ((0.5, 0.0, 0.25), (0.28, 0.95, 0.22), (-0.2, 0.42, 0.2), (-0.38, 1.22, 0.2), (-0.72, 0.55, 0.19)):  # x, angle from the top
        k = math.sqrt(1 - (x / 1.12) ** 2)
        for sg in ((1,) if a == 0 else (1, -1)):
            spots.append((x, sg * 0.98 * k * math.sin(a), 0.86 * k * math.cos(a), r))
    for x, y, z, r in spots:
        d = N.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        d.inputs[1].default_value = (x, y, z)
        L.new(geo.outputs["Object"], d.inputs[0])
        k = N.new("ShaderNodeMapRange")
        k.inputs["From Min"].default_value = r
        k.inputs["From Max"].default_value = r + 0.012
        k.inputs["To Min"].default_value = 1
        k.inputs["To Max"].default_value = 0
        L.new(d.outputs["Value"], k.inputs["Value"])
        if last is None:
            last = k.outputs["Result"]
        else:
            mx = N.new("ShaderNodeMath")
            mx.operation = "MAXIMUM"
            L.new(last, mx.inputs[0])
            L.new(k.outputs["Result"], mx.inputs[1])
            last = mx.outputs[0]
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.78, 0.012, 0.012, 1)
    ramp.color_ramp.elements[1].color = (0.01, 0.01, 0.013, 1)
    L.new(last, ramp.inputs[0])
    L.new(ramp.outputs["Color"], bsdf(m).inputs["Base Color"])
    return m


RED = shell_material()
HANDLES = {}  # parts the animation (anim.py) moves; ladybug() returns its own copy
PAINT = mat("paint", (0.72, 0.01, 0.01), 0.2, coat=1.0)


# ---------------------------------------------------------------- the ladybug (faces +X, stands on z=0)
def half_shell(side, parent):
    A, B, C = 1.12, 0.98, 0.86
    v, f, nu, nv = [], [], 48, 32
    for i in range(nu + 1):  # along the body
        t = math.pi * i / nu
        for j in range(nv + 1):  # from the middle seam to the side rim
            p = (math.pi / 2 + 0.16) * j / nv
            v.append((A * math.cos(t), side * (B * math.sin(t) * math.sin(p) + 0.006), C * math.sin(t) * math.cos(p)))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            q = (a, a + 1, a + nv + 2, a + nv + 1)
            f.append(q if side < 0 else q[::-1])
    o = obj("shell", v, f, RED, parent)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness = 0.05
    s.offset = -1
    return o


def eye(parent, side, look=(0.0, 0.0), lid=0.28):
    e = empty("eye", (0.27, side * 0.235, 0.27), parent)
    e.rotation_euler = (0, 0, side * 0.2)
    sphere("white", (0, 0, 0), 0.25, WHITE, e)
    g = empty("gaze", parent=e)
    g.rotation_euler = (0, -look[1], look[0] - side * 0.2)
    sphere("iris", (0.125, 0, 0), (0.137, 0.15, 0.15), IRIS, g)
    sphere("pupil", (0.165, 0, 0), (0.106, 0.098, 0.098), PUPIL, g)
    sphere("glint", (0.247, -0.05, 0.06), 0.027, GLINT, g)
    # upper eyelid: part of a slightly bigger sphere
    v, fcs, n, k = [], [], 40, 14
    for i in range(k + 1):
        t = (math.pi / 2) * i / k
        for j in range(n):
            a = 2 * math.pi * j / n
            v.append((0.266 * math.sin(t) * math.cos(a), 0.266 * math.sin(t) * math.sin(a), 0.266 * math.cos(t)))
    for i in range(k):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            fcs.append((a, a + n, b + n, b))
    l = obj("lid", v, fcs, LID, e)
    l.modifiers.new("s", "SOLIDIFY").thickness = 0.02
    l.rotation_euler = (0, -0.75 + lid, 0)
    e.name = "eye"
    HANDLES.setdefault("eyes", []).append((e, g, l))
    return e


def smile(w, h, n=24):
    top = [(-w + 2 * w * i / n, 0.04 * (2 * i / n - 1) ** 2) for i in range(n + 1)]
    low = [(w * math.cos(math.pi * i / n), 0.04 * math.cos(math.pi * i / n) ** 2 - h * math.sin(math.pi * i / n) ** 0.8) for i in range(1, n)]
    return top + low


def patch(head, name, outline, m, lift):
    """2D outline (y, z) wrapped on the front of the skull"""
    def on(y, z):
        z -= 0.09
        k = max(0.0, 1 - (y / 0.47) ** 2 - (z / 0.4) ** 2)
        return (0.42 * math.sqrt(k) + lift, y, z)
    cy, cz = sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)
    rings, v, f, n = 10, [on(cy, cz)], [], len(outline)
    for i in range(1, rings + 1):
        for y, z in outline:
            v.append(on(cy + (y - cy) * i / rings, cz + (z - cz) * i / rings))
    for j in range(n):
        f.append((0, 1 + j, 1 + (j + 1) % n))
    for i in range(rings - 1):
        for j in range(n):
            a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n
            f.append((a, a + n, b + n, b))
    return obj(name, v, f, m, head)


def ladybug(car=False):
    HANDLES.clear()
    root = empty("bug")
    body = empty("body", (0, 0, 0.62), root)
    if not car:
        sphere("belly", (0, 0, 0.0), (1.05, 0.9, 0.4), SKIN, body)
    top = empty("top", (-0.35, 0, 0.2) if car else (0, 0, 0), body)
    top.scale = (0.95, 0.95, 0.9) if car else (1, 1, 1)
    shells = []
    for s in (1, -1):
        h = empty("hinge", (0.78, s * 0.1, 0.34), top)
        sh = half_shell(s, h)
        sh.location = (-0.78, -s * 0.1, -0.34)
        shells.append(h)
        if car:  # supercar doors
            h.rotation_euler = (s * 0.35, 0.62, -s * 1.15)
        else:
            h.rotation_euler = (0, 0, 0)
    sphere("collar", (0.86, 0, 0.12), (0.42, 0.68, 0.5), BLACK, top)
    for s in (1, -1):
        sphere("cheek", (1.0, s * 0.45, 0.2), (0.25, 0.2, 0.26), CREAM, top)
    head = empty("head", (1.34, 0, 0.22) if not car else (0.98, 0, 0.72), body)
    head.scale = (1.12,) * 3
    sphere("skull", (0, 0, 0), (0.42, 0.47, 0.4), SKIN, head)
    for s in (1, -1):
        eye(head, s, look=(-0.12, 0.05) if not car else (0.0, 0.02), lid=0.0 if not car else 0.5)
        tube("antenna", [(0.08, s * 0.16, 0.42), (0.16, s * 0.27, 0.68), (0.36, s * 0.42, 0.84)], 0.024, SKIN, head)
        sphere("tip", (0.36, s * 0.42, 0.84), 0.062, BLACK, head)
    # mouth: an open smile painted on the skull (curved patches just above the surface)
    w, h = (0.27, 0.17) if not car else (0.3, 0.17)
    patch(head, "mouth", smile(w, h), MOUTH, 0.004)
    patch(head, "tongue", [(y * 0.55, z * 0.5 - h * 0.47) for y, z in smile(w, h)], TONGUE, 0.010)
    patch(head, "teeth", [(-w * 0.8, 0.012), (-w * 0.7, -0.035), (0, -0.05), (w * 0.7, -0.035), (w * 0.8, 0.012), (0, -0.004)], WHITE, 0.012)
    if car:
        build_car(body)
    else:
        legs = []
        for s in (1, -1):
            for x, reach in ((0.72, 0.42), (0.08, 0.0), (-0.55, -0.38)):
                k = Vector((x + reach * 0.45, s * 1.12, 0.12))
                o = Vector((x, s * 0.6, -0.12))  # hip: the leg turns around it
                hip = empty("hip", o, body)
                legs.append((hip, k - o, s, x))
                tube("leg", [(0, 0, 0), k - o, Vector((x + reach * 0.9, s * 1.3, -0.56)) - o], 0.062, SKIN, hip, [1.25, 1.0, 0.75])
                sphere("knee", k - o, 0.088, SKIN, hip)
                sphere("foot", Vector((x + reach * 0.9 + 0.05, s * 1.32, -0.565)) - o, (0.13, 0.1, 0.06), SKIN, hip)
        HANDLES["legs"] = legs
    HANDLES.update(root=root, body=body, top=top, hinges=shells, head=head)
    return root


def wheel(loc, side, parent, r=0.5, w=0.36):
    g = empty("wheel", loc, parent)
    g.rotation_euler = (math.pi / 2 * -side, 0, 0)  # local +Z = outside
    prof = []
    for i in range(33):  # tyre section
        a = math.pi * 2 * i / 32
        c, s = math.cos(a), math.sin(a)
        prof.append((r - 0.13 + 0.13 * math.copysign(abs(c) ** 0.55, c), w / 2 * math.copysign(abs(s) ** 0.6, s)))
    lathe("tyre", prof, RUBBER, g, 72)
    for i in range(40):  # tread blocks
        a = 2 * math.pi * i / 40
        for z in (-0.085, 0.085):
            b = box("tread", (math.cos(a) * r, math.sin(a) * r, z), (0.024, 0.05, 0.13), RUBBER, g, 0.006)
            b.rotation_euler = (0, 0, a)
    lathe("stripe", [(r - 0.085, w / 2 - 0.008), (r - 0.085, w / 2 + 0.006), (r - 0.13, w / 2 + 0.004), (r - 0.13, w / 2 - 0.01)], CANCAP, g, 72)
    lathe("rim", [(r - 0.23, -0.1), (r - 0.21, w / 2 - 0.03), (r - 0.2, w / 2), (r - 0.235, w / 2 + 0.004), (r - 0.26, w / 2 - 0.05), (r - 0.27, 0)], GOLD, g, 72)
    lathe("disc", [(0.0, 0.03), (0.2, 0.03), (0.2, 0.0)], CHROME, g, 48)
    for i in range(10):
        a = 2 * math.pi * i / 10
        sp = box("spoke", (math.cos(a) * 0.14, math.sin(a) * 0.14, w / 2 - 0.045), (0.26, 0.032, 0.035), GOLD, g, 0.01)
        sp.rotation_euler = (0, 0, a)
    sphere("hub", (0, 0, w / 2 - 0.02), (0.055, 0.055, 0.03), CHROME, g)
    return g


# hypercar body: superellipse sections along X (z in world units, the body empty sits at 0.62)
ST = [(-2.05, .82, .88), (-1.8, 1.04, 1.04), (-1.25, 1.2, 1.13), (-.55, 1.07, 1.05), (.15, 1.03, 1.0), (.75, 1.12, 1.05), (1.25, 1.2, 1.1), (1.65, 1.1, .97), (1.92, .92, .84), (2.02, .78, .76)]
AXLES, WHEEL_R = (1.2, -1.25), 0.5
SECT = 3.6


def station(x):
    x = min(max(x, ST[0][0]), ST[-1][0])
    i = next(i for i in range(len(ST) - 1) if x <= ST[i + 1][0])
    p = [ST[max(0, min(len(ST) - 1, k))] for k in (i - 1, i, i + 1, i + 2)]
    t = (x - p[1][0]) / (p[2][0] - p[1][0])
    f = lambda k: 0.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * t + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t + (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t ** 3)
    return f(1), f(2)


def side(x, z, lift=0.0):
    """point on the flank at world height z"""
    w, top = station(x)
    c, h = (top + 0.17) / 2, (top - 0.17) / 2
    k = max(0.0, 1 - min(1.0, abs((z - c) / h)) ** SECT)
    return w * k ** (1 / SECT) + lift


C_LINE = [(0.72, 0.9), (0.1, 0.89), (-0.3, 0.78), (-0.45, 0.56), (-0.3, 0.34), (0.1, 0.25), (0.6, 0.245)]


def in_front(x, z):
    """True = red front part, False = black rear, split along the C line"""
    zz = max(0.245, min(0.9, z))
    return x > -0.45 + 0.6 * abs((zz - 0.56) / 0.335) ** 2.6


def car_body(body):
    nx, na, v, f = 150, 72, [], []
    for i in range(nx + 1):
        x = ST[0][0] + (ST[-1][0] - ST[0][0]) * i / nx
        w, top = station(x)
        c, h = (top + 0.17) / 2, (top - 0.17) / 2
        for j in range(na):
            t = 2 * math.pi * j / na
            cs, sn = math.cos(t), math.sin(t)
            v.append((x, w * math.copysign(abs(cs) ** (2 / SECT), cs), c + h * math.copysign(abs(sn) ** (2 / SECT), sn) - 0.62))
    for i in range(nx):
        for j in range(na):
            q, b = i * na + j, i * na + (j + 1) % na
            f.append((q, b, b + na, q + na))
    f.append(tuple(range(na))[::-1])
    f.append(tuple(nx * na + j for j in range(na)))
    o = obj("carbody", v, f, PAINT, body)
    o.data.materials.append(BLACK)
    o.data.materials.append(RUBBER)
    for pl in o.data.polygons:
        if not in_front(pl.center.x, pl.center.z + 0.62):
            pl.material_index = 1
    for x in AXLES:  # wheel arches
        for sd in (1, -1):
            c = lathe("cut", [(0, -0.3), (WHEEL_R + 0.075, -0.3), (WHEEL_R + 0.075, 0.6), (0, 0.6)], RUBBER, body, 64)
            c.location = (x, sd * 0.98, WHEEL_R - 0.62)
            c.rotation_euler = (math.pi / 2 * -sd, 0, 0)
            c.hide_render = True
            m = o.modifiers.new("arch", "BOOLEAN")
            m.operation, m.object, m.solver = "DIFFERENCE", c, "EXACT"
            pts = []
            for k in range(9):
                an = math.pi * (0.06 + 0.88 * k / 8)
                px, pz = x + (WHEEL_R + 0.08) * math.cos(an), WHEEL_R + (WHEEL_R + 0.08) * math.sin(an)
                pts.append((px, sd * side(px, min(pz, station(px)[1] - 0.05), 0.0), pz - 0.62))
            tube("flare", pts, 0.028, CARBON, body)


def build_car(body):
    car_body(body)
    for x in AXLES:
        for s in (1, -1):
            HANDLES.setdefault("wheels", []).append((wheel((x, s * 0.99, WHEEL_R - 0.62), s, body, WHEEL_R, 0.4), s))
    for s in (1, -1):
        tube("cline", [(x, s * side(x, z, 0.012), z - 0.62) for x, z in C_LINE], 0.03, CHROME, body)
        # side intake inside the C
        for i in range(3):
            z = 0.42 + i * 0.13
            b = box("vent", (-0.62, s * (side(-0.62, z) + 0.0), z - 0.62), (0.26, 0.05, 0.045), CARBON, body, 0.012)
            b.rotation_euler = (0, 0.25, 0)
        # headlight: a slim dark pod with 4 LED blocks
        pod = empty("pod", (2.03, s * 0.56, 0.66 - 0.62), body)
        pod.rotation_euler = (s * 0.12, 0, s * 0.12)
        box("podbase", (0, 0, 0), (0.08, 0.44, 0.15), CARBON, pod, 0.03)
        for i in range(4):
            box("led", (0.05, s * (-0.15 + i * 0.1), 0), (0.03, 0.08, 0.085), LIGHT, pod, 0.01)
        box("intake", (2.01, s * 0.56, 0.34 - 0.62), (0.08, 0.4, 0.17), CARBON, body, 0.035).rotation_euler = (0, 0, s * 0.08)
    # the horseshoe
    X = 2.07
    shoe = [(-0.17, 0.17), (-0.31, 0.38), (-0.26, 0.63), (0, 0.77), (0.26, 0.63), (0.31, 0.38), (0.17, 0.17)]
    tube("horseshoe", [(X - 0.06 * abs(z - 0.2), y, z - 0.62) for y, z in shoe], 0.042, CHROME, body)
    tube("shoebase", [(X, -0.17, 0.17 - 0.62), (X, 0.17, 0.17 - 0.62)], 0.036, CHROME, body)
    v = [(X - 0.03, y, z - 0.62) for y, z in shoe]
    obj("shoefill", v, [tuple(range(len(v)))], RUBBER, body, False)
    for i in range(-3, 4):
        k = 0.14 * (1 - (i / 4) ** 2)
        tube("mesh", [(X - 0.015, i * 0.072, 0.44 - k * 1.7 - 0.62), (X - 0.03, i * 0.072, 0.46 + k * 1.7 - 0.62)], 0.009, CHROME, body)
    box("splitter", (1.78, 0, 0.13 - 0.62), (0.66, 1.9, 0.045), CARBON, body, 0.02)
    for s in (1, -1):
        box("skirt", (0, s * 1.0, 0.14 - 0.62), (1.5, 0.14, 0.05), CARBON, body, 0.02)
    # engine in the back, under the open shell
    top = 1.09 - 0.62
    box("block", (-0.95, 0, top + 0.06), (1.15, 0.72, 0.2), CARBON, body, 0.05)
    for i in range(4):
        x = -1.36 + i * 0.27
        for s in (1, -1):
            c = lathe("cyl", [(0, 0.27), (0.08, 0.27), (0.1, 0.24), (0.1, 0), (0, 0)], CHROME, body, 32)
            c.location = (x, s * 0.17, top + 0.12)
            c.rotation_euler = (-s * 0.5, 0, 0)
            tube("pipe", [(x, s * 0.31, top + 0.28), (x - 0.03, s * 0.52, top + 0.2), (x - 0.12, s * 0.6, top - 0.04)], 0.04, GOLD, body)
    # rear wing + exhausts
    for s in (1, -1):
        box("strut", (-1.85, s * 0.5, 1.12 - 0.62), (0.14, 0.05, 0.42), CARBON, body, 0.02).rotation_euler = (0, -0.3, 0)
        ex = lathe("exhaust", [(0.09, 0), (0.12, 0), (0.12, 0.35), (0.09, 0.35), (0.085, 0.02)], CHROME, body, 40)
        ex.location = (-1.9, s * 0.17, 0.4 - 0.62)
        ex.rotation_euler = (0, -math.pi / 2 - 0.05, 0)
    box("wing", (-1.96, 0, 1.33 - 0.62), (0.4, 2.1, 0.05), PAINT, body, 0.022).rotation_euler = (0, 0.12, 0)


# ---------------------------------------------------------------- the garden
def blade_tuft(seed, n=70, spread=0.42, hmin=0.18, hmax=0.42):
    r = random.Random(seed)
    v, f = [], []
    for _ in range(n):
        a, d = r.uniform(0, 6.283), spread * math.sqrt(r.random())
        x, y = d * math.cos(a), d * math.sin(a)
        h, w, yaw, bend = r.uniform(hmin, hmax), r.uniform(0.014, 0.026), r.uniform(0, 6.283), r.uniform(0.05, 0.22)
        dx, dy = math.cos(yaw), math.sin(yaw)
        base = len(v)
        for i in range(5):
            t = i / 4
            ww, off = w * (1 - t ** 2 * 0.94), bend * t * t
            cx, cy, cz = x + dx * off, y + dy * off, h * t * (1 - 0.15 * t)
            v.append((cx - dy * ww, cy + dx * ww, cz))
            v.append((cx + dy * ww, cy - dx * ww, cz))
        for i in range(4):
            b = base + i * 2
            f.append((b, b + 1, b + 3, b + 2))
    return v, f


def grass():
    m = mat("grass", (0.1, 0.42, 0.02), 0.45, sss=0.0)
    nt = m.node_tree
    info, ramp = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.055, 0.3, 0.008, 1)
    ramp.color_ramp.elements[1].color = (0.24, 0.6, 0.03, 1)
    nt.links.new(info.outputs["Random"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf(m).inputs["Base Color"])
    tr, add, out = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader"), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    nt.links.new(ramp.outputs[0], tr.inputs["Color"])
    add.inputs[0].default_value = 0.35
    nt.links.new(bsdf(m).outputs[0], add.inputs[1])
    nt.links.new(tr.outputs[0], add.inputs[2])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    soil = mat("soil", (0.05, 0.19, 0.01), 0.9)
    obj("ground", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], soil)
    meshes = []
    for s in range(8):
        me = bpy.data.meshes.new("tuft")
        v, f = blade_tuft(s)
        me.from_pydata(v, [], f)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.append(m)
        meshes.append(me)
    step = 0.4
    for ix in range(-52, 22):
        for iy in range(-30, 30):
            x, y = ix * step + rnd.uniform(-0.2, 0.2), iy * step + rnd.uniform(-0.2, 0.2)
            o = bpy.data.objects.new("t", rnd.choice(meshes))
            near = math.hypot(x / 1.7, y / 1.6) < 1  # short where the bug stands, so the feet / wheels stay visible
            s = rnd.uniform(0.85, 1.25)
            o.scale = (s, s, s * (0.38 if near else 1.0))
            o.location = (x, y, 0)
            o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            COL.objects.link(o)


def flower(loc, h, size, petal, tilt=(0.2, 0.3)):
    g = empty("flower", loc)
    tube("stem", [(0, 0, 0), (0.08, 0.03, h * 0.5), (0, 0, h)], 0.045 * size, STEM, g)
    k = empty("k", (0, 0, h), g)
    k.rotation_euler = (tilt[0], tilt[1], 0)
    sphere("core", (0, 0, 0.05 * size), (0.26 * size, 0.26 * size, 0.15 * size), YELLOW, k)
    for ring, n in ((0, 13), (1, 13)):
        for i in range(n):
            a = 2 * math.pi * (i + ring * 0.5) / n
            p = sphere("petal", (math.cos(a) * 0.52 * size, math.sin(a) * 0.52 * size, (0.03 - ring * 0.05) * size),
                       (0.36 * size, 0.115 * size, 0.028 * size), petal, k, 20, 12)
            p.rotation_euler = (0, -0.18 + ring * 0.14, a)
    for s in (1, -1):
        lf = sphere("leaf", (s * 0.3 * size, 0, h * 0.4), (0.36 * size, 0.13 * size, 0.025 * size), STEM, g, 20, 12)
        lf.rotation_euler = (0, -s * 0.6, 0)


def garden():
    grass()
    for x, y, h, s, p in ((-3.2, 2.7, 2.6, 1.1, PETAL), (-4.3, -2.9, 3.3, 1.3, PINK), (-5.6, 1.1, 2.2, 1.0, PINK), (-7, -1.2, 3.0, 1.3, PETAL),
                          (-6.3, 4.3, 3.6, 1.4, PINK), (-8.5, 2.6, 2.6, 1.2, PETAL), (-7.6, -4.8, 2.9, 1.3, PETAL), (-1.3, -3.2, 1.3, 0.7, PETAL)):
        flower((x, y, 0), h, s, p, (rnd.uniform(-0.12, 0.12), rnd.uniform(0.8, 1.1)))
    for i in range(-14, 15):  # picket fence far behind
        b = box("picket", (-13, i * 0.95, 1.7), (0.18, 0.62, 3.4), FENCE, None, 0.05)
        t = obj("point", [(-0.09, -0.31, 0), (0.09, -0.31, 0), (0.09, 0.31, 0), (-0.09, 0.31, 0), (-0.09, 0, 0.4), (0.09, 0, 0.4)],
                [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], FENCE, None, False)
        t.location = (-13, i * 0.95, 3.39)
    for z in (1.0, 2.5):
        box("rail", (-13.15, 0, z), (0.15, 30, 0.35), FENCE)
    bush = mat("bush", (0.05, 0.27, 0.03), 0.7, sheen=0.3)
    leafm = mat("bushleaf", (0.09, 0.4, 0.04), 0.5, sheen=0.2)
    kinds = []
    for q in range(4):
        rr, v, f = random.Random(50 + q), [], []
        for _ in range(1500):
            n = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized()
            t = n.cross(Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)))).normalized()
            u = (n.cross(t) + n * rr.uniform(-0.5, 0.7)).normalized()
            c, z = n * rr.uniform(0.92, 1.07), rr.uniform(0.07, 0.12)
            b0 = len(v)
            v += [tuple(c - t * z * 1.6), tuple(c + u * z * 0.7), tuple(c + t * z * 1.6), tuple(c - u * z * 0.7)]
            f.append((b0, b0 + 1, b0 + 2, b0 + 3))
        me = bpy.data.meshes.new("leaves")
        me.from_pydata(v, [], f)
        me.materials.append(leafm)
        kinds.append(me)
    for i in range(46):
        loc, sc = (-17 + rnd.uniform(-1, 1), rnd.uniform(-17, 17), rnd.uniform(1, 5.0)), rnd.uniform(1.2, 2.3)
        sphere("bush", loc, sc * 0.95, bush, None, 20, 14)
        o = bpy.data.objects.new("leaves", kinds[i % 4])
        COL.objects.link(o)
        o.location, o.scale, o.rotation_euler = loc, (sc,) * 3, (0, 0, rnd.uniform(0, 6))


def oil_can(loc, rot):  # returns the can (origin = centre of its base)
    g = empty("can", loc)
    g.rotation_euler = rot
    lathe("tin", [(0, 0), (0.5, 0), (0.54, 0.03), (0.54, 0.09), (0.51, 0.12), (0.51, 1.28), (0.54, 1.31), (0.54, 1.37), (0.5, 1.4), (0, 1.4)], CANRED, g)
    lathe("band", [(0.514, 0.34), (0.518, 0.35), (0.518, 1.02), (0.514, 1.03)], WHITE, g)
    c = lathe("cap", [(0.0, 0.2), (0.13, 0.2), (0.15, 0.17), (0.15, 0.0)], CANCAP, g, 40)
    c.location = (0.2, 0, 1.4)
    for txt, z, size, m in (("RACING", 0.74, 0.24, BLACK), ("OIL", 0.42, 0.33, mat("ink", (0.8, 0.02, 0.02), 0.4))):
        cu = bpy.data.curves.new(txt, "FONT")
        cu.body = txt
        cu.align_x = "CENTER"
        cu.size = size
        cu.offset = 0.008
        cu.materials.append(m)
        o = bpy.data.objects.new(txt, cu)
        COL.objects.link(o)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bpy.data.objects.remove(o)
        for vv in me.vertices:  # wrap around the tin, facing +X
            a = vv.co.x / 0.522
            vv.co = (0.522 * math.cos(a), 0.522 * math.sin(a), vv.co.y + z)
        t = bpy.data.objects.new(txt, me)
        COL.objects.link(t)
        t.parent = g
    return g


# ---------------------------------------------------------------- light, sky, camera
def world():
    w = bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    L.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.42, 0.74, 1.0, 1)
    e[1].position, e[1].color = 0.4, (0.02, 0.2, 0.85, 1)
    noise, cr, mix = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB"), N.new("ShaderNodeMix")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 4.2)
    L.new(tc.outputs["Generated"], mp.inputs[0])
    L.new(mp.outputs[0], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = 1.7
    noise.inputs["Detail"].default_value = 6
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.5, 0.64
    L.new(noise.outputs[0], cr.inputs[0])
    mix.data_type = "RGBA"
    L.new(cr.outputs[0], mix.inputs[0])
    ci = [s for s in mix.inputs if s.type == "RGBA"]
    L.new(ramp.outputs[0], ci[0])
    ci[1].default_value = (1.75, 1.75, 1.8, 1)
    L.new(next(s for s in mix.outputs if s.type == "RGBA"), bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.62


def sun():
    d = bpy.data.lights.new("sun", "SUN")
    d.energy = 4.2
    d.angle = 0.05
    d.color = (1, 0.93, 0.8)
    o = bpy.data.objects.new("sun", d)
    COL.objects.link(o)
    o.rotation_euler = Vector((-0.8, 0.75, -0.8)).to_track_quat("-Z", "Y").to_euler()
    k = bpy.data.lights.new("rim", "AREA")
    k.energy, k.size, k.color = 420, 4, (1, 0.85, 0.65)
    r = bpy.data.objects.new("rim", k)
    COL.objects.link(r)
    r.location = (-4, -3.4, 4.6)
    r.rotation_euler = (Vector((0, 0, 0.8)) - r.location).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens, fstop, focus):
    d = bpy.data.cameras.new("cam")
    d.lens = lens
    d.sensor_fit = "VERTICAL"
    d.sensor_height = 36
    d.dof.use_dof = True
    d.dof.focus_distance = (Vector(focus) - Vector(loc)).length
    d.dof.aperture_fstop = fstop
    o = bpy.data.objects.new("cam", d)
    COL.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = o
    return o


def render_settings():
    r = scene.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, SCALE
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.12
    r.image_settings.file_format = "PNG"


if SHOT != "anim":
    world()
    sun()
    garden()
    bug = ladybug(CAR)
    if CAR:
        bug.rotation_euler = (0, 0, 0.6)
        camera((11.0, -1.2, 3.7), (0, 0.0, 0.85), 50, 0.16, (1.6, 0.6, 0.9))
    else:
        bug.rotation_euler = (0, 0, -0.5)
        oil_can((0.9, 1.75, 0.0), (0, 0, 0.1))
        camera((11.0, 0.6, 3.2), (0, 0.38, 0.95), 50, 0.16, (1.3, -0.4, 1.0))

    render_settings()
    scene.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print("DONE", OUT)
