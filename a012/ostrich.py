"""an ostrich in a tie, from scratch. Faces -Y, metres. ostrich() -> rig dict, ostrich_pose() moves it"""
from dar10 import *
from math import sin, cos, pi
def skinm(name, c, c2, r=.55):
    m = pmat(name, c, r, sss=.12); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); tc = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 14; n.inputs["Detail"].default_value = 6; k = t.nodes.new("ShaderNodeValToRGB"); e = k.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .35, (*c2, 1), .65, (*c, 1)
    v = t.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 110; bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .004; L = t.links.new
    L(tc.outputs["Object"], n.inputs["Vector"]); L(tc.outputs["Object"], v.inputs["Vector"]); L(n.outputs[0], k.inputs[0]); L(k.outputs[0], b.inputs["Base Color"]); L(v.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); return m
def plumes(name, items, m, parent=None):
    """items = (base, direction, normal, length, width, droop): soft feathers with split barbs, one mesh"""
    vs, fs = [], []; rd = random.Random(7)
    for p, d, n, ln, w, dr in items:
        p, d, n = V(p), V(d).normalized(), V(n).normalized(); s = d.cross(n).normalized(); N = 9
        spine = [p + d * ln * u + n * (.16 * ln * sin(u * pi * .8)) - V((0, 0, dr * ln * u ** 2.2)) for u in [i / N for i in range(N + 1)]]
        for i in range(N):   # barbs: thin slivers on both sides, each one leaning to the tip
            for g in (1, -1):
                for j in range(3):
                    u = (i + j / 3) / N; q = spine[i].lerp(spine[i + 1], j / 3); ww = w * (sin(pi * min(1, u * .92 + .1)) ** .6) * rd.uniform(.75, 1.15); tip = q + s * g * ww + d * ww * .75 + n * rd.uniform(-.25, .35) * ww - V((0, 0, .12 * ww)); e = d * (ln / N / 3 * .62); b = len(vs); vs += [q - e * .5, q + e * .8, tip + e * .3, tip - e * .25]; fs.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
GZ = .42   # how far each eye looks outwards
def ohead(parent):
    """origin = top of the neck, beak along -Y"""
    h = em("ohead", (0, 0, 0), parent); G = {"head": h}; sk = skinm("oskin", (.66, .42, .34), (.5, .27, .21)); bk = pmat("beak", (.62, .36, .2), .38, coat=.35); dark = pmat("odark", (.012, .009, .008), .5)
    blob("sk", [((0, .01, 0), .05, (0, -.005, .045), .068, 1), ((0, -.005, .045), .068, (0, -.06, .035), .05, 1), ((.035, -.022, .055), .038, (.04, -.035, .05), .03, 1), ((-.035, -.022, .055), .038, (-.04, -.035, .05), .03, 1)], sk, h, .006, 5)
    def bill(name, z0, up, par, off=(0, 0, 0)):
        vs, fs = [], []; n, k = 14, 9
        for i in range(n + 1):
            u = i / n; w = .05 * (1 - u ** 3.2) ** .5 * (.86 + .2 * sin(u * pi)); y = -.055 - .15 * u
            for j in range(k):
                a = j / (k - 1) * pi; vs.append(V((w * cos(a), y, z0 + up * ((.036 * (1 - u) ** .7 + .012 * (1 - u ** 6)) * sin(a)) - .012 * u * u)) - V(off))
        for i in range(n):
            for j in range(k - 1): fs.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
            fs.append((i * k, (i + 1) * k, (i + 1) * k + k - 1, i * k + k - 1))
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(bk); [setattr(p, "use_smooth", True) for p in me.polygons]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = par; q = o.modifiers.new("e", "EDGE_SPLIT"); q.split_angle = .9; return o
    bill("up", .018, 1, h); j = G["jaw"] = em("ojaw", (0, -.045, .01), h); bill("lo", .012, -.55, j, (0, -.045, .01)); ell("otg", (0, -.07, .002), (.022, .06, .007), pmat("otong", (.62, .2, .2), .4, coat=.4), j)
    ell("inm", (0, -.1, .016), (.036, .075, .003), dark, h)
    for s in (1, -1):
        ell("nos", (s * .017, -.118, .052), (.0045, .013, .004), dark, h, (.25, 0, .15 * s))
        g = s * GZ; e = G["eye%d" % s] = em("oeye", (s * .052, -.045, .062), h); e.rotation_euler = (0, 0, g); ell("ew", (0, 0, 0), (.036,) * 3, pmat("owhite", (.9, .87, .8), .12, coat=1), e)
        def cap(nm, r, ang, m, par, lo=0):
            vs, fs = [], []; A, B = 14, 40   # a piece of sphere looking along -Y
            for i in range(A + 1):
                q = ang * i / A
                for j in range(B): f = 2 * pi * j / B; vs.append((r * sin(q) * cos(f), -r * cos(q), r * sin(q) * sin(f)))
            fs = [(i * B + j, (i + 1) * B + j, (i + 1) * B + (j + 1) % B, i * B + (j + 1) % B) for i in range(A) for j in range(B)]; me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.materials.append(m); [setattr(x, "use_smooth", True) for x in me.polygons]; o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.parent = par; return o
        cap("iris", .0364, .66, pmat("oiris", (.2, .075, .02), .15, coat=1), e); cap("pup", .0368, .4, pmat("opup", (.004, .003, .003), .05, coat=1), e)
        def half(nm, keep, r, par):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=40); o = bpy.context.object; o.name = nm; o.data.materials.append(sk); o.parent, o.scale = par, (r,) * 3; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co.z)], context="VERTS"); bm.to_mesh(o.data); bm.free(); [setattr(x, "use_smooth", True) for x in o.data.polygons]; q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .05; q.offset = -1; return o
        l = G["lid%d" % s] = em("olid", (s * .052, -.045, .062), h); half("lidu", lambda z: z > -.01, .0405, l); u = em("olow", (s * .052, -.045, .062), h); u.rotation_euler = (.0, 0, g); half("lidl", lambda z: z < -.62, .0395, u)
        for k in range(17):
            a = -pi / 2 + math.radians(-66 + 132 * k / 16); p = V((.0398 * cos(a), .0398 * sin(a), .0005)); d = V((cos(a), sin(a), .35)).normalized(); w_ = wire([p, p + d * .018 + V((0, 0, .002)), p + d * .034 + V((0, 0, .012))], .0013, dark, l); [setattr(b_, 'radius', r_) for b_, r_ in zip(w_.data.splines[0].bezier_points, (1, .85, .3))]
    rd = random.Random(3); tf = pmat("otuft", (.36, .235, .17), .95, sss=.1)   # soft short down hugging the skull, no spikes
    c = bpy.data.curves.new("down", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .0007, 0; c.materials.append(tf)
    for k in range(2600):
        a = rd.uniform(0, 2 * pi); el = math.acos(1 - rd.random() * .95); n = V((sin(el) * cos(a), sin(el) * sin(a), cos(el)))
        if n.y < -.55: continue
        p = V((0, -.004, .045)) + n * .0655; d = (n * .55 + V((0, .75, .12)) + V((rd.gauss(0, .22), rd.gauss(0, .2), rd.gauss(0, .2)))).normalized(); ln = rd.uniform(.012, .024) * (1.25 if n.z > .8 else 1); sp = c.splines.new("POLY"); sp.points.add(2)
        for i, (q, w) in enumerate(((p, 1), (p + d * ln * .55, .8), (p + d * ln - n * .002, .15))): sp.points[i].co = (*q, 1); sp.points[i].radius = w
    o = bpy.data.objects.new("down", c); bpy.context.scene.collection.objects.link(o); o.parent = h
    return G
NP = [(0, -.2, 1.12), (0, -.4, 1.27), (0, -.4, 1.5), (0, -.36, 1.7)]
def ostrich(at=(0, 0, 0), yaw=0, tie=True):
    root = em("ostrich"); G = {"root": root}; rd = random.Random(5); sk = skinm("oleg", (.66, .42, .34), (.48, .26, .2)); blk = pmat("fblack", (.012, .011, .014), .55); wht = pmat("fwhite", (.86, .83, .77), .7, sss=.15); next(n for n in blk.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Sheen Weight"].default_value = .35
    C, R = V((0, .13, 1.03)), V((.27, .41, .27)); blob("obody", [((0, -.1, 1.07), .2, (0, .3, 1.03), .24, 1.0)], blk, root, .02, 6)
    it = []
    for k in range(1500):
        z = rd.uniform(-1, 1); a = rd.uniform(0, 2 * pi); q = (1 - z * z) ** .5; u = V((q * cos(a), q * sin(a), z)); p = C + V((u.x * R.x, u.y * R.y, u.z * R.z)) * .93; n = V((u.x / R.x, u.y / R.y, u.z / R.z)).normalized(); d = V((u.x * .25, 1, -.55)); d = d - n * d.dot(n)
        if d.length < .05: continue
        it.append((p, d.normalized() + n * .32 + V((rd.gauss(0, .15), rd.gauss(0, .15), rd.gauss(0, .15))), n, rd.uniform(.13, .22), rd.uniform(.03, .05), .25))
    plumes("fb", it, blk, root); it = []
    for k in range(75): a = rd.uniform(-1, 1); it.append(((a * .1, .5, 1.12 + rd.uniform(-.07, .09)), (a * .75, .8, .75 + rd.gauss(0, .25)), (0, -.6, 1), rd.uniform(.24, .36), .06, .75))
    plumes("tail", it, wht, root)
    for s in (1, -1):
        w = G["wing%d" % s] = em("owing", (s * .24, -.06, 1.14), root); it, iw = [], []
        for k in range(130): u = rd.random(); it.append(((s * rd.uniform(0, .05), .05 + .32 * u, .03 - .16 * rd.random()), (s * .3, .9, -.45), (s, 0, .2), rd.uniform(.14, .2), .045, .3))
        for k in range(46): u = rd.random(); iw.append(((s * rd.uniform(.02, .06), .12 + .28 * u, -.09 - .06 * rd.random()), (s * .3, .55, -.8), (s, 0, .2), rd.uniform(.2, .32), .06, .35))
        plumes("wb", it, blk, w); plumes("ww", iw, wht, w)
        l = G["leg%d" % s] = em("oleg", (s * .12, .1, .9), root); blob("ol", [((0, 0, 0), .115, (.0, .08, -.24), .075, 1), ((0, .08, -.24), .07, (0, .15, -.4), .042, 1), ((0, .15, -.4), .046, (0, .13, -.46), .034, 1), ((0, .13, -.46), .032, (0, -.01, -.82), .025, 1), ((0, -.01, -.82), .034, (0, -.03, -.86), .03, 1), ((0, -.02, -.865), .032, (s * .01, -.19, -.875), .024, 1), ((s * .02, -.02, -.865), .024, (s * .075, -.1, -.878), .017, 1)], sk, l, .009, 5)
        ell("claw", (s * .012, -.215, -.88), (.015, .035, .012), pmat("oclaw", (.08, .05, .04), .35, coat=.4), l)
    G["neck"] = neck_curve(NP, [.105, .064, .05, .046], skinm("oneck", (.68, .44, .36), (.55, .32, .25)), root); G.update(ohead(root))
    it = []
    for k in range(260): a = rd.uniform(0, 2 * pi); u = rd.random() ** 1.5; it.append(((.095 * cos(a) * (1 - .3 * u), -.2 - .11 * u + .0 * a, 1.12 + .08 * u + .09 * sin(a)), (cos(a) * .5, .4, -.3 + sin(a) * .5), (cos(a), -.5, sin(a) + .2), .1, .03, .2))
    plumes("ruff", it, blk, root)
    if tie:
        wh = pmat("ocol", (.93, .93, .91), .55); c = lathe("ocollar", [(.066, -.03), (.082, -.034), (.076, 0), (.064, .028), (.058, .028)], wh, root, loc=(0, -.406, 1.41)); tm = pmat("otie", (.62, .015, .03), .42, coat=.25); t = G["tie"] = em("otie", (0, -.478, 1.385), root)
        nt = tm.node_tree; tb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, .8, 0); wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 7; rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"; e = rp.color_ramp.elements; e[0].color = (.55, .012, .025, 1); e[1].position = .84; e[1].color = (.9, .68, .2, 1); nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs[0]); nt.links.new(wv.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], tb.inputs["Base Color"])
        def slab(nm, P):
            vs = [(x, y, z) for y in (-.007, .007) for x, z in P]; n = len(P); fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]; me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(tm); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); o.parent = t; b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = .005, 3; return o
        k = slab("knot", [(-.033, .025), (.033, .025), (.02, -.03), (-.02, -.03)]); k.scale = (1, 2.0, 1); slab("blade", [(-.018, -.028), (.018, -.028), (.05, -.36), (0, -.42), (-.05, -.36)])
    root.location, root.rotation_euler = at, (0, 0, yaw); return G
def ostrich_pose(G, t, yaw=0, pitch=0, roll=0, jaw=0, lid=.15, hs=1.35):
    h = G["head"]; h.location = (0, NP[-1][1] + .0, NP[-1][2] + .01); h.rotation_euler = (pitch, roll, yaw); h.scale = (hs,) * 3; G["jaw"].rotation_euler = (jaw * .45, 0, 0); bl = 1 if t % 2.3 < .1 else 0
    for s in (1, -1): G["lid%d" % s].rotation_euler = (-.75 + 1.5 * max(lid, bl), 0, s * GZ)   # lid 0 = wide open, .5 = half closed, 1 = shut
