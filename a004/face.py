"""sculpted cartoon heads for the office guy: remake(H, style) replaces the simple head of kit.man()"""
from kit import *
import kit as K

STY = {
    "B": dict(prof=[(0, -.13), (.19, -.115), (.32, -.03), (.395, .1), (.415, .26), (.395, .44), (.375, .62), (.33, .78), (.21, .91), (0, .95)], sx=1.0, sy=1.0, eye=(.3, .168, .5), es=.76, ez=1.14, nose=(.44, 0, .335), ns=(.085, .078, .075), mouth=(.375, .115), mw=1.0, brow=(.415, .175, .70)),
    "C": dict(prof=[(0, -.2), (.17, -.185), (.3, -.1), (.375, .06), (.385, .25), (.36, .48), (.345, .7), (.31, .9), (.2, 1.05), (0, 1.1)], sx=1.02, sy=.96, eye=(.265, .165, .56), es=.7, ez=1.05, nose=(.44, 0, .34), ns=(.125, .095, .14), mouth=(.36, .04), mw=.9, brow=(.40, .175, .8)),
}
SK, SKD = mat("skB", (.9, .5, .33), .42, sss=.35), mat("skBd", (.72, .27, .18), .45, sss=.3)
HB, HC = mat("hrB", (.11, .035, .012), .3, coat=.5), mat("hrC", (.16, .15, .15), .4, sheen=.3)
TEETH, DARKM = mat("teeth", (.95, .94, .9), .15, coat=1), mat("dkm", (.09, .004, .008), .5)
IR = {"B": mat("irB", (.03, .3, .42), .15, coat=1), "C": mat("irC", (.2, .09, .02), .15, coat=1)}
WIRE = mat("wire", (.9, .62, .2), .2, metal=1)


def smooth(p, n=10):
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return [(max(0, r), z) for r, z in out + [p[-1]]]


def shell(name, st, line, thick, m, head):
    """hair: the head surface, a bit bigger, above the hair line(angle)"""
    pr, n, v, f = smooth(st["prof"]), 72, [], []
    top = pr[-1][1]
    k = 22
    for i in range(k + 1):
        for j in range(n):
            q = 2 * math.pi * j / n
            z0 = line(q if q < math.pi else q - 2 * math.pi)
            z = lerp(z0, top, (i / k) ** .8)
            r = next((lerp(a[0], b[0], (z - a[1]) / max(1e-6, b[1] - a[1])) for a, b in zip(pr, pr[1:]) if a[1] <= z <= b[1]), 0)
            t = thick * min(1, i / 2.5) + .004
            v.append(((r + t) * math.cos(q) * st["sx"], (r + t) * math.sin(q) * st["sy"], z + t * (i / k)))
    for i in range(k):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            f.append((a, b, b + n, a + n))
    return obj(name, v, f, m, head)


def slab(name, w, h, d, z0, z1, m, parent):
    """part of an ellipsoid between heights z0..z1 (teeth that follow the mouth)"""
    v, f, n, k = [], [], 24, 5
    for i in range(k + 1):
        z = lerp(z0, z1, i / k)
        c = math.sqrt(max(0, 1 - z * z))
        for j in range(n + 1):
            q = lerp(-1.35, 1.35, j / n)
            v.append((d * c * math.cos(q), w * c * math.sin(q), h * z))
    for i in range(k):
        for j in range(n):
            a = i * (n + 1) + j
            f.append((a, a + 1, a + n + 2, a + n + 1))
    return obj(name, v, f, m, parent)


# mouth shapes: w half width, up / dn opening above / below the line, c corners down (+) or up (-), p squareness, k wider at the bottom, te / lo teeth, z height
SHAPES = {   # j = how far the jaw drops
    "rest": dict(w=.105, up=.004, dn=.006, c=.012, p=2, k=0, te=.0, lo=.0, z=0, j=0),
    "scared": dict(w=.14, up=.06, dn=.1, c=.035, p=2.3, k=.06, te=.27, lo=.2, z=.02, j=.07),     # corners pulled down, both rows of teeth
    "scream": dict(w=.128, up=.075, dn=.17, c=.022, p=2.25, k=.08, te=.17, lo=.1, z=.03, j=.16),
    "ah": dict(w=.115, up=.035, dn=.1, c=.01, p=2.2, k=.04, te=.24, lo=.0, z=.01, j=.07),
    "oh": dict(w=.062, up=.05, dn=.075, c=.0, p=2.0, k=0, te=.0, lo=.0, z=.01, j=.05),
    "ee": dict(w=.15, up=.022, dn=.035, c=.02, p=2.8, k=0, te=.46, lo=.4, z=0, j=.01),
    "flat": dict(w=.12, up=.003, dn=.005, c=-.004, p=2, k=0, te=.0, lo=.0, z=0, j=0),
}
JZ = .22   # the jaw hinge height: everything below it stretches down


def jaw_down(z, j, zmin):
    return z if z >= JZ else z - j * ((JZ - z) / (JZ - zmin)) ** .8


def jaw_up(z, j, zmin):
    a, b = zmin, JZ
    if z >= JZ:
        return z
    for _ in range(24):
        m = (a + b) / 2
        a, b = (m, b) if jaw_down(m, j, zmin) < z else (a, m)
    return (a + b) / 2


def mouth(st, head, skull):
    """one mesh lying on the face, with a shape key per mouth shape; returns {name: key block}"""
    pr = smooth(st["prof"])
    z0 = st["mouth"][1] + .01

    zmin = pr[0][1]

    def fx(y, z, lift, j=0):
        z = jaw_up(z, j, zmin)
        r = next((lerp(a[0], b[0], (z - a[1]) / max(1e-6, b[1] - a[1])) for a, b in zip(pr, pr[1:]) if a[1] <= z <= b[1]), .1)
        return st["sx"] * math.sqrt(max(.0025, r * r - (y / st["sy"]) ** 2)) + lift

    N, K = 28, 5

    def verts(q):
        out = []

        def band(pad, t0, t1, lift, sm=1.0, bulge=0.0, dome=0.0):
            for i in range(K + 1):
                for j in range(N + 1):
                    c0 = -math.cos(math.pi * j / N)
                    u = c0 * sm
                    t = lerp(t0, lerp(t0, t1, math.sqrt(max(0, 1 - c0 * c0)) if dome else 1), i / K)          # 0 = lower lip, 1 = upper lip
                    e = max(0, 1 - abs(u) ** q["p"]) ** (1 / q["p"])
                    hi, lo = (q["up"] + pad) * e, -(q["dn"] + pad) * e
                    z = z0 + q["z"] - q["c"] * u * u * 1.0 + lerp(lo, hi, t)
                    y = (q["w"] + pad) * u * (1 + q["k"] * (.5 - t))
                    out.append((fx(y, z, lift + bulge * math.sin(math.pi * i / K) * e, q["j"]), y, z))
        band(.026, 0, 1, .008, 1, .02)                      # lips
        band(0, 0, 1, .031)                                 # dark inside
        g = q["up"] + q["dn"]
        band(-.012 if g > .05 else 0, .08, .08 + (.42 if g > .08 else .02), .034, .74, .014 if g > .08 else 0, 1)   # tongue
        band(-.004 if g > .05 else 0, 1 - q["te"], 1.0, .039 if q["te"] else .012, .93, .006)                     # upper teeth
        band(-.004 if g > .05 else 0, 0.0, q["lo"], .039 if q["lo"] else .012, .9, .006)                          # lower teeth
        return out

    v = verts(SHAPES["rest"])
    f, per = [], (N + 1) * (K + 1)
    for b in range(5):
        for i in range(K):
            for j in range(N):
                a = b * per + i * (N + 1) + j
                f.append((a, a + 1, a + N + 2, a + N + 1))
    o = obj("mouthm", v, f, None, head)
    for m in (mat("lipm", (.78, .3, .21), .4, sss=.3, coat=.2), DARKM, S.TONGUE, TEETH, TEETH):
        o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", [b for b in range(5) for _ in range(K * N)])
    o.shape_key_add(name="rest")
    skull.shape_key_add(name="rest")
    keys = {}
    for n, q in SHAPES.items():
        if n != "rest":
            k = o.shape_key_add(name=n, from_mix=False)
            k.value = 0
            for d, c in zip(k.data, verts(q)):
                d.co = c
            sk = skull.shape_key_add(name=n, from_mix=False)
            sk.value = 0
            for d in sk.data:
                d.co.z = jaw_down(d.co.z, q["j"], zmin)
            keys[n] = (k, sk)
            DATA.extend([(k, "value"), (sk, "value")])
    return keys


def say(H, **kw):
    """say(H, scared=1) or mixes: say(H, ah=.6, scared=.4)"""
    for n, k in H["mk"].items():
        k[0].value = k[1].value = kw.get(n, 0)


def wipe(o):
    for c in list(o.children):
        wipe(c)
        if c in ANIM:
            ANIM.remove(c)
        bpy.data.objects.remove(c, do_unlink=True)


def remake(H, style="B"):
    st, head = STY[style], H["head"]
    wipe(head)
    hair = HB if style == "B" else HC
    s_ = lathe("skull", smooth(st["prof"]), SK, head, 72)
    s_.scale = (st["sx"], st["sy"], 1)
    sphere("nose", st["nose"], st["ns"], mat("ns", (.93, .42, .28), .4, sss=.4), head, 40, 28)
    if style == "C":
        for s in (1, -1):
            sphere("nst", (.42, s * .07, .29), (.075, .055, .055), SK, head, 28, 18)
    for s in (1, -1):
        e = sphere("ear", (-.02, s * st["sy"] * .41, .36), (.085, .05, .125), SK, head)
        e.rotation_euler = (0, 0, s * -.35)
        sphere("earin", (.03, s * st["sy"] * .432, .36), (.045, .03, .075), SKD, head)
    # eyes: big, close together, sitting in the head
    lid = mat("lidB", (.84, .43, .28), .42, sss=.3)
    S.LID, S.IRIS = lid, IR[style]
    f = empty("face", (0, 0, 0), head)
    f.scale = (st["es"], st["es"], st["es"] * st["ez"])
    S.HANDLES.pop("eyes", None)
    ex, ey, ez = st["eye"]
    for s in (1, -1):
        S.eye(f, s).location = (ex / st["es"] - .1, s * ey / st["es"], ez / (st["es"] * st["ez"]))
    H["eyes"] = S.HANDLES.pop("eyes")
    for e in H["eyes"]:
        track(*e)
        lo = sphere("lowlid", (0, 0, -.012), .262, lid, e[0], 40, 24)  # lower lid: a slice of a slightly bigger ball
        me = lo.data
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -.62 + .25 * v.co.x], context="VERTS")
        bm.to_mesh(me); bm.free()
        lo.modifiers.new("s", "SOLIDIFY").thickness = .03
    H["brows"], H["bp"] = [], st["brow"]
    for s in (1, -1):
        g = track(empty("brow", st["brow"], head))
        tube("browt", [(.0, -s * .115, -.005), (.03, -s * .02, .03), (-.05, s * .14, -.01)], .036, hair, g, [1.15, 1.2, .5])
        H["brows"].append((g, s))
    H["mouth"] = track(empty("mouth", (0, 0, 0), head))
    H["mk"] = mouth(st, head, s_)
    if style == "B":
        shell("hair", st, lambda q: .855 - .13 * cl((abs(q) - .55) / .4) - .22 * cl((abs(q) - 1.05) / .25) - .5 * cl((abs(q) - 1.75) / .7), .045, hair, head)
        for i, (y, z, r) in enumerate(((-.2, .87, .085), (-.09, .93, .105), (.04, .955, .115), (.17, .93, .095))):  # quiff
            tube("quiff", [(-.16, y - .02, z + .02), (.1, y, z + .09), (.3, y + .07, z + .045), (.33, y + .16, z - .045)], r, hair, head, [.9, 1.05, .85, .2])
    else:
        shell("hair", st, lambda q: 1.06 - .0 * q if abs(q) < 1.05 else 1.06 - .62 * cl((abs(q) - 1.05) / .22) - .38 * cl((abs(q) - 1.9) / .6), .04, hair, head)
        for i in range(5):
            tube("comb", [(-.05 + .05 * i, -.32, .93), (.0 + .05 * i, -.1, 1.115 - .012 * i), (.0 + .05 * i, .14, 1.105 - .012 * i), (-.02 + .05 * i, .3, .95)], .014, hair, head, [.9, 1, 1, .4])
        for s in (1, -1):
            tube("mou", [(.43, 0, .2), (.45, s * .1, .19), (.4, s * .21, .12)], .05, hair, head, [1.0, 1.15, .3])
            pts = [(.0, s * ey + .157 * math.cos(a), ez + .175 * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(17)]]
            tube("rim", [(.475 - .5 * abs(p[1]) ** 2, p[1], p[2]) for p in pts], .014, WIRE, head)
            tube("arm", [(.42, s * .35, ez), (.2, s * .4, ez - .01), (-.05, s * .42, ez - .05)], .012, WIRE, head)
        tube("bridge", [(.475, -.02, ez + .05), (.485, 0, ez + .06), (.475, .02, ez + .05)], .013, WIRE, head)
    H["sweat"] = [track(sphere("sw", p, (.026, .024, .04), mat("swt", (.6, .85, 1), .03, coat=1), head, 20, 14)) for p in ((.33, .24, .76), (.29, -.31, .66))]
    return H


# ------------------------------------------------------------ close-up eyes: one ball, iris + pupil painted by the shader, clean light spots
def iris_mat():
    m = mat("eyeball", (.93, .93, .9), .16, coat=.5)
    nt, b = m.node_tree, S.bsdf(m)
    b.inputs["Coat Roughness"].default_value = .12
    N = lambda k, **kw: _set(nt.nodes.new(k), kw)
    L = nt.links.new
    xyz = N("ShaderNodeSeparateXYZ"); L(N("ShaderNodeTexCoord").outputs["Object"], xyz.inputs[0])

    def M(op, a, c=None):
        n = N("ShaderNodeMath", operation=op)
        for i, q in enumerate((a, c)):
            if q is not None:
                (L(q, n.inputs[i]) if hasattr(q, "links") else setattr(n.inputs[i], "default_value", q))
        return n.outputs[0]
    x, y, z = xyz.outputs
    r = M("SQRT", M("ADD", M("MULTIPLY", y, y), M("MULTIPLY", z, z)))
    ang = M("ARCTAN2", z, y)
    v = N("ShaderNodeCombineXYZ"); L(M("COSINE", ang), v.inputs[0]); L(M("SINE", ang), v.inputs[1]); L(M("MULTIPLY", r, .5), v.inputs[2])
    no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 9; no.inputs["Detail"].default_value = 3; L(v.outputs[0], no.inputs["Vector"])

    def ramp(fac, stops):
        n = N("ShaderNodeValToRGB"); e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for q, (p, c) in zip(e, stops):
            q.position, q.color = p, (*c, 1)
        L(fac, n.inputs[0]); return n.outputs[0]
    dark, mid, lit = (.002, .02, .035), (.012, .2, .3), (.06, .55, .62)
    base = ramp(r, [(0, (.002,) * 3), (.268, (.002,) * 3), (.292, dark), (.33, lit), (.45, mid), (.52, dark), (.55, dark), (.585, (.9, .9, .88)), (1, (.82, .8, .78))])
    fib = ramp(no.outputs[0], [(.32, (.45,) * 3), (.68, (1.55,) * 3)])
    low = M("SUBTRACT", 1.05, M("MULTIPLY", z, 1.5))                      # the iris is lighter at the bottom: light goes through it
    f2 = N("ShaderNodeVectorMath", operation="SCALE"); L(fib, f2.inputs[0]); L(low, f2.inputs["Scale"])
    inside = M("LESS_THAN", r, .555)
    mx = N("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); L(inside, mx.inputs[0]); L(base, mx.inputs[6]); L(f2.outputs[0], mx.inputs[7])
    L(mx.outputs[2], b.inputs["Base Color"])
    return m


def _set(n, kw):
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def fine_eyes(H, glint=(-.046, .058), size=1.0):
    """replaces the flat iris/pupil of remake(); glint = (y, z) of the light spot on the eye"""
    m, lash = iris_mat(), mat("lash", (.12, .04, .02), .5)
    for e, g, l in H["eyes"]:
        for o in list(e.children) + list(g.children):
            if o.name.split(".")[0] in ("white", "iris", "pupil", "glint"):
                bpy.data.objects.remove(o, do_unlink=True)
        ball = sphere("ball", (0, 0, 0), .25, m, g, 128, 96)
        for v in ball.data.vertices:                                       # cornea: a soft bulge over the iris
            q = math.hypot(v.co.y, v.co.z)
            if v.co.x > 0 and q < .62:
                v.co *= 1 + .05 * (1 - (q / .62) ** 2) ** 2
        for (y, z), r in ((glint, .024 * size), ((-glint[0] * .95, glint[1] - .095), .010 * size)):
            x = math.sqrt(.25 ** 2 - y * y - z * z) * 1.035
            o = sphere("spot", (x, y, z), (.004, r, r), GL, g, 32, 20)
            o.rotation_euler = (0, -math.asin(z / .25), math.asin(y / .25))
        pts = [(.288 * math.cos(a), .288 * math.sin(a), -.002) for a in [math.radians(-66 + 132 * i / 24) for i in range(25)]]
        tube("lash", pts, .0062, lash, l, [.15 + .95 * math.sin(math.pi * i / 24) ** .5 for i in range(25)])


GL = mat("spotm", (1, 1, 1), .2, emit=2.2)
