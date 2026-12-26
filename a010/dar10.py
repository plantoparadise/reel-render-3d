"""the aunt's house: dining room (table at the origin), couscous, cat, small car"""
from sets import *
from math import pi, sin, cos
from cafe9 import chair
def checker(name, a, b, size):
    m = pmat(name, a, .55, coat=.25); t = m.node_tree; q = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); c = t.nodes.new("ShaderNodeTexChecker"); g = t.nodes.new("ShaderNodeNewGeometry"); c.inputs["Scale"].default_value = 1 / size; c.inputs["Color1"].default_value = (*a, 1); c.inputs["Color2"].default_value = (*b, 1); t.links.new(g.outputs["Position"], c.inputs["Vector"]); t.links.new(c.outputs[0], q.inputs["Base Color"]); return m
def grains(pts, r, m, name="grains"):
    """thousands of little balls in one mesh"""
    P = [(0, 0, 1), (.9, 0, 0), (.28, .85, 0), (-.73, .53, 0), (-.73, -.53, 0), (.28, -.85, 0), (0, 0, -1)]; F = [(0, 1 + i, 1 + (i + 1) % 5) for i in range(5)] + [(6, 1 + (i + 1) % 5, 1 + i) for i in range(5)]; vs, fs = [], []
    for p in pts: k = len(vs); vs += [tuple(V(p) + V(q) * r) for q in P]; fs += [tuple(k + i for i in f) for f in F]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def lamb(parent=None, s=1.0, seed=0):
    """a braised lamb piece with its bone (along +X), about 12 cm"""
    r = em("lamb", (0, 0, 0), parent); r.scale = (s,) * 3; m = rough("meatb", (.36, .13, .05), .35, 38, .45); bo = pmat("bone", (.86, .78, .62), .45); fat = pmat("fat", (.78, .5, .24), .35, coat=.4)
    blob("lm", [((-.045, 0, 0), .024, (.012, .004, .004), .036, .9), ((.012, .004, .004), .036, (.04, 0, 0), .017, 1), ((-.02, .018, .012), .02, (.01, .02, .016), .018, 1), ((-.04, -.012, .012), .016, (.0, -.02, .012), .02, 1)], m, r, .0055, 2)
    blob("bn", [((.03, 0, 0), .0085, (.085, 0, .002), .0075, 1), ((.085, .007, .003), .0095, (.086, .007, .003), .0095, 1), ((.085, -.007, .003), .0095, (.086, -.007, .003), .0095, 1)], bo, r, .003, 3); [ell("ft", (-.03 + .022 * k, -.02 + .016 * (k % 2), .026), (.013, .006, .005), fat, r, (0, .2, k)) for k in range(3)]; return r
def couscous(at, R=.27, H=.46, plate=.2, n=16000, seed=3, parent=None, spill=500):
    r = em("cous", at, parent); rd = random.Random(seed); sm = rough("semo", (.86, .5, .16), .18, 40, .75); gm = pmat("grain", (.93, .6, .22), .6, sss=.1); prof = lambda u: H * (1 - u ** 1.35) * (1 - .12 * u)
    bump = lambda a, u: 1 + .07 * sin(a * 3 + u * 5) + .05 * sin(a * 7 - u * 9)
    vs = []; fs = []; N, K = 72, 26
    for j in range(K + 1):
        for i in range(N): u = j / K; a = 2 * pi * i / N; q = R * u * bump(a, u); vs.append((q * cos(a), q * sin(a), .02 + prof(u)))
    for j in range(K):
        for i in range(N): fs.append((j * N + i, (j + 1) * N + i, (j + 1) * N + (i + 1) % N, j * N + (i + 1) % N))
    me = bpy.data.meshes.new("mound"); me.from_pydata(vs, [], fs); me.materials.append(sm); [setattr(p, "use_smooth", True) for p in me.polygons]; o = bpy.data.objects.new("mound", me); bpy.context.scene.collection.objects.link(o); o.parent = r
    pts = []
    for _ in range(n): u = rd.random() ** .5; a = rd.uniform(0, 2 * pi); q = R * u * bump(a, u); pts.append((q * cos(a), q * sin(a), .02 + prof(u) + rd.uniform(-.001, .003)))
    pts += [(rd.gauss(0, R * 1.05), rd.gauss(0, R * 1.05), .002) for _ in range(spill)]
    grains(pts, .0026, gm).parent = r; lathe("plate", [(0, 0), (plate * .6, 0), (plate, .025), (plate * .985, .03), (plate * .6, .008), (0, .008)], pmat("porc", (.88, .88, .85), .15, coat=.6), r, 64)
    car_ = pmat("carrot", (.9, .22, .015), .4, coat=.3); pot = pmat("potato", (.85, .5, .1), .5, coat=.2); cg = pmat("courge", (.2, .38, .06), .45, coat=.3); meat = rough("meat", (.24, .085, .035), .25, 30, .5); chk = pmat("chick", (.85, .58, .22), .5); pep = pmat("pepper", (.05, .3, .03), .25, coat=.6)
    def put(u, a, f): q = R * u * bump(a, u); return f(V((q * cos(a), q * sin(a), .02 + prof(u))), a)
    for k in range(9): a = k * .7; put(.31 + .1 * (k % 2), a, lambda p, a: ell("veg", p, (.022, .06, .02) if k % 3 == 0 else (.036, .042, .032), (car_, pot, cg)[k % 3], r, (.3, .5, a + 1.2)))
    for k in range(13): a = 4.1 + k * .49; put(.52 + .1 * (k % 3), a, lambda p, a: ell("veg2", p, (.02, .055, .019) if k % 2 else (.034, .038, .03), (car_, cg)[k % 2] if k % 3 else pot, r, (.4, .3, a)))
    for k in range(4): a = k * 1.57 - 1.9; L_ = lamb(r, 1.15 * (R / .29) ** .5); L_.location = (R * .15 * cos(a), R * .15 * sin(a), H + .012 + .01 * (k % 2)); L_.rotation_euler = (0, -.55 + .2 * (k % 2), a)
    for k in range(110): put(rd.uniform(.12, .95), rd.uniform(0, 6.28), lambda p, a: ell("ch", p + V((0, 0, .003)), (.0085, .0085, .008), chk, r))
    for k in range(2): blob("pep", [((0, 0, 0), .017, (.05, 0, .01), .014, 1), ((.05, 0, .01), .014, (.1, 0, -.02), .006, 1)], pep, r, .005, 4).matrix_basis = Matrix.Translation((R * .3 * cos(k * 2.4 - 1.9), R * .3 * sin(k * 2.4 - 1.9), H * .83)) @ Matrix.Rotation(k * 2.4 - 1.9, 4, "Z") @ Matrix.Rotation(.6, 4, "Y")
    return r
def potbig(at, s=1, parent=None, full=True):
    r = em("pot", at, parent); al = pmat("alup", (.74, .74, .73), .27, metal=1); lathe("p", [(0, 0), (.15 * s, 0), (.17 * s, .02 * s), (.175 * s, .2 * s), (.185 * s, .21 * s), (.182 * s, .214 * s), (.166 * s, .2 * s), (.16 * s, .03 * s), (0, .03 * s)], al, r, 64)
    for g in (1, -1): wire([(g * .172 * s, -.045 * s, .16 * s), (g * .225 * s, -.035 * s, .165 * s), (g * .225 * s, .035 * s, .165 * s), (g * .172 * s, .045 * s, .16 * s)], .009 * s, al, r)
    if full: c = couscous((0, 0, .13 * s), .16 * s, .16 * s, .05, 7000, 9, r, 0)
    return r
def ladle(parent=None, L=.32):
    r = em("ladle", (0, 0, 0), parent); st = pmat("inoxl", (.65, .66, .67), .22, metal=1); wire([(0, 0, .1), (0, 0, -L * .6), (0, .004, -L)], .0062, st, r); wire([(0, 0, .1), (0, .012, .125), (0, .03, .115)], .0055, st, r); o = lathe("bowl", [(0, -.045), (.03, -.038), (.052, -.012), (.056, .008), (.053, .008), (.048, -.012), (.028, -.034), (0, -.04)], st, r); o.location = (0, -.05, -L - .0); return r
def dining():
    """back wall y 1.7, left wall x -2.1; table .74 high"""
    pl = rough("plaster", (.78, .6, .36), .1, 1.6); til = tiled("wtile", "tile.png", .3, .3); fl = tiled("ftile", "damier.png", .55, .35); wd = pmat("wood", (.2, .085, .03), .35, coat=.4); gr = pmat("trim", (.03, .2, .3), .4, coat=.3)
    box("floor", (-2.1, -3.6, -.05), (2.6, 1.7, 0), fl, bev=0); box("wb", (-2.1, 1.7, 0), (2.6, 1.8, 2.9), pl, bev=0); box("wbt", (-2.1, 1.68, 0), (2.6, 1.7, 1.1), til, bev=0); box("tr", (-2.1, 1.66, 1.1), (2.6, 1.7, 1.15), gr); box("wl", (-2.2, -3.6, 0), (-2.1, 1.7, 2.9), pl, bev=0); box("wlt", (-2.1, -3.6, 0), (-2.08, 1.7, 1.1), til, bev=0); box("trl", (-2.1, -3.6, 1.1), (-2.06, 1.7, 1.15), gr); box("ce", (-2.2, -3.6, 2.9), (2.6, 1.8, 2.95), pmat("ceil", (.85, .82, .75), .9), bev=0)
    # dresser with plates, x .35..1.95
    box("d1", (.45, 1.25, 0), (2.05, 1.68, .88), wd, bev=.015); box("d2", (.42, 1.22, .88), (2.08, 1.68, .92), wd, bev=.01); [box("dd", (.5 + .52 * k, 1.235, .08), (.98 + .52 * k, 1.255, .82), pmat("wood2", (.28, .13, .05), .35, coat=.4), bev=.012) for k in range(3)]; box("d3", (.45, 1.5, .92), (.48, 1.68, 2.05), wd); box("d3", (2.02, 1.5, .92), (2.05, 1.68, 2.05), wd); box("d5", (.42, 1.46, 2.05), (2.08, 1.68, 2.1), wd, bev=.012)
    cols = ((.05, .2, .5), (.75, .5, .1), (.1, .38, .22), (.65, .12, .06))
    for z in (1.28, 1.66):
        box("sh", (.47, 1.48, z), (2.03, 1.68, z + .025), wd)
        for k in range(5): o = lathe("pl", [(0, .0), (.075, .0), (.13, .02), (.128, .024), (.075, .006), (0, .006)], pmat("pw", (.88, .87, .82), .15, coat=.6), loc=(.68 + .3 * k, 1.62, z + .155)); o.rotation_euler = (pi / 2 - .16, 0, 0); q = lathe("pl2", [(.085, .0085), (.118, .0215)], pmat("pc%d" % (k % 4), cols[k % 4], .2, coat=.5), loc=(.68 + .3 * k, 1.619, z + .155)); q.rotation_euler = (pi / 2 - .16, 0, 0)
    for k in range(5): lathe("cup", [(.024, 0), (.04, .02), (.045, .07), (.041, .07), (.03, .012), (0, .01)], pmat("pc%d" % (k % 4), cols[k % 4], .2, coat=.5), loc=(.72 + .13 * k, 1.42, .92))
    go = pmat("gold", (.8, .55, .16), .3, metal=1); box("fr", (-1.35, 1.64, 1.45), (-.35, 1.7, 2.15), go, bev=.02); pic("rug", "carpet.png", (-1.29, 1.635, 1.51), (-.41, 1.635, 2.09), "-y")
    ck = em("clock", (.05, 1.66, 2.2)); o = lathe("ck", [(0, .0), (.17, .0), (.17, .04), (.15, .045), (.148, .03), (0, .03)], pmat("ckc", (.86, .84, .76), .4), ck); o.rotation_euler = (pi / 2, 0, 0); [box("ckh", lo, hi, pmat("ckb", (.02, .02, .02), .4), ck, 0) for lo, hi in (((-.006, -.05, 0), (.006, -.045, .11)), ((0, -.05, -.006), (.08, -.045, .006)))]
    lp = em("lamp", (-.1, .1, 2.12)); wire([(0, 0, .8), (0, 0, .15)], .006, pmat("cord", (.05, .05, .05), .6), lp); lathe("shade", [(.05, .16), (.24, -.02), (.236, -.02), (.045, .155)], pmat("shade", (.75, .16, .06), .6), lp); ell("blb", (0, 0, .03), (.045, .045, .06), pmat("blb", (1, .8, .5), emit=14), lp)
def table():
    c = checker("nappe", (.75, .05, .04), (.9, .87, .8), .075); wd = pmat("wood", (.2, .085, .03), .35, coat=.4); box("tt", (-.8, -.42, .715), (.8, .42, .74), c, bev=.01); [box("ts", lo, hi, c, bev=.004) for lo, hi in (((-.803, -.425, .52), (.803, -.42, .735)), ((-.803, .42, .52), (.803, .425, .735)), ((-.805, -.42, .52), (-.8, .42, .735)), ((.8, -.42, .52), (.805, .42, .735)))]; [box("tl", (x - .03, y - .03, 0), (x + .03, y + .03, .715), wd) for x in (-.72, .72) for y in (-.35, .35)]
def bread(at, yaw, L=.26):
    cr = rough("crust", (.62, .3, .08), .3, 22, .6); r = em("bread", at); r.rotation_euler = (0, 0, yaw); blob("br", [((-L / 2, 0, .03), .028, (0, 0, .035), .038, 1.1), ((0, 0, .035), .038, (L / 2, 0, .03), .028, 1.1)], cr, r, .008, 5); [setattr(ell("cut", (-L * .3 + L * .2 * k, 0, .068), (.026, .008, .005), pmat("mie", (.9, .72, .42), .8), r), "rotation_euler", (0, 0, .7)) for k in range(4)]
def cat(at, yaw, paw=None, scale=1.0):
    """a very round tabby, sitting, faces -Y"""
    r = em("cat", at); r.rotation_euler = (0, 0, yaw); r.scale = (scale,) * 3
    m = pmat("catfur", (.75, .33, .08), .9); t = m.node_tree; q = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); q.inputs["Sheen Weight"].default_value = .6; g = t.nodes.new("ShaderNodeTexCoord"); w = t.nodes.new("ShaderNodeTexWave"); w.bands_direction = "Z"; w.inputs["Scale"].default_value = 7; w.inputs["Distortion"].default_value = 5; w.inputs["Detail"].default_value = 3; w.inputs["Detail Scale"].default_value = 2.2; e = t.nodes.new("ShaderNodeValToRGB"); c = e.color_ramp.elements; c[0].position, c[0].color, c[1].position, c[1].color = .25, (.4, .13, .025, 1), .6, (.82, .4, .11, 1); t.links.new(g.outputs["Object"], w.inputs["Vector"]); t.links.new(w.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], q.inputs["Base Color"])
    n2 = t.nodes.new("ShaderNodeTexNoise"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (170, 170, 34); bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .45; bp.inputs["Distance"].default_value = .006; t.links.new(g.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], n2.inputs["Vector"]); t.links.new(n2.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], q.inputs["Normal"])
    wh = pmat("catw", (.9, .85, .76), .9); pk = pmat("catp", (.8, .32, .3), .5); dk = pmat("catd", (.02, .015, .01), .4)
    blob("body", [((0, .02, .15), .17, (0, .02, .2), .165, .95), ((0, .0, .22), .14, (0, -.01, .34), .085, .95), ((.1, -.03, .07), .075, (.12, -.09, .05), .055, 1.1), ((-.1, -.03, .07), .075, (-.12, -.09, .05), .055, 1.1)], m, r, .011, 6)
    blob("belly", [((0, -.055, .14), .125, (0, -.05, .22), .1, .9)], wh, r, .011, 6)
    [blob("foot", [((s * .115, -.1, .03), .036, (s * .12, -.165, .028), .034, 1)], wh, r, .007, 4) for s in (1, -1)]
    wire([(.1, .16, .04), (.24, .12, .035), (.3, -.02, .035), (.26, -.13, .045)], .026, m, r)
    h = em("cath", (0, -.03, .42), r); blob("sk", [((0, 0, 0), .082, (0, -.012, .012), .086, .95), ((.045, -.03, -.022), .045, (-.045, -.03, -.022), .045, 1)], m, h, .007, 5); blob("mz", [((.02, -.078, -.026), .025, (-.02, -.078, -.026), .025, .9), ((0, -.066, -.045), .02, (0, -.07, -.045), .02, 1)], wh, h, .005, 4); ell("nose", (0, -.103, -.01), (.0095, .006, .007), pk, h)
    for s in (1, -1):
        me = bpy.data.meshes.new("ear"); 
        for nm, mm, k, yy in (("ear", m, 1, 0), ("eari", pk, .66, -.006)):
            o = lathe(nm, [(.034 * k, 0), (.028 * k, .025 * k), (.012 * k, .06 * k), (0, .072 * k)], mm, h, 20, (s * .048, .0 + yy, .066)); o.scale = (1, .42, 1); o.rotation_euler = (.12, s * .32, 0)
        ell("eb", (s * .034, -.068, .014), (.0215, .016, .0215), pmat("ceg", (.45, .62, .08), .08, coat=1), h); ell("pu", (s * .0335, -.0835, .012), (.0065, .003, .013), dk, h); ell("gl", (s * .0335 + .005, -.0858, .019), (.003, .0015, .003), pmat("glint", (1, 1, 1), emit=2), h)
        o = ell("lid", (s * .034, -.066, .0165), (.0245, .0195, .024), m, h); o.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .12], context="VERTS"); bm.to_mesh(o.data); bm.free(); o.rotation_euler = (0, s * -.12, 0)
        for k in range(4): wire([(s * .035, -.09, -.024 - .004 * k), (s * .09, -.1, -.016 - .012 * k), (s * .15, -.085, -.02 - .02 * k)], .0008, pmat("wsk", (.95, .95, .92), .4), h)
        wire([(0, -.1, -.026), (s * .012, -.1, -.036), (s * .027, -.094, -.033)], .0016, dk, h)
    if paw is not None:
        p = V(paw); blob("arm", [((-.07, -.08, .27), .042, tuple(V((-.07, -.08, .27)).lerp(p, .8)), .03, 1)], m, r, .008, 4); blob("pawb", [(tuple(V((-.07, -.08, .27)).lerp(p, .78)), .031, tuple(p), .033, 1)], wh, r, .006, 4)
        blob("arm2", [((.075, -.08, .27), .042, (.06, -.17, .19), .03, 1), ((.06, -.17, .19), .031, (.02, -.185, .175), .029, 1)], m, r, .008, 4)
    return r, h
def carin(at=(0, 0, 0)):
    """small car from inside, nose = -Y, driver on +X; seat .5"""
    r = em("carin", at); g = pmat("seat", (.16, .17, .2), .85); g2 = pmat("seat2", (.3, .05, .04), .8); d = pmat("dash", (.035, .036, .04), .6); b = pmat("cbody", (.75, .62, .15), .25, coat=1); hl = pmat("head", (.62, .6, .55), .9)
    for x, h in ((.38, 1.08), (-.4, .82)):
        box("sc", (x - .24, -.5, .34), (x + .24, .02, .5), g, r, .05); o = box("sb", (-.24, 0, 0), (.24, .13, h - .46), g, r, .05); o.location = (x, .0, .46); o.rotation_euler = (-.16, 0, 0); o = box("sb2", (-.13, -.008, .06), (.13, .02, h - .56), g2, r, .02); o.location = (x, .0, .46); o.rotation_euler = (-.16, 0, 0)
    [wire([(.38 + s * .07, .11, 1.05), (.38 + s * .07, .13, 1.2)], .007, pmat("chr", (.7, .7, .7), .2, metal=1), r) for s in (1, -1)]; box("hr", (.38 - .13, .09, 1.13), (.38 + .13, .18, 1.3), g, r, .04)
    box("rb", (-.7, .55, .32), (.7, 1.1, .5), g, r, .05); o = box("rbb", (-.7, 0, 0), (.7, .14, .6), g, r, .05); o.location = (0, 1.08, .46); o.rotation_euler = (-.2, 0, 0); box("fl", (-.78, -1.3, .16), (.78, 1.3, .2), d, r, 0)
    for s in (1, -1):
        box("dr", (s * .8 - .04, -1.15, .2), (s * .8 + .04, 1.2, .92), b, r, .03); box("drc", (s * .755 - .015, -1.1, .3), (s * .755 + .015, 1.15, .86), g, r, .02)
        for a, c in (((-.95, .92), (-.34, 1.49)), ((.2, .92), (.2, 1.44)), ((1.35, .92), (.95, 1.42))): wire([(s * .79, a[0], a[1]), (s * .72, (a[0] + c[0]) / 2, 1.2), (s * .64, c[0], c[1])], .032, d if a[0] < 0 else hl, r)
    box("roof", (-.66, -.35, 1.47), (.66, 1.0, 1.5), hl, r, .02); box("rooft", (-.68, -.37, 1.495), (.68, 1.02, 1.53), b, r, .02); box("shelf", (-.7, 1.2, .9), (.7, 1.5, .94), d, r)
    box("dashb", (-.76, -1.2, .55), (.76, -.82, .86), d, r, .05); sw = em("sw", (.38, -.66, .84), r); sw.rotation_euler = (-1.05, 0, 0); bpy.ops.mesh.primitive_torus_add(major_radius=.17, minor_radius=.013, major_segments=64); o = bpy.context.object; o.data.materials.append(d); o.parent = sw; [setattr(p, "use_smooth", True) for p in o.data.polygons]; ell("hub", (0, 0, 0), (.05, .05, .02), d, sw); [wire([(0, 0, 0), (.165 * cos(a), .165 * sin(a), 0)], .01, d, sw) for a in (0, pi, -pi / 2)]
    return r, sw
