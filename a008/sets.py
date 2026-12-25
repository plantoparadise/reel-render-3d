"""the places of the weird reel"""
from kit import *
def pic(name, img, lo, hi, axis, parent=None, r=.6, flip=False):
    """a printed board: image plane between two corners; axis = the way it faces ('-y','-x','+x','z')"""
    lo, hi = V(lo), V(hi)
    P = {"-y": [(lo.x, lo.y, lo.z), (hi.x, lo.y, lo.z), (hi.x, lo.y, hi.z), (lo.x, lo.y, hi.z)], "+y": [(hi.x, lo.y, lo.z), (lo.x, lo.y, lo.z), (lo.x, lo.y, hi.z), (hi.x, lo.y, hi.z)], "+x": [(lo.x, lo.y, lo.z), (lo.x, hi.y, lo.z), (lo.x, hi.y, hi.z), (lo.x, lo.y, hi.z)],
         "-x": [(lo.x, hi.y, lo.z), (lo.x, lo.y, lo.z), (lo.x, lo.y, hi.z), (lo.x, hi.y, hi.z)], "z": [(lo.x, lo.y, lo.z), (hi.x, lo.y, lo.z), (hi.x, hi.y, lo.z), (lo.x, hi.y, lo.z)]}[axis]
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    m = pmat(name, (1, 1, 1), r); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, img)); t.links.new(i.outputs[0], b.inputs["Base Color"]); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def rough(name, c, k=.12, sc=3, r=.85):
    m = pmat(name, c, r); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); g = t.nodes.new("ShaderNodeNewGeometry"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = 6; q = t.nodes.new("ShaderNodeValToRGB")
    t.links.new(g.outputs["Position"], n.inputs["Vector"]); t.links.new(n.outputs[0], q.inputs[0]); e = q.color_ramp.elements; e[0].position, e[1].position = .3, .7; e[0].color = (*[x * (1 - k) for x in c], 1); e[1].color = (*[min(1, x * (1 + k)) for x in c], 1); t.links.new(q.outputs[0], b.inputs["Base Color"])
    u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .25; u.inputs["Distance"].default_value = .02; t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"]); return m
def glass(name="glass", tintc=(.8, .93, .95), a=.16):
    m = pmat(name, tintc, .03); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Alpha"].default_value = a; return m
def lathe(name, prof, m, parent=None, n=40, loc=(0, 0, 0)):
    vs, fs = [], []
    for R, z in prof: vs += [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(prof) - 1): fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent, o.location = parent, loc
    for p in me.polygons: p.use_smooth = True
    return o
def palm(loc, h=6, seed=0, lean=.5, parent=None, sc=1):
    R = random.Random(seed); root = em("palm", loc, parent); root.scale = (sc,) * 3; root.rotation_euler = (0, 0, R.uniform(0, 6)); tr = bpy.data.materials.get("trunk") or rough("trunk", (.3, .19, .1), .3, 12); lf = bpy.data.materials.get("frond") or pmat("frond", (.05, .24, .04), .5, coat=.1)
    n = int(h / .16)
    vs, fs = [], []; path = lambda u: V((lean * u * u, 0, h * u))
    for k in range(n * 2 + 1):
        u = k / (n * 2); r = (.19 - .07 * u) * (1.13 if k % 2 else .93); c = path(u); vs += [tuple(c + V((r * math.cos(a * math.pi / 7), r * math.sin(a * math.pi / 7), 0))) for a in range(14)]
        if k: fs += [((k - 1) * 14 + a, (k - 1) * 14 + (a + 1) % 14, k * 14 + (a + 1) % 14, k * 14 + a) for a in range(14)]
    me = bpy.data.meshes.new("trunk"); me.from_pydata(vs, [], fs); me.materials.append(tr); o = bpy.data.objects.new("trunk", me); bpy.context.scene.collection.objects.link(o); o.parent = root
    vs, fs = [], []; top = path(1)
    for k in range(26):
        a = k * 2.4; el = 1.15 - 1.5 * k / 26 + R.uniform(-.1, .1); L = R.uniform(1.9, 2.5); d = V((math.cos(a), math.sin(a), 0)); sd = V((-d.y, d.x, 0)); P = lambda u: top + d * (L * u * math.cos(el) * (1 - .1 * u)) + V((0, 0, L * (u * math.sin(el) - .62 * u * u)))
        for i in range(24):
            u = .1 + .9 * i / 24; p, q = P(u), P(min(1, u + .045)); w = .5 * math.sin(math.pi * min(1, u * .82 + .16)) * (1 if i < 22 else .5)
            for s in (1, -1): b = len(vs); tip = p + sd * s * w + (q - p).normalized() * w * .55 - V((0, 0, .3 * w)); vs += [tuple(p), tuple(q), tuple(tip)]; fs.append((b, b + 1, b + 2))
    me = bpy.data.meshes.new("fronds"); me.from_pydata(vs, [], fs); me.materials.append(lf); o = bpy.data.objects.new("fronds", me); bpy.context.scene.collection.objects.link(o); o.parent = root; return root
def flowers(pts, r, cols, seed=0, parent=None):
    """bunches of little petals balls merged in one mesh per colour"""
    R = random.Random(seed); bm = {i: bmesh.new() for i in range(len(cols))}
    for p in pts:
        i = R.randrange(len(cols)); g = bmesh.ops.create_icosphere(bm[i], subdivisions=2, radius=r * R.uniform(.7, 1.3)); 
        for v in g["verts"]: v.co = v.co * (1 + .22 * math.sin(9 * math.atan2(v.co.y, v.co.x) + 5 * v.co.z / r)) + V(p)
    for i, b in bm.items():
        me = bpy.data.meshes.new("fl"); b.to_mesh(me); b.free(); me.materials.append(pmat("flw", cols[i], .7)); [setattr(p, "use_smooth", True) for p in me.polygons]; o = bpy.data.objects.new("fl", me); bpy.context.scene.collection.objects.link(o); o.parent = parent
# ------------------------------------------------------------------ the camel, sitting like on a sofa
def camel(at=(0, 0, 0), yaw=0, groom=False, scale=1):
    F = fur(); root = em("camel", (0, 0, 0)); G = {"root": root}; dark = pmat("toe", (.12, .07, .05), .5)
    blob("body", [((.0, .32, .62), .23, (.04, .32, .9), .17, 1), ((-.14, .46, .64), .17, (.2, .46, .64), .17, 1)], F, root, .016, 6)
    G["legs"] = []
    for x0, x1, dz in ((-.14, -.23, 0), (.18, .26, -.05)):
        k = em("leg", (x0, .2, .62), root); G["legs"].append(k); q = lambda p: tuple(V(p) - V((x0, .2, .62)))
        blob("leg", [(q((x0, .2, .62)), .1, q((x1, -.1, .56)), .066, 1), (q((x1, -.1, .56)), .07, q((x1, -.125, .5)), .058, 1), (q((x1, -.125, .5)), .054, q((x1 + .01, -.12, .24 + dz)), .04, 1), (q((x1 + .01, -.12, .24 + dz)), .046, q((x1 + .01, -.135, .19 + dz)), .056, 1)], F, k, .012, 5)
        for s in (1, -1): ell("toe", q((x1 + .01 + s * .03, -.165, .165 + dz)), (.033, .062, .034), F, k); ell("nail", q((x1 + .01 + s * .03, -.215, .16 + dz)), (.018, .016, .016), dark, k)
    H = head(F, root); G.update(H); G["nk"] = neck_curve([(.02, .5, .7), (.07, .33, .92), (.1, .24, 1.2), (.1, .13, 1.49)], [.2, .19, .135, .108], F, root)
    if groom:
        fe = pmat("felt2", (.42, .012, .015), .95); c = lathe("chech", [(.094, 0), (.095, .02), (.088, .1), (.08, .115), (.01, .12)], fe, G["head"], loc=(-.02, 0, .15)); c.rotation_euler = (0, -.12, 0); bk = pmat("tas", (.01, .01, .012), .7); wire([(-.03, 0, .27), (-.02, -.06, .29), (.0, -.115, .22), (.0, -.12, .15)], .006, bk, G["head"])
        wh = pmat("colr", (.92, .92, .9), .6); c = lathe("collar", [(.158, -.075), (.172, -.05), (.166, .0), (.156, .045), (.146, .05)], wh, root, loc=(.093, .262, 1.18)); c.rotation_euler = (.18, 0, 0)
        bow = em("bow", (.095, .068, 1.165), root); sa = pmat("bowt", (.55, .01, .03), .35, coat=.5); bow.rotation_euler = (0, 0, 0)
        for s in (1, -1):
            me = bpy.data.meshes.new("wing"); P = [(s * .012, y, z) for y in (-.012, .012) for z in (-.016, .016)] + [(s * .095, y, z) for y in (-.02, .02) for z in (-.05, .05)]; me.from_pydata(P, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(sa); o = bpy.data.objects.new("wing", me); bpy.context.scene.collection.objects.link(o); o.parent = bow; q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = .009, 3
        box("knot", (-.018, -.026, -.022), (.018, .018, .022), sa, bow, .007); G["bow"] = bow
        ell("rose", (-.1, .085, .93), (.03, .026, .03), pmat("rose", (.75, .02, .05), .6), root)
    root.location, root.rotation_euler, root.scale = at, (0, 0, yaw), (scale,) * 3
    return G
def camel_pose(G, t, look=0, pitch=.12, chew=1, lid=.3, roll=0, up=0):
    """look = head yaw from straight ahead (radians, + = screen right when it faces -Y)"""
    h = G["head"]; h.location = (.1 + .03 * look, .1, 1.5 + up + .004 * math.sin(t * 2.2)); h.rotation_euler = (roll, pitch + .012 * math.sin(t * 1.7), -math.pi / 2 + look)
    G["jaw"].rotation_euler = (0, .1 + chew * (.07 + .07 * math.sin(t * 9)), .05 + chew * .1 * math.sin(t * 9 + 1.5))
    bl = 1 if t % 2.3 < .12 else 0
    for s in (1, -1): G["lid%d" % s].rotation_euler = (0, max(lid, .95 * bl), 0); G["ear%d" % s].rotation_euler = (.25 * s * max(0, math.sin(t * 3.1 + s)) ** 6, 0, 0)
    if "bow" in G: G["bow"].rotation_euler = (0, .06 * math.sin(t * 9), 0)
def camel_track(G): return [G["head"], G["jaw"], G["root"], *G["legs"], *[G[k + str(s)] for s in (1, -1) for k in ("lid", "ear")]] + ([G["bow"]] if "bow" in G else [])
def milk(loc=(0, 0, 0), parent=None):
    r = em("milk", loc, parent); m = pmat("milk", (.9, .93, .97), .35); b = pmat("milkb", (.05, .2, .6), .35); box("carton", (-.055, -.055, 0), (.055, .055, .205), m, r, .003); box("stripe", (-.057, -.057, .035), (.057, .057, .105), b, r, .002); box("ctop", (-.05, -.015, .2), (.05, .015, .245), m, r, .003); return r
# ------------------------------------------------------------------ kitchen
X0, X1, FH, TH = .02, .92, 1.95, .05
def kitchen(door=108, food=False, light=1.0):
    wh = pmat("fridgewhite", (.86, .87, .85), .28, coat=.5); inn = pmat("inner", (.9, .93, .95), .4); gl = pmat("shelf", (.75, .9, .92), .1); chrome = pmat("chrome", (.7, .7, .72), .2, metal=1); wood = pmat("cab", (.10, .29, .27), .45, coat=.2); top = pmat("top", (.72, .66, .55), .3); H, t = FH, TH; K = {}
    box("floor", (-3, -4, -.05), (3, 1, 0), pmat("floor", (.45, .2, .11), .35), bev=0); box("wall", (-3, .8, 0), (3, .9, 3), tiled("walltile", "tile.png", .4), bev=0); pl = rough("plaster", (.72, .62, .45), .06, 2)
    box("side", (1.7, -4, 0), (1.8, 1, 3), pl, bev=0); box("sidel", (-3.05, -4, 0), (-3, 1, 3), pl, bev=0); box("back", (-3, -4.1, 0), (3, -4, 3), pl, bev=0); box("ceil", (-3, -4, 2.75), (3, 1, 2.8), pmat("ce", (.7, .7, .68), .9), bev=0)
    for lo, hi in (((X0, 0, .06), (X0 + t, .78, H)), ((X1 - t, 0, .06), (X1, .78, H)), ((X0 + .01, .004, H - t), (X1 - .01, .77, H - .004)), ((X0 + .01, .004, .064), (X1 - .01, .77, .12)), ((X0 + .01, .72, .07), (X1 - .01, .775, H - .01))): box("fr", lo, hi, wh)
    box("lin", (X0 + t, .7, .12), (X1 - t, .72, H - t), inn, bev=0); box("lampb", (.3, .3, H - t - .025), (.64, .5, H - t - .005), pmat("lamp", (.85, .95, 1), emit=9 * light))
    box("drawer", (X0 + t, .03, .13), (X1 - t, .65, .4), pmat("drw", (.55, .8, .85), .15), bev=.02)
    if food:
        for z in (.72, 1.05, 1.42): box("sh", (X0 + t, .04, z), (X1 - t, .7, z + .015), gl, bev=.002)
        al = pmat("alu2", (.75, .75, .74), .25, metal=1); red = pmat("tom", (.75, .04, .02), .25, coat=.8); egg = pmat("egg", (.85, .62, .45), .5); gr = pmat("sal", (.12, .4, .05), .6); ye = pmat("lem", (.95, .72, .05), .4); hr = pmat("harissa", (.7, .04, .01), .3, coat=.5)
        for k in range(5): ell("tom", (.17 + .085 * k + .01 * (k % 2), .22 + .06 * (k % 2), .775), (.045, .045, .04), red, None)
        for k in range(6): ell("egg", (.6 + .05 * (k % 3), .16 + .06 * (k // 3), .765), (.021, .021, .028), egg, None)
        lathe("pot", [(0, 0), (.13, 0), (.14, .02), (.14, .16), (.15, .17), (.14, .18), (.05, .21), (.0, .215)], al, loc=(.3, .32, 1.066)); ell("pk", (.3, .32, 1.29), (.018, .018, .015), pmat("pkn", (.02, .02, .02), .4), None)
        lathe("har", [(0, 0), (.05, 0), (.052, .1), (.04, .115), (0, .115)], hr, loc=(.55, .2, 1.066)); lathe("harc", [(0, 0), (.044, 0), (.044, .02), (0, .02)], ye, loc=(.55, .2, 1.18)); lathe("wm", [(0, 0), (.06, .01), (.11, .05), (.13, .12), (.11, .19), (.05, .235), (0, .24)], pmat("mel2", (.09, .3, .08), .3, coat=.6), loc=(.73, .33, 1.07))
        R = random.Random(2)
        for k in range(26): ell("sal", (.24 + R.uniform(-.1, .1), .25 + R.uniform(-.07, .07), 1.47 + R.uniform(0, .1)), (.045, .04, .012), gr, None, (R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 3)))
        for k in range(4): ell("lem", (.46 + .07 * k, .2, 1.468), (.035, .03, .03), ye, None)
        K["milk"] = milk((.79, .17, 1.435))
    else: box("shelfL", (X0 + t, .02, .93), (.33, .25, .945), gl, bev=.002)
    D = K["door"] = em("door", (X1, 0, 0)); D.rotation_euler = (0, 0, math.radians(door)); box("doorp", (-.9, -.07, .06), (0, 0, H), wh, D, .02); box("rack1", (-.84, 0, 1.0), (-.06, .11, 1.1), gl, D); box("rack2", (-.84, 0, .4), (-.06, .11, .5), gl, D); wire([(-.83, -.07, 1.25), (-.83, -.13, 1.3), (-.83, -.13, 1.6), (-.83, -.07, 1.65)], .012, chrome, D)
    for k, (x, c) in enumerate(((-.72, (.75, .1, .05)), (-.6, (.1, .4, .12)), (-.46, (.9, .6, .1)), (-.3, (.85, .85, .8)))):
        for z in (1.02, .42): ell("bot", (x, .055, z + .12), (.036, .036, .13), pmat("bot", c, .15, coat=1), D); box("cap", (x - .014, .041, z + .24), (x + .014, .069, z + .29), wh, D, .004)
    box("cab", (-3, .2, 0), (X0 - .03, .8, .86), wood); box("ctr", (-3, .16, .86), (X0 - .02, .8, .91), top); cd = pmat("cabd", (.13, .36, .33), .4, coat=.3)
    for x in (-.5, -1.05, -1.6, -2.15): box("cabd", (x - .24, .185, .08), (x + .24, .205, .8), cd, bev=.012); ell("knob", (x + .19, .175, .62), (.014, .014, .014), chrome, None); box("cabu", (x - .24, .43, 1.8), (x + .24, .45, 2.65), cd, bev=.012)
    box("up", (-3, .45, 1.75), (X0 - .05, .8, 2.7), wood); al = pmat("alu", (.75, .75, .74), .25, metal=1)
    lathe("pot", [(0, 0), (.16, 0), (.17, .02), (.17, .19), (.18, .2), (.16, .22), (.05, .25), (0, .255)], al, loc=(-1.75, .5, .91)); ell("potk", (-1.75, .5, 1.18), (.02, .02, .016), wood, None); lathe("wmel", [(0, 0), (.07, .012), (.13, .06), (.15, .14), (.13, .21), (.06, .265), (0, .27)], pmat("mel", (.09, .3, .08), .3, coat=.6), loc=(-.24, .5, .91))
    area((.47, .25, H - .1), (.45, -.2, .9), .45, 10 * light, (.85, .95, 1)); area((-.1, -.1, 1.75), (-.9, -1, 1.2), .5, 9 * light, (.8, .93, 1)); area((-2.2, -2.6, 2.6), (0, 0, 1.1), 1.4, 90, (.42, .56, 1)); area((1.4, -2.6, 2.7), (.2, 0, 1.2), .8, 60, (1, .66, .36))
    return K
def microwave(x=-.72, z=.91):
    """+ returns door hinge, plate, digits(text setter)"""
    bk = pmat("mwb", (.05, .055, .06), .3, coat=.6); st = pmat("mws", (.72, .72, .74), .3, metal=1); r = em("mw", (x, .2, z)); K = {"root": r}
    for lo, hi in (((-.27, 0, .01), (.27, .4, .035)), ((-.27, 0, .285), (.27, .4, .31)), ((-.27, 0, .035), (-.25, .4, .285)), ((.13, 0, .035), (.27, .4, .285)), ((-.25, .38, .035), (.13, .4, .285))): box("mwc", lo, hi, st, r, .006)
    box("mwp", (.135, -.012, .02), (.268, 0, .3), bk, r, .004); lm = K["lamp"] = area((-.06, .2, .275), (-.06, .2, 0), .12, .001, (1, .78, .42)); lm.parent = r; lm.location = (-.06, .2, .275); lm.rotation_euler = (0, 0, 0)
    K["plate"] = p = em("plate", (-.06, .2, .05), r); lathe("pl", [(0, 0), (.13, 0), (.14, .01), (.13, .012), (0, .006)], glass("plg", (.85, .95, .95), .5), p)
    d = K["door"] = em("mwd", (-.27, 0, 0), r)
    for lo, hi in (((0, -.025, .01), (.04, 0, .31)), ((.36, -.025, .01), (.4, 0, .31)), ((.04, -.025, .01), (.36, 0, .05)), ((.04, -.025, .27), (.36, 0, .31))): box("dfr", lo, hi, bk, d, .004)
    box("dgl", (.04, -.016, .05), (.36, -.01, .27), glass("dg", (.15, .13, .1), .22), d, 0); wire([(.375, -.025, .06), (.375, -.055, .08), (.375, -.055, .24), (.375, -.025, .26)], .007, st, d)
    c = bpy.data.curves.new("dig", "FONT"); c.size, c.align_x, c.extrude, c.offset = .05, "CENTER", .0005, .0008; c.materials.append(pmat("led", (.1, 1, .45), emit=5)); o = bpy.data.objects.new("dig", c); bpy.context.scene.collection.objects.link(o); o.parent, o.location, o.rotation_euler = r, (.2, -.0135, .235), (math.pi / 2, 0, 0); K["dig"] = c
    for i in range(12): box("key", (.15 + .036 * (i % 3), -.016, .19 - .032 * (i // 3)), (.178 + .036 * (i % 3), -.012, .213 - .032 * (i // 3)), pmat("key", (.3, .31, .33), .4), r, .002)
    box("start", (.15, -.017, .035), (.25, -.012, .07), pmat("startk", (.05, .5, .12), .4), r, .003); return K
# ------------------------------------------------------------------ louage: front = -Y, driver on +X
def van(face=True):
    r = em("van", (0, 0, 0)); body = pmat("vwhite", (.86, .86, .83), .25, coat=.8); red = pmat("vred", (.62, .02, .02), .3, coat=.7); rub = pmat("rub", (.02, .02, .022), .7); chrome = pmat("chr", (.75, .75, .77), .15, metal=1); seat = pmat("seat", (.2, .11, .07), .7); dash = pmat("dash", (.035, .035, .04), .6); K = {"root": r}
    pr = [(-2.28, .42), (-2.33, .62), (-2.31, .98), (-2.12, 1.12), (-1.72, 1.22), (-1.1, 2.0), (-.85, 2.1), (2.15, 2.1), (2.28, 1.95), (2.32, .9), (2.3, .42)]
    def ext(name, P, w0, w1, m, bev):
        me = bpy.data.meshes.new(name); n = len(P); me.from_pydata([(w0, y, z) for y, z in P] + [(w1, y, z) for y, z in P], [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if bev: q = o.modifiers.new("b", "BEVEL"); q.width, q.segments, q.limit_method = bev, 4, "ANGLE"; q.angle_limit = .35
        return o
    o = ext("vbody", pr, -.95, .95, body, .07); cuts = [ext("in", [(-1.68, .62), (-1.66, 1.16), (-1.03, 1.97), (-.83, 2.04), (2.12, 2.04), (2.2, 1.9), (2.2, .62)], -.89, .89, body, 0)]
    cuts.append(ext("ws", [(-1.95, 1.28), (-1.4, 1.28), (-.95, 1.87), (-1.45, 1.87)], -.82, .82, body, 0))   # windscreen
    cuts.append(ext("rw", [(2.0, 1.3), (2.6, 1.3), (2.6, 1.88), (2.0, 1.88)], -.72, .72, body, 0))
    for P in ([(-1.42, 1.28), (-.98, 1.86), (-.45, 1.86), (-.45, 1.28)], [(-.28, 1.28), (-.28, 1.86), (.85, 1.86), (.85, 1.28)], [(1.0, 1.28), (1.0, 1.86), (2.0, 1.86), (2.0, 1.28)]): cuts.append(ext("sw", P, -1.2, 1.2, body, 0))
    for y in (-1.5, 1.45):
        c = lathe("arch", [(0, -1.3), (.42, -1.3), (.42, 1.3), (0, 1.3)], body); c.rotation_euler = (0, math.pi / 2, 0); c.location = (0, y, .36); bpy.context.view_layer.update(); c.data.transform(c.matrix_world); c.matrix_world = Matrix(); cuts.append(c); bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(c.data); bm.free()
    for c in cuts: m = o.modifiers.new("c", "BOOLEAN"); m.operation, m.object, m.solver = "DIFFERENCE", c, "EXACT"
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; o.parent = r
    for c in cuts: bpy.data.objects.remove(c)
    [setattr(p, "use_smooth", True) for p in me.polygons]; me.set_sharp_from_angle(angle=.5)
    for s in (1, -1):
        g = s * .952; box("strp", (g - .004, -2.0, .98), (g + .004, 2.22, 1.13), red, r, 0); box("mir", (s * 1.0, -1.42, 1.3), (s * 1.16, -1.36, 1.52), rub, r, .02); box("mirg", (s * 1.01, -1.362, 1.32), (s * 1.15, -1.355, 1.5), chrome, r, 0)
        box("door", (g - .003, -.4, .5), (g + .003, -.39, 1.27), rub, r, 0); box("hnd", (g - .012, -.62, 1.17), (g + .016, -.48, 1.195), rub, r, .005)
        ell("lamp", (s * .7, -2.29, .84), (.16, .06, .1), pmat("hl", (1, .95, .8), .1, coat=1, emit=1.5), r); box("tail", (s * .82 - .07, 2.27, .95), (s * .82 + .07, 2.335, 1.3), pmat("tl", (.7, .01, .01), .2, coat=1, emit=.6), r, .02)
    box("grl", (-.45, -2.345, .74), (.45, -2.3, .92), rub, r, .015); box("bmp", (-.93, -2.4, .4), (.93, -2.22, .6), rub, r, .04); box("bmpr", (-.93, 2.24, .4), (.93, 2.4, .58), rub, r, .04); box("plate", (-.24, -2.41, .45), (.24, -2.4, .55), pmat("plt", (.02, .02, .02), .4), r, .003); box("plate2", (-.24, 2.4, .43), (.24, 2.41, .53), pmat("plt", (.02, .02, .02), .4), r, .003)
    box("rs", (-.5, -.78, 2.1), (.5, -.62, 2.34), body, r, .02); pic("lw", "louage.png", (-.3, -.785, 2.115), (.3, -.785, 2.33), "-y", r); pic("lwb", "louage.png", (-.3, -.615, 2.115), (.3, -.615, 2.33), "+y", r)
    for s, a in ((1, "+x"), (-1, "-x")): pic("dst", "dest.png", (s * .962, .2, .68), (s * .962, 1.0, .92), a, r) if False else pic("dst", "dest.png", (s * .957, -.2, .62), (s * .957, .95, .85), a, r)
    pic("dstb", "dest.png", (-.55, 2.335, .98), (.55, 2.335, 1.2), "+y", r); gl = glass("vgl", (.02, .03, .035), .05)
    me = bpy.data.meshes.new("wsg"); me.from_pydata([(-.84, -1.7, 1.24), (.84, -1.7, 1.24), (.84, -1.13, 1.9), (-.84, -1.13, 1.9)], [], [(0, 1, 2, 3)]); me.materials.append(gl); q = bpy.data.objects.new("wsg", me); bpy.context.scene.collection.objects.link(q); q.parent = r
    q = pic("hoodtxt", "hood.png", (-.31, 0, 0), (.31, 0, 1), "-y", r, .5)
    for v, (y, z) in zip(q.data.vertices, ((-2.06, 1.143), (-2.06, 1.143), (-1.84, 1.198), (-1.84, 1.198))): v.co.y, v.co.z = y, z
    for x, d in ((-.1, -.55), (.72, .12)): wire([(x, -1.735, 1.235), (x + (d - x) * .5, -1.66, 1.32), (d, -1.6, 1.39)], .011, rub, r); ell("wp", (x, -1.735, 1.232), (.028, .028, .02), rub, r)
    box("dash", (-.88, -1.7, .8), (.88, -1.16, 1.17), dash, r, .05); box("rmir", (-.13, -1.1, 1.78), (.13, -1.07, 1.86), rub, r, .01)
    for x in (.42, -.42): box("st", (x - .25, -.78, .72), (x + .25, -.22, .93), seat, r, .05); box("sb", (x - .25, -.24, .85), (x + .25, -.1, 1.52), seat, r, .06); box("hr", (x - .13, -.21, 1.55), (x + .13, -.12, 1.74), seat, r, .04)
    for y in (.75, 1.65): box("st", (-.8, y - .5, .72), (.8, y, .93), seat, r, .05); box("sb", (-.8, y - .02, .85), (.8, y + .1, 1.5), seat, r, .06)
    w = K["wheel"] = em("sw", (.42, -1.05, 1.2), r); w.rotation_euler = (math.radians(-25) + math.pi / 2, 0, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=.19, minor_radius=.014, major_segments=48); q = bpy.context.object; q.data.materials.append(rub); q.parent = w; ell("hub", (0, 0, 0), (.05, .05, .02), rub, w); [wire([(0, 0, 0), (.19 * math.cos(a), .19 * math.sin(a), 0)], .012, rub, w) for a in (math.pi, 0, -math.pi / 2)]
    for q in list(w.children): [setattr(p, "use_smooth", True) for p in getattr(q.data, "polygons", [])]
    K["wh"] = []
    for x in (.8, -.8):
        for y in (-1.5, 1.45):
            e = em("wh", (x, y, .35), r); K["wh"].append(e); q = lathe("ty", [(.2, -.1), (.33, -.1), (.35, -.07), (.35, .07), (.33, .1), (.2, .1)], rub, e); q.rotation_euler = (0, math.pi / 2, 0); q = lathe("rm", [(0, -.07), (.07, -.09), (.2, -.06), (.21, -.1), (.21, .1), (.2, .06), (.07, .09), (0, .07)], chrome, e); q.rotation_euler = (0, math.pi / 2, 0)
            for k in range(5): a = k * 1.2566; ell("bolt", (.093 * (1 if x > 0 else -1), .11 * math.cos(a), .11 * math.sin(a)), (.012, .025, .025), rub, e)
    return K
# ------------------------------------------------------------------ street: pavement x<0, road x>0, runs along Y
def facade(y0, y1, h, c, x=-2.6, s=1, seed=0, shop=None):
    """wall whose face is at x and looks to +s x"""
    R = random.Random(seed); wm = rough("wl", c, .05, 1.5); bl = pmat("blu", (.03, .16, .5), .4, coat=.3); ir = pmat("iron", (.02, .05, .16), .5); st = pmat("stn", (.74, .62, .42), .8); dk = pmat("wdk", (.05, .07, .1), .15, coat=.6); f = lambda a, b: (min(x + s * a, x + s * b), max(x + s * a, x + s * b))
    B = {}
    def X(a, b, y, yy, z, zz, m, bev=.01):
        u = f(a, b); vs, fs = B.setdefault(m.name, ([], [])); k = len(vs); vs += [(p, q, w) for p in u for q in (y, yy) for w in (z, zz)]; fs += [tuple(k + i for i in t) for t in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    X(-4, 0, y0, y1, 0, h, wm, 0); X(0, .1, y0, y1, h - .18, h, st); X(0, .05, y0, y1, 0, .45, bl if seed % 2 else st); n = max(1, int((y1 - y0) / 1.7)); fl = int(h / 2.9)
    for k in range(n):
        y = y0 + (k + .5) * (y1 - y0) / n
        for i in range(1 if shop else 0, fl):
            z = 1.0 + 2.9 * i
            if i == 0 and k == n // 2:
                X(0, .08, y - .62, y + .62, 0, 2.45, st); X(.04, .11, y - .46, y + .46, 0, 2.25, bl); [ell("stud", (x + s * .112, y - .36 + .12 * a + (.0), .3 + .28 * b), (.008, .014, .014), pmat("stud", (.02, .02, .02), .4), None) for a in range(7) for b in range(7) if (a + b) % 2 == 0]; continue
            X(-.05, .012, y - .45, y + .45, z, z + 1.35, dk, 0); X(0, .07, y - .55, y + .55, z + 1.35, z + 1.47, st); X(0, .1, y - .55, y + .55, z - .1, z, st)
            if R.random() < .55:
                for g in (1, -1): X(.01, .05, y + g * .68 - .21, y + g * .68 + .21, z, z + 1.35, bl); [X(.05, .06, y + g * .68 - .17, y + g * .68 + .17, z + .08 + .11 * q, z + .14 + .11 * q, ir, 0) for q in range(11)]
            else:
                for q in range(8): X(.14, .155, y - .44 + .125 * q, y - .425 + .125 * q, z - .02, z + 1.3, ir, 0)
                for q in range(4): X(.14, .15, y - .45, y + .45, z + .02 + .4 * q, z + .04 + .4 * q, ir, 0)
                X(0, .16, y - .46, y + .46, z - .04, z - .01, ir, 0)
    if shop:
        img, col = shop; ym = (y0 + y1) / 2; w = (y1 - y0) * .42; X(-.02, .02, ym - w, ym + w, .45, 2.3, dk, 0); X(0, .06, ym - w, ym + w, 2.45, 2.95, pmat("sb", (.1, .1, .1), .5)); pic("shop", img, (x + s * .065, ym - w * .9, 2.48), (x + s * .065, ym + w * .9, 2.92), "+x" if s > 0 else "-x")
        for k in range(12): a = ym - w + 2 * w * k / 12; me = bpy.data.meshes.new("awn"); me.from_pydata([(x + s * .05, a, 2.42), (x + s * .05, a + w / 6, 2.42), (x + s * 1.0, a + w / 6, 2.05), (x + s * 1.0, a, 2.05), (x + s * 1.0, a, 1.92), (x + s * 1.0, a + w / 6, 1.92)], [], [(0, 1, 2, 3), (3, 2, 5, 4)]); me.materials.append(pmat("aw", col if k % 2 else (.9, .88, .8), .8)); o = bpy.data.objects.new("awn", me); bpy.context.scene.collection.objects.link(o)
    _flush(B)
def _flush(B):
    for n, (vs, fs) in B.items():
        me = bpy.data.meshes.new("fac"); me.from_pydata(vs, [], fs); me.materials.append(bpy.data.materials[n]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); bpy.context.scene.collection.objects.link(bpy.data.objects.new("fac", me))
def sun(e, to, c=(1, .9, .74)):
    l = bpy.data.lights.new("s", "SUN"); l.energy, l.color, l.angle = e, c, .012; o = bpy.data.objects.new("s", l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = V(to).to_track_quat("Z", "Y").to_euler(); return o
def clouds():
    w = bpy.context.scene.world.node_tree; bg = w.nodes["Background"]; tc = w.nodes.new("ShaderNodeTexCoord"); n = w.nodes.new("ShaderNodeTexNoise"); mp = w.nodes.new("ShaderNodeMapping"); r = w.nodes.new("ShaderNodeValToRGB"); mp.inputs["Scale"].default_value = (1.4, 1.4, 5); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 7
    w.links.new(tc.outputs["Generated"], mp.inputs[0]); w.links.new(mp.outputs[0], n.inputs["Vector"]); w.links.new(n.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .48, (.16, .42, .9, 1), .68, (.95, .96, 1, 1); w.links.new(r.outputs[0], bg.inputs[0])
def street():
    box("road", (0, -30, -.2), (7.5, 60, -.12), rough("asph", (.075, .078, .085), .2, 9), bev=0); box("pav", (-2.7, -30, -.2), (-.25, 60, 0), tiled("pave", "pave.png", .62, .55), bev=0); box("pav2", (7.7, -30, -.2), (10.2, 60, 0), tiled("pave2", "pave.png", .62, .55), bev=0)
    a, b = pmat("kb", (.03, .03, .035), .7), pmat("kw", (.85, .84, .8), .7)
    for k in range(60):
        y = -10 + k * .8
        for x in (-.25, 7.45): box("kerb", (x, y, -.2), (x + .25, y + .79, .015), a if k % 2 else b, bev=.015)
    for k in range(16): box("ln", (3.68, -8 + 3 * k, -.12), (3.8, -6.6 + 3 * k, -.117), b, bev=0)
    y = -9
    for i, (L, h, c, sh) in enumerate(((6, 6.2, (.86, .83, .76), None), (5, 9, (.8, .5, .33), ("cafe.png", (.05, .32, .2))), (5.5, 6.2, (.88, .86, .82), None), (4.5, 9, (.86, .7, .42), ("hallaq.png", (.06, .14, .42))), (6, 6.2, (.86, .84, .8), None), (7, 9, (.78, .46, .34), None), (9, 6.2, (.87, .84, .78), None))): facade(y, y + L, h, c, -2.6, 1, i, sh); y += L
    y = -9
    for i, (L, h, c) in enumerate(((7, 9, (.86, .7, .45)), (6, 6.2, (.88, .86, .8)), (7, 9, (.8, .5, .36)), (6, 6.2, (.86, .83, .76)), (8, 9, (.84, .66, .42)), (9, 6.2, (.88, .85, .8)))): facade(y, y + L, h, c, 10.2, -1, i + 11); y += L
    box("end", (-8, 36, 0), (16, 40, 9.2), rough("endw", (.8, .48, .35), .06, 1.5), bev=0)
    for k in range(9):
        for z in (1.2, 4.1, 6.9): box("ew", (-6.4 + 2.3 * k, 35.95, z), (-5.4 + 2.3 * k, 36.02, z + 1.4), pmat("ewd", (.03, .16, .45), .4), bev=0)
    for k, y in enumerate((-3.5, 5.5, 14, 23)): palm((-.75, y, 0), 5.2, k, .3); palm((8.2, y + 3, 0), 5.6, k + 9, .3); box("pit", (-1.1, y - .35, -.02), (-.4, y + .35, .012), pmat("soil", (.16, .09, .05), .9), bev=0)
def car(x, y, c, z=-.12):
    r = em("car", (x, y, z)); m = pmat("cp", c, .25, coat=1); g = pmat("cg", (.03, .045, .06), .08, coat=1); k = pmat("ck", (.02, .02, .02), .7); ch = pmat("cc", (.7, .7, .72), .2, metal=1)
    o = box("cb", (-.78, -1.9, .32), (.78, 1.9, .86), m, r, .12); o.modifiers["b"].segments = 6; o = box("ct", (-.66, -.75, .8), (.66, 1.35, 1.38), g, r, .16); o.modifiers["b"].segments = 6; o = box("crf", (-.6, -.5, 1.33), (.6, 1.1, 1.42), m, r, .04)
    for s in (1, -1):
        for yy in (-1.2, 1.2): q = lathe("w", [(0, -.1), (.17, -.1), (.18, -.085), (.29, -.1), (.31, -.06), (.31, .06), (.29, .1), (.18, .085), (.17, .1), (0, .1)], k, r, loc=(s * .7, yy, .31)); q.rotation_euler = (0, math.pi / 2, 0); q = lathe("h", [(0, 0), (.15, 0), (.12, .03), (0, .04)], ch, r, loc=(s * .8, yy, .31)); q.rotation_euler = (0, s * math.pi / 2, 0)
        ell("hl", (s * .55, -1.88, .65), (.13, .05, .09), pmat("chl", (1, .95, .85), .1, coat=1), r); ell("tl", (s * .6, 1.88, .65), (.11, .04, .07), pmat("ctl", (.6, .01, .01), .2, coat=1), r)
    box("bp", (-.75, -1.98, .36), (.75, -1.86, .48), ch, r, .03); box("bp", (-.75, 1.86, .36), (.75, 1.98, .48), ch, r, .03); return r
def yard():
    """wedding garden at dusk; arch at y=3"""
    box("g", (-14, -14, -.1), (14, 14, 0), tiled("ptile", "pave.png", .9, .5), bev=0); wl = rough("ww", (.86, .82, .74), .06, 1.2); box("wb", (-14, 4.6, 0), (14, 4.9, 3.4), wl, bev=0); box("wt", (-14, 4.5, 3.4), (14, 5, 3.55), pmat("wtr", (.03, .16, .5), .4), bev=.02); P = []; R = random.Random(8)
    for k in range(420): a = math.pi * k / 420; P.append((.75 + 1.75 * math.cos(a) + R.uniform(-.13, .13), 3.2 + R.uniform(-.13, .13), 1.35 + 1.75 * math.sin(a) + R.uniform(-.13, .13)))
    for s in (1, -1): P += [(.75 + s * 1.75 + R.uniform(-.13, .13), 3.2 + R.uniform(-.13, .13), R.uniform(.05, 1.35)) for _ in range(150)]
    flowers(P, .06, [(.85, .1, .3), (.95, .9, .86), (.9, .45, .55), (.08, .28, .06)], 3); pic("mab", "mabrouk.png", (-.55, 4.55, 2.3), (2.05, 4.55, 2.92), "-y"); bulb = pmat("bulb", (1, .72, .35), emit=14); dk = pmat("wr", (.02, .02, .02), .8)
    for j, (y, x0, x1) in enumerate(((4.2, -8, 9), (1.2, -8, 9), (-1.6, -8, 9))):
        q = [(x0 + (x1 - x0) * k / 36, y, 3.5 - .5 * (1 - (2 * ((k / 9) % 1) - 1) ** 2)) for k in range(37)]; wire(q, .008, dk); [ell("bl", (p[0], p[1], p[2] - .05), (.04, .04, .05), bulb, None) for p in q[::2]]
    for k, x in enumerate((-6, 5.6, 8)): palm((x, 3.7, 0), 5, k, .4)
    for x in (-3.2, 3.9): box("tb", (x - .5, 3.0, .7), (x + .5, 3.9, .76), pmat("cl", (.9, .88, .84), .8)); box("tc", (x - .48, 3.02, 0), (x + .48, 3.88, .72), pmat("cl2", (.86, .83, .8), .8), bev=.04); flowers([(x + R.uniform(-.2, .2), 3.4 + R.uniform(-.2, .2), .86 + R.uniform(0, .15)) for _ in range(22)], .06, [(.85, .1, .3), (.95, .9, .86)], 5)
def salon():
    """living room; sofa along y=0 (front edge), seat z .47"""
    box("fl", (-4, -7, -.05), (4, 1.2, 0), rough("tilef", (.55, .33, .2), .12, 2, .35), bev=0); box("wb", (-4, .85, 0), (4, 1, 3.2), tiled("pap", "paper.png", .62, .8), bev=0); pl = pmat("wsd", (.72, .55, .32), .8); [box("ws", (s * 3.6 - .05, -7, 0), (s * 3.6 + .05, 1, 3.2), pl, bev=0) for s in (1, -1)]; box("ce", (-4, -7, 3.2), (4, 1.2, 3.25), pmat("ceil", (.85, .82, .75), .9), bev=0); box("sk", (-4, .82, 0), (4, .86, .16), pmat("skr", (.25, .12, .06), .5))
    pic("rug", "carpet.png", (-2.1, -3.7, .012), (2.1, -.55, .012), "z", r=.95); ve = rough("velv", (.32, .03, .06), .15, 14, .8); go = pmat("gold", (.8, .55, .16), .3, metal=1); wd = pmat("swd", (.16, .07, .03), .4, coat=.4)
    box("s0", (-2.4, .02, .12), (2.4, .8, .3), wd, bev=.03)
    for k in range(4): box("s1", (-2.38 + 1.19 * k, -.02, .28), (-1.2 + 1.19 * k, .6, .47), ve, bev=.05); box("s2", (-2.38 + 1.19 * k, .5, .45), (-1.2 + 1.19 * k, .78, 1.02), ve, bev=.07)
    for s in (1, -1): box("s3", (s * 2.5 - .12, 0, .1), (s * 2.5 + .12, .8, .72), ve, bev=.08)
    wire([(-2.45, .72, 1.0), (-1.2, .74, 1.14), (0, .74, 1.2), (1.2, .74, 1.14), (2.45, .72, 1.0)], .028, go)
    for x, w, h, c in ((-1.75, .8, .6, (.1, .35, .5)), (1.75, .8, .6, (.5, .25, .12)), (0, .62, .8, (.12, .3, .16))): box("frm", (x - w / 2, .8, 2.05 - h / 2), (x + w / 2, .85, 2.05 + h / 2), go, bev=.02); box("cnv", (x - w / 2 + .06, .79, 2.05 - h / 2 + .06), (x + w / 2 - .06, .8, 2.05 + h / 2 - .06), rough("art", c, .8, 5), bev=0)
    wa = pmat("lampw", (1, .75, .42), emit=10)
    for k in range(6): a = k * math.pi / 3; ell("lb", (.42 * math.cos(a), -1.6 + .42 * math.sin(a), 2.62), (.055, .055, .07), wa, None); wire([(0, -1.6, 2.7), (.22 * math.cos(a), -1.6 + .22 * math.sin(a), 2.5), (.42 * math.cos(a), -1.6 + .42 * math.sin(a), 2.55)], .012, go)
    wire([(0, -1.6, 3.2), (0, -1.6, 2.65)], .015, go); R = random.Random(5)
    for k in range(15): x = -3.3 + .47 * k; ell("bal", (x, .55 + R.uniform(-.1, .1), 2.8 + R.uniform(-.14, .14)), (.15, .15, .18), pmat("balm", ((.8, .05, .12), (.9, .86, .8), (.85, .6, .15))[k % 3], .15, coat=1), None)
    area((0, -3.4, 2.9), (0, 0, .9), 2.2, 150, (1, .88, .72)); area((-2.8, -4.5, 2.4), (0, 0, 1), 1, 80, (.75, .85, 1))
def confetti(n, x=(-2, 2), y=(-3, .4), seed=1):
    R = random.Random(seed); O = []; M = [pmat("cf", c, .4) for c in ((.9, .1, .2), (1, .75, .15), (.1, .5, .8), (.95, .93, .9), (.2, .65, .25))]
    for k in range(n): o = box("cf", (-.014, -.02, -.0008), (.014, .02, .0008), M[k % 5], bev=0); o["p"] = (R.uniform(*x), R.uniform(*y), R.uniform(0, 3), R.uniform(2, 7), R.uniform(0, 6)); O.append(o)
    return O
def confetti_pose(O, t, t0=0):
    for o in O: x, y, z, w, p = o["p"]; h = 3.0 - ((t - t0) * .85 + z) % 3.0; o.location = (x + .12 * math.sin(t * 2 + p), y + .08 * math.cos(t * 1.7 + p), h); o.rotation_euler = (t * w + p, t * w * .7, p)
def darbouka(loc, parent=None):
    r = em("darb", loc, parent); lathe("db", [(.0, 0), (.1, 0), (.085, .05), (.07, .16), (.09, .24), (.145, .32), (.15, .42), (.14, .425)], pmat("dbm", (.1, .3, .5), .2, coat=1), r); lathe("ds", [(.142, .42), (.13, .432), (0, .434)], pmat("skin", (.9, .84, .7), .5), r); lathe("dr", [(.153, .385), (.158, .395), (.153, .42)], pmat("gold2", (.8, .55, .16), .3, metal=1), r); return r
