"""OVERRIDE road reels: Tunisian autoroute at sunset, Clio 2, louage. Cars look towards -Y, their right side is -X.
Clio model: "Renault Clio 2" by 0x7s0lt1, jet engine by blenderbirb, engine by boraozakaltun (Sketchfab, CC BY 4.0)."""
from sets import *
import random
PERIOD = 48.0          # the roadside repeats every 48 m, so it can scroll for ever
LX, RX = .2, -3.4      # middle of the left (fast) and right lane


def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def load(f, size, turn=0.0):
    """import a glb, bake its transforms, longest side = size metres, centred on x/y, bottom at z=0"""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, f)); new = [o for o in bpy.data.objects if o not in old]
    bpy.context.view_layer.update(); ms = [o for o in new if o.type == "MESH"]; W = {o: o.matrix_world.copy() for o in ms}
    P = [W[o] @ V(c) for o in ms for c in o.bound_box]; lo = V([min(p[i] for p in P) for i in range(3)]); hi = V([max(p[i] for p in P) for i in range(3)])
    s = size / max(hi - lo); M = Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
    for o in ms: o.data = o.data.copy(); o.data.transform(M @ W[o]); o.parent = None; o.matrix_world = Matrix()
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    return ms


def islands(o):
    """split a mesh into its loose pieces"""
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    old = set(bpy.data.objects); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    return [o] + [q for q in bpy.data.objects if q not in old]


def bounds(o):
    c = [v.co for v in o.data.vertices]; return V([min(p[i] for p in c) for i in range(3)]), V([max(p[i] for p in c) for i in range(3)])


def flake(name, c):
    """car paint: fine metallic flakes under a clear coat"""
    m = pmat(name, c, .32, coat=1, metal=.35); bsdf(m).inputs["Coat Roughness"].default_value = .03; return m


def clio(paint=(.62, .018, .012)):
    ms = load("clio.glb", 3.77, math.pi / 2); r = em("clio"); K = {"root": r, "wh": [], "glass": []}
    pa, ty = flake("cpaint", paint), pmat("ctyre", (.018, .018, .02), .8); rim = pmat("crim", (.62, .63, .65), .25, metal=1); bk = pmat("cblack", (.02, .02, .022), .55); gl = glass("cglass", (.04, .045, .05), .16); cl = glass("clens", (.95, .97, 1), .18)
    fab = pmat("cseat", (.09, .095, .11), .85); red = pmat("ctail", (.55, .004, .003), .12, coat=1, emit=.55); amb = pmat("camb", (1, .28, .02), .15, coat=1); ref = pmat("cref", (.8, .82, .85), .12, metal=1); plate = pmat("cplate", (.02, .02, .022), .4)
    G = {"mat0": gl, "mat5": red, "mat7": bk, "mat8": rim, "mat11": rim, "mat13": red, "mat16": cl, "mat19": pmat("cseat2", (.028, .028, .032), .7), "mat21": bk, "mat23": cl, "mat25": amb, "mat29": bk, "material_0": pa}
    AX = [(sx * .69, y) for y in (-1.185, 1.29) for sx in (1, -1)]; W = [em("cw", (x, y, .3), r) for x, y in AX]; K["wh"] = W
    for o in ms:
        k = o.data.materials[0].name.split(".")[0]
        if k == "mat5" and False: continue
        for q in islands(o) if k in ("material_0", "mat8", "mat29", "mat0", "mat7") else [o]:
            lo, hi = bounds(q); c = (lo + hi) / 2; d = hi - lo; q.data.materials.clear(); m = G[k]
            i = min(range(4), key=lambda i: (c.x - AX[i][0]) ** 2 + (c.y - AX[i][1]) ** 2); near = math.hypot(c.y - AX[i][1], c.z - .3) < .12 and abs(abs(c.x) - .69) < .2 and max(d.y, d.z) < .72
            if k in ("material_0", "mat8", "mat29") and near and d.x < .4:
                m = ty if k == "material_0" else rim if k == "mat8" else bk; q.data.transform(Matrix.Translation(-W[i].location)); q.parent = W[i]
            else:
                q.parent = r
                if k == "mat0": K["glass"].append(q); m = cl if c.y < -1.3 else gl
                if k == "mat8": m = ref
            q.data.materials.append(m); [setattr(p, "use_smooth", True) for p in q.data.polygons]; q.data.set_sharp_from_angle(angle=.6)
            if k in ("material_0", "mat0") and m is not ty: z = q.modifiers.new("s", "SUBSURF"); z.levels = z.render_levels = 1; z.use_limit_surface = False
    t = pa.node_tree; N, L = t.nodes, t.links; b = bsdf(pa); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); x, y, z = sp.outputs   # rear lamps, drawn by position on the back corners
    def f(op, *a):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate(a):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    ax = f("ABSOLUTE", x); mk = f("MULTIPLY", f("MULTIPLY", f("GREATER_THAN", y, 1.5), f("LESS_THAN", f("ABSOLUTE", f("SUBTRACT", z, .80)), .115)), f("GREATER_THAN", ax, f("ADD", .565, f("MULTIPLY", f("POWER", f("DIVIDE", f("ABSOLUTE", f("SUBTRACT", z, .80)), .115), 4), .06))))
    b.inputs["Emission Color"].default_value = (1, .006, .004, 1); L.new(f("MULTIPLY", mk, .5), b.inputs["Emission Strength"])
    for s in (1, -1): K["hl%d" % s] = beam((s * .495, -1.655, .685), r)
    pic("cpl", "pl_clio.png", (-.26, -1.9, .33), (.26, -1.9, .44), "-y", r, .4); pic("cpl2", "pl_clio.png", (-.26, 1.875, .74), (.26, 1.875, .85), "+y", r, .4)
    return K


def beam(at, parent, e=90):
    """a headlight: bright lens + spot on the road"""
    q = ell("bulb", at, (.07, .03, .055), bpy.data.materials.get("bulbm") or pmat("bulbm", (1, .93, .78), .2, emit=14), parent); l = bpy.data.lights.new("hl", "SPOT"); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = e, (1, .9, .72), 1.25, 1.0, .08
    o = bpy.data.objects.new("hl", l); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = V(at) + V((0, -.12, 0)); o.rotation_euler = (V((0, -1, -.06))).to_track_quat("-Z", "Y").to_euler(); return l


def livery(m):
    """white van paint with the louage's red stripe and tinted passenger windows, drawn by position"""
    t = m.node_tree; N, L = t.nodes, t.links; b = bsdf(m); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); x, y, z = sp.outputs
    def f(op, *a):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate(a):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def rect(u, v, cu, cv, hu, hv, r=.07):
        p, q = [f("MAXIMUM", f("SUBTRACT", f("ABSOLUTE", f("SUBTRACT", w, c)), h - r), 0) for w, c, h in ((u, cu, hu), (v, cv, hv))]; return f("LESS_THAN", f("SQRT", f("ADD", f("MULTIPLY", p, p), f("MULTIPLY", q, q))), r)
    side = f("GREATER_THAN", f("ABSOLUTE", x), .82); back = f("GREATER_THAN", y, 2.2); W = [f("MULTIPLY", side, rect(y, z, c, 1.62, h, .29)) for c, h in ((.16, .47), (1.1, .42), (1.93, .36))] + [f("MULTIPLY", back, rect(x, z, c, 1.6, .33, .28)) for c in (-.42, .42)]
    win = W[0]
    for w in W[1:]: win = f("MAXIMUM", win, w)
    st = f("MULTIPLY", f("LESS_THAN", f("ABSOLUTE", f("SUBTRACT", z, 1.12)), .075), f("GREATER_THAN", y, -1.75)); mix = lambda k, A, B: (lambda n: (setattr(n, "data_type", "RGBA"), L.new(k, n.inputs[0]), [setattr(n.inputs[i], "default_value", (*c, 1)) if isinstance(c, tuple) else L.new(c, n.inputs[i]) for i, c in ((6, A), (7, B))], n.outputs[2])[-1])(N.new("ShaderNodeMix"))
    L.new(mix(win, mix(st, (.8, .8, .77), (.62, .012, .012)), (.012, .017, .024)), b.inputs["Base Color"]); L.new(f("SUBTRACT", .3, f("MULTIPLY", win, .27)), b.inputs["Roughness"]); b.inputs["Coat Weight"].default_value = .8; b.inputs["Metallic"].default_value = 0


def louage():
    ms = load("ducato.glb", 4.99); r = em("louage"); K = {"root": r, "wh": []}; AX = {"FR": (-.91, -1.54), "FL": (.91, -1.54), "BR": (-.91, 1.46), "BL": (.91, 1.46)}; W = {k: em("lw", (*p, .349), r) for k, p in AX.items()}; K["wh"] = list(W.values()); seen = set()
    for o in ms:
        k = next((k for k in AX if k + "_wheel" in o.name), None)
        if k: o.data.transform(Matrix.Translation(-W[k].location)); o.parent = W[k]
        else: o.parent = r
        [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.55)
        for m in o.data.materials:
            if m.name in seen: continue
            seen.add(m.name); n = m.name.split(".")[0]; b = bsdf(m)
            if n == "varnish": livery(m)
            if n == "front_lamps": b.inputs["Emission Color"].default_value = (1, .9, .72, 1); b.inputs["Emission Strength"].default_value = 5
            if n == "brakelights_red": b.inputs["Emission Color"].default_value = (1, .02, .01, 1); b.inputs["Emission Strength"].default_value = .8
            if n.startswith("glass"): b.inputs["Base Color"].default_value = (.5, .6, .62, 1); b.inputs["Alpha"].default_value = .1; b.inputs["Roughness"].default_value = .02
    for s in (1, -1): K["hl%d" % s] = beam((s * .78, -2.2, 1.1), r)
    w = pmat("lsg", (.85, .85, .82), .35, coat=.5); box("rs", (-.42, -.95, 2.24), (.42, -.75, 2.5), w, r, .03); pic("lw", "louage.png", (-.36, -.955, 2.26), (.36, -.955, 2.48), "-y", r); pic("lwb", "louage.png", (-.36, -.745, 2.26), (.36, -.745, 2.48), "+y", r)
    pic("lpl", "pl_louage.png", (-.27, -2.505, .5), (.27, -2.505, .615), "-y", r, .4); return K


# ---------------------------------------------------------------- the road
def dusk(ex=.1):
    """sunset sky: warm at the horizon, deep blue above, long lit clouds"""
    setup(1080, 1920, 32, (1, 1, 1), 1); S = bpy.context.scene; S.view_settings.exposure = ex; w = S.world.node_tree; N, L = w.nodes, w.links; bg = N["Background"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); g = N.new("ShaderNodeValToRGB"); L.new(sp.outputs[2], g.inputs[0]); e = g.color_ramp.elements
    e[0].position, e[0].color = 0, (1.0, .44, .16, 1); e[1].position, e[1].color = .62, (.03, .13, .42, 1)
    for p, c in ((.06, (.95, .42, .24, 1)), (.16, (.62, .40, .38, 1)), (.3, (.16, .32, .62, 1))): q = e.new(p); q.color = c
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DIVIDE"; cb = N.new("ShaderNodeCombineXYZ"); ad = N.new("ShaderNodeMath"); ad.inputs[1].default_value = .12; L.new(sp.outputs[2], ad.inputs[0]); [L.new(ad.outputs[0], cb.inputs[i]) for i in range(3)]; L.new(tc.outputs["Generated"], dv.inputs[0]); L.new(cb.outputs[0], dv.inputs[1])
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.55, 1.3, 1); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.1; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .58; L.new(dv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], n.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .5, .72; L.new(n.outputs[0], r.inputs[0]); c2 = N.new("ShaderNodeValToRGB"); L.new(sp.outputs[2], c2.inputs[0]); f = c2.color_ramp.elements; f[0].color = (1, .5, .2, 1); f[1].position = .5; f[1].color = (.62, .4, .46, 1)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(r.outputs[0], mx.inputs[0]); L.new(g.outputs[0], mx.inputs[6]); L.new(c2.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .85
    LK = (1.5, (.55, .62, .16), (1, .42, .2), .36); S.view_settings.look = "AgX - High Contrast"
    sun(*LK[:3]); bg.inputs[1].default_value = LK[3]
    realsky(w, bg)


def realsky(w, bg, turn=88, k=.17):
    """a photographed sunset (kloppenheim_06_puresky, Poly Haven, CC0) for what the camera and the reflections see; the painted sky keeps lighting the scene"""
    N, L = w.nodes, w.links; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.vector_type = "VECTOR"; mp.inputs["Rotation"].default_value = (0, 0, math.radians(-turn)); L.new(tc.outputs["Generated"], mp.inputs[0])
    def f(op, *a):
        n = N.new("ShaderNodeMath"); n.operation = op
        for q, v in enumerate(a):
            if isinstance(v, (int, float)): n.inputs[q].default_value = v
            else: L.new(v, n.inputs[q])
        return n.outputs[0]
    nz = N.new("ShaderNodeVectorMath"); nz.operation = "NORMALIZE"; L.new(mp.outputs[0], nz.inputs[0]); s3 = N.new("ShaderNodeSeparateXYZ"); L.new(nz.outputs[0], s3.inputs[0]); H = 4232 / 8192   # the two files hold the sky down to 3 degrees under the horizon, left and right half
    u = f("ADD", f("DIVIDE", f("ARCTAN2", s3.outputs[1], s3.outputs[0]), -2 * math.pi), .5); v = f("ADD", f("DIVIDE", f("ARCSINE", s3.outputs[2]), math.pi), .5); v = f("DIVIDE", f("SUBTRACT", v, 1 - H), H); T = []
    for q in (0, 1):
        cb = N.new("ShaderNodeCombineXYZ"); L.new(f("SUBTRACT", f("MULTIPLY", u, 2), q), cb.inputs[0]); L.new(v, cb.inputs[1]); t_ = N.new("ShaderNodeTexImage"); t_.image = bpy.data.images.load(os.path.join(HERE, "sky%d.exr" % q)); t_.image.colorspace_settings.name = "Linear Rec.709"; t_.interpolation, t_.extension = "Cubic", "EXTEND"; L.new(cb.outputs[0], t_.inputs[0]); T.append(t_)
    im = N.new("ShaderNodeMix"); im.data_type = "RGBA"; L.new(f("GREATER_THAN", u, .5), im.inputs[0]); L.new(T[0].outputs[0], im.inputs[6]); L.new(T[1].outputs[0], im.inputs[7])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); r = N.new("ShaderNodeValToRGB"); L.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements   # push it to the reel's dusk: warm low, deep blue high
    e[0].position, e[0].color, e[1].position, e[1].color = 0, (1.0, .44, .17, 1), .62, (.26, .46, .95, 1)
    for p_, c in ((.10, (1.0, .50, .26, 1)), (.24, (.80, .54, .50, 1)), (.40, (.42, .52, .82, 1))): q = e.new(p_); q.color = c
    m = N.new("ShaderNodeMix"); m.data_type, m.blend_type = "RGBA", "MULTIPLY"; m.inputs[0].default_value = 1; L.new(im.outputs[2], m.inputs[6]); L.new(r.outputs[0], m.inputs[7])
    b2 = N.new("ShaderNodeBackground"); L.new(m.outputs[2], b2.inputs[0]); b2.inputs[1].default_value = k; lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    s = N.new("ShaderNodeMixShader"); out = next(n for n in N if n.type == "OUTPUT_WORLD"); L.new(mx.outputs[0], s.inputs[0]); L.new(bg.outputs[0], s.inputs[1]); L.new(b2.outputs[0], s.inputs[2]); L.new(s.outputs[0], out.inputs[0])


def merged(name, mats):
    """collect many small boxes in one mesh per material: {material: (verts, faces)}"""
    return {m: ([], []) for m in mats}


def add(B, m, lo, hi):
    vs, fs = B[m]; b = len(vs); vs += [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; fs += [tuple(b + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]


def flush(B, parent=None):
    for m, (vs, fs) in B.items(): me = bpy.data.meshes.new("mb"); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new("mb", me); bpy.context.scene.collection.objects.link(o); o.parent = parent


def olive_mesh(seed):
    R = random.Random(seed); tk = bpy.data.materials.get("otrunk") or rough("otrunk", (.2, .15, .11), .35, 9); lf = bpy.data.materials.get("oleaf")
    if not lf:
        lf = pmat("oleaf", (.13, .17, .085), .55); t = lf.node_tree; q = t.nodes.new("ShaderNodeObjectInfo"); h = t.nodes.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value = (.13, .17, .085, 1); mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value, mr.inputs[4].default_value = .7, 1.3; t.links.new(q.outputs["Random"], mr.inputs[0]); t.links.new(mr.outputs[0], h.inputs["Value"]); t.links.new(h.outputs[0], bsdf(lf).inputs["Base Color"])
    vs, fs, mi = [], [], []
    for a in (0, 2.1, 4.2):
        p, d, rr = V((0, 0, -.1)), V((.25 * math.cos(a), .25 * math.sin(a), 1)), .2; ring = None
        for k in range(8):
            b = len(vs); vs += [tuple(p + V((rr * math.cos(i * math.pi / 4), rr * math.sin(i * math.pi / 4), 0))) for i in range(8)]
            if k: fs += [(b - 8 + i, b - 8 + (i + 1) % 8, b + (i + 1) % 8, b + i) for i in range(8)]; mi += [0] * 8
            p = p + d * .28; rr *= .84; d = (d + V((R.uniform(-.3, .3) + .2 * math.cos(a), R.uniform(-.3, .3) + .2 * math.sin(a), 0))).normalized()
    B = [(V((R.uniform(-1.1, 1.1), R.uniform(-1.1, 1.1), R.uniform(1.8, 3.1))), R.uniform(.75, 1.15)) for _ in range(9)]
    for k in range(5200):
        c, rad = R.choice(B); u = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); p = c + u * rad * R.uniform(.72, 1.03) * V((1, 1, .8)).length / 1.63; a = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); s = a.cross(u).normalized() * .03; a = a * R.uniform(.1, .17); b = len(vs); vs += [tuple(p - a), tuple(p + s), tuple(p + a), tuple(p - s)]; fs.append((b, b + 1, b + 2, b + 3)); mi.append(1)
    me = bpy.data.meshes.new("olive"); me.from_pydata(vs, [], fs); me.materials.append(tk); me.materials.append(lf); me.polygons.foreach_set("material_index", mi); return me


def ridge(x, side, h, c, seed, y0=-600, y1=600):
    """a far mountain line beside the road"""
    R = random.Random(seed); ph = [(R.uniform(.004, .03), R.uniform(0, 6), R.uniform(.3, 1)) for _ in range(9)]; f = lambda y: h * (.55 + .45 * sum(a * math.sin(y * w + p) for w, p, a in ph) / 3)
    ys = [y0 + (y1 - y0) * i / 240 for i in range(241)]; vs = [(x, y, -3) for y in ys] + [(x + side * 40, y, max(2, f(y))) for y in ys]; me = bpy.data.meshes.new("ridge"); me.from_pydata(vs, [], [(i, i + 1, i + 242, i + 241) for i in range(240)]); me.materials.append(pmat("ridgem%d" % seed, c, 1)); o = bpy.data.objects.new("ridge", me); bpy.context.scene.collection.objects.link(o)


def boukornine():
    """the two-horned mountain of Hammam-Lif, far behind the cars"""
    n = 200; X = [-520 + 1040 * i / n for i in range(n + 1)]; R = random.Random(4); g = lambda x, c, w, h: h * math.exp(-abs((x - c) / w) ** 1.5)
    Z = [max(g(x, -75, 62, 120), g(x, 70, 52, 104), g(x, 0, 300, 50)) + R.uniform(-1.2, 1.2) + 2.5 * math.sin(x * .09) for x in X]; me = bpy.data.meshes.new("bk"); m = len(X)
    me.from_pydata([(x - 190, 1150, -5) for x in X] + [(x - 190, 1210, z) for x, z in zip(X, Z)], [], [(i, i + 1, i + m + 1, i + m) for i in range(n)]); me.materials.append(pmat("bkm", (.2, .15, .2), 1)); o = bpy.data.objects.new("bk", me); bpy.context.scene.collection.objects.link(o)


def autoroute(sign_=True, far=260):
    """two lanes + shoulder each way. returns the empty to slide along +Y (modulo PERIOD) to drive"""
    E = em("scroll"); asp = rough("asph", (.05, .052, .058), .12, 7, .34); wht = pmat("wline", (.82, .81, .76), .6); met = pmat("rail", (.5, .52, .54), .38, metal=1); con = rough("conc", (.42, .4, .37), .15, 2); soil = rough("soil", (.36, .2, .11), .3, .35, 1); grass = rough("dry", (.13, .1, .05), .35, 1.2, 1); yel = pmat("yline", (.8, .5, .05), .6)
    a, b = -far, far
    box("ground", (-400, a * 2, -.6), (400, b * 2, -.06), soil, bev=0); box("verge", (-11, a, -.3), (-7.6, b, -.03), grass, bev=0); box("med", (2.7, a, -.3), (6.3, b, -.02), grass, bev=0); box("verge2", (16.4, a, -.3), (20, b, -.03), grass, bev=0)
    for x0, x1 in ((-7.6, 2.7), (6.3, 16.4)): box("asphalt", (x0, a, -.3), (x1, b, 0), asp, bev=0)
    for x in (-5.3, 2.1, 6.9, 14.2): box("edge", (x - .09, a, 0), (x + .09, b, .004), wht, bev=0)
    B = {m: ([], []) for m in (wht, met, con)}; n = int(far / 12)
    for k in range(-n, n):
        for x in (-1.6, 10.5): add(B, wht, (x - .07, k * 12, 0), (x + .07, k * 12 + 4, .004))
    for k in range(-far // 4, far // 4):
        for x in (3.3, 5.7, -8.1): add(B, met, (x - .04, k * 4, -.05), (x + .04, k * 4 + .1, .72))
    flush(B, E)
    for x, s in ((3.3, -1), (5.7, 1), (-8.1, 1)):   # W-beam guardrails: one long profile each
        pr = [(0, .42), (.05, .47), (.05, .53), (0, .58), (.05, .63), (.05, .69), (0, .74)]; vs = [(x + s * (.05 + p), y, z) for y in (a, b) for p, z in pr]; me = bpy.data.meshes.new("wb"); me.from_pydata(vs, [], [(i, i + 1, i + 8, i + 7) for i in range(6)]); me.materials.append(met); o = bpy.data.objects.new("wb", me); bpy.context.scene.collection.objects.link(o)
    O = [olive_mesh(i) for i in range(4)]; R = random.Random(5); base = [(x, y, R.choice(O), R.uniform(0, 6), R.uniform(.8, 1.15), R.uniform(-.7, .7), R.uniform(-.7, .7)) for x in [-15 - 8 * i for i in range(9)] + [24 + 8 * i for i in range(8)] for y in range(0, int(PERIOD), 8)]
    for k in range(-5, 5):
        for x, y, me, a_, s, dx, dy in base: o = bpy.data.objects.new("olv", me); bpy.context.scene.collection.objects.link(o); o.parent, o.location, o.rotation_euler, o.scale = E, (x + dx, y + dy + k * PERIOD, 0), (0, 0, a_), (s,) * 3
    ol = bpy.data.materials["rail"]
    for k in range(-5, 5):   # oleanders in the middle, like the A1
        for j in range(8):
            o = bpy.data.objects.new("ole", O[j % 4]); bpy.context.scene.collection.objects.link(o); o.parent, o.location, o.rotation_euler, o.scale = E, (4.5, j * 6 + k * PERIOD + (j * 7 % 3) * .3, -.75), (0, 0, j), (.42, .42, .52)
    ridge(-330, -1, 46, (.2, .15, .2), 1); ridge(-250, -1, 24, (.16, .11, .12), 2); boukornine(); ridge(330, 1, 40, (.18, .15, .22), 3)
    return E


def panel(y=-34, img="panneau.png"):
    """big green direction sign on two posts, right side; the drivers read its +Y face"""
    met = bpy.data.materials["rail"]; r = em("panel", (0, y, 0)); [box("post", (x, -.06, 0), (x + .16, .1, 6.4), met, r, 0) for x in (-14.2, -10.2)]; box("pback", (-15, -.02, 3.2), (-9.4, .1, 6.5), met, r, .03); pic("pn", img, (-14.95, .115, 3.25), (-9.45, .115, 6.45), "+y", r, .45); return r
