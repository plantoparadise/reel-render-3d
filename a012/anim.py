"""the ostrich in the lift. cast and sets live in ../a011, helpers in ../a011h. blender -b -P anim.py -- anim <outdir> <scale%> <samples> <first> <last> [step]"""
import os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); _s = open(os.path.join(H_, "..", "a011h", "anim.py"), encoding="utf8").read(); _a, _b = _s.split("# ================================================================== shots")
FRAMES = 'FR = [("lift", 0), ("ask", 66), ("ppl", 107), ("jp1", 156), ("la", 203), ("mel", 237), ("glp", 288), ("egg", 331), ("por", 372), ("btn", 407), ("fsh", 446), ("lad", 499), ("flp", 540), ("arr", 574), ("gap", 605), ("rid", 634), ("jp2", 662), ("end", 731)]'
exec(compile("\n".join(FRAMES if l.startswith("FR = ") else l for l in _a.split("\n")), os.path.join(H_, "anim.py"), "exec")); sys.path.insert(0, H_)
from ostrich import *
def world(col, st, ex=.35): setup(1080, 1920, SM, col, st); bpy.context.scene.view_settings.exposure = ex
def link(o, p=None): bpy.context.scene.collection.objects.link(o); o.parent = p; return o
def text(s, loc, size, m, rot=(pi / 2, 0, 0), p=None, ex=.002): c = bpy.data.curves.new("t", "FONT"); c.body, c.size, c.align_x, c.align_y, c.extrude = s, size, "CENTER", "CENTER", ex; c.materials.append(m); o = link(bpy.data.objects.new("t", c), p); o.location, o.rotation_euler = loc, rot; return o
def poly(nm, vs, fs, m, p=None): me = bpy.data.meshes.new(nm); me.from_pydata(vs, [], fs); me.materials.append(m); return link(bpy.data.objects.new(nm, me), p)
def steel(n="stl", c=(.62, .63, .65), r=.28): return pmat(n, c, r, metal=1)
def hides(o, t, on): o.location = V(o.location) if on else V((0, 30, -40))
# ------------------------------------------------------------------ the ostrich moves
NKS, NN = [], 44
def bez(a, b, c, d, u): v = 1 - u; return a * v ** 3 + b * 3 * v * v * u + c * 3 * v * u * u + d * u ** 3
def bird(at=(0, 0, 0), yaw=0, tie=True):
    G = ostrich(at, yaw, tie); o = G["neck"]; c = o.data; c.splines.clear(); s = c.splines.new("POLY"); s.points.add(NN - 1); s.use_smooth = True; NKS.append(s); G["sp"] = s; G["col"] = next((o for o in G["root"].children if o.name.startswith("ocollar")), None); tr(G["root"], G["head"], G["jaw"], *[G[k + str(q)] for k in ("lid", "wing", "leg") for q in (1, -1)]); SCL.extend([G["leg1"], G["leg-1"], G["head"]])
    if tie: [setattr(G[k], "rotation_mode", "QUATERNION") for k in ("col", "tie")]; tr(G["col"], G["tie"]); SCL.append(G["col"])
    G["at"], G["yaw"] = V(at), yaw; return G
REST = (0, -.36, 1.7)
def op(G, t, head=REST, yaw=0, pitch=0, roll=0, jaw=0, lid=.5, hs=1.5, up=(0, .1, 1), bul=None, duck=0, tie=0, at=None, turn=0, wob=.012):
    """head = where the neck ends (own axes), up = the way the neck arrives there, bul = (place 0..1, size) of the thing going down"""
    L = V((wob * sin(t * 1.9), wob * .7 * sin(t * 2.3 + 1), wob * .6 * sin(t * 3.1))); h = V(head) + L; A = V((0, -.2, 1.12)); d = (h - A).length; u_ = V(up).normalized(); P = [bez(A, A + V((0, -.34, .07)) * d, h - u_ * d * .55, h, i / (NN - 1)) for i in range(NN)]
    for i, (p, q) in enumerate(zip(P, G["sp"].points)):
        u = i / (NN - 1); q.co = (*p, 1); q.radius = kf(u, [(0, .09), (.22, .068), (.62, .052), (1, .05)]) + (bul[1] * math.exp(-((u - bul[0]) / .11) ** 2) if bul else 0)
    k = int(NN * .56); T = (P[k + 1] - P[k - 1]).normalized(); q = V((0, 0, 1)).rotation_difference(T); b = bul[1] * math.exp(-((.56 - bul[0]) / .11) ** 2) if bul else 0
    if G["col"]: g = 1 + b / .066; G["col"].location, G["col"].rotation_quaternion, G["col"].scale = P[k], q, (g, g, 1); G["tie"].location = P[k] + q @ V((0, -.07 * g, -.025)); G["tie"].rotation_quaternion = Quaternion((1, 0, 0), -.06 - tie) @ Quaternion((0, 1, 0), .04 * sin(t * 2.4))
    H = G["head"]; H.location = h + u_ * .01; H.rotation_euler = (pitch, roll, yaw); H.scale = (hs,) * 3; G["jaw"].rotation_euler = (jaw * .45, 0, 0); bl = 1 if t % 2.3 < .1 else 0
    for s in (1, -1): G["lid%d" % s].rotation_euler = (-.75 + 1.5 * max(lid, bl), 0, s * GZ); G["leg%d" % s].scale = (1, 1, (.9 - duck) / .9)
    G["root"].location = (V(at) if at else G["at"]) - V((0, 0, duck)); G["root"].rotation_euler = (0, 0, G["yaw"] + turn)
def beak(G): return G["head"]
# ------------------------------------------------------------------ places
def liftset(num="4", up=True, op_=1.0, hall=True):
    st, sd = steel(), steel("std", (.4, .41, .43), .35); W_, Z_, D_ = .6, 2.28, 1.5; cream = rough("wallc", (.86, .74, .55), .1); tl = tiled("tl", "tile.png", .4, .22); fl = pmat("flr", (.62, .56, .48), .16, coat=.5); dk = pmat("dk", (.02, .02, .022), .5); wd = pmat("liftw", (.3, .13, .05), .3, coat=.5)
    box("floor", (-3, -5, -.06), (3, .02, 0), fl); box("lf", (-W_, .02, -.06), (W_, D_, 0), pmat("lfl", (.1, .1, .11), .35, coat=.3))
    for a, b in ((-3, -W_ - .1), (W_ + .1, 3)): box("w", (a, 0, 1.1), (b, .12, 3.2), cream); box("wt", (a, -.015, 0), (b, .12, 1.1), tl); box("wb", (a, -.03, 1.1), (b, .0, 1.14), wd)
    box("top", (-W_ - .1, 0, Z_ + .1), (W_ + .1, .12, 3.2), cream); DR = []
    for s in (1, -1):
        box("jamb", *((W_ if s > 0 else -W_ - .1, -.04, 0), (W_ + .1 if s > 0 else -W_, .14, Z_ - .001)), st); e = tr(em("door")); box("door", (-.305, .05, 0), (.305, .085, Z_), sd, e); box("dl", (-.0, .046, .1), (.006, .05, Z_ - .1), dk, e, 0); DR.append((e, s))
    box("lint", (-W_ - .101, -.045, Z_), (W_ + .101, .14, Z_ + .102), st)
    box("sideL", (-W_ - .03, .1, 0), (-W_, D_, Z_), wd); box("sideR", (W_, .1, 0), (W_ + .03, D_, Z_), wd); box("bk", (-W_, D_, 0), (W_, D_ + .03, .95), wd); box("mir", (-W_, D_, .95), (W_, D_ + .03, Z_), pmat("mirr", (.9, .92, .92), .02, metal=1)); wire([(-W_ + .04, D_ - .05, .93), (W_ - .04, D_ - .05, .93)], .017, st)
    box("ceil", (-W_, .1, Z_), (W_, D_, Z_ + .03), sd); box("lamp", (-.35, .4, Z_ - .02), (.35, 1.1, Z_ - .004), pmat("lampe", (1, .9, .72), .5, emit=7)); area((0, .7, Z_ - .05), (0, .6, 0), .6, 42, (1, .86, .64))
    box("disp", (-.2, -.06, Z_ + .16), (.2, -.0, Z_ + .36), dk); text(num, (-.04, -.064, Z_ + .26), .17, pmat("led", (1, .06, .02), .5, emit=6)); z0, z1 = (.22, .3) if up else (.3, .22); poly("arr", [(.08, -.066, Z_ + z0), (.14, -.066, Z_ + z0), (.11, -.066, Z_ + z1)], [(0, 1, 2)], pmat("led2", (1, .06, .02), .5, emit=6))
    box("cp", (W_ + .2, -.03, 1.2), (W_ + .33, .0, 1.48), st)
    for z, e in ((1.27, 0), (1.39, 5)): c = lathe("btn", [(0, .012), (.026, .012), (.03, 0)], pmat("bt%d" % e, (1, .5, .1) if e else (.8, .8, .8), .4, emit=e), loc=(W_ + .265, -.03, z)); c.rotation_euler = (pi / 2, 0, 0)
    box("cp2", (-W_, .4, .92), (-W_ + .012, .58, 1.56), st)
    for i in range(6): c = lathe("b", [(0, .01), (.026, .01), (.03, 0)], pmat("bw", (.9, .88, .8), .4, emit=.6), loc=(-W_ + .012, .49, .99 + .1 * i)); c.rotation_euler = (0, pi / 2, 0)
    lathe("pot", [(0, 0), (.15, 0), (.2, .36), (.18, .36), (.16, .3), (0, .3)], pmat("terra", (.5, .17, .07), .75), loc=(1.25, -.35, 0)); palm((1.25, -.35, .25), 1.0, 3, .05, None, .32)
    box("hb", (-3, -5.1, 0), (3, -5, 3.2), pmat("hbm", (.8, .68, .5), .8)); box("hd", (-.5, -5, 0), (.5, -4.95, 2.1), pmat("hdm", (.03, .2, .42), .4)); [box("hs", (s * 3.05 - .05, -5, 0), (s * 3.05 + .05, .1, 3.2), cream) for s in (1, -1)]; box("hc", (-3, -5, 3.2), (3, .1, 3.25), pmat("hcm", (.85, .8, .7), .9))
    area((2.3, -3.2, 2.9), (0, 0, 1.1), 1.6, 150, (1, .84, .62)); area((-2.4, -3.0, 2.4), (-.3, 0, 1.2), 1.4, 70, (.72, .84, 1)); doors(DR, op_); return DR
def doors(DR, k): [setattr(e, "location", (s * (.305 + .545 * k), 0, 0)) for e, s in DR]
def hall(num="4", up=True, op_=1.0): world((.55, .68, 1), .35, .25); return liftset(num, up, op_)
def melon(r=.15):
    m = pmat("melon", (.1, .3, .07), .25, coat=.7); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); tc = t.nodes.new("ShaderNodeTexCoord"); g = t.nodes.new("ShaderNodeTexGradient"); g.gradient_type = "RADIAL"; n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 5; n.inputs["Detail"].default_value = 5; a = t.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 11; f = t.nodes.new("ShaderNodeMath"); f.operation = "PINGPONG"; f.inputs[1].default_value = .5; r_ = t.nodes.new("ShaderNodeValToRGB"); e = r_.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .16, (.01, .06, .012, 1), .26, (.16, .4, .09, 1); L = t.links.new
    L(tc.outputs["Object"], g.inputs[0]); L(tc.outputs["Object"], n.inputs["Vector"]); L(g.outputs[0], a.inputs[0]); L(n.outputs[0], a.inputs[2]); L(a.outputs[0], f.inputs[0]); L(f.outputs[0], r_.inputs[0]); L(r_.outputs[0], b.inputs["Base Color"])
    c = tr(em("melon")); bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=r); o = bpy.context.object; o.scale = (1, 1, 1.12); o.parent = c; o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]; wire([(0, 0, r * 1.1), (.005, 0, r * 1.22), (.02, 0, r * 1.3)], .006, pmat("stalk", (.2, .25, .05), .7), c); SCL.append(c); return c
def eggo(s=1.0):
    c = tr(em("egg")); o = lathe("egg", [(.078 * (max(0, sin(pi * i / 30)) ** .95) * (1.0 - .16 * cos(pi * i / 30) * -1 * -1), -.1 * cos(pi * i / 30)) for i in range(31)], pmat("eggm", (.9, .8, .62), .28, coat=.5, sss=.1), c, 48); o.scale = (s,) * 3; SCL.append(c); return c
def house():
    """a small Tunisian house that lives its own life; origin = floor middle, front -Y, .62 wide, .8 high"""
    r = tr(em("house")); SCL.append(r); w = rough("hw", (.9, .87, .8), .07, 9); b = pmat("hblue", (.02, .14, .5), .35, coat=.4); dk = pmat("hdk", (.03, .035, .05), .12, coat=.6); lit = pmat("hlit", (1, .68, .25), .4, emit=2.2); st = pmat("hst", (.72, .58, .36), .7); mt = steel("htk", (.7, .71, .72), .35); H = {"r": r, "sh": []}
    box("hb", (-.31, -.25, 0), (.31, .25, .74), w, r, .012); box("hp", (-.33, -.27, .72), (.33, .27, .8), w, r, .012); box("hpt", (-.335, -.275, .79), (.335, .275, .812), b, r, .006); box("hst", (-.325, -.265, 0), (.325, .265, .07), st, r, .008)
    box("dr", (-.085, -.262, .05), (.085, -.245, .34), b, r, .006); ell('ar', (0, -.25, .34), (.085, .0125, .085), b, r)
    bpy.ops.mesh.primitive_torus_add(major_radius=.1, minor_radius=.014); q = bpy.context.object; q.data.materials.append(st); q.parent, q.location, q.rotation_euler = r, (0, -.255, .34), (pi / 2, 0, 0); [box("aj", (s * .1 - .014, -.269, .05), (s * .1 + .014, -.241, .34), st, r, .004) for s in (1, -1)]; [ell("st", (x, -.264, z), (.004, .004, .004), dk, r) for x in (-.05, -.02, .02, .05) for z in (.1, .16, .22, .28, .34)]; box("sp", (-.13, -.33, 0), (.13, -.25, .03), st, r, .005)
    for s in (1, -1):
        x = s * .18; box("wi", (x - .068, -.256, .46), (x + .068, -.246, .64), lit, r, 0); box("pu", (x - .03, -.262, .5), (x + .03, -.254, .58), dk, r, .003); H.setdefault("pu", []).append(tr(bpy.data.objects[bpy.context.scene.collection.objects[-1].name])); box("wl", (x - .085, -.285, .44), (x + .085, -.245, .46), st, r, .004); box("wt", (x - .08, -.275, .64), (x + .08, -.245, .66), st, r, .004)
        for g in (1, -1):
            e = tr(em("shu", (x + g * .07, -.262, .55), r)); box("s", (-.068 if g > 0 else 0, -.008, -.09), (0 if g > 0 else .068, .002, .09), b, e, .003); [box("sl", (-.06 if g > 0 else .008, -.012, -.075 + .022 * k), (-.008 if g > 0 else .06, -.006, -.063 + .022 * k), pmat("hb2", (.03, .2, .6), .4), e, 0) for k in range(7)]; H["sh"].append((e, g))
    lathe("tk", [(0, 0), (.07, 0), (.07, .14), (.055, .16), (0, .165)], mt, r, loc=(.17, .1, .8)); o = lathe("di", [(0, 0), (.05, .01), (.095, .04), (.1, .045), (.05, .015)], pmat("dish", (.8, .8, .8), .5), r, loc=(-.18, .05, .95)); o.rotation_euler = (1.0, 0, .4); wire([(-.18, .05, .79), (-.18, .06, .95)], .007, mt, r); return H
def hpose(H, at, yaw=0, shut=.06, s=1.0, tilt=0, side=0, look=0, sq=1):
    r = H["r"]; r.location, r.rotation_euler, r.scale = at, (tilt, side, yaw), (s / sq ** .5, s / sq ** .5, s * sq)
    for e, g in H["sh"]: e.rotation_euler = (0, 0, g * 2.75 * (1 - shut))
    for p in H["pu"]: p.location = (look, 0, 0)
def house_tie(H, G):
    """she gave it her tie"""
    t = tr(em("htie", (0, -.335, .44), H["r"])); SCL.append(t); [setattr(o, "parent", t) for o in list(G["tie"].children)]; t.scale = (.8,) * 3; wh = pmat("ocol2", (.93, .93, .91), .55); [box("cl", (min(s * .005, s * .1), -.012, -.0), (max(s * .005, s * .1), .012, .05), wh, t, .006) for s in (1, -1)]; return t
def petals(n, x, y, seed=3):
    R = random.Random(seed); m = pmat("petal", (.95, .5, .62), .6, sss=.1); O = []
    for k in range(n): o = poly("pt", [(-.016, 0, 0), (0, -.022, .004), (.016, 0, 0), (0, .022, .006)], [(0, 1, 2, 3)], m); o["p"] = (R.uniform(*x), R.uniform(*y), R.uniform(0, 4), R.uniform(1, 4), R.uniform(0, 6)); O.append(o)
    return tr(*O) and O
def petal_pose(O, t, dy=0):
    for o in O: x, y, z, w, p = o["p"]; h = 4 - (t * .9 + z) % 4; o.location = (x + .3 * sin(t * 1.4 + p), y + dy + .2 * cos(t + p), h); o.rotation_euler = (t * w + p, t * w * .8, p)
def japan(long=90):
    """road along Y, cherry trees, the red gate, the mountain at the far end"""
    world((.3, .55, 1), 1.0, .4); clouds(); sun(4.6, (.22, -.9, .7), (1, .93, .82)); gr = rough("grass", (.2, .36, .08), .25, 1.5); box("gr", (-160, -20, -.3), (160, 260, -.02), gr, bev=0); box("rd", (-3, -20, -.1), (3, 200, 0), rough("asj", (.11, .115, .13), .15, 8), bev=0); wh = pmat("lnw", (.85, .85, .82), .7)
    for k in range(40): box("dl", (-.06, -18 + 4 * k, 0), (.06, -16 + 4 * k, .004), wh, bev=0)
    for s in (1, -1): box("el", (s * 2.75 - .05, -20, 0), (s * 2.75 + .05, 200, .004), wh, bev=0); box("kb", (s * 3.12 - .12, -20, -.1), (s * 3.12 + .12, 200, .14), pmat("kst", (.6, .58, .55), .8), bev=0); box("pv", (s * 4.1 - .9, -20, -.1), (s * 4.1 + .9, 200, .1), pmat("pvj", (.7, .6, .58), .8), bev=0)
    R = random.Random(4); F = lambda u: 62 * (1 - u) ** 1.75; n = 30   # the mountain
    P = [(150 * (1 - .0) * (i / n) ** 1.0, 88 * (1 - i / n) ** 1.9) for i in range(n + 1)]; P[0] = (6, 86); P[1] = (8, 84); mt = lathe("fuji", P, pmat("fuj", (.2, .29, .48), 1), None, 90, (24, 245, -3)); nt = mt.data.materials[0].node_tree; b = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"); g = nt.nodes.new("ShaderNodeNewGeometry"); x = nt.nodes.new("ShaderNodeSeparateXYZ"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .22; no.inputs["Detail"].default_value = 4; a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 30; rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .62, .66; rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (.2, .3, .52, 1), (.92, .94, 1, 1); dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 100; L = nt.links.new
    L(g.outputs["Position"], x.inputs[0]); L(g.outputs["Position"], no.inputs["Vector"]); L(no.outputs[0], a.inputs[0]); L(x.outputs[2], a.inputs[2]); L(a.outputs[0], dv.inputs[0]); L(dv.outputs[0], rp.inputs[0]); L(rp.outputs[0], b.inputs["Base Color"])
    tk = rough("sakt", (.13, .07, .06), .3, 9); base = em("sak"); D = []; pts = []
    for k in range(7):
        a = k * 2.4; p1 = V((.12 * cos(a), .12 * sin(a), 1.5 + .1 * k)); p2 = p1 + V((.9 * cos(a), .9 * sin(a), .7)); p3 = p2 + V((.8 * cos(a + .3), .8 * sin(a + .3), .35)); D.append(wire([(0, 0, .0), (.05, 0, .9), p1, p2, p3], .055, tk)); pts += [tuple(p2.lerp(p3, R.random()) + V((R.gauss(0, .32), R.gauss(0, .32), R.gauss(.12, .24)))) for _ in range(230)]
    D.append(wire([(0, 0, -.1), (.04, .02, .9), (.1, .05, 1.9)], .13, tk)); S_ = bpy.context.scene.collection.objects; n0 = set(o.name for o in S_); flowers(pts, .085, [(.95, .42, .56), (.98, .68, .76), (.92, .32, .48)], 2); fl = [o for o in S_ if o.name not in n0]; [setattr(q, 'use_smooth', True) for o in fl for q in o.data.polygons]; D += fl
    for k in range(13):
        for s in (1, -1):
            if k == 0 and s == 1: pass
            y = -8 + 5.5 * k + 2 * (s > 0); e = em("sk", (s * (4.4 + .3 * R.random()), y, 0)); e.rotation_euler, e.scale = (0, 0, R.uniform(0, 6)), (R.uniform(1.25, 1.6),) * 3
            for o in D: q = link(o.copy(), e)
    for o in D: o.hide_render = True
    rd = pmat("torii", (.72, .06, .02), .4, coat=.3); bk = pmat("torb", (.03, .025, .025), .5); T = em("torii", (0, 34, 0))
    for s in (1, -1): lathe("tp", [(.26, 0), (.22, 5.2)], rd, T, loc=(s * 3.0, 0, 0)); lathe("tb", [(.36, 0), (.34, .6), (.25, .62)], bk, T, loc=(s * 3.0, 0, 0))
    box("t1", (-3.7, -.14, 3.9), (3.7, .14, 4.3), rd, T, .02); wire([(-4.7, 0, 5.55), (-2.3, 0, 5.28), (0, 0, 5.2), (2.3, 0, 5.28), (4.7, 0, 5.55)], .25, rd, T); wire([(-4.8, 0, 5.85), (-2.3, 0, 5.57), (0, 0, 5.48), (2.3, 0, 5.57), (4.8, 0, 5.85)], .17, bk, T); box("t3", (-.3, -.17, 4.3), (.3, .17, 5.1), bk, T, .02)
    for k in range(7):   # paper lanterns
        for s in (1, -1): y = -4 + 9 * k; wire([(s * 3.35, y, 0), (s * 3.35, y, 2.7), (s * 3.0, y, 2.75)], .03, bk); ell("lan", (s * 3.0, y, 2.4), (.17, .17, .24), pmat("lanm", (1, .32, .12), .5, emit=1.2), None); lathe("lc", [(.1, 0), (.1, .04)], bk, loc=(s * 3.0, y, 2.62))
def jcar(c=(.95, .62, .05)):
    """tiny open car, faces -Y, the wheel is on the Japanese side (x<0), floor .3, seats .52"""
    r = tr(em("jcar")); K = {"r": r, "wh": []}; m = pmat("jc", c, .2, coat=1); k = pmat("jk", (.02, .02, .022), .7); ch = steel("jch", (.8, .8, .82), .15); se = pmat("jse", (.5, .06, .04), .6, coat=.2); wt = pmat("jw", (.92, .92, .9), .3, coat=.5)
    box("lo", (-.76, -1.55, .24), (.76, 1.5, .5), m, r, .1); box("hood", (-.72, -1.52, .42), (.72, -.72, .8), m, r, .13).modifiers["b"].segments = 8; box("tail", (-.72, .78, .42), (.72, 1.48, .82), m, r, .13).modifiers["b"].segments = 8; [box("sd", (s * .73 - .035, -.8, .4), (s * .73 + .035, .86, .78), m, r, .03) for s in (1, -1)]; box("flo", (-.7, -.8, .26), (.7, .85, .32), k, r, 0); box("dash", (-.7, -.85, .62), (.7, -.58, .84), k, r, .04)
    for s in (1, -1):
        box("st", (s * .35 - .28, -.28, .34), (s * .35 + .28, .36, .52), se, r, .05); box("sb", (s * .35 - .28, .3, .4), (s * .35 + .28, .44, .92), se, r, .05); q = lathe("hl", [(0, .05), (.07, .045), (.115, .02), (.125, 0), (.13, -.06)], pmat("jhl", (1, .96, .86), .1, coat=1), r, loc=(s * .48, -1.5, .66)); q.rotation_euler = (pi / 2, 0, 0); q = lathe("hr", [(.125, .0), (.145, .01), (.15, -.06)], ch, r, loc=(s * .48, -1.505, .66)); q.rotation_euler = (pi / 2, 0, 0)
        for y in (-1.0, 1.0):
            e = tr(em("wh", (s * .7, y, .3), r)); K["wh"].append(e); q = lathe("w", [(0, -.09), (.17, -.09), (.18, -.08), (.28, -.09), (.3, -.05), (.3, .05), (.28, .09), (.18, .08), (.17, .09), (0, .09)], k, e); q.rotation_euler = (0, pi / 2, 0); q = lathe("h", [(0, .02), (.05, .03), (.15, .012), (.17, 0)], wt, e, loc=(s * .09, 0, 0)); q.rotation_euler = (0, s * pi / 2, 0); [ell("hn", (s * .11, .1 * cos(a), .1 * sin(a)), (.008, .018, .018), k, e) for a in (0, 1.57, 3.14, 4.71)]
    wire([(-.68, -.74, .8), (-.63, -.66, .98), (0, -.64, 1.01), (.63, -.66, .98), (.68, -.74, .8)], .02, ch, r); g = pmat("jgl", (.9, .97, 1), .02); b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Alpha"].default_value = .1; poly("ws", [(-.66, -.73, .82), (.66, -.73, .82), (.61, -.66, .98), (-.61, -.66, .98)], [(0, 1, 2, 3)], g, r)
    box("bp", (-.74, -1.64, .3), (.74, -1.52, .42), ch, r, .04); box("bp", (-.74, 1.48, .3), (.74, 1.6, .42), ch, r, .04); sw = K["sw"] = tr(em("sw", (-.35, -.5, .9), r)); bpy.ops.mesh.primitive_torus_add(major_radius=.16, minor_radius=.014, major_segments=60); o = bpy.context.object; o.data.materials.append(k); o.parent = sw; [setattr(p, "use_smooth", True) for p in o.data.polygons]; [wire([(0, 0, 0), (.15 * cos(a), .15 * sin(a), 0)], .011, k, sw) for a in (0, pi, -pi / 2)]; sw.rotation_euler = (1.0, 0, 0)
    M = em("mk", (0, -1.2, .806), r); M.rotation_euler = (.03, 0, 0); [poly("mk%d" % s, [(0, -.17, .0), (s * .13, -.05, 0), (s * .13, .17, 0), (0, .05, 0)], [(0, 1, 2, 3)], pmat("mk%d" % s, col, .4, coat=.4), M) for s, col in ((-1, (.02, .42, .12)), (1, (1, .85, .02)))]; box("pl", (-.34, -1.665, .28), (.34, -1.645, .44), wt, r, .01); text("AUTO ÉCOLE", (0, -1.668, .36), .105, pmat("plt", (.02, .05, .3), .5), p=r); return K
def drive(K, y, x=-1.5, roll=0, pit=0, yaw=0, z=0, turn=0):
    r = K["r"]; r.location, r.rotation_euler = (x, y, z), (pit, roll, yaw); [setattr(w, "rotation_euler", (y / .3, 0, 0)) for w in K["wh"]]; K["sw"].rotation_euler = (1.0, turn, 0); return r
def ladder(L=2.3):
    r = tr(em("ladder")); w = rough("ladw", (.62, .4, .16), .2, 14, .6); [box("lr", (s * .2 - .025, -.022, 0), (s * .2 + .025, .022, L), w, r) for s in (1, -1)]; [wire([(-.2, 0, .22 + .28 * k), (.2, 0, .22 + .28 * k)], .017, w, r) for k in range(int((L - .2) / .28))]; return r
def fish(L=.34):
    r = tr(em("fish")); m = pmat("fishm", (.5, .6, .68), .18, coat=1, metal=.5); o = pmat("fisho", (.85, .3, .06), .4, coat=.4); ell("fb", (0, 0, -L * .5), (.035, .075, L * .46), m, r); [poly("ft", [(0, 0, -L * .9), (0, .09, -L * 1.2), (0, .0, -L * 1.1), (0, -.09, -L * 1.2)], [(0, 1, 2, 3)], o, r)]; poly("fd", [(0, .06, -L * .3), (0, .13, -L * .5), (0, .06, -L * .75)], [(0, 1, 2)], o, r); [ell("fe", (s * .026, -.02, -L * .18), (.014, .018, .018), pmat("few", (.95, .95, .9), .1, coat=1), r) and ell("fp", (s * .036, -.02, -L * .18), (.006, .009, .009), pmat("feb", (.01, .01, .01), .1), r) for s in (1, -1)]; return r
def arms(h, t, o=0): idle(h, t, o)
# ------------------------------------------------------------------ shots (t = seconds)
LX = (.13, .2, 0); WARP = {}
def s_lift():
    D = hall(); O = bird(LX, -.1); h = who("hero")
    def pose(t):
        k = bk(t, .1, .95, .8); doors(D, .18 + .82 * k); n = ez(t, .9, 1.7); nod = ez(t, 1.5, 1.9); op(O, t, vm((.05, -.1, 1.68), (-.05, -.4, 1.72), n), yaw=-.5 * n - .05, pitch=.05 + .11 * n, roll=.1 * nod, lid=.5, jaw=.0)
        j = ez(t, .75, 1.0); st = ez(t, .7, 1.05); h.root((-.66, -.62 - .2 * st, 0), 1.0 + .0 * st); h.spine(.04 - .22 * st); h.stand(.1); h.lookat(vm((.1, 0, 1.5), (.0, -.35, 1.85), st), .85); h.face(jaw=.62 * j * (1 - .35 * ez(t, 1.6, 2.2)), brow=1.3 * j, lid=-.35 * j + blink(t, .7) * (t > 1.5))
        idle(h, t, 0, R=(-.27, -.02, .93)); u = ez(t, .7, 1.0); h.arm("L", vm((.25, -.05, .94), (.34, -.3, 1.2), u), pole=(.7, .4, -.6), f=vm((0, -.2, -1), (.3, -.2, 1), u), n=vm((-1, 0, 0), (0, -1, .1), u), curl=.15); z = ez(t, 0, 2.7); camera(vm((.34, -3.35, 1.45), (.26, -2.75, 1.55), z), vm((-.16, 0, 1.3), (-.12, 0, 1.45), z), 33, 0, t)
    return pose
def s_ask():
    D = hall(); O = bird(LX, -.1); area((-.5, -1.4, 2.0), (0, -.5, 1.8), .5, 14, (1, .9, .75))
    def pose(t):
        a, b = ez(t, 3.25, 3.42) * (1 - ez(t, 3.62, 3.8)), ez(t, 3.84, 4.0); ln = ez(t, 2.7, 3.2); h = vm((-.05, -.4, 1.72), (-.06, -.62, 1.72), ln); h = V(h) + V((0, 0, .1 * a - .1 * b)); op(O, t, h, yaw=-.28 + .1 * sin(t * 2), pitch=.1 - .5 * a + .42 * b, roll=.1 - .22 * ez(t, 3.6, 3.9), jaw=talk(t, (2.72, 3.55), (3.62, 4.42)) * 1.5, lid=.5 - .32 * (a + b), up=(0, -.35 * ln + .1, 1), hs=1.55)
        camera(vm((-.38, -1.75, 1.78), (-.34, -1.6, 1.8), ez(t, 2.7, 4.4)), (.06, -.3, 1.74), 43, 0, t)
    return pose
def s_ppl():
    D = hall(); O = bird((.3, .75, 0), -.1); P = [(who("grandma"), -.62, -1.0, .1), (who("cousin"), -.14, -1.4, 0), (who("khalti"), .3, -1.15, -.1)]; area((-.2, .3, 2.2), (0, -1.1, 1.3), .7, 46, (1, .88, .7)); area((-1.6, -.4, 2.4), (0, -1.2, 1.2), .7, 30, (.8, .88, 1))
    def pose(t):
        g = bk(t, 5.75, 6.0, 1.4) if t > 5.75 else 0; u = ez(t, 5.95, 6.2)
        for i, (c, x, y, yw) in enumerate(P):
            hp = .05 * abs(sin(pi * cl((t - 5.75) / .28))); c.root((x, y, hp), pi + yw); c.spine(-.06 * g); c.stand(.09); idle(c, t, i); H = c.hipz / .93; sd = "R" if i != 1 else "L"; s = -1 if sd == "R" else 1; d = ez(t, 5.72 + .04 * i, 5.92 + .04 * i); c.arm(sd, vm((s * .25, -.05, .92 * H), (s * .24, -.22, 1.78 * H), d), pole=(s, .4, -.4), f=vm((0, -.1, -1), (0, -.1, 1), d), n=vm((-s, 0, 0), (0, -1, 0), d), curl=(mix(.3, .02, d), .3 + 1.2 * d, .3 + 1.2 * d, .3 + 1.2 * d), thumb=.2 + .7 * d)
            c.lookat(vm((.2, .3, 1.8), (.1, .2, 2.8), .55 * ez(t, 5.8, 6.1)), .9); c.face(jaw=talk(t, (5.6 + .05 * i, 6.45)) * 1.5 + .05, brow=.5 + .6 * g, smile=.8, lid=blink(t, i * .7))
        op(O, t, (-.0, -.42, 1.72 + .05 * u), yaw=-.25 - .2 * u, pitch=.05 - .55 * u, lid=.5, hs=1.35, roll=.05); camera(vm((-.16, 1.4, 1.62), (-.12, 1.3, 1.6), ez(t, 4.4, 6.5)), (.06, -1.1, 1.42), 25, 0, t)
    return pose
def s_jp1():
    japan(); K = jcar(); g = who("grandma"); c, ch = cat((0, 0, 0), 0, paw=(-.2, -.2, .62), scale=1.45); tr(c, ch); P = petals(120, (-3.5, 3), (-5, 7)); pad = tr(em("pad")); box("pd", (-.11, -.008, -.15), (.11, .008, .15), pmat("pdw", (.3, .16, .07), .5), pad); box("pp", (-.095, -.012, -.135), (.095, -.008, .12), pmat("ppw", (.95, .95, .92), .7), pad)
    def pose(t):
        u = t - 6.5; y = 22 - 6.5 * u; sw = sin(u * 4.3); x = -1.45 + .42 * sin(u * 4.3 - .9); yw = -.14 * sw; bp = .018 * abs(sin(u * 9)); drive(K, y, x, .035 * sw, .0, yw, bp, sw * .9); petal_pose(P, t, y)
        M = lambda p: V((x, y, bp)) + Matrix.Rotation(yw, 3, "Z") @ V(p); c.location = M((-.35, .06, .5)); c.rotation_euler = (0, .1 * sw, yw); ch.rotation_euler = (.05 * sin(t * 9), .1 * sw, .35 * sin(t * 5))
        p = M((.35, .08, 0)); sit(g, p.x, p.y, yw, .52, .0, .1, -.34, .1, .32); g.spine(-.05); q = .07 * sin(t * 11) * ez(t, 6.9, 7.1); g.arm("R", (-.16, -.3, g.hipz + .28), pole=(-1, 0, -.6), f=(.5, -.4, .7), n=(0, 1, -.2), curl=.6); pad.location = g.at((-.04, -.36, g.hipz + .33)); pad.rotation_euler = (-.9, 0, yw); g.arm("L", (.22, -.42, g.hipz + .62 + q), pole=(1, 0, -.5), f=(-.25, -1, .15), n=(-.3, 0, -1), curl=(.02, 1.4, 1.5, 1.5), thumb=.9); g.lookat(M((-.4, -.9, 1.35)), .8); g.face(frown=.6, jaw=talk(t, (6.7, 7.2), (7.3, 8.4)) * 1.2, lid=.15 + blink(t))
        camera((-1.2, y - 3.5, 1.62), (-1.45 + .5 * (x + 1.45), y, 1.34), 36, .0, t, .01)
    return pose
def s_la():
    D = hall(); O = bird(LX, -.1); h = who("hero"); area((-.9, -2.6, 2.0), (-.2, -.9, 1.5), .8, 24, (1, .88, .7))
    def pose(t):
        w = .3 * sin((t - 8.5) * 15) * (1 - ez(t, 9.5, 9.8)); r = ez(t, 8.42, 8.58); h.root((-.24, -.85, 0), .08); h.spine(.05); h.stand(); h.arm("R", vm((-.26, -.1, 1.0), (-.24 + .05 * w, -.4, 1.42), r), pole=(-1, .2, -.8), f=V((-w * .9, -.12, 1)), n=(0, -1, -.1), curl=(.02, 1.55, 1.6, 1.6), thumb=1.0); h.arm("L", (.25, -.03, .93), f=(0, -.12, -1), n=(-1, 0, 0), curl=.3)
        h.head(-.35 * w, .02); h.eyes((-.1, -3, 1.5)); h.face(jaw=talk(t, (8.46, 8.84), (8.86, 9.85)), frown=.9, lid=.12 + blink(t, .9)); op(O, t, (.12, -.42, 1.76), yaw=-.25 + .45 * sin((t - 8.5) * 9) * ez(t, 8.5, 8.7), pitch=.1, lid=.5); z = ez(t, 8.4, 9.9); camera(vm((-.1, -3.0, 1.5), (-.14, -2.75, 1.55), z), (-.14, 0, 1.46), 33, 0, t)
    return pose
def s_mel():
    D = hall(); O = bird(LX, -.1); h = who("hero"); M = melon(.15)
    def pose(t):
        u = ez(t, 10.55, 11.1); k = ez(t, 9.85, 10.5); h.root((mix(-1.15, -.62, k), -.68, .02 * abs(sin(t * 9)) * (1 - k)), 1.0); h.spine(mix(.0, .1, u) - .06); h.stand(.1); p = V(h.at(vm((0, -.3, 1.02), (.0, -.44, 1.3), u))); M.location = p; M.rotation_euler = (.3, .2, .6)
        for sd, g in (("L", 1), ("R", -1)): h.arm(sd, p + h.d((g * .17, .03, -.07)), pole=h.d((g, .3, -.7)), f=h.d((-g * .3, -.9, .3)), n=h.d((-g, 0, .6)), curl=.35, local=False)
        h.lookat(vm((.1, -.4, 1.8), (.0, -.5, 1.8), u), .85); h.face(smile=.9 * u, brow=.7 * u, jaw=talk(t, (10.0, 10.5), (10.65, 11.8)) * .8, lid=blink(t, .2)); n = ez(t, 11.0, 11.5); w = ez(t, 11.05, 11.25); op(O, t, vm((-.02, -.38, 1.74), (-.16, -.5, 1.68), n), yaw=-.55 - .15 * n, pitch=.12 + .25 * n, roll=.12 * sin(t * 3) * (1 - n), lid=.5 - .5 * w, jaw=.35 * ez(t, 11.4, 11.6))
        z = ez(t, 9.9, 12); camera(vm((.25, -2.95, 1.5), (.16, -2.5, 1.55), z), vm((-.24, 0, 1.38), (-.2, 0, 1.5), z), 34, 0, t)
    return pose
def s_glp():
    D = hall(); O = bird(LX, -.1); h = who("hero"); M = melon(.15); area((.9, -1.9, 2.1), (.1, -.2, 1.5), .7, 20, (1, .9, .75))
    def pose(t):
        R_ = lambda p: V(LX) + Matrix.Rotation(-.1, 3, "Z") @ V(p); th = cl((t - 12.18) / .3); inn = ez(t, 12.5, 12.68); sw = cl((t - 12.66) / .8); dn = ez(t, 12.5, 12.7) * (1 - ez(t, 13.25, 13.5)); wn = ez(t, 12.0, 12.35); aft = ez(t, 13.35, 13.6); hd = vm((-.06, -.42, 1.68), (-.02, -.36, 1.74 + .05 * dn), wn); ho = R_(hd)
        bp = mix(1.0, .1, sw ** 1.1); br = .13 * ez(t, 12.62, 12.7) * (1 - ez(t, 13.3, 13.46)); kick = .9 * math.exp(-((t - 13.05) / .09) ** 2); op(O, t, hd, yaw=-.45 * (1 - dn) - .1, pitch=.25 - 1.0 * wn + .15 * inn + .8 * aft, jaw=2.3 * ez(t, 12.1, 12.35) * (1 - ez(t, 12.58, 12.68)) + .5 * math.exp(-((t - 13.62) / .05) ** 2), lid=mix(.1, .5, aft) + .5 * dn * (1 - inn), bul=(bp, br), tie=kick, hs=1.55)
        h.root((-.62, -.72, 0), 1.0); h.stand(.1); a = V(h.at((.0, -.44, 1.3))); g_ = ho + Matrix.Rotation(-.1, 3, "Z") @ V((0, -.26, .17)); arc = vm(a, g_, th) + V((0, 0, .22 * sin(pi * th) * .8)); M.location = vm(arc, ho + V((0, -.05, .05)), inn); s = 1 - .45 * inn; M.scale = (s,) * 3; M.rotation_euler = (t * 5 * (t > 12.18), .2, .6)
        if inn >= 1: M.location = (0, 30, -20)
        h.spine(.05 - .1 * th); rl = ez(t, 12.18, 12.3)
        for sd, g in (("L", 1), ("R", -1)): h.arm(sd, vm(a + h.d((g * .17, .03, -.07)), a + h.d((g * .27, .06, .1)), rl), pole=h.d((g, .3, -.7)), f=h.d((-g * .3, -.9, .3 + rl)), n=h.d((-g, 0, .6)), curl=.3, local=False)
        h.lookat(ho + V((0, 0, .1)) if t < 12.7 else ho + V((0, 0, -.6 * sw)), .9); h.face(jaw=.55 * ez(t, 12.4, 12.7), brow=1.1, lid=-.2); z = ez(t, 12, 13.8); camera(vm((-.06, -2.35, 1.62), (-.02, -2.0, 1.56), z), (.0, 0, 1.52), 38, 0, t)
    return pose
def s_egg():
    D = hall(); O = bird(LX, -.1); h = who("hero"); E = eggo(1.45)
    def pose(t):
        dk = ez(t, 13.82, 14.2) * (1 - bk(t, 14.5, 14.75, 2)) if t < 14.75 else 0; sh = .012 * sin(t * 55) * ez(t, 14.1, 14.2) * (t < 14.5); op(O, t, (-.02 + sh, -.4, 1.72), yaw=-.35 - .25 * ez(t, 14.9, 15.1), pitch=.1, duck=.34 * dk, lid=mix(.5, .98, dk) if t < 14.5 else .5 - .5 * math.exp(-max(0, t - 14.5) * 5), jaw=.5 * math.exp(-((t - 14.55) / .08) ** 2), roll=.1 * ez(t, 14.9, 15.2))
        h.root((-.62, -.72, 0), 1.0); h.spine(.1 - .1 * ez(t, 14.9, 15.0)); h.stand(.1); c = V(h.at((0, -.4, 1.18))); q = cl((t - 14.5) / .38); dr = .05 * math.exp(-max(0, t - 14.88) * 9) * sin(max(0, t - 14.88) * 22); e0 = V((.05, .0, .55)); E.location = (vm(e0, c + V((0, 0, .11)), q) + V((0, 0, .75 * sin(pi * q)))) if t > 14.5 else (0, 30, -20); E.location.z -= dr if q >= 1 else 0; E.rotation_euler = (9 * (1 - q), .25, .5); E.scale = (1,) * 3
        for sd, g in (("L", 1), ("R", -1)): h.arm(sd, c + h.d((g * .11, .08, -.03 - dr)), pole=h.d((g, .3, -.7)), f=h.d((-g * .35, -.9, .1)), n=h.d((-g * .35, 0, 1)), curl=.35, local=False)
        h.lookat((.05, -.3, 1.6) if t < 14.5 else tuple(E.location), .9); h.face(brow=.4 + ez(t, 14.5, 14.7), jaw=.1 + .5 * ez(t, 14.5, 14.7), lid=-.2 * ez(t, 14.5, 14.7) + blink(t, .1)); z = ez(t, 13.8, 15.5); camera(vm((.3, -2.9, 1.42), (.16, -2.5, 1.42), z), vm((-.2, 0, 1.28), (-.22, 0, 1.34), z), 34, 0, t)
    return pose
def s_por():
    world((.55, .68, 1), .35, .25); cream = rough("wallc", (.86, .74, .55), .1); go = pmat("gold", (.8, .55, .16), .28, metal=1); tl = tiled("tl", "tile.png", .4, .22); wd = pmat("liftw", (.3, .13, .05), .3, coat=.5); w, z0, z1 = .46, 1.5, 2.66
    for lo, hi in (((-3, 0, 1.1), (-w, .1, 4.6)), ((w, 0, 1.1), (3, .1, 4.6)), ((-w, 0, 1.1), (w, .1, z0)), ((-w, 0, z1), (w, .1, 4.6))): box("w", lo, hi, cream, bev=0)
    box("wt", (-3, -.015, 0), (3, .1, 1.1), tl, bev=0); box("wb", (-3, -.03, 1.1), (3, 0, 1.14), wd); box("fl", (-3, -5, -.05), (3, 0, 0), pmat("flr", (.62, .56, .48), .16, coat=.5), bev=0)
    for lo, hi in (((-w - .1, -.07, z0 - .1), (w + .1, .03, z0)), ((-w - .1, -.07, z1), (w + .1, .03, z1 + .1)), ((-w - .1, -.07, z0), (-w, .03, z1)), ((w, -.07, z0), (w + .1, .03, z1))): box("fr", lo, hi, go, bev=.025)
    for lo, hi in (((-w - .015, -.085, z0 - .015), (w + .015, -.05, z0)), ((-w - .015, -.085, z1), (w + .015, -.05, z1 + .015)), ((-w - .015, -.085, z0), (-w, -.05, z1)), ((w, -.085, z0), (w + .015, -.05, z1))): box("fr2", lo, hi, pmat("gold3", (.5, .3, .07), .35, metal=1), bev=.004)
    box("bg", (-1.5, 1.6, .5), (1.5, 1.65, 3.5), rough("bgp", (.05, .2, .2), .5, 1.2), bev=0); area((-.7, .2, 2.9), (0, .8, 2.1), .5, 30, (1, .85, .6)); box("plq", (-.42, -.03, 1.19), (.42, 0, 1.375), go, bev=.012); text("Résidence NA3AMA", (0, -.033, 1.283), .088, pmat("plk", (.03, .02, .01), .5)); [ell("scr", (s * .39, -.032, 1.283), (.008, .004, .008), steel(), None) for s in (1, -1)]; wire([(-.25, -.09, z1 + .22), (0, -.16, z1 + .25), (.25, -.09, z1 + .22)], .014, go); area((0, -.4, z1 + .25), (0, .2, 2.0), .3, 12, (1, .8, .5)); area((1.6, -2.6, 2.8), (0, 0, 1.6), 1.2, 110, (1, .84, .62)); area((-2, -2.6, 2.2), (-.4, 0, 1.3), 1.2, 60, (.72, .84, 1)); O = bird((.02, .75, .5), 0); h = who("hero"); E = eggo(1.45)
    def pose(t):
        wk = ez(t, 16.35, 16.45) * (1 - ez(t, 16.62, 16.72)); op(O, 15.3 if t < 16.3 else t - .25, (0, -.36, 1.68), yaw=-.3 - .25 * ez(t, 16.15, 16.35), pitch=.06, roll=-.06, lid=.5 + 0 * wk, wob=0, hs=1.5); O["lid-1"].rotation_euler[0] = mix(0, .75, wk); O["lid1"].rotation_euler[0] = 0 if t < 16.3 else O["lid1"].rotation_euler[0]
        h.root((-.78, -.7, 0), pi - .6); lk = ez(t, 15.5, 15.85); h.spine(-.08 * lk); h.stand(.1); c = V(h.at((.02, -.36, 1.2))); E.location = c + V((0, 0, .11)); E.rotation_euler = (0, .2, .5)
        for sd, g in (("L", 1), ("R", -1)): h.arm(sd, c + h.d((g * .11, .08, -.03)), pole=h.d((g, .3, -.7)), f=h.d((-g * .35, -.9, .1)), n=h.d((-g * .35, 0, 1)), curl=.35, local=False)
        h.lookat(vm(tuple(c + V((0, 0, .1))), (.0, .3, 2.1), lk), .9); h.face(jaw=.5 * lk, brow=lk, lid=blink(t, 1)); z = ez(t, 15.5, 16.9); camera(vm((.5, -3.3, 1.5), (.36, -2.8, 1.6), z), vm((-.16, 0, 1.62), (-.12, 0, 1.72), z), 31, 0, t)
    return pose
def s_btn():
    world((.55, .68, 1), .35, .2); st = steel("stb", (.6, .61, .63), .32); wd = pmat("liftw", (.3, .13, .05), .3, coat=.5); box("w", (-2, 0, 0), (2, .05, 3.2), wd, bev=0); box("pn", (-.17, -.02, 1.22), (.17, 0, 2.06), st, bev=.01); [ell("sc", (x, -.021, z), (.008, .004, .008), steel("s2", (.3, .3, .32)), None) for x in (-.145, .145) for z in (1.245, 2.035)]; B = {}; dk = pmat("bdk", (.03, .03, .035), .5)
    for i, s in enumerate(("3", "4", "5", "5½", "6", "7")):
        z = 1.3 + .135 * i; e = B[s] = tr(em("b", (0, -.02, z))); on = s == "5½"; q = lathe("rg", [(.05, 0), (.058, .006), (.062, 0)], steel("rg", (.75, .75, .77), .15), e); q.rotation_euler = (pi / 2, 0, 0); q = lathe("bt", [(0, .014), (.044, .014), (.05, 0)], pmat("bon" if on else "bof", (1, .42, .05) if on else (.86, .84, .78), .35, emit=2.6 if on else 0), e); q.rotation_euler = (pi / 2, 0, 0); text(s, (0, -.0146, 0), .058 if not on else .05, dk, p=e)
    area((.9, -1.6, 2.5), (0, 0, 1.6), .7, 36, (1, .86, .64)); area((-1, -1.3, 1.5), (0, 0, 1.6), .7, 16, (.75, .85, 1)); O = bird((.62, .0, 0), 0, True); B5 = V((0, -.02, 1.3 + .135 * 3)); O["yaw"] = -1.05; O["at"] = V((.78, -.62, .0))
    def pose(t):
        pk = [17.64, 18.0]; k = max(math.exp(-((t - p) / .055) ** 2) for p in pk); n = ez(t, 16.95, 17.45); B["5½"].location = (0, -.02 + .009 * k, B5.z); yw = -1.05; I = lambda p: Matrix.Rotation(-yw, 3, "Z") @ (V(p) - O["at"]); hy = -2.35; d = Matrix.Rotation(hy, 3, "Z") @ V((0, -1, 0)); tip = .205 * 1.45; tgt = B5 + V((.0, -.012, .0)) - d * (tip + .11 * (1 - k)) + V((0, 0, -.04)) ; hp = vm(tgt + V((.25, -.1, .12)), tgt, n); op(O, t, tuple(I(hp)), yaw=hy - yw + .25 * (1 - n), pitch=.05 + .1 * k, lid=.5 - .15 * k, jaw=.05, up=(.0, -.5, 1), hs=1.45, wob=.004); z = ez(t, 17, 18.5); camera(vm((-.42, -1.3, 1.66), (-.3, -1.05, 1.68), z), (.09, 0, 1.68), 40, 0, t, .003)
    return pose
HO = V((.34, -1.95, 0))
def sea_salon():
    world((.6, .5, .45), .35, .45); salon(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("bal")]; w = pmat("wat", (.0, .16, .22), .03, coat=1); o = lathe("hole", [(0, .018), (.36, .018)], w, loc=tuple(HO)); nt = w.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "SPHERICAL"; wv.inputs["Scale"].default_value = 5; tc = nt.nodes.new("ShaderNodeTexCoord"); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .02; nt.links.new(tc.outputs["Object"], wv.inputs[0]); nt.links.new(wv.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); R = random.Random(3); rc = rough("rubble", (.62, .4, .26), .3, 9)
    for k in range(34): a = k * 2 * pi / 34; q = .385 + R.uniform(-.02, .04); e = box("rb", (-.06, -.045, 0), (.06, .045, R.uniform(.03, .075)), rc, bev=.012); e.location = HO + V((q * cos(a), q * sin(a), .005)); e.rotation_euler = (R.uniform(-.3, .3), R.uniform(-.3, .3), a + R.uniform(-.4, .4))
    st = pmat("stool", (.2, .1, .05), .5); box("stl", (-.72, -1.3, 0), (-.28, -.86, .42), st, bev=.03); bu = pmat("buck", (.06, .25, .6), .35, coat=.5); lathe("bk", [(0, .01), (.11, 0), (.15, .28), (.158, .285), (.145, .28), (.11, .03)], bu, loc=(-.92, -1.55, .015)); [setattr(f, "location", (-.94 + .07 * i, -1.55, .1 + .03 * i)) or setattr(f, "rotation_euler", (pi + .2 * i, .25 - .4 * i, i)) for i, f in enumerate((fish(.26), fish(.28)))]; area((.2, -4.2, 2.0), (-.3, -1.2, .9), 1.2, 60, (1, .9, .75))
def rodrig():
    rd = pmat("rod", (.35, .17, .05), .35, coat=.6); r = tr(em("rod")); r.rotation_mode = "QUATERNION"; wire([(0, .22, 0), (0, -.5, .02), (0, -1.5, .0)], .011, rd, r); lathe("rl", [(0, -.025), (.045, -.025), (.045, .025), (0, .025)], steel(), r, loc=(0, -.02, -.05)).rotation_euler = (0, pi / 2, 0); l = tr(em("line")); SCL.append(l); l.rotation_mode = "QUATERNION"; wire([(0, 0, 0), (0, 0, -1)], .0022, pmat("ln", (.9, .9, .9), .5), l); return r, l
def rodpose(r, l, a, tip, end):
    d = V(tip) - V(a); q = V((0, -1, 0)).rotation_difference(d.normalized()); r.location, r.rotation_quaternion = a, q; T = V(a) + d.normalized() * 1.5; e = V(end) - T; l.location = T; l.rotation_quaternion = V((0, 0, -1)).rotation_difference(e.normalized()); l.scale = (1, 1, e.length); return T
def s_fsh():
    sea_salon(); u = who("uncle"); R, L = rodrig(); F = fish(.36); ld = ladder(); ld.location = (1.35, .35, 0); ld.rotation_euler = (-.2, 0, .1)
    def pose(t):
        sit(u, -.5, -1.0, .5, .42, -.02, .13, -.4, .1); p = bk(t, 19.3, 19.62, 1.3) if t > 19.3 else 0; nib = .05 * abs(sin(t * 16)) * ez(t, 19.0, 19.1) * (t < 19.32); u.spine(.1 - .25 * p); a = V(u.at(vm((.0, -.42, u.hipz + .14), (.0, -.34, u.hipz + .34), p))); tip = vm((.3, -2.0, 1.45 - nib), (.2, -1.9, 2.25), p) + V((0, 0, .03 * sin(t * 2)))
        e = vm(tuple(HO + V((0, 0, .02))), (.34 + .1 * sin((t - 19.3) * 5), -1.93, 1.0), p); T = rodpose(R, L, a, tip, e); [u.arm(sd, a + V((0, 0, -.01)) + (V(tip) - a).normalized() * (.02 if sd == "R" else -.16) + u.d((s * .035, .05, -.03)), pole=u.d((s, .5, -.7)), f=u.d((-s * .55, -.7, .25)), n=u.d((-s * .6, -.2, -.5)), curl=1.3, thumb=.8, local=False) for sd, s in (("L", 1), ("R", -1))]
        F.location = e if p > 0 else HO + V((0, 0, -.6)); F.rotation_euler = (.35 * sin(t * 23) * p, .25 * sin(t * 19), t * 4); u.lookat(tuple(V(e) + V((0, 0, -.1))), .85); u.face(smile=.5 + .6 * p, lid=.35 * (1 - p) + blink(t, .4), jaw=.45 * p, brow=p); z = ez(t, 18.5, 20.8); camera(vm((.35, -4.9, 1.75), (.2, -4.2, 1.5), z), vm((-.05, -.8, .95), (-.1, -1, 1.02), z), 30, 0, t)
    return pose
def s_lad():
    sea_salon(); u = who("uncle"); h = who("hero"); R, L = rodrig(); ld = ladder(2.15)
    def pose(t):
        sit(u, -.5, -1.0, .5, .42, .05, .13, -.4, .1); a = V(u.at((-.1, -.42, u.hipz + .14))); tip = V((.25, -2.1, 1.25 + .03 * sin(t * 2))); rodpose(R, L, a, tip, tuple(HO + V((0, 0, .02)))); u.arm("R", a + u.d((-.03, .05, -.03)), pole=u.d((-1, .5, -.7)), f=u.d((.5, -.7, .25)), n=u.d((.6, -.2, -.5)), curl=1.3, thumb=.8, local=False)
        s = ez(t, 20.8, 21.0) * (1 - ez(t, 21.35, 21.55)); g = ez(t, 21.3, 21.5); k = bk(t, 21.66, 22.0, 1.2) if t > 21.66 else 0; lx = mix(.1, .62, k); ld.location = (lx, -1.0, .02); ld.rotation_euler = (0, mix(-.05, .08, k), .0); stop = (.3, -.36, u.hipz + .66); gr = (lx - .24, -1.03, 1.18); w = V(vm(u.at((.22, -.2, u.hipz + .1)), u.at(stop), s)); w = vm(tuple(w), gr, g); u.arm("L", w, pole=u.d((1, .4, -.5)), f=vm(tuple(u.d((-.1, -.5, .8))), (.9, -.3, .2), g), n=vm(tuple(u.d((.7, -.6, 0))), (.2, -.9, 0), g), curl=mix(.05, .9, g), thumb=.3, local=False)
        u.lookat(tuple(HO), .7) if t < 21.25 else u.lookat((.9, -1.1, 1.4), .5 * ez(t, 21.25, 21.6)); u.face(frown=.5, lid=.4, jaw=talk(t, (20.8, 21.55), (21.6, 22.4)) * .8)
        q = ez(t, 20.75, 21.0); h.root((1.12 + .05 * k, -1.02, 0), -.75); h.spine(.1 - .12 * k); h.stand(.11); pt = 1 - ez(t, 21.2, 21.5); h.arm("R", vm(vm((-.26, -.08, .94), (-.3, -.42, 1.12), ez(t, 21.5, 21.75)), (-.2, -.5, 1.2), pt), pole=(-1, .3, -.6), f=vm((-.5, -.6, .6), (-.1, -1, -.35), pt), n=(.3, -.5, -.5) if pt > .5 else (.3, -.9, .3), curl=mix(.4, .2, pt) + .7 * ez(t, 21.9, 22.05)); h.arm("L", vm((.25, -.06, .94), (.05, -.45, 1.42), ez(t, 21.65, 21.9)), pole=(1, .2, -.5), f=vm((0, -.2, -1), (-.7, -.6, .3), ez(t, 21.65, 21.9)), n=vm((-1, 0, 0), (-.2, -.9, 0), ez(t, 21.65, 21.9)), curl=.3 + .7 * ez(t, 21.9, 22.05))
        h.lookat(vm(tuple(HO), (-.3, -1.2, 1.35), ez(t, 20.95, 21.2)), .85); h.face(jaw=.55 * (1 - ez(t, 21.0, 21.25)) + .3 * k, brow=1.1, lid=blink(t, .3) - .1); z = ez(t, 20.8, 22.5); camera(vm((.42, -4.0, 1.5), (.45, -3.6, 1.5), z), (.34, -1, 1.12), 31, 0, t)
    return pose
def s_flp():
    world((.4, .6, 1), 1.0, .3); clouds(); sun(4.6, (.8, -.45, .7)); facade(-8, 8, 30, (.86, .6, .36), -2.6, 1, 4); facade(8, 14, 30, (.88, .86, .8), -2.6, 1, 7); facade(-14, -8, 30, (.8, .5, .36), -2.6, 1, 5); ld = ladder(26); ld.rotation_euler = (0, 0, pi / 2); ld.location = (-1.55, 0, 0); h = who("hero")
    def pose(t):
        u = t - 22.5; v = 1.9; z0 = 14 - v * u; ph = u * v / .56; h.root((-1.16, 0, z0), -pi / 2); h.spine(.12)
        for sd, g, o in (("L", 1, 0), ("R", -1, .5)):
            f = (ph + o) % 1; zz = lambda b, sp: z0 + b - z0 + (sp * (f / .8 - .5) if f < .8 else sp * (.5 - (f - .8) / .2)); h.leg(sd, (g * .1, -.24, .16 + .28 * ((f / .8 - .5) if f < .8 else .5 - (f - .8) / .2) * 1.0 + .1), pole=(g * .3, -1, .2)); f2 = (ph + o + .5) % 1; h.arm(sd, (g * .19, -.36, 1.5 + .28 * ((f2 / .8 - .5) if f2 < .8 else .5 - (f2 - .8) / .2)), pole=(g, .4, -.8), f=(-g * .3, -.6, .6), n=(0, -1, .2), curl=1.3, thumb=.7)
        r = pi * bk(t, 22.82, 23.25, .9) if t > 22.82 else 0; h.lookat((1.0, .3, z0 + 1.2) if t > 23.2 else (.0, .2, z0 - .5), .8); h.face(jaw=.5 * ez(t, 23.0, 23.3), brow=ez(t, 23, 23.3), lid=-.2); camera((2.1, .75, z0 + 1.3), (-1.3, .0, z0 + .95), 29, r, t)
    return pose
def plot():
    """the street, and the clean rectangle where a house used to be (y -2.4..2.4)"""
    world((.4, .6, 1), 1.0, .3); clouds(); sun(4.6, (.75, -.5, .8)); facade(-9.5, -2.4, 6.2, (.87, .84, .78), -2.6, 1, 3); facade(2.4, 9, 6.2, (.8, .5, .33), -2.6, 1, 6); box("pav", (-2.6, -30, -.2), (-.25, 30, 0), tiled("pave", "pave.png", .62, .55), bev=0); box("road", (0, -30, -.2), (7.5, 30, -.12), rough("asph", (.075, .078, .085), .2, 9), bev=0); [box("kb", (-.25, -12 + .8 * k, -.2), (0, -11.21 + .8 * k, .015), pmat("kb%d" % (k % 2), (.03, .03, .035) if k % 2 else (.85, .84, .8), .7), bev=.015) for k in range(30)]
    box("soil", (-8.5, -2.4, -.1), (-2.6, 2.4, .0), rough("soilg", (.42, .29, .17), .25, 4), bev=0); box("slab", (-7.6, -2.2, 0), (-2.9, 2.2, .05), rough("slabm", (.62, .6, .56), .12, 3), bev=.01); box("bw", (-9, -3, 0), (-8.5, 3, 3.1), rough("bwm", (.85, .78, .62), .1, 2), bev=0); palm((-10, .9, 0), 5.4, 2, .6)
    for s, y in ((-1, -2.4), (1, 2.4)):   # the neighbours' side walls keep the print of the rooms
        yy = y - s * .012; rm = [(-7.4, -5.3, .05, 2.75, (.62, .3, .28)), (-5.2, -3.0, .05, 2.75, (.3, .5, .52)), (-7.4, -5.3, 2.9, 5.5, (.75, .6, .3)), (-5.2, -3.0, 2.9, 5.5, (.5, .55, .35))]; [box("rm", (a, min(y, yy), c), (b, max(y, yy), d), rough("rm%d%d" % (i, s), col, .15, 3), bev=0) for i, (a, b, c, d, col) in enumerate(rm)]; box("tlz", (-5.2, min(y, yy) - .004, .05), (-3.0, max(y, yy) + .004, 1.2), tiled("tlp%d" % s, "tile.png", .3, .3), bev=0)
    mt = steel("pip", (.5, .42, .36), .45); wire([(-5.0, .9, .03), (-5.0, .9, .55), (-4.9, .86, .72), (-4.72, .8, .7)], .035, mt); wire([(-3.3, -1.6, .03), (-3.3, -1.6, .9), (-3.34, -1.55, 1.1)], .022, pmat("cab", (.75, .1, .03), .5)); mat = pmat("matm", (.45, .14, .05), .95); box("mat", (-2.5, -.42, 0), (-1.95, .42, .025), mat, bev=.01); t_ = text("\ufe8e\ufe92\ufea3\ufeae\ufee3", (-2.22, 0, .027), .2, pmat("matt", (.9, .8, .55), .9), (0, 0, pi / 2)); wd = pmat("gbl", (.02, .14, .5), .4, coat=.3); box("mbp", (-2.3, 1.0, 0), (-2.24, 1.06, 1.0), mt); box("mbx", (-2.38, .86, 1.0), (-2.16, 1.2, 1.3), wd, bev=.03); text("5", (-2.155, 1.03, 1.15), .2, pmat("mbt", (.95, .95, .9), .5), (pi / 2, 0, pi / 2))
    dr = [tr(ell("drop", (0, 0, 0), (.016, .016, .024), pmat("dropm", (.6, .8, .95), .05, coat=1), None)) for _ in range(3)]; area((3, -1, 3.4), (-1.5, 0, 1), 1.5, 40, (1, .9, .78)); return dr
def drops(D, t):
    for i, d in enumerate(D): u = (t + i * .2) % .6; d.location = (-4.7, .79, max(.05, .66 - 4.9 * u * u))
def s_arr():
    D = plot(); h = who("hero"); ld = ladder(2.15)
    def pose(t):
        drops(D, t); o = ez(t, 24.35, 24.7); dn = ez(t, 24.95, 25.2); h.root((-.9, .0, 0), pi / 2 + .0 - .25); h.spine(-.12 * o * (1 - dn)); h.stand(.13); q = ez(t, 23.9, 24.2)
        for sd, g in (("L", 1), ("R", -1)): h.arm(sd, vm((g * .26, -.08, .95), (g * .62, -.16, 1.42), o), pole=(g * .3, .6, -1), f=vm((0, -.2, -1), (g * .8, -.35, .5), o), n=vm((-g, 0, 0), (0, -1, .3), o), curl=.15)
        h.lookat((3, -.9, 1.7), .8); h.face(smile=1.2, jaw=talk(t, (23.95, 25.0)), brow=.6, lid=.3 * (1 - dn) + blink(t, .3)); ld.location = (-.55, .75, 0); ld.rotation_euler = (0, -.35, pi / 2); ld.location = (-1.1, .95, 0); ld.rotation_euler = (.0, 0, pi / 2 + .2); z = ez(t, 23.9, 25.2); camera(vm((2.3, -1.0, 1.35), (1.75, -.85, 1.45), z), vm((-1, .0, 1.3), (-1, 0, 1.4), z), 32, 0, t)
    return pose
def s_gap():
    D = plot(); h = who("hero")
    def pose(t):
        drops(D, t); k = ez(t, 25.25, 25.6); dr = ez(t, 25.7, 25.95); h.root((-1.25, -.85, 0), mix(pi / 2 - .25, -pi / 2 + .15, k)); h.spine(-.05); h.stand(.13)
        for sd, g in (("L", 1), ("R", -1)): h.arm(sd, vm((g * .62, -.16, 1.42), (g * .27, -.02, .93), dr), pole=(g * .3, .6, -1), f=vm((g * .8, -.35, .5), (0, -.1, -1), dr), n=vm((0, -1, .3), (-g, 0, 0), dr), curl=.2)
        h.head(.25 * sin((t - 25.9) * 6) * ez(t, 25.9, 26.0), .02); h.face(jaw=.5, brow=1); z = ez(t, 25.2, 26.4); camera(vm((1.55, .1, 1.6), (2.1, .3, 2.0), z), vm((-3.0, -.05, 1.25), (-3.2, 0, 1.3), z), 25, 0, t)
    return pose
def s_rid():
    D = hall("5", True); G = bird((0, 20, -9), 0); H = house(); T = house_tie(H, G); T.location.y = -.392; [setattr(o.location, 'y', .06) for o in T.children if o.name.startswith('cl')]; op(G, 0); h = who("hero")
    def pose(t):
        op(G, t, at=(0, 20, -9)); c = ez(t, 26.95, 27.36); doors(D, 1 - c); b = 1 if 26.62 < t < 26.72 else 0; hpose(H, (0, .7, .03 * abs(sin(t * 9))), 0, max(.06, b), 1.8, 0, .05 * sin(t * 9), look=-.02 * ez(t, 26.5, 26.7) )
        r = ez(t, 26.4, 27.38); u = t - 26.4; st = t > 27.36; x = mix(-1.75, -.32, cl(u / .95)); h.root((x, -.62 + .12 * r, 0), 1.35 + .75 * ez(t, 27.1, 27.38)); h.spine(.25 - .3 * ez(t, 27.36, 27.45)); ph = u * 2.3; h.stand(.12) if st else h.walk(ph, .36, .16)
        g = ez(t, 26.5, 26.9); hit = ez(t, 27.3, 27.4); h.arm("L", vm((.25, -.1, 1.0), (.12, -.56, 1.42), g), pole=(1, .3, -.5), f=vm((0, -.3, -1), (-.1, -1, .15), g) if not hit else (0, -.1, 1), n=(0, 0, -1) if not hit else (0, -1, 0), curl=.1); h.arm("R", vm((-.28, -.05 + .2 * sin(ph * 6.28), 1.0), (-.2, -.42, 1.5), hit), pole=(-1, .3, -.5), f=vm((0, -.4, -1), (0, -.1, 1), hit), n=(.5, -1, 0), curl=.2)
        h.lookat((.0, .3, 1.35), .8); h.face(jaw=.75, brow=1.2, lid=-.2); z = ez(t, 26.4, 27.6); camera(vm((.36, -3.4, 1.35), (.28, -3.0, 1.4), z), (-.12, 0, 1.28), 33, 0, t, .01)
    return pose
TB = 29.2
def s_jp2():
    japan(); K = jcar(); G = bird((0, 0, 0), 0); H = house(); T = house_tie(H, G); [setattr(o, "hide_render", True) for o in (G["col"], *G["leg1"].children, *G["leg-1"].children)]; h = who("hero"); P = petals(150, (-4, 3), (-6, 8)); v = 6.0
    def pose(t):
        u = t - 27.58; tb = TB - 27.58; y = 24 - v * min(u, tb); sl = .26
        if u > tb: q = cl((u - tb) / sl); y -= v * sl * (q - q * q / 2)
        b = ez(t, TB, TB + .1) * (1 - ez(t, TB + .28, TB + .55)); rb = math.exp(-max(0, t - TB - .5) * 6) * sin(max(0, t - TB - .5) * 16) * .25 if t > TB + .5 else 0; w = (1 - ez(t, TB - .1, TB)); sw = sin(u * 4.6) * w; x = -1.45 + .3 * sin(u * 4.6 - .9) * w; pit = .055 * b - .02 * rb; drive(K, y, x, .03 * sw, pit, -.1 * sw, .012 * abs(sin(u * 10)) * w, sw * .9); petal_pose(P, t, y)
        yw = -.1 * sw; M = lambda p: V((x, y, 0)) + Matrix.Rotation(yw, 3, "Z") @ V(p); tn = ez(t, TB + .75, TB + 1.0); op(G, t, vm((.0, -.3, 1.72), (.0, -.95, 1.5), b + .35 * rb), yaw=.12 * sin(u * 5) * w + .95 * tn, pitch=.0 + .75 * b, lid=mix(.5, 0, ez(t, TB, TB + .06) * (1 - ez(t, TB + .9, TB + 1.1))), jaw=1.0 * b, up=V((0, .1, 1)).lerp(V((0, -1.2, .7)), b), at=tuple(M((-.35, .16, -.24))), turn=yw, hs=1.4)
        for s in (1, -1): G["wing%d" % s].rotation_euler = (.15, 0, s * (2.5 + .12 * sin(u * 9 + s)))
        bl = 1 if t % 1.1 < .09 and t < TB else 0; stern = ez(t, TB - .12, TB); hpose(H, tuple(M((.36, .16 - .05 * b, .55))), yw - .35 * ez(t, TB + .5, TB + .7), max(.05, bl, .5 * ez(t, TB + .55, TB + .7)), 1.06, .3 * b + .1 * rb, .05 * sw, look=-.018 * (1 - b)); T.rotation_euler = (-.9 * b - .5 * rb, .08 * sin(t * 7), 0)
        hit = TB + .62; cy = y + 4.2; k = cl((t - TB) / .62); hy = cy + .25 * sin(u * 2) if t < TB else mix(y + 4.2, y + 1.15, k); r_ = t < hit; ph = u * 2.6; f = ez(t, hit - .06, hit + .06)
        if r_ : h.root((x - .06, hy, 0), yw); h.spine(.22); dz = h.walk(ph, .42, .2); [h.arm(sd, (g * .3, -.3 - .1 * sin(ph * 6.28 + g), 1.5 + .12 * sin(ph * 12 + g)), pole=(g, .4, -.5), f=(0, -.3, 1), n=(0, -1, 0), curl=.15) for sd, g in (("L", 1), ("R", -1))]
        else: kk = .06 * math.exp(-(t - hit) * 7); h.root((x - .02, y + 1.72 + kk, 0), yw); h.spine(.5); h.stand(.12); [h.arm(sd, (g * .28, -.62, .86), pole=(g, .3, .2), f=(-g * .2, -1, -.05), n=(0, 0, -1), curl=.1) for sd, g in (("L", 1), ("R", -1))]
        h.lookat((x + .1, y - 4, 1.5), .9); h.face(jaw=.65 * (1 - .6 * ez(t, hit + .2, hit + .4)), brow=1.1, lid=-.15 + .6 * ez(t, hit + .3, hit + .5)); cz = ez(t, TB + .45, TB + 1.2); camera(vm((-1.3, y - 4.0, 1.62), (-1.45, y - 3.5, 1.66), cz) + V((0, 0, quake(t, TB + .05, .04) + quake(t, hit, .05))), (-1.47, y, 1.38), 35, 0, t, .01)
    return pose
# ================================================================== bake + render (same as a011h, plus the neck)
_k = _b[_b.index("# ================================================================== bake"):].replace("    for o in SCL:", "    for s in NKS: [(p.keyframe_insert('co', frame=f), p.keyframe_insert('radius', frame=f)) for p in s.points]\n    for o in SCL:")
assert "NKS" in _k; exec(compile(_k, os.path.join(H_, "anim.py"), "exec"))
