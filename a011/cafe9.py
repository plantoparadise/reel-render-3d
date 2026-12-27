"""the popular cafe: table at the origin, comptoir at the back"""
from sets import *
from math import pi, sin, cos
def chair(x, y, yaw, m):
    r = em("chair", (x, y, 0)); r.rotation_euler = (0, 0, yaw); box("cs", (-.22, -.22, .42), (.22, .22, .45), m, r, .015)
    for a in (-1, 1): wire([(a * .19, -.19, .43), (a * .215, -.23, 0)], .016, m, r); wire([(a * .19, .19, .43), (a * .215, .25, 0)], .016, m, r); wire([(a * .2, .2, .43), (a * .205, .25, .7), (a * .19, .29, .88)], .016, m, r); wire([(a * .2, .21, .64), (a * .245, .02, .65), (a * .22, -.18, .62), (a * .2, -.19, .44)], .014, m, r)
    for k in range(5): wire([(-.12 + .06 * k, .215, .45), (-.12 + .06 * k, .255, .68), (-.11 + .055 * k, .29, .87)], .011, m, r)
    wire([(-.19, .29, .88), (0, .305, .9), (.19, .29, .88)], .017, m, r); return r
def express(loc, full=.055):
    r = em("glass", loc); g = glass("gl", (.8, .85, .85), .09); lathe("g", [(0, 0), (.026, 0), (.031, .03), (.035, .085), (.0325, .085), (.0285, .03), (.02, .008), (0, .008)], g, r); lathe("cof", [(0, .009), (.0275, .009), (.029, .03), (.0305, full), (0, full)], pmat("coffee", (.03, .012, .005), .2, coat=.6), r); lathe("crema", [(0, full + .001), (.0305, full + .001), (.031, full + .006), (0, full + .007)], pmat("crema", (.3, .13, .035), .6), r); return r
def table(x, y, r=.36, h=.74):
    t = em("table", (x, y, 0)); st = pmat("inox", (.62, .63, .64), .28, metal=1); lathe("top", [(0, h - .02), (r - .01, h - .02), (r, h - .012), (r, h - .004), (r - .008, h), (0, h)], st, t, 64); lathe("leg", [(.028, .03), (.028, h - .02)], st, t); lathe("ft", [(0, 0), (.2, 0), (.2, .015), (.05, .035), (.03, .06)], pmat("cast", (.03, .035, .03), .5), t); return t
def sheet(name, img, w, h, m_r=.7, bend=.0, crump=.0, sub=14):
    """a bank note: bent sheet, origin at its middle, w along X, h along Z"""
    vs = [((i / sub - .5) * w, bend * ((i / sub - .5) * 2) ** 2 + crump * (sin(i * 1.9 + j) * cos(j * 1.3 - i * .7)), (j / 6 - .5) * h) for j in range(7) for i in range(sub + 1)]; fs = [(j * (sub + 1) + i, j * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i) for j in range(6) for i in range(sub)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = True
        for l in p.loop_indices: v = me.loops[l].vertex_index; uv.data[l].uv = (v % (sub + 1) / sub, v // (sub + 1) / 6)
    m = pmat(name, (1, 1, 1), m_r); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, img)); t.links.new(i.outputs[0], b.inputs["Base Color"]); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def bar(old=0):
    """comptoir: x -2.6..1.2, y 2.0..2.5, top 1.1; work side is y > 2.5"""
    wd = pmat("barw", (.16, .07, .03), .4, coat=.4); st = pmat("inox", (.62, .63, .64), .28, metal=1); top = rough("marb", (.72, .69, .62), .1, 6, .25); box("bf", (-2.6, 2.02, 0), (1.2, 2.08, 1.06), wd, bev=.01); [box("bp", (-2.5 + .62 * k, 1.99, .12), (-1.98 + .62 * k, 2.03, .95), pmat("barp", (.05, .2, .15), .4, coat=.3), bev=.012) for k in range(6)]
    box("btop", (-2.65, 1.94, 1.06), (1.25, 2.52, 1.1), top, bev=.012); [box("bs", (-2.6, 2.1, z), (-.15, 2.48, z + .025), wd) for z in (.35, .7)]; [box("bd", (x, 2.08, 0), (x + .03, 2.48, 1.06), wd) for x in (-2.6, -.15, 1.17)]
    R = random.Random(4); crate = pmat("crate", (.75, .12, .05), .5)
    for k in range(12): x = -2.4 + .19 * k; lathe("bt", [(0, 0), (.035, 0), (.036, .15), (.013, .2), (.013, .245), (0, .247)], pmat("btm%d" % (k % 3), ((.35, .16, .02), (.03, .25, .08), (.75, .3, .03))[k % 3], .12, coat=1), loc=(x, 2.3 + R.uniform(-.05, .05), .376))
    for k in range(14): express((-2.35 + .15 * k, 2.3 + .05 * (k % 2), .726), .02)
    m = em("machine", (-1.7, 2.2, 1.1)); red = pmat("mred", (.5, .03, .02), .25, coat=.8); box("m1", (-.42, -.1, .1), (.42, .24, .46), st, m, .03); box("m2", (-.42, -.12, .36), (.42, -.09, .46), red, m, .01); box("m3", (-.4, -.14, 0), (.4, .24, .05), st, m, .01); lathe("mc", [(0, .46), (.03, .46), (.04, .52), (.0, .56)], pmat("brass", (.75, .5, .15), .25, metal=1), m)
    for x in (-.24, .06): lathe("grp", [(0, .2), (.045, .2), (.045, .28), (0, .28)], st, m, loc=(x, -.05, 0)); wire([(x, -.09, .22), (x, -.24, .2)], .013, pmat("hnd", (.02, .02, .02), .4), m); wire([(x, .2, .47), (x, .2, .5)], .01, st, m)
    [express((-.55 + .12 * k, 2.15, 1.1), .02) for k in range(2)]; g = glass("jar", (.9, .97, .97), .2); lathe("jar", [(0, 0), (.08, 0), (.085, .16), (.06, .19), (0, .2)], g, loc=(.85, 2.25, 1.1)); [ell("cake", (.85 + .035 * cos(k * 2.1), 2.25 + .035 * sin(k * 2.1), 1.125 + .022 * k), (.03, .03, .013), pmat("cake", (.62, .34, .1), .8), None) for k in range(6)]
def room(old=0, back=True):
    """x -3.4..3.2, y -3.4..3.9"""
    k_ = .72 if old else 1; pl = rough("plaster", tuple(q * k_ for q in ((.72, .6, .4) if not old else (.66, .6, .47))), .1 if not old else .28, 1.6); til = tiled("wtile", "tile.png", .3, .3); fl = tiled("ftile", "damier.png", .5, .35); st = pmat("inox", (.62, .63, .64), .28, metal=1); wd = pmat("doorw", (.03, .16, .42) if not old else (.16, .25, .36), .5, coat=.2)
    box("floor", (-3.4, -3.4, -.05), (3.2, 3.9, 0), fl, bev=0); box("ceil", (-3.4, -3.4, 3.1), (3.2, 3.9, 3.15), pmat("ce", (.75, .7, .6), .9), bev=0)
    for lo, hi in (((-3.5, 3.8), (3.3, 3.9)), ((-3.5, -3.4), (-3.4, 3.9)))[0 if back else 1:]: box("w", (*lo, 0), (*hi, 3.1), pl, bev=0)
    if back: box("wt1", (-3.4, 3.78, 0), (3.2, 3.8, 1.35), til, bev=0); box("wt2", (-3.4, -3.4, 0), (-3.38, 3.9, 1.35), til, bev=0); back and box("tr1", (-3.4, 3.76, 1.35), (3.2, 3.8, 1.41), wd); box("tr2", (-3.4, -3.4, 1.35), (-3.36, 3.9, 1.41), wd)
    # street side (x = 3.2): two big windows and a door, the sun comes in
    for y0, y1, z0, z1 in ((-3.4, -2.6, 0, 2.4), (-1.0, -.5, 0, 2.4), (1.1, 1.6, 0, 2.4), (2.6, 3.9, 0, 2.4), (-3.4, 3.9, 2.4, 3.1), (-2.6, -1, 0, .8), (-.5, 1.1, 0, .8)): box("ws", (3.2, y0, z0), (3.3, y1, z1), pl, bev=0)
    for y0, y1 in ((-2.6, -1), (-.5, 1.1)): [box("wf", (3.18, y, .8), (3.26, y + .05, 2.4), wd) for y in (y0, (y0 + y1) / 2 - .025, y1 - .05)]; [box("wf", (3.18, y0, z), (3.26, y1, z + .05), wd) for z in (.8, 1.7, 2.35)]
    # front wall (y = -3.4), only seen from behind the comptoir
    box("wfr", (-3.4, -3.5, 0), (3.2, -3.4, 3.1), pl, bev=0); box("wfrt", (-3.4, -3.4, 0), (3.2, -3.38, 1.35), til, bev=0); box("frd", (-.6, -3.4, 0), (.7, -3.36, 2.3), pmat("outd", (.95, .88, .7), emit=2.2), bev=0); [box("frf", (x, -3.42, 0), (x + .08, -3.32, 2.35), wd) for x in (-.68, .0, .7)]; box("frf", (-.68, -3.42, 2.3), (.78, -3.32, 2.38), wd)
    # shelf wall behind the comptoir
    R = random.Random(8)
    if not back: return
    for z in (1.65, 2.1): 
        box("sh", (-1.6, 3.5, z), (1.6, 3.78, z + .03), pmat("barw", (.16, .07, .03), .4, coat=.4))
        if z < 2:
            for k in range(13):
                x = -1.5 + .245 * k
                if old and R.random() < .4: continue
                if k % 3 == 2: [lathe("cup", [(.024, 0), (.04, .02), (.045, .06), (.041, .06), (.03, .012), (0, .01)], pmat("porc2", (.85, .84, .8), .2, coat=.5), loc=(x, 3.64, z + .03 + .045 * q)) for q in range(4)]
                else: lathe("tin", [(0, 0), (.075, 0), (.075, .2), (.078, .2), (.078, .225), (0, .23)], pmat("tin%d" % (k % 4), ((.6, .05, .03), (.75, .5, .1), (.04, .25, .15), (.35, .16, .06))[k % 4], .3, metal=.3, coat=.5), loc=(x, 3.64, z + .03)); lathe("lab", [(.0757, .06), (.0757, .15)], pmat("lab", (.88, .82, .66), .7), loc=(x, 3.64, z + .03))
            continue
        for k in range(20): x = -1.5 + .157 * k; lathe("b2", [(0, 0), (.04, 0), (.042, .17), (.015, .23), (.015, .28), (0, .285)], pmat("b2m%d" % (k % 4), ((.6, .06, .03), (.03, .28, .1), (.8, .45, .05), (.7, .72, .7))[k % 4], .15, coat=1), loc=(x, 3.64, z + .03)) if R.random() < (.92 if not old else .5) else None
    pic("sg", "qahwa.png", (-.95, 3.75, 2.42), (.95, 3.75, 2.86), "-y"); box("sgb", (-.98, 3.755, 2.39), (.98, 3.79, 2.89), pmat("gold", (.8, .55, .16), .3, metal=1))
    tv = em("tv", (2.1, 3.35, 2.15)); tv.rotation_euler = (.12, 0, -.35); box("tvb", (-.42, 0, -.3), (.42, .34, .3), pmat("tvc", (.03, .03, .035), .4), tv, .03); o = pic("tvs", "match.png", (-.36, -.006, -.23), (.36, -.006, .23), "-y", tv); m = o.data.materials[0]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); i = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"); m.node_tree.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.4
    f = em("fan", (.2, .6, 2.75)); wire([(0, 0, .35), (0, 0, 0)], .015, st, f); lathe("fh", [(0, -.05), (.09, -.04), (.1, .03), (0, .05)], st, f); [setattr(box("fb", (.1, -.065, -.006), (.72, .065, .004), pmat("fbl", (.35, .2, .1), .5), f), "rotation_euler", (.12, 0, k * 2 * pi / 3 + .4)) for k in range(3)]
    if old:   # forty years of cobwebs and a crack
        cw = pmat("web", (.8, .8, .78), .9); R = random.Random(2)
        for cx, cy, sx in ((-3.38, 3.76, 1),): [wire([(cx, cy, 3.08 - .09 * k), (cx + sx * .05 * k, cy - .02, 3.02 - .055 * k), (cx + sx * .11 * k, cy, 3.08)], .0022, cw) for k in range(1, 9)]; [wire([(cx, cy, 3.08), (cx + sx * .95 * cos(a), cy, 3.08 - .8 * sin(a))], .002, cw) for a in (.15, .5, .85, 1.2, 1.5)]
        wire([(-1.5, 3.795, 3.1), (-1.32, 3.795, 2.9), (-1.42, 3.795, 2.72), (-1.2, 3.795, 2.5), (-1.25, 3.795, 2.4)], .008, pmat("crk", (.12, .09, .06), .9))
