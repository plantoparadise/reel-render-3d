"""a001 "BUG-ATTI": the animation. Renders frames f0..f1 (inclusive, all inside ONE shot).
usage: blender -b --factory-startup -P anim.py -- anim <outdir> <scale%> <samples> <f0> <f1> [step]
Timed to voice.wav (24 fps). Shots: eat, spit, knees, drink, bugatti."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector

import scene as S

FPS = 24
SHOTS = [("eat", 0.0, 2.5), ("spit", 2.5, 3.95), ("knees", 3.95, 8.6), ("drink", 8.6, 11.85), ("bugatti", 11.85, 18.2)]
a = S.args
OUTDIR, F0, F1 = a[1], int(a[4]), int(a[5])
STEP = int(a[6]) if len(a) > 6 else 1
shot, T0, T1 = next(s for s in SHOTS if s[1] <= F0 / FPS + 1e-6 < s[2])
ANIM, VALUES = [], []  # objects keyed on every frame, value nodes keyed on every frame
empty, sphere, tube, lathe, box, mat, obj = S.empty, S.sphere, S.tube, S.lathe, S.box, S.mat, S.obj


# ---------------------------------------------------------------- small maths
def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t, a, b):
    x = cl((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def back(t, a, b, k=1.9):
    """0 → 1 with overshoot"""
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
        o.rotation_euler = rot
    if scale is not None:
        k = scale if not isinstance(scale, (int, float)) else (scale,) * 3
        o.scale = [max(1e-4, v) for v in k]


def value_mix(m, color):
    """material tint driven by one number (0 = normal colour, 1 = `color`)"""
    nt = m.node_tree
    b = S.bsdf(m)
    val, mix = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    ins = [i for i in mix.inputs if i.type == "RGBA"]
    link = b.inputs["Base Color"].links
    if link:
        nt.links.new(link[0].from_socket, ins[0])
    else:
        ins[0].default_value = b.inputs["Base Color"].default_value
    ins[1].default_value = (*color, 1)
    nt.links.new(val.outputs[0], mix.inputs[0])
    nt.links.new(next(o for o in mix.outputs if o.type == "RGBA"), b.inputs["Base Color"])
    val.outputs[0].default_value = 0
    VALUES.append(val.outputs[0])
    return val.outputs[0]


# ---------------------------------------------------------------- the bird (faces +X, feet on z=0)
def feather_mat(name, dark, light):
    m = mat(name, light, 0.62, sheen=0.35)
    nt = m.node_tree
    g, ramp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    nt.links.new(g.outputs["Random Per Island"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], S.bsdf(m).inputs["Base Color"])
    return m


def coat(parent, loc, scale, m, n, length, width, seed, flow=(-0.45, 0, -1), keep=None):
    """an ellipsoid covered with small overlapping feathers"""
    r = random.Random(seed)
    v, f, fl = [], [], Vector(flow)
    for _ in range(n):
        p = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        if keep and not keep(p):
            continue
        c = Vector((p.x * scale[0], p.y * scale[1], p.z * scale[2]))
        nn = Vector((p.x / scale[0], p.y / scale[1], p.z / scale[2])).normalized()
        d = fl - nn * fl.dot(nn) + Vector((r.gauss(0, 0.12), r.gauss(0, 0.12), r.gauss(0, 0.12)))
        d = (d - nn * d.dot(nn)).normalized()
        u = nn.cross(d)
        L, W, b0 = length * r.uniform(0.8, 1.25), width * r.uniform(0.85, 1.15), len(v)
        for k, w, h in ((0, 0.45, -0.01), (0.35, 1.0, 0.03), (0.75, 0.75, 0.05)):
            v += [tuple(c + d * L * k - u * W * w + nn * h), tuple(c + d * L * k + nn * (h + 0.02)), tuple(c + d * L * k + u * W * w + nn * h)]
        v.append(tuple(c + d * L + nn * 0.045))
        for q in (0, 3):
            f += [(b0 + q, b0 + q + 1, b0 + q + 4, b0 + q + 3), (b0 + q + 1, b0 + q + 2, b0 + q + 5, b0 + q + 4)]
        f += [(b0 + 6, b0 + 7, b0 + 9), (b0 + 7, b0 + 8, b0 + 9)]
    sphere("under", loc, scale, m, parent)
    o = obj("coat", v, f, m, parent)
    o.location = loc
    return o


def beak(parent, m, up):
    v, f, nx, na = [], [], 16, 24
    for i in range(nx + 1):
        t = i / nx
        w, h = 0.36 * (1 - t) ** 0.62 + 0.004, (0.27 if up else 0.15) * (1 - t) ** 0.62 + 0.004
        for j in range(na):
            an = 2 * math.pi * j / na
            sn = math.sin(an)
            z = h * sn if (sn > 0) == up else h * sn * 0.12
            v.append((0.92 * t, w * math.cos(an), z - (0.13 * t * t if up else -0.02 * t)))
    for i in range(nx):
        for j in range(na):
            q, b = i * na + j, i * na + (j + 1) % na
            f.append((q, b, b + na, q + na))
    return obj("beak", v, f, m, parent)


def make_bird():
    blue = feather_mat("blue", (0.01, 0.09, 0.52), (0.05, 0.36, 0.95))
    pale = feather_mat("pale", (0.55, 0.68, 0.86), (0.93, 0.95, 0.98))
    orange = mat("orange", (1.0, 0.38, 0.02), 0.35, coat=0.5)
    B = {}
    root = B["root"] = track(empty("bird"))
    for s in (1, -1):
        tube("shin", [(0.0, s * 0.4, 1.0), (-0.08, s * 0.42, 0.5), (0, s * 0.42, 0.06)], 0.075, orange, root)
        for d in (-0.45, 0, 0.45):
            tube("toe", [(0, s * 0.42, 0.07), (0.3 * math.cos(d), s * 0.42 + 0.3 * math.sin(d), 0.12), (0.55 * math.cos(d), s * 0.42 + 0.55 * math.sin(d), 0.03)], 0.06, orange, root)
        tube("toe", [(0, s * 0.42, 0.07), (-0.3, s * 0.42, 0.04)], 0.055, orange, root)
    hip = B["hip"] = track(empty("hipb", (0, 0, 1.25), root))
    coat(hip, (0, 0, 0.62), (0.98, 0.95, 1.12), blue, 2600, 0.3, 0.1, 1, keep=lambda p: not (p.x > 0.35 and abs(p.y) < 0.62 and p.z < 0.6))
    coat(hip, (0.1, 0, 0.55), (0.93, 0.8, 0.98), pale, 1300, 0.26, 0.09, 2, keep=lambda p: p.x > 0.05)
    for s in (1, -1):
        w = track(empty("wing", (0.1, s * 0.88, 1.05), hip))
        B.setdefault("wings", []).append((w, s))
        coat(w, (-0.2, s * 0.1, -0.42), (0.62, 0.15, 0.62), blue, 700, 0.42, 0.12, 5, flow=(-0.9, 0, -0.8))
        for i in range(5):
            e = sphere("quill", (-0.52 - i * 0.09, s * 0.1, -0.62 - 0.12 * (4 - i) + 0.1), (0.46, 0.05, 0.12), blue, w, 20, 12)
            e.rotation_euler = (0, -0.75 + i * 0.1, 0)
    for i in range(5):
        e = sphere("tail", (-1.25, (i - 2) * 0.16, 0.28), (0.72, 0.15, 0.045), blue, hip, 20, 12)
        e.rotation_euler = (0, -0.35, -(i - 2) * 0.16)
    neck = B["neck"] = track(empty("neck", (0.12, 0, 1.55), hip))
    coat(neck, (0, 0, 0.0), (0.6, 0.6, 0.5), blue, 500, 0.24, 0.09, 8)
    head = B["head"] = track(empty("headb", (0.08, 0, 0.62), neck))
    coat(head, (0, 0, 0), (0.74, 0.74, 0.72), blue, 1500, 0.2, 0.075, 3, flow=(-1, 0, -0.25), keep=lambda p: p.x < 0.72)
    B["cheeks"] = []
    for s in (1, -1):
        c = track(empty("cheekb", (0.34, s * 0.5, -0.24), head))
        coat(c, (0, 0, 0), (0.3, 0.24, 0.26), pale, 260, 0.14, 0.06, 4, flow=(-1, 0, -0.4))
        B["cheeks"].append(c)
    face = empty("face", (0.1, 0, -0.14), head)
    face.scale = (1.42,) * 3
    S.HANDLES.pop("eyes", None)
    for s in (1, -1):
        S.eye(face, s, (0, 0), 0.0)
    B["eyes"] = S.HANDLES.pop("eyes")
    for e in B["eyes"]:
        track(*e)
    up = B["beak"] = track(empty("bk", (0.6, 0, -0.14), head))
    beak(up, orange, True)
    jaw = B["jaw"] = track(empty("jaw", (0.6, 0, -0.17), head))
    beak(jaw, orange, False)
    B["tongue"] = track(empty("tg", (0.1, 0, 0.0), jaw))
    sphere("tongueb", (0.3, 0, 0.075), (0.34, 0.16, 0.055), S.TONGUE, B["tongue"])
    sphere("throat", (0.02, 0, -0.01), (0.12, 0.27, 0.17), S.MOUTH, up)
    for i, x in enumerate((0.12, -0.05, -0.22)):
        q = sphere("crest", (x - 0.13, 0, 0.86 - i * 0.03), (0.09, 0.05, 0.3 - i * 0.04), blue, head, 16, 10)
        q.rotation_euler = (0, -0.5 - i * 0.28, 0)
    B["sick"] = value_mix(blue, (0.2, 0.5, 0.06))
    B["sick2"] = value_mix(pale, (0.5, 0.66, 0.16))
    B["dust"] = [value_mix(m, (0.022, 0.02, 0.02)) for m in (blue, pale, orange)]
    return B


def bird_pose(B, pitch=0.0, neck=0.0, head=0.0, yaw=0.0, jaw=0.0, lid=0.0, look=(0, 0), wing=0.0, cheeks=1.0, tongue=0.0, eye=1.0, roll=0.0):
    put(B["hip"], rot=(0, pitch, 0))
    put(B["neck"], rot=(0, neck, 0))
    put(B["head"], rot=(roll, head, yaw))
    put(B["beak"], rot=(0, -jaw * 0.35, 0))
    put(B["jaw"], rot=(0, jaw * 0.75, 0))
    put(B["tongue"], rot=(0, -0.05 - tongue * 0.16, 0), scale=(0.85 + tongue * 0.2, 1, 1 + 0.3 * tongue))
    for w, s in B["wings"]:
        put(w, rot=(s * wing, 0, 0))
    for c in B["cheeks"]:
        put(c, scale=cheeks)
    eyes_pose(B["eyes"], lid, look, eye)


def eyes_pose(eyes, lid, look=(0, 0), size=1.0):
    """lid: 0 open … 1 closed"""
    for i, (e, g, l) in enumerate(eyes):
        side = 1 if i == 0 else -1
        put(e, scale=size)
        put(g, rot=(0, -look[1], look[0] - side * 0.2))
        put(l, rot=(0, -0.75 + lid * 2.1, 0))


# ---------------------------------------------------------------- the ladybug's moving parts
def make_bug(car=False):
    S.ladybug(car)
    H = dict(S.HANDLES)
    track(H["root"], H["body"], H["head"], H["top"], *H["hinges"])
    for h, *_ in H.get("legs", []):
        track(h)
    for w, _ in H.get("wheels", []):
        w.rotation_mode = "XYZ"
        track(w)
    for e in H["eyes"]:
        track(*e)
    return H


def walk(H, t, speed=7.0, amp=0.35):
    for i, (h, _, s, x) in enumerate(H["legs"]):
        ph = t * speed + (0 if (i % 3) % 2 == (s > 0) else math.pi)
        put(h, rot=(s * max(0, math.sin(ph)) * 0.22 * amp / 0.35, 0, math.cos(ph) * amp * s * 0.8))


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


def burst(ps, t, t0, centre, size=1.0, spread=1.6, life=0.9, up=0.6):
    """cartoon smoke: balls that jump out, then shrink away"""
    for i, (o, _) in enumerate(ps):
        r = random.Random(i * 7 + 3)
        an, el, d = r.uniform(0, 6.283), r.uniform(-0.1, 1.2), r.uniform(0.55, 1.0)
        dirv = Vector((math.cos(an) * math.cos(el), math.sin(an) * math.cos(el), math.sin(el)))
        k = (t - t0) / (life * r.uniform(0.75, 1.15))
        if k <= 0 or k >= 1:
            put(o, (0, 0, -5), None, 0)
            continue
        out = 1 - (1 - k) ** 3
        put(o, Vector(centre) + dirv * spread * d * out + Vector((0, 0, up * k)), None, size * r.uniform(0.35, 0.62) * min(1, k * 9) * (1 - k ** 2.2))


def trail(ps, t, t0, t1, where, size=0.5, life=0.7, drift=(0, 0, 0.8)):
    """continuous smoke from a moving point; where(time) → position"""
    n = len(ps)
    for i, (o, _) in enumerate(ps):
        r = random.Random(i * 13 + 5)
        period = life
        phase = i / n * period
        born = math.floor((t - phase) / period) * period + phase
        k = (t - born) / life
        if born < t0 or born > t1 or not 0 < k < 1:
            put(o, (0, 0, -5), None, 0)
            continue
        off = Vector((r.uniform(-0.3, 0.3), r.uniform(-0.45, 0.45), r.uniform(-0.05, 0.2)))
        put(o, where(born) + off + Vector(drift) * k, None, size * r.uniform(0.6, 1.1) * min(1, k * 5) * (1 - k ** 2))


CAM = {}


def cam(loc, target, lens=50, f=0.16, focus=None):
    o = CAM.get("o")
    if not o:
        o = CAM["o"] = track(S.camera(loc, target, lens, f, target))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    d = o.data
    d.lens = lens
    d.dof.aperture_fstop = f
    d.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(loc)).length


# ---------------------------------------------------------------- shot 1: the bird eats the ladybug
def shot_eat():
    S.garden()
    bug, bird = make_bug(), make_bird()
    BS, BP, BA = 1.3, Vector((-1.9, 1.75, 0)), -0.86
    end = Vector((0.55, -1.05, 0))  # the ladybug sits here, minding its own business
    far = BP - Vector((math.cos(BA), math.sin(BA), 0)) * 4.6
    HOPS = ((-0.1, 0.36), (0.4, 0.76), (0.8, 1.14))

    def pose(t):
        p = end
        hop = sum(ease(t, *h) for h in HOPS) / 3
        air = sum(bump(t, *h) for h in HOPS)
        squash = sum(bump(t, h[1] - 0.02, h[1] + 0.12) for h in HOPS)
        seen = ease(t, 1.35, 1.5)  # it notices: freezes, looks up
        gone = ease(t, 1.86, 2.0)
        reach = ease(t, 1.5, 1.82) - ease(t, 2.02, 2.4)
        anticip = bump(t, 1.2, 1.62)
        put(bird["root"], vlerp(far, BP, hop) + Vector((0, 0, 0.95 * air)), (0, 0, BA), (BS * (1 + 0.05 * squash), BS * (1 + 0.05 * squash), BS * (1 - 0.09 * squash)))
        bird_pose(bird, pitch=-0.22 * anticip + 1.75 * reach + 0.05 * math.sin(t * 5) * (1 - reach), neck=-0.35 * reach + 0.12 * anticip,
                  head=0.32 - 0.82 * reach, jaw=1.15 * (ease(t, 1.5, 1.72) - ease(t, 1.9, 2.0)),
                  lid=0.12 if t < 1.0 else 0.0, look=(0.0, -0.22 * (1 - reach)), wing=0.1 + 0.9 * reach + air * (0.75 + 0.55 * math.sin(t * 44)), cheeks=1 + 0.55 * gone)
        put(bug["root"], p + Vector((0, 0, 0.55 * gone)), (0, 0, 0.28), 1 - gone)
        put(bug["body"], rot=(0.05 * math.sin(t * 8) * (1 - seen), 0, 0), scale=(1, 1, 1 + 0.035 * math.sin(t * 16) * (1 - seen)))
        put(bug["head"], rot=(0.16 * math.sin(t * 8) * (1 - seen), -0.28 * seen, 0.45 * seen - 0.3 * (1 - seen)))
        walk(bug, 0, 0, 0.0)
        eyes_pose(bug["eyes"], max(0.1 * (1 - seen), bump(t, 0.55, 0.7)), (0.4 * seen - 0.25 * (1 - seen), 0.25 * seen), 1 + 0.16 * seen)
        cam((12.6 - 0.35 * t, -0.2, 3.3), (-0.4, 0.28, 2.35 - 0.12 * t), 43, 0.2, (0.4, -0.6, 1.2))
    return pose


# ---------------------------------------------------------------- shot 2: it spits it back out
def shot_spit():
    S.garden()
    bug, bird = make_bug(), make_bird()
    yel = mat("juice", (0.95, 0.72, 0.02), 0.12, coat=1)
    drops = [track(sphere("dr", (0, 0, -5), 1, yel, None, 16, 12)) for _ in range(26)]
    BS, BP = 1.3, Vector((-1.6, 0.7, 0))

    def pose(t):
        sp = 0.42
        gag = ease(t, 0.05, 0.3) * (1 - ease(t, sp, sp + 0.08))
        out = ease(t, sp, sp + 0.07)
        yuck = ease(t, sp + 0.25, sp + 0.4)
        shake = math.sin(t * 60) * 0.035 * gag + math.sin(t * 38) * 0.11 * yuck * (1 - ease(t, 1.1, 1.4))
        put(bird["root"], BP, (0, 0, -0.28), BS)
        rec = bump(t, sp, sp + 0.35)
        bird_pose(bird, pitch=-0.16 * gag + 0.34 * out * (1 - yuck) + 0.1 * yuck, neck=-0.1 * gag + 0.2 * rec, head=-0.12 * gag + 0.12 * out, yaw=shake, roll=shake * 0.7,
                  jaw=1.25 * out - 0.45 * yuck, lid=0.0 if not yuck else 0.42, look=(0, -0.1 * yuck), wing=0.25 * gag + 1.1 * rec, cheeks=1.5 + 0.55 * gag - 0.6 * out,
                  tongue=yuck, eye=1 + 0.3 * gag + 0.12 * rec)
        for v in ("sick", "sick2"):
            bird[v].default_value = 0.85 * max(gag, 0.8 * yuck, out * 0.8)
        mouth = Vector((0.75, 0.1, 3.75))
        k = cl((t - sp) / 0.62)
        fly = mouth + Vector((7.4 * k, -2.9 * k, 1.5 * k - 3.4 * k * k))
        put(bug["root"], fly if t > sp else (0, 0, -9), (t * 9, t * 13, t * 7), 0.25 + 0.75 * cl(k * 4))
        walk(bug, t, 30, 0.6)
        eyes_pose(bug["eyes"], 0, (0.2 * math.sin(t * 40), 0.2 * math.cos(t * 40)), 1.2)
        for i, d in enumerate(drops):
            r = random.Random(i)
            kk = (t - sp - r.uniform(0, 0.16)) / 0.7
            if not 0 < kk < 1:
                put(d, (0, 0, -9), None, 0)
                continue
            put(d, mouth + Vector((r.uniform(1.5, 5.5) * kk, r.uniform(-2.4, 1.1) * kk, r.uniform(0.0, 1.9) * kk - 3.6 * kk * kk)), None, r.uniform(0.05, 0.13))
        push = bump(t, sp, sp + 0.25) * 0.06
        cam((10.6 - 0.5 * ease(t, 0, 0.4), -0.6 + push, 3.9), (-0.8, 0.25, 3.45 + push), 58, 0.2, (0.2, 0.3, 3.6))
    return pose


# ---------------------------------------------------------------- shot 3: the fact, on a studio stand
def studio():
    w = bpy.data.worlds.new("st")
    S.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc, sep, ramp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    L.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.95, 0.5, 0.75, 1)
    e[1].position, e[1].color = 0.42, (0.2, 0.12, 0.75, 1)
    L.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.8
    fl = mat("floor", (0.24, 0.16, 0.72), 0.25, coat=0.3)
    obj("floor", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], fl)
    grid = mat("grid", (0.75, 0.65, 1.0), 0.4, emit=0.5)
    for i in range(-14, 15):
        box("g", (-6, i * 1.6, 0.004), (44, 0.03, 0.006), grid, None, 0.001)
        box("g", (i * 1.6 - 6, 0, 0.004), (0.03, 44, 0.006), grid, None, 0.001)
    white, pink = mat("ped", (0.93, 0.9, 0.96), 0.3, coat=0.5), mat("ped2", (1.0, 0.42, 0.3), 0.3, coat=0.5)
    lathe("ped", [(0, 1.3), (2.15, 1.3), (2.25, 1.27), (2.28, 1.2), (2.25, 1.02), (2.15, 1.0)], white, None, 96)
    lathe("band", [(2.12, 1.02), (2.14, 0.85), (2.12, 0.7)], pink, None, 96)
    lathe("base", [(2.1, 0.72), (2.45, 0.7), (2.55, 0.62), (2.6, 0.1), (2.7, 0.0)], white, None, 96)


def shot_knees():
    studio()
    S.sun()
    bug = make_bug()
    yel = mat("juice", (1.0, 0.68, 0.0), 0.08, coat=1, emit=0.12)
    knees = []
    turn = -0.55
    base = Vector((0, 0, 1.3))
    R = Matrix.Rotation(turn, 3, "Z")
    for h, k, s, x in bug["legs"]:
        knees.append(base + R @ (Vector((x, s * 0.6, -0.12 + 0.62)) + Vector(k)))
    hero = max(knees, key=lambda q: q.x + q.y * 0.25)
    order = sorted(knees, key=lambda q: (q - hero).length)
    drops = [[track(sphere("dr", (0, 0, -5), 1, yel, None, 24, 16)) for _ in range(3)] for _ in order]
    blobs = [track(sphere("bl", (0, 0, -5), 1, yel, None, 24, 16)) for _ in order]
    pud = [track(sphere("pd", (0, 0, -5), 1, yel, None, 32, 12)) for _ in order]

    def pose(t):
        leak = 0.8  # "leak"
        shock = ease(t, leak, leak + 0.2)
        put(bug["root"], base + Vector((0, 0, 0.35 * bump(t, 0, 0.3) + 0.06 * bump(t, leak, leak + 0.25))), (0, 0, turn), back(t, -0.05, 0.3) if t < 0.35 else 1)
        put(bug["head"], rot=(0, 0.1 * shock, 0.12 * math.sin(t * 3) + 0.38 * ease(t, 1.2, 1.7)))
        put(bug["body"], scale=(1, 1, 1 + 0.025 * math.sin(t * 7)))
        walk(bug, 0, 0, 0.0)
        blink = bump(t, 0.45, 0.6) + bump(t, 2.3, 2.45)
        eyes_pose(bug["eyes"], max(blink, 0.12), (0.3 * ease(t, 1.2, 1.6), -0.3 * ease(t, 1.2, 1.6)), 1 + 0.14 * shock * (1 - ease(t, 1.4, 1.8)))
        for i, (kn, ds, bl, pu) in enumerate(zip(order, drops, blobs, pud)):
            st = leak + i * 0.09
            g = ease(t, st, st + 0.35)
            per = 0.62 + 0.05 * i
            swell = ((t - st) / per) % 1 if t > st else 0
            put(bl, kn + Vector((0.02, 0, -0.03)), None, (0.115 * g, 0.115 * g, (0.105 + 0.07 * swell) * g))
            for j, d in enumerate(ds):
                q = (t - st) / per - j / 3 * 0 - j
                q = q % 3 if t > st + 0.2 else -1
                if not 0 < q < 0.75:
                    put(d, (0, 0, -9), None, 0)
                    continue
                z = kn.z - 0.13 - 3.2 * (q * per) ** 2 * 1.4
                put(d, (kn.x + 0.02, kn.y, z) if z > 1.34 else (0, 0, -9), None, (0.06, 0.06, 0.085))
            sz = 0.42 * ease(t, st + 0.5, st + 3.2)
            put(pu, (kn.x + 0.02, kn.y, 1.302), None, (sz, sz * 0.9, 0.022 if sz > 0.01 else 0))
        z = ease(t, 2.75, 3.6)  # "from their knees": push in on the knee
        orbit = lerp(-0.12, 0.1, t / 4.65)
        wide = Vector((10.8 * math.cos(orbit), 10.8 * math.sin(orbit), 3.9))
        close = hero + Vector((3.7, 0.55, 0.55))
        tgt = vlerp((0, 0.1, 2.0), hero + Vector((-0.1, -0.18, 0.02)), z)
        cam(vlerp(wide, close, z), tgt, lerp(50, 62, z), lerp(0.2, 0.22, z), vlerp((1.2, 0, 2.0), hero, z))
    return pose


# ---------------------------------------------------------------- shot 4: a whole can of racing oil
def shot_drink():
    S.garden()
    bug = make_bug()
    can = track(S.oil_can((0, 0, 0), (0, 0, 0)))
    can.rotation_mode = "XYZ"
    oil = mat("oil", (0.16, 0.055, 0.004), 0.05, coat=1)
    stream = track(sphere("stream", (0, 0, -9), 1, oil, None, 24, 16))
    drips = [track(sphere("dp", (0, 0, -9), 1, oil, None, 14, 10)) for _ in range(12)]
    heading = 1.12
    R = Matrix.Rotation(heading, 3, "Z")

    def pose(t):
        up = ease(t, 0.55, 0.95) - ease(t, 2.55, 2.8)
        pour = ease(t, 1.05, 1.25) - ease(t, 2.3, 2.45)
        full = ease(t, 1.2, 2.4)
        rumble = ease(t, 2.6, 2.9)
        base = Vector((-0.5, -0.75, 0))
        gulp = math.sin(t * 16) * 0.035 * pour
        put(bug["root"], base + Vector((0.03 * math.sin(t * 50), 0.03 * math.cos(t * 43), 0)) * rumble, (0, 0, heading))
        put(bug["body"], (0, 0, 0.62 + 0.42 * up), (0, -0.62 * up, 0), (1 + 0.1 * full, 1 + 0.22 * full + gulp, 1 + 0.25 * full + gulp))
        put(bug["head"], rot=(0, -0.3 * pour, 0.3 * (1 - ease(t, 0.4, 0.7))), scale=1.12 - 0.05 * full)
        for h, _, s, x in bug["legs"]:
            front = x > 0.5
            put(h, rot=(s * (0.25 * full if not front else 0.45 * up), 0.62 * up * (0 if front else 1), s * (-0.55 * up if front else 0)))
        wide_eye = 1 + 0.12 * ease(t, 0.1, 0.4) + 0.12 * rumble
        eyes_pose(bug["eyes"], 0.75 * pour, (0.35 * (1 - ease(t, 0.5, 0.8)) + 0.25 * rumble * math.sin(t * 30), 0.05), wide_eye)
        # the can: stands in front, jumps up, tips over the mouth, is thrown away
        stand = base + R @ Vector((3.0, 0.15, 0))
        mouth = base + R @ Vector((1.72, 0, 2.02))
        ax = (R @ Vector((-0.62, 0, -0.78))).normalized()
        tipped = mouth + Vector((0, 0, 0.22)) - ax * 1.6
        ang = 2.24 * ease(t, 0.6, 1.1)
        loc = vlerp(stand, tipped, ease(t, 0.55, 1.05)) + Vector((0, 0, 0.8 * bump(t, 0.55, 1.05)))
        thrown = cl((t - 2.5) / 0.6)
        if thrown > 0:
            loc = tipped + Vector((-1.5, 4.8, 1.2)) * thrown + Vector((0, 0, 1.8 * thrown - 3.5 * thrown ** 2))
        q = Matrix.Rotation(heading, 4, "Z") @ Matrix.Rotation(-ang - thrown * 7, 4, "Y") @ Matrix.Rotation(-heading - 0.05, 4, "Z")
        put(can, loc, q.to_euler("XYZ", can.rotation_euler))
        top = tipped + ax * 1.6
        if pour > 0.01:
            c = (top + mouth) / 2 + Vector((0, 0, -0.1))
            put(stream, c, (0, 0, 0), (0.085 + 0.012 * math.sin(t * 40), 0.085, 0.36 * pour))
        else:
            put(stream, (0, 0, -9), None, 0)
        for i, d in enumerate(drips):
            r = random.Random(i)
            k = ((t * 1.7 + r.random()) % 1)
            if pour < 0.5:
                put(d, (0, 0, -9), None, 0)
                continue
            put(d, mouth + Vector((r.uniform(-0.1, 0.9) * k, r.uniform(-0.7, 0.7) * k, 0.5 * k - 2.2 * k * k)), None, r.uniform(0.03, 0.06))
        z = ease(t, 0.3, 1.4)
        cam((lerp(12.2, 11.0, z), 0.5, 3.4), (0, lerp(0.35, 0.25, z), lerp(1.55, 1.85, z)), 50, 0.18, (0.5, -0.1, 1.5))
    return pose


# ---------------------------------------------------------------- shot 5: BUG-ATTI
def shot_bugatti():
    S.garden()
    bug, car, bird = make_bug(), make_bug(True), make_bird()
    sm = smoke_mat()
    boom, exh, exh2 = puffs(70, sm, 1), puffs(54, sm, 2), puffs(44, sm, 3)
    fl_o, fl_i = mat("flameo", (1.0, 0.2, 0.008), 0.5, emit=3.2), mat("flamei", (1.0, 0.75, 0.25), 0.5, emit=9)
    flames = [(track(sphere("fo", (0, 0, -9), 1, fl_o, None, 20, 14)), track(sphere("fi", (0, 0, -9), 1, fl_i, None, 20, 14)), s) for s in (1, -1)]
    fire = puffs(40, smoke_mat("fire", (0.9, 0.2, 0.01), (1.0, 0.24, 0.012, 1), 4.0), 4)
    soot = puffs(14, smoke_mat("soot", (0.05, 0.05, 0.055), (0.2, 0.2, 0.22, 1), 0.05), 5)
    wick = [track(sphere("wick", (0, 0, -9), 1, fl_o, None, 20, 14)), track(sphere("wicki", (0, 0, -9), 1, fl_i, None, 20, 14))]
    for w in wick:
        w.parent = bird["head"]
    heading = 0.6
    R = Matrix.Rotation(heading, 3, "Z")
    base = Vector((-0.2, 0.1, 0))
    POOF, OPEN, GO, LIM = 0.68, 0.98, 3.75, 2.6  # LIM: launch control, "watatata"

    def drive(t):
        if t < GO:
            return -0.45 * ease(t, GO - 0.35, GO)
        x = t - GO
        return -0.45 + 2.0 * x + 19 * x * x

    def tailpos(t):
        return base + R @ Vector((drive(t) - 2.2, 0, 0.35))

    def pose(t):
        # the bug swells and shakes…
        sh = ease(t, 0, 0.5)
        fat = 1.18 + 0.3 * ease(t, 0.2, POOF)
        on = 1 if t < POOF + 0.02 else 0
        put(bug["root"], base + Vector((math.sin(t * 90), math.cos(t * 77), abs(math.sin(t * 60)))) * 0.05 * sh, (0, 0, heading), on)
        put(bug["body"], scale=(fat * 0.95, fat, fat))
        put(bug["head"], rot=(0.1 * math.sin(t * 70) * sh, 0, 0.1 * math.sin(t * 55)))
        eyes_pose(bug["eyes"], 0, (0.3 * math.sin(t * 45), 0.2 * math.cos(t * 50)), 1.12 + 0.25 * sh)
        # …and is a car
        pop = 0 if t < POOF else 0.35 + 0.65 * back(t, POOF, POOF + 0.3, 2.6)
        rev = (0.45 * bump(t, 1.6, 2.2) + ease(t, LIM - 0.1, LIM + 0.05)) * (1 - ease(t, GO, GO + 0.1))
        jig = Vector((0, 0.018 * math.sin(t * 95), 0.022 * abs(math.sin(t * 80)))) * rev
        x = drive(t)
        hop = 0.55 * bump(t, POOF, POOF + 0.34)
        put(car["root"], base + R @ Vector((x, 0, 0)) + jig + Vector((0, 0, hop)), (0, 0, heading), pop if x < 16 else 0)
        put(car["body"], (0, 0, 0.62), (0.012 * math.sin(t * 60) * rev, -0.07 * ease(t, GO, GO + 0.15) + 0.03 * ease(t, GO - 0.35, GO) + 0.02 * math.sin(t * 50) * rev, 0))
        op = back(t, OPEN, OPEN + 0.3, 2.2) if t > OPEN else 0
        flap = 0.05 * math.sin(t * 40) * rev
        for (h, s) in zip(car["hinges"], (1, -1)):
            put(h, rot=(s * 0.35 * op, (0.62 + flap) * op, -s * 1.15 * op))
        spin = 26 * max(0, t - LIM) * ease(t, LIM, LIM + 0.35) + 20 * max(0, t - GO)
        for w, s in car["wheels"]:
            m = Matrix.Rotation(-math.pi / 2 * s, 4, "X") @ Matrix.Rotation(-spin * s if s > 0 else spin, 4, "Z")
            w.rotation_mode = "QUATERNION"
            w.rotation_quaternion = m.to_quaternion()
        put(car["head"], rot=(0, -0.08 * op + 0.02 * math.sin(t * 60) * rev, 0.12 * ease(t, 1.3, 1.6)))
        wink = bump(t, 2.05, 2.35)
        eyes_pose(car["eyes"], 0.24, (0.05, 0.0), 1)
        e, g, l = car["eyes"][0]
        put(l, rot=(0, -0.25 + 1.6 * wink, 0))
        # smoke
        burst(boom, t, POOF - 0.06, base + Vector((0.3, 0, 0.7)), 1.5, 2.1, 0.62)
        trail(exh, t, GO - 0.12, GO + 0.45, tailpos, 0.62, 0.62, tuple(R @ Vector((-1.4, 0, 0.75))))
        for i, (fo, fi, s) in enumerate(flames):  # it bangs on the limiter, 13 times a second
            pw = ((t - LIM) * 13 + 0.5 * i) % 1
            k = (1 - pw) ** 1.5 if LIM < t < GO + 0.3 else 0
            d = Vector((-0.72, -0.55 - 0.12 * i, 0.3 + 0.16 * i)).normalized()  # out to the side, where the camera sees them
            w = base + R @ (Vector((x - 1.95, -0.62, 0.42 + 0.12 * i)) + d * 1.1 * k) + jig
            rt = (R @ d).to_track_quat("X", "Z").to_euler("XYZ", fo.rotation_euler)
            put(fo, w if k > 0.05 else (0, 0, -9), rt, (1.15 * k, 0.32 * k, 0.32 * k))
            put(fi, w - R @ d * 0.45 * k if k > 0.05 else (0, 0, -9), rt, (0.72 * k, 0.2 * k, 0.2 * k))
        burst(exh2, t, GO + 0.02, base + Vector((-1.6, -0.7, 0.7)), 2.3, 2.4, 1.15, 1.2)
        # the bird, watching from behind; it takes all the dust
        BP = Vector((-3.7, -1.55, 0))
        hit = 1 if t > GO + 0.28 else 0
        heat = ease(t, LIM + 0.25, LIM + 0.5) * (1 - hit)  # the exhaust roasts it
        src = base + R @ Vector((x - 2.0, -0.2, 0.75)) if t < GO else base + R @ Vector((-2.3, -0.2, 0.75))
        for i, (o, _) in enumerate(fire):  # flame thrower: tail → bird, one blast per bang, a huge one at the start
            rr = random.Random(i * 5 + 1)
            big = t > GO - 0.05
            life = 0.42 if big else 0.3
            born = GO - 0.05 + 0.012 * i if big else math.floor((t - i / 40 * life) / life) * life + i / 40 * life
            k = (t - born) / life
            if not 0 < k < 1 or born < LIM + 0.2 or (not big and born > GO):
                put(o, (0, 0, -9), None, 0)
                continue
            goal = BP + Vector((0.9 + rr.uniform(-0.3, 0.3), rr.uniform(-1.0, 1.0), rr.uniform(0.9, 4.2 if big else 2.9)))
            put(o, src.lerp(goal, 1 - (1 - k) ** 1.7), None, (0.2 + (1.0 if big else 0.55) * k) * (1 - k ** 3))
        for i, (o, _) in enumerate(soot):  # it smokes afterwards
            k = (t * 0.9 + i / len(soot)) % 1
            rr = random.Random(i)
            put(o, BP + Vector((rr.uniform(-0.4, 0.5), rr.uniform(-0.8, 0.8), 3.7 + 1.9 * k)) if hit and t > GO + 0.6 else (0, 0, -9), None, 0.34 * math.sin(math.pi * k) ** 0.7)
        fk = back(t, GO + 0.75, GO + 0.95) * (1 + 0.16 * math.sin(t * 41) + 0.1 * math.sin(t * 67)) if t > GO + 0.75 else 0
        for o, q in zip(wick, (1.0, 0.55)):  # a candle on its head
            put(o, (-0.16 + 0.03 * math.sin(t * 23), 0.02 * math.sin(t * 31), 1.12 + 0.24 * q * fk) if fk else (0, 0, -40), (0.12 * math.sin(t * 19), 0, 0), (0.15 * q * fk, 0.15 * q * fk, 0.33 * q * fk))
        put(bird["root"], BP, (0, 0, 0.12), 1.12)
        wow = ease(t, POOF, POOF + 0.2)
        cough = bump(t, 5.35, 5.55) + bump(t, 5.62, 5.8)
        bl = bump(t, 4.85, 4.97) + bump(t, 5.05, 5.17)
        bird_pose(bird, pitch=-0.12 * wow * (1 - hit) - 0.13 * heat + 0.16 * cough, neck=0.1 * cough, head=0.18, yaw=0.12, jaw=0.75 * wow * (1 - hit) + 0.1 * hit + 0.6 * cough,
                  lid=max(bl, 0.12) if hit else 0.75 * heat, look=(0.1 * (1 - hit), 0.35 * ease(t, 5.0, 5.2) * (1 - ease(t, 5.3, 5.4)) - 0.12 * (1 - hit)), wing=0.35 * wow * (1 - hit) + 0.05, eye=1 + 0.22 * wow)
        for v in bird["dust"]:
            v.default_value = 0.97 if hit else 0.6 * ease(t, LIM + 0.3, GO)
        rum = (0.02 * rev + 0.09 * bump(t, GO, GO + 0.4) + 0.05 * bump(t, POOF, POOF + 0.25))
        jx, jz = math.sin(t * 83) * rum, math.cos(t * 71) * rum
        z = ease(t, GO + 0.5, GO + 1.0)  # end: settle on the dusty bird
        p = vlerp((11.6 - 0.5 * ease(t, 0.7, 1.4), -1.1, 3.3), (8.6, -1.3, 3.4), z) + Vector((0, jx, jz))
        side = 0.45 * (ease(t, LIM - 0.35, LIM) - ease(t, GO, GO + 0.35))  # make room for the flames
        cam(p + Vector((0.9 * side, -side, 0)), vlerp((-0.2, 0.2 - side, 1.75), (-3.5, -1.5, 2.75), z), lerp(48, 56, z), 0.2, vlerp((1.4, 0.7, 1.0), (-3.0, -1.5, 3.0), z))
    return pose


# ---------------------------------------------------------------- run
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
if shot != "knees":
    S.world()
    S.sun()
pose = {"eat": shot_eat, "spit": shot_spit, "knees": shot_knees, "drink": shot_drink, "bugatti": shot_bugatti}[shot]()
for f in range(F0 - 1, F1 + 2):
    pose(f / FPS - T0)
    for o in ANIM:
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
        o.keyframe_insert("scale", frame=f)
    for v in VALUES:
        v.keyframe_insert("default_value", frame=f)
    c = CAM["o"].data
    for path in ("lens", "dof.focus_distance", "dof.aperture_fstop"):
        c.keyframe_insert(path, frame=f)

S.render_settings()
S.scene.cycles.transparent_max_bounces = 24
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
