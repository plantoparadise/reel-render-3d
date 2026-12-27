"""ma klit chay. blender -b -P anim.py -- anim <outdir> <scale%> <samples> <first> <last> [step]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dar10 import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT, SC, SM, F0, F1 = A[1], int(A[2]), int(A[3]), int(A[4]), int(A[5]); STEP = int(A[6]) if len(A) > 6 else 1; FPS = 24
FR = [("slam", 0), ("shba", 43), ("pour", 89), ("plate", 139), ("fill", 185), ("cat1", 222), ("cat2", 273), ("tip", 320), ("door", 357), ("dead", 428), ("win", 527), ("roll", 563), ("chase", 636), ("back", 690), ("sit", 714), ("end", 768)]
name, S0, S1 = next((n, a, FR[i + 1][1]) for i, (n, a) in enumerate(FR[:-1]) if a <= F0 < FR[i + 1][1]); assert F1 < S1, (name, S1)
HU, TR, SCL = [], [], []; T0 = S0 / FPS
cl = lambda x, a=0., b=1.: max(a, min(b, x)); mix = lambda a, b, k: a + (b - a) * k
def ez(t, a, b): x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x)
def bk(t, a, b, s=1.6): x = cl((t - a) / (b - a)) - 1; return 1 + (s + 1) * x ** 3 + s * x * x
def vm(a, b, k): return V(a).lerp(V(b), k)
def kf(t, ks):
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: k = ez(t, a, b); return tuple(vm(x, y, k)) if isinstance(x, tuple) else mix(x, y, k)
    return ks[-1][1]
def talk(t, *sp): return max([(.16 + .42 * abs(sin(t * 15.5 + 1)) * (.6 + .4 * sin(t * 7.3))) if a <= t <= b else 0 for a, b in sp] + [0])
def blink(t, o=0): return .95 if (t + o) % 2.6 < .11 else 0
def boneit(h, o, bone):
    """o was built around the rest pose: glue it to a bone"""
    bpy.context.view_layer.update(); B = h.b[bone]; m = o.matrix_world.copy(); o.parent, o.parent_type, o.parent_bone = h.r, "BONE", bone; o.matrix_parent_inverse = (h.r.matrix_world @ B.matrix_local @ Matrix.Translation((0, B.length, 0))).inverted(); o.matrix_basis = m
def mouth(h):
    """teeth and tongue, so an open mouth is never a black hole"""
    from mathutils.bvhtree import BVHTree
    o = h.ob[h.name]; T = BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); mz = (h.b["levator05.L"].head_local.z + h.b["levator05.R"].head_local.z) / 2; w = abs(h.b["levator05.L"].head_local.x); p = T.ray_cast(V((0, -1, mz + .006)), V((0, 1, 0)))[0]; y = p.y if p else h.b["levator05.L"].head_local.y - .015
    tm = pmat("teethm", (.86, .82, .74), .25, coat=.6); gm = pmat("gum", (.5, .13, .12), .4, coat=.4)
    def arch(z0, z1, k, m, d=0): 
        vs, fs = [], []; n = 28
        for i in range(n + 1):
            u = i / n * 2 - 1; x = u * w * k; q = y + .0085 + d + (u * u) * .017; g = .0009 * (1 - abs(cos(i * pi / 2.33)) ** 6)
            vs += [(x, q - g, z0), (x, q - g, z1)]
        fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; me = bpy.data.meshes.new("te"); me.from_pydata(vs, [], fs); me.materials.append(m); [setattr(f, "use_smooth", True) for f in me.polygons]; q = bpy.data.objects.new("te", me); bpy.context.scene.collection.objects.link(q); s = q.modifiers.new("s", "SOLIDIFY"); s.thickness = .003; return q
    boneit(h, arch(mz - .0045, mz + .007, .84, tm), "head"); boneit(h, arch(mz - .013, mz - .0055, .72, tm, .0035), "jaw"); boneit(h, ell("tong", (0, y + .036, mz - .0135), (w * .62, .026, .007), pmat("tongm", (.62, .19, .18), .35, coat=.5), None), "jaw")
def trim(h):
    """skin under cloth goes away for good: no poke-through on the sleeve or the scarf"""
    import bmesh
    from mathutils.bvhtree import BVHTree
    o = h.ob[h.name]; ez_ = h.b["eye.L"].head_local; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    if h.name == "khalti": hi = max(v.co.z for v in bm.verts); H_ = hi - ez_.z; bad = [v for v in bm.verts if v.co.z > ez_.z - .3 * H_ and (v.co.y > ez_.y + .05 or v.co.z > ez_.z + .52 * H_)]
    else:
        T = [BVHTree.FromPolygons([tuple(v.co) for v in q.data.vertices], [tuple(f.vertices) for f in q.data.polygons]) for k, q in h.ob.items() if q.type == "MESH" and "shirt" in k]; bad = [v for v in bm.verts if v.co.z < h.b["neck01"].head_local.z - .03 and any(t.ray_cast(v.co - v.normal * .02, v.normal, .08)[0] for t in T)]; S_ = set(bad); bad = [v for v in bad if all(e.other_vert(v) in S_ for e in v.link_edges)]
    print("TRIM", h.name, len(bad), flush=True); bmesh.ops.delete(bm, geom=bad, context="VERTS"); bm.to_mesh(o.data); bm.free()
def who(n): h = Human(n); HU.append(h); n in ("hero", "khalti") and trim(h); n in ("hero", "khalti", "uncle") and mouth(h); n == "khalti" and waist(h); return h
def waist(h):
    """closes the top of the skirt: no hole at her waist when she bends"""
    ap = h.ob["apron"]; W = [q.matrix_world @ v.co for q in (h.ob["skirt"], ap) for v in q.data.vertices]; top = max(v.z for v in W); E = [v for v in W if v.z > top - .05]; x0, x1, y0, y1 = min(v.x for v in E), max(v.x for v in E), min(v.y for v in E), max(v.y for v in E); print("WAIST", top, x0, x1, y0, y1)
    o = ell("waist", ((x0 + x1) / 2, (y0 + y1) / 2, top - .02), ((x1 - x0) / 2 + .002, (y1 - y0) / 2 + .002, .075), h.ob["skirt"].data.materials[0], None); boneit(h, o, h.ob["skirt"].parent_bone or "root"); h.ob["waist"] = o
def kneel(h):
    """real kneeling lower body (on her knees, sitting on her heels) under one long dress, in body axes"""
    for n in ("skirt", "apron", "belt", "waist"): h.ob[n].hide_render = True
    sm = h.ob["skirt"].data.materials[0]; ap = h.ob["apron"].data.materials[0]; r = em("kneel"); zw = max((h.ob["skirt"].matrix_world @ v.co).z for v in h.ob["skirt"].data.vertices) - .5; print("KNEELZ", zw, flush=True)
    B = [((0, .0, zw - .01), .135, (0, .03, zw - .12), .165, .8), ((.075, .06, .3), .15, (-.075, .06, .3), .15, .95)]
    for g in (1, -1): B += [((g * .085, .02, .3), .145, (g * .14, -.4, .15), .105, 1), ((g * .14, -.4, .13), .115, (g * .13, -.3, .08), .11, 1), ((g * .13, -.3, .09), .1, (g * .11, .24, .08), .085, 1.1)]
    B += [((0, -.05, .24), .13, (0, -.36, .13), .09, 1), ((-.2, -.1, .05), .07, (.2, -.1, .05), .07, 2.2), ((-.13, .24, .06), .075, (.13, .24, .06), .075, 1.2)]
    o = blob("kneelb", B, sm, r, .012, 10); me = o.data
    for v in me.vertices:   # folds falling from the waist, and flat on the floor
        c = v.co; a = math.atan2(c.y, c.x); k = cl((zw - .06 - c.z) / .3); v.co = c + v.normal * (.011 * k * sin(a * 11 + c.z * 9) + .006 * k * sin(a * 23 - c.z * 14)); v.co.z = max(.014, v.co.z)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); keep = lambda f: abs(f.calc_center_median().x) < .1 + .055 * cl((zw - f.calc_center_median().z) / .3) and f.calc_center_median().y < .0 and f.calc_center_median().z > .17 and (f.normal.y < -.15 or f.normal.z > .3)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context="FACES"); [setattr(v, "co", v.co + v.normal * .007) for v in bm.verts]
    for _ in range(12): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    m2 = bpy.data.meshes.new("kap"); bm.to_mesh(m2); bm.free(); m2.materials.clear(); m2.materials.append(ap); q = bpy.data.objects.new("kap", m2); bpy.context.scene.collection.objects.link(q); q.parent = r; s_ = q.modifiers.new("s", "SOLIDIFY"); s_.thickness = .006; s_.offset = 1; [setattr(p, "use_smooth", True) for p in m2.polygons]
    return tr(r)
BC, BR = V((0, -.03, 1.0)), .46
def fat(h):
    """shape key 'ball' on his clothes: everything near the belly is pushed out on a sphere, head arms and shins stay"""
    h.bk, h.sc = [], 1
    for k, o in h.ob.items():
        if o.type != "MESH" or "eye" in k or "teeth" in k or "hair" in k or "mous" in k: continue
        W = o.matrix_world; WI = W.inverted(); n = sum((W @ v.co - BC).length < BR for v in o.data.vertices); print("FAT", k, len(o.data.vertices), n, flush=True)
        if n < 30: continue
        if not o.data.shape_keys: o.shape_key_add(name="Basis")
        kb = o.shape_key_add(name="ball"); off = -.04 if k == h.name else .022 if "shirt" in k else 0
        for i, v in enumerate(o.data.vertices):
            p = W @ v.co - BC; d = p.length; R = BR + off
            if d < R + .12: q = max(R, R + .12 - .12 * math.exp(-max(0, d - R + .06) / .12) - .0) if d > R - .06 else R; kb.data[i].co = WI @ (BC + p.normalized() * max(d if d > R else 0, min(q, R + .06)))
        vg = o.vertex_groups.get("spine03") or o.vertex_groups.new(name="spine03")   # the ball is stiff: it follows the back, not the thighs
        for i, v in enumerate(o.data.vertices):
            d = (W @ v.co - BC).length; w = 1 - ez(d, BR * .85, BR * 1.12)
            if w <= 0: continue
            G_ = [(g.group, g.weight) for g in v.groups]; T_ = sum(x for _, x in G_) or 1
            for g, x in G_: o.vertex_groups[g].add([i], x / T_ * (1 - w), "REPLACE")
            vg.add([i], w, "ADD")
        h.bk.append(kb)
    return h
def ballpose(h, c, roll=0, yaw=0, side=0, sq=1):
    """rigid roll: the whole posed body turns about the belly centre, which sits at world c"""
    h.root0 = Matrix.Translation(V(c)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(side, 4, "Y") @ Matrix.Rotation(roll, 4, "X") @ Matrix.Diagonal((1 / sq ** .5, 1 / sq ** .5, sq, 1)) @ Matrix.Translation(-BC); h.c = {}; h.sc = sq
def swell(h, k, f=None): [setattr(b, "value", k) for b in h.bk]; h.sw = k
def idle(h, t, o=0, L=(.24, -.04, .93), R=(-.24, -.04, .93)):
    for sd, p, g in (("L", L, 1), ("R", R, -1)): h.arm(sd, V(p) + V((0, .008 * sin(t * 2 + o), .004 * sin(t * 2.6 + o))), pole=(g * .5, .8, -.2), f=(0, -.12, -1), n=(-g, 0, 0), curl=.3)
def sit(h, x, y, yaw, seat=.45, lean=0, fx=.12, fy=-.42, sc=.1, floor=0, side=0):
    h.root((x, y, seat + sc - h.hipz), yaw); h.spine(lean, side)
    for sd, g in (("L", 1), ("R", -1)): h.leg(sd, (g * fx, fy, floor - h.pos.z), toe=g * .15)
CAMO = None
def camera(loc, at, lens=30, roll=0, t=0, shake=.005):
    global CAMO
    if CAMO is None: CAMO = cam(loc, at, lens); CAMO.rotation_mode = "QUATERNION"; TR.append(CAMO)
    n = V((sin(t * 1.7) + .5 * sin(t * 3.9 + 1), cos(t * 1.3), sin(t * 2.1 + 2))) * shake; loc, at = V(loc) + n, V(at) + n * .4
    CAMO.location, CAMO.rotation_quaternion, CAMO.data.lens = loc, (at - loc).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll), lens
def tr(*o): TR.extend(o); return o[0]
def quake(t, at, k=.03): u = t - at; return k * math.exp(-u * 9) * sin(u * 60) if u > 0 else 0
def hold(h, sd, o, turn=0, fwd=.085, out=.035, axis=None):
    f, n = h.hand(sd); P = h.H("wrist." + sd) + f * fwd + n * out; z = -V(axis).normalized(); y = V((0, 1, 0)); y = (y - z * y.dot(z)).normalized(); m = Matrix((y.cross(z), y, z)).transposed().to_quaternion() @ Quaternion((0, 0, 1), turn); o.rotation_mode = "QUATERNION"; o.location, o.rotation_quaternion = P, m; return P
def bowl(o): return o.location + o.rotation_quaternion @ (V((0, -.05, -.32)) * o.scale.x)
def spoon():
    r = em("spoon"); st = pmat("inoxs", (.7, .71, .72), .2, metal=1); wire([(0, 0, .07), (0, 0, -.03), (0, .003, -.1)], .0032, st, r); ell("sp", (0, .003, -.122), (.016, .005, .026), st, r); r.rotation_mode = "QUATERNION"; return tr(r)
def skin_world(ex=.15): setup(1080, 1920, SM, (.6, .75, 1), .5); bpy.context.scene.view_settings.exposure = ex
def lights(): area((2.4, -1.6, 2.1), (0, .2, .9), 1.5, 105, (1, .86, .66)); area((-1.5, -2.8, 2.3), (0, .3, 1), 1.4, 60, (.78, .87, 1)); area((-.1, .1, 2.05), (-.1, .1, 0), .4, 26, (1, .74, .42)); area((.2, 1.0, 2.75), (.2, 1.6, 1.2), 1.0, 28, (1, .82, .56))
def setting(ex=.15): skin_world(ex); dining(); table(); lights()
def glass_(at): lathe("gls", [(0, 0), (.03, 0), (.037, .11), (.034, .11), (.028, .008), (0, .008)], glass("gl", (.8, .9, .9), .14), loc=at)
def dishes(): glass_((.52, .06, .74)); bread((.5, -.26, .74), .5); lathe("har", [(0, 0), (.05, 0), (.07, .035), (.066, .035), (.05, .022), (0, .02)], pmat("bowlb", (.05, .2, .5), .2, coat=.6), loc=(-.55, -.24, .74)); lathe("hr2", [(.056, .026), (.03, .034), (0, .038)], pmat("harissa", (.6, .03, .008), .3, coat=.5), loc=(-.55, -.24, .74))
def cloud(n=420, s=.03, seed=1):
    rd = random.Random(seed); return tr(grains([(rd.gauss(0, s), rd.gauss(0, s), rd.gauss(0, s * 1.5)) for _ in range(n)], .0028, pmat("grain2", (.93, .6, .22), .6, sss=.1)))
RED = lambda: pmat("plr", (.05, .22, .3), .45)
KS = dict(smile=1.3, brow=.8, lid=-.1)
def spoon_hand(h, s, p, axis=(0, .6, -.5), pole=(-1, .2, -.8)): h.arm("R", p, pole=pole, f=(.35, -.6, .5), n=(.75, .4, -.2), curl=1.1, thumb=.7); hold(h, "R", s, 0, .075, .03, axis)
# ================================================================== shots (t = seconds of the reel)
def s_slam():
    setting(); dishes(); a, k = who("hero"), who("khalti"); chair(.12, .72, 0, RED()); m = tr(couscous((-.02, -.08, .74), .26, .33, .2)); SCL.append(m); s = spoon(); c = [cloud(260, .05, i) for i in range(5)]
    def pose(t):
        hit = .3; z = .74 + 1.05 * (1 - (min(t, hit) / hit) ** 2); u = t - hit; sq = 1 - .22 * math.exp(-max(0, u) * 7) * cos(max(0, u) * 26) if u > 0 else 1.12; m.location.z = z; m.scale = (1 + (1 - sq) * .5, 1 + (1 - sq) * .5, sq); j = ez(t, .3, .42)
        for i, o in enumerate(c): q = 2 * pi * i / 5 + .5; v = max(0, u); o.location = (-.02 + cos(q) * (.2 + .75 * v), -.06 + sin(q) * (.2 + .6 * v), .8 + 1.5 * v - 4.0 * v * v if u > 0 else -1)
        sit(a, .16, .62 + .06 * j, 0, .45 + .05 * math.exp(-max(0, u) * 6) * j, lean=.1 - .3 * j); a.arm("L", (.27, -.36 + .12 * j, .85 + .35 * j - a.pos.z), pole=(1, .2, -.6), f=(.1, -.6, .1 + 1.0 * j), n=(0, -1 * j, -1 + j), curl=.25 - .1 * j); spoon_hand(a, s, (-.27, -.32, .98 + .25 * j - a.pos.z), (0, -.2, 1))
        a.lookat(vm((0, -.1, 1.5), (0, -.3, 1.2), j), .8); a.face(smile=.8 * (1 - j), jaw=.12 + .8 * j, brow=.5 + 1.3 * j, lid=-.15 * j)
        k.root((-.55, .66, 0), .5); k.spine(.16 - .1 * j); k.stand(.12); r = ez(t, .34, .8); k.arm("L", (.16, -.42 + .14 * r, 1.15 - .14 * r), pole=(1, .2, -.6), f=(.1, -1, .1), n=(-.6, 0, -.6), curl=.2); k.arm("R", (-.12, -.42 + .14 * r, 1.17 - .14 * r), pole=(-1, .2, -.6), f=(0, -1, .1), n=(.6, 0, -.6), curl=.2); k.lookat(vm((0, 0, .95), a.H("head") + V((-.1, -.6, .05)), ez(t, .5, .8)), .75); k.face(**{**KS, "jaw": .1 * ez(t, .5, .7)})
        camera(vm((.02, -2.2, 1.42), (.0, -1.95, 1.5), ez(t, 0, 1.8)), (-.08 + quake(t, hit, .02), .2, 1.1 + quake(t, hit, .035)), 45, 0, t)
    return pose
def s_shba():
    setting(); dishes(); a, k = who("hero"), who("khalti"); chair(.1, .72, 0, RED()); lathe("plate", [(0, 0), (.12, 0), (.2, .025), (.197, .03), (.12, .008), (0, .008)], pmat("porc", (.88, .88, .85), .15, coat=.6), None, 64, (.1, -.1, .74))
    def pose(t):
        j = ez(t, 3.0, 3.16); sit(a, .12, .62, 0, lean=-.12 + .06 * j); a.arm("R", (-.03, -.2, .98 + .01 * sin(t * 11) * (1 - j) - a.pos.z), pole=(-1, .2, -.5), f=(1, -.1, .05), n=(0, 1, 0), curl=.2); w = ez(t, 1.85, 2.15); a.arm("L", (.26, -.34, .85 + .4 * w - .1 * j - a.pos.z), pole=(1, .2, -.8), f=(.1, -.25 - .6 * (1 - w), 1 * w + .05), n=(0, -1 * w, -1 + w), curl=.12)
        a.lookat(vm((.1, -2.2, 1.2), (-.5, .3, 1.35), j), .85); a.face(smile=.7 * (1 - j), jaw=talk(t, (2.3, 2.95)) + .3 * j, brow=.5 + 1.2 * j, lid=blink(t, .7) - .15 * j)
        q = bk(t, 2.98, 3.2, 1.2); k.root((-.36 - .7 * (1 - q), .5, 0), .55); k.spine(.32); k.stand(.12); k.arm("R", (-.2, -.25, 1.12), pole=(-1, .3, -.6), f=(.1, -.3, 1), n=(.6, -.6, 0), curl=(.0, 1.5, 1.5, 1.5), thumb=.9); k.arm("L", (.3, .05, .95), pole=(1, .5, 0), f=(-.8, -.4, -.3), n=(-.2, .9, 0), curl=.3); k.lookat(a.H("head") + V((0, -.12, .05)), .8); k.face(smile=.0, frown=1.3 * q, brow=-.2, lid=-.1, jaw=talk(t, (3.1, 3.62)) * .5)
        camera(vm((.08, -1.5, 1.27), (-.02, -1.3, 1.27), ez(t, 1.8, 3.7)), (mix(.1, -.07, ez(t, 2.7, 3.2)), .3, 1.18), mix(46, 48, j), 0, t)
    return pose
def pouring(k, l, t, cyc, top, pt):
    """ladle: pot -> top of the mountain, one trip per cyc start"""
    u = 0
    for c0 in cyc: u = max(u, kf(t, [(c0, 0), (c0 + .28, 1), (c0 + .48, 1), (c0 + .72, 0)]))
    w = vm(pt + V((-.3, -.02, .34)), top + V((-.42, .06, .2)), u) + V((0, 0, .1 * sin(pi * u))); k.arm("R", w, pole=(-1, .3, -.5), f=(.6, -.5, .3), n=(.7, .5, -.4), curl=1.25, thumb=.7, local=False); hold(k, "R", l, .3 + 1.7 * u, axis=vm((.62, .02, -.5), (.95, -.12, -.1), u)); return u
def s_pour():
    setting(); dishes(); a, k = who("hero"), who("khalti"); chair(.34, .72, 0, RED()); m = tr(couscous((-.04, -.04, .74), .29, .45, .21)); SCL.append(m); p = tr(potbig((0, 0, 0), .8)); l = tr(ladle()); g = [cloud(500, .028, 4), cloud(500, .028, 5)]; CY = (3.95, 4.75)
    def pose(t):
        gr = .72 + .2 * bk(t, 4.4, 4.62) + .22 * bk(t, 5.18, 5.4); m.scale = (.9 + .13 * gr, .9 + .13 * gr, gr); top = V((-.04, -.04, .76 + .45 * gr)); j = ez(t, 4.35, 4.6)
        k.root((-.62, .56, 0), .42); k.spine(.1, .06); k.stand(.12); pt = k.at((.06, -.3, .9)); p.location = pt; k.arm("L", (.24, -.3, .97), pole=(1, .3, -.4), f=(-.6, -.7, .1), n=(-.7, .4, 0), curl=.6); pouring(k, l, t, CY, top, pt)
        b_ = bowl(l)
        for o, c0 in zip(g, CY): v = t - c0 - .34; o.location = b_ + V((.0, 0, .02)) if c0 < t and v < 0 else vm(b_, top, 0) + V((.05 * v, 0, -4.5 * v * v)) if 0 <= v < .2 else (0, 0, -2)
        k.lookat(vm(a.H("head") + V((-.1, -.9, .02)), top, .3), .65); k.eyes(a.H("head") + V((0, -.1, .07))); k.face(**{**KS, "jaw": talk(t, (4.98, 5.4)) * .6})
        sit(a, .34, .62, 0, lean=-.1 - .1 * j); a.arm("L", (.24, -.4, .82 + .25 * j - a.pos.z), pole=(1, .2, -.6), f=(0, -.7, .1 + .9 * j), n=(0, -j, -1 + j), curl=.2); a.arm("R", (-.18 + .03 * sin(t * 18) * j, -.36, 1.08 - a.pos.z), pole=(-1, .2, -.8), f=(0, -.35, 1), n=(0, -1, -.2), curl=.1, thumb=0); a.lookat(vm((-.3, -.1, 1.35), top + V((0, -.2, 0)), ez(t, 4.2, 4.4)), .75); a.face(jaw=.35 + .5 * j, brow=1.2 + .6 * j, lid=-.12 + blink(t, .3))
        camera(vm((.1, -2.35, 1.4), (.04, -2.1, 1.42), ez(t, 3.7, 5.8)), (-.12, .2, 1.17), 46, 0, t)
    return pose
def s_plate():
    setting(); dishes(); a, k = who("hero"), who("khalti"); chair(.05, .72, 0, RED()); s = spoon(); m = tr(couscous((.05, -.12, .742), .1, .03, .2, 1500, 5, None, 0)); SCL.append(m); l = tr(ladle()); lathe("plate2", [(0, 0), (.12, 0), (.2, .025), (.197, .03), (.12, .008), (0, .008)], bpy.data.materials.get("porc") or pmat("porc", (.88, .88, .85), .15, coat=.6), None, 64, (.05, -.12, .74))
    [o.hide_set(False) or setattr(o, "hide_render", True) for o in m.children if o.name.split(".")[0] in ("lamb", "veg", "veg2", "pep")]; [setattr(q, "hide_render", True) for o in m.children if o.name.startswith("lamb") for q in o.children]
    def pose(t):
        e = kf(t, [(5.85, 0), (6.15, 1), (6.3, 1), (6.55, .25)]); d = ez(t, 5.95, 6.05); m.scale = (1, 1, 1) if d < .5 else (.001, .001, .001); j = ez(t, 6.78, 6.95); sit(a, .05, .62, 0, lean=.14 - .22 * ez(t, 6.2, 6.5)); hd = a.H("head")
        spoon_hand(a, s, (-.13, -.36 + .12 * e, .9 + .2 * e - a.pos.z), vm((.25, -.1, -1), (.75, .25, .35), e)); a.arm("L", (.22, -.34, .83 + .32 * ez(t, 6.4, 6.6) - a.pos.z), pole=(1, .2, -.7), f=(.05, -.5, .2 + .8 * ez(t, 6.4, 6.6)), n=(-.6, -.4, -.4), curl=(.9, 1.2, 1.3, 1.3), thumb=-.3)
        a.lookat(vm((.05, -.4, .8), (.0, -2.4, 1.25), ez(t, 6.1, 6.4)), .85); a.eyes(vm((.0, -2.4, 1.25), (-.35, -.2, 1.5), j)); a.face(smile=.9 * ez(t, 6.3, 6.5) * (1 - j), jaw=.5 * e * (t < 6.3) + .12 * abs(sin(t * 12)) * (6.3 < t < 6.8) + .1 * j, brow=.5 + 1.0 * j, lid=.3 * (1 - ez(t, 6.1, 6.3)) + blink(t, 1.1))
        q = bk(t, 6.8, 7.1, 1.1); k.root((-.5 - .6 * (1 - q), .5, 0), .55); k.spine(.2); k.stand(.12); k.arm("L", (.3, .05, .95), pole=(1, .5, 0), f=(-.8, -.4, -.3), n=(-.2, .9, 0), curl=.3); k.arm("R", (-.3, -.3, 1.18 + .02 * sin(t * 9)), pole=(-1, .3, -.7), f=(.25, -.45, .85), n=(.8, -.3, 0), curl=1.25, thumb=.7); hold(k, "R", l, .2, axis=(-.12, -.1, 1)); k.lookat(vm((0, -.1, .8), a.H("head"), ez(t, 7.3, 7.5)), .7); k.face(**KS)
        camera(vm((.06, -1.75, 1.42), (.0, -1.75, 1.45), ez(t, 5.8, 7.7)), (-.1, .2, 1.1), 40, 0, t)
    return pose
def s_fill():
    setting(); dishes(); a = who("hero"); chair(.05, .72, 0, RED()); m = tr(couscous((.05, -.12, .742), .27, .4, .2)); SCL.append(m); lathe("plate", [(0, 0), (.12, 0), (.2, .025), (.197, .03), (.12, .008), (0, .008)], bpy.data.materials["porc"], None, 64, (.05, -.12, .74)); c = [cloud(200, .04, i) for i in range(4)]
    def pose(t):
        q = ez(t, 7.85, 8.95); w = .02 + .98 * q + .03 * sin(t * 30) * (0 < q < 1); m.scale = (.1 + .9 * min(1, q * 1.5), .1 + .9 * min(1, q * 1.5), max(.001, w)); j = ez(t, 7.9, 8.2)
        for i, o in enumerate(c): v = (t * 1.6 + i * .25) % 1; g = 1.57 * i + .4; o.location = (.05 + cos(g) * (.12 + .25 * v), -.12 + sin(g) * (.12 + .2 * v), .78 + .47 * q + .5 * v - .9 * v * v) if .05 < q < .98 else (0, 0, -2)
        sit(a, .05, .62 + .05 * j, 0, lean=-.02 - .15 * j); [a.arm(sd, (g * .3, -.38 + .05 * j, .83 + .2 * j - a.pos.z), pole=(g, .2, -.6), f=(g * .1, -.6, .1 + .9 * j), n=(0, -j, -1 + j), curl=.15) for sd, g in (("L", 1), ("R", -1))]
        a.lookat((.05, -.25, .8 + .47 * q), .85); a.eyes(vm((.05, -.2, .8 + .47 * q), (0, -2.2, 1.3), ez(t, 8.85, 9.0))); a.face(jaw=.25 + .5 * q, brow=.8 + 1.0 * j, lid=-.15); camera(vm((.05, -1.75, 1.3), (.05, -1.5, 1.38), ez(t, 7.7, 9.2)), (.05, .1, 1.1 + .04 * q), 40, 0, t)
    return pose
def cats(a, c, h, M, t, push, tw=0):
    sit(a, -.52, .12, pi / 2 - .15, lean=.95, fx=.16, fy=-.3); a.arm("R", M + V((-.19, .0, .03)), pole=(-.2, -1, -.3), f=(1, 0, -.1), n=(0, .25, -1), curl=(.5, .7, .85, .95), thumb=.5, local=False); a.arm("L", V((-.2, .2, .6)), pole=(-.6, 1, .3), f=(1, -.1, -.2), n=(0, 0, -1), curl=.3, local=False)
def catset():
    skin_world(.25); dining(); lights(); a = who("hero"); n0 = set(bpy.data.objects); table()
    for o in set(bpy.data.objects) - n0: o.location.y += .62; o.location.x += .15
    chair(-.62, .12, pi / 2, RED()); area((.9, -1.5, .9), (.3, 0, .3), .7, 22, (1, .9, .74)); L = tr(lamb(None, 1.25)); L.rotation_euler = (0, 0, pi); return a, L
def s_cat1():
    a, L = catset(); c, h = cat((.42, -.02, 0), -.75, paw=None); tr(c, h)
    def pose(t):
        r = ez(t, 9.3, 9.95); M = vm((-.36, -.12, .62), (-.02, -.12, .37), r) + V((.012 * sin(t * 14) * (t > 10.2), 0, 0)); L.location = M; cats(a, c, h, M, t, 0); hd = c.matrix_world @ V((0, -.08, .42)) if 0 else V((.36, -.08, .42))
        c.rotation_euler = (0, 0, -.75); h.rotation_euler = (-.05 + .12 * ez(t, 10.2, 10.6), 0, -.1 - .35 * ez(t, 9.6, 10.0) + .5 * ez(t, 10.9, 11.1)); q = ez(t, 10.0, 10.3); a.lookat(vm((.3, -.1, .42), (-.1, -1.6, .8), 0), .75); a.face(smile=.8, brow=1.2 + .5 * q, jaw=.1 + talk(t, (9.7, 10.9)) * .4, lid=blink(t, .2))
        camera(vm((.06, -2.25, .56), (.16, -2.05, .5), ez(t, 9.2, 11.4)), (.07, 0, .5), 39, 0, t)
    return pose
def s_cat2():
    a, L = catset(); c, h = cat((.42, -.02, 0), -.75, paw=(-.17, -.2, .345)); tr(c, h); SCL.append(c); piv = V((.42, -.02, 0))
    def pose(t):
        p = kf(t, [(11.6, 0), (11.85, 1), (12.1, .75), (12.35, 1.25)]); yaw = -.75 - .1 * (1 - ez(t, 11.4, 11.8)) ; c.rotation_euler = (0, 0, yaw + .02 * p); c.location = piv + V((-.05 * p + .05, 0, 0)); b = quake(t, 12.52, .05); c.scale = (1 + b, 1 + b, 1 - b); pw = c.location + Matrix.Rotation(yaw, 3, "Z") @ V((-.17, -.2, .345)); M = pw + V((-.075, 0, .012)); L.location = M; cats(a, c, h, M, t, p)
        no = sin((t - 11.5) * 13) * .32 * (11.5 < t < 12.45); h.rotation_euler = (-.1 - .22 * ez(t, 12.5, 12.65) , .06, -.05 + no + .55 * ez(t, 12.75, 12.95)); a.lookat(vm((.3, -.1, .42), (.2, -1.9, .55), ez(t, 12.75, 12.95)), .8); a.face(brow=1.6, jaw=.25 + .25 * ez(t, 11.7, 11.9), smile=.0, lid=-.12 + blink(t, .1))
        q = ez(t, 11.4, 13.3); camera(vm((.32, -1.3, .42), (.3, -1.12, .42), q), vm((.23, 0, .4), (.27, 0, .4), q), 34, .02, t)
    return pose
def corridor():
    skin_world(.2); pl = rough("plaster", (.78, .6, .36), .1, 1.6); til = tiled("wtile", "tile.png", .3, .3); fl = tiled("ftile", "damier.png", .55, .35); wd = pmat("doorm", (.03, .2, .42), .4, coat=.3); fr = pmat("dframe", (.85, .8, .7), .5)
    box("floor", (-1.2, -4, -.05), (1.2, 2.6, 0), fl, bev=0); box("ce", (-1.2, -4, 2.8), (1.2, 2.6, 2.85), pmat("ceil", (.85, .82, .75), .9), bev=0)
    for s in (1, -1): box("ws", (s * 1.2 - .05, -4, 0), (s * 1.2 + .05, 2.6, 2.8), pl, bev=0); box("wst", (s * 1.15 - .01, -4, 0), (s * 1.15 + .01, .5, 1.1), til, bev=0); box("wst2", (s * 1.14 - .01, .62, 0), (s * 1.14 + .01, 2.6, 2.1), til, bev=0)
    for lo, hi in (((-1.2, 0), (-.46, 2.8)), ((.46, 0), (1.2, 2.8)), ((-.46, 2.12), (.46, 2.8))): box("wd", (lo[0], .5, lo[1]), (hi[0], .62, hi[1]), pl, bev=0)
    for lo, hi in (((-1.2, 0), (-.5, 1.1)), ((.5, 0), (1.2, 1.1))): box("wdt", (lo[0], .485, lo[1]), (hi[0], .5, hi[1]), til, bev=0)
    for lo, hi in (((-.53, 0), (-.45, 2.18)), ((.45, 0), (.53, 2.18)), ((-.449, 2.1), (.449, 2.18))): box("df", (lo[0], .46, lo[1]), (hi[0], .64, hi[1]), fr)
    box("back", (-1.2, 2.5, 0), (1.2, 2.6, 2.8), til, bev=0); box("mir", (-.3, 2.44, 1.3), (.3, 2.5, 2.0), pmat("mirr", (.8, .85, .88), .05, metal=1), bev=.01)
    lathe("sink", [(0, .78), (.2, .8), (.26, .9), (.24, .9), (.18, .83), (0, .81)], pmat("porc", (.88, .88, .85), .15, coat=.6), loc=(0, 2.25, 0)); lathe("sinkl", [(.07, 0), (.06, .8)], pmat("porc", (.88, .88, .85), .15, coat=.6), loc=(0, 2.25, 0))
    d = em("door", (-.45, .56, 0)); box("dp", (0, -.03, .01), (.9, .02, 2.1), wd, d, .01); [box("dq", (.12, -.042, z), (.78, -.03, z + h_), pmat("doorm2", (.05, .27, .52), .4, coat=.3), d, .01) for z, h_ in ((.2, .75), (1.1, .8))]; ell("kn", (.82, -.07, 1.0), (.03, .03, .03), pmat("brass", (.8, .55, .16), .25, metal=1), d); tr(d)
    area((.6, -2.6, 2.6), (0, 0, 1.1), 1.0, 70, (1, .87, .68)); area((-.6, -.8, 2.7), (0, 0, 1), .8, 26, (1, .84, .62)); area((0, 1.6, 2.72), (0, 1.0, 1), .9, 46, (.85, .94, 1)); return d
def s_tip():
    d = corridor(); a = who("hero")
    def pose(t):
        ph = (t - 13.3) * 1.7; y = mix(-1.5, -.36, ez(t, 13.2, 14.75)); a.root((0, y, .04), pi); a.spine(.12, .05 * sin(ph * 2 * pi)); a.walk(ph, .22, .16, .1); g = ez(t, 14.45, 14.75)
        a.arm("L", (.2, -.3, 1.22 + .02 * sin(t * 9)), pole=(1, .3, -.6), f=(-.1, -.4, .9), n=(-.5, 0, .1), curl=.9) ; a.arm("R", vm((-.24, -.3, 1.2), (-.33, -.52, 1.0), g), pole=(-1, .3, -.6), f=(.1, -.5 - .5 * g, .9 * (1 - g)), n=(.5, 0, -.3), curl=.9)
        lk = 1 - ez(t, 14.35, 14.6); a.lookat(vm((0, 2, 1.3), (1.0, -2.6, 1.5), lk), .95 * lk + .05); lk > .5 and a.eyes((.35, -3, 1.5)); a.face(smile=1, brow=.9, jaw=talk(t, (13.4, 14.4)) * .5, lid=.15 + blink(t, .5)); d.rotation_euler = (0, 0, 0)
        camera(vm((.42, -3.1, 1.35), (.34, -2.6, 1.45), ez(t, 13.3, 14.9)), (0, 0, 1.12), 34, 0, t)
    return pose
def s_door():
    d = corridor(); a, k = who("hero"), who("khalti"); l = tr(ladle()); p = tr(potbig((0, 0, 0), .85))
    def pose(t):
        o = bk(t, 14.98, 15.35, 1.0); d.rotation_euler = (0, 0, 1.75 * o); j = ez(t, 15.32, 15.45); a.root((.16 + .2 * j, -.36 - .3 * j, 0), pi - .25 * j); a.spine(.05 - .22 * j); a.stand(.12); [a.arm(sd, vm((g * .25, -.2, 1.05), (g * .2, -.2, 1.42), j), pole=(g, .3, -.6), f=(0, -.6 + .4 * j, .4 + .6 * j), n=(0, -.8, -.4 * (1 - j)), curl=.4 - .3 * j) for sd, g in (("L", 1), ("R", -1))]; a.lookat((-.05, 1, 1.45), .9); a.face(jaw=.6 * j, brow=1.5)
        k.root((-.08, .98 - .1 * ez(t, 15.5, 17.6), 0), .05); k.spine(.04, .04 * sin(t * 3)); k.stand(.12); pt = k.at((.12, -.3, .92)); p.location = pt; k.arm("L", (.33, -.3, 1.0), pole=(1, .3, -.4), f=(-.6, -.7, .1), n=(-.7, .4, 0), curl=.6); u = kf(t, [(16.5, 0), (16.75, 1)]); wv = .05 * sin(t * 11) * u; k.arm("R", (-.33 + wv, -.24, 1.12 + .16 * u), pole=(-1, .3, -.7), f=(.25, -.45, .85), n=(.8, -.3, 0), curl=1.25, thumb=.7); hold(k, "R", l, .2, axis=(.1 + wv * 3, -.15, 1))
        k.lookat((.1, -2.6, 1.42), .8, roll=.1 * sin(t * 2.2)); k.eyes(vm(a.H("head") + V((0, 0, .06)), (.1, -2.6, 1.42), ez(t, 16.4, 16.6))); k.face(smile=1, brow=.8 + .4 * u, lid=-.1 + blink(t, .9), jaw=.12 * ez(t, 15.4, 15.6) + talk(t, (16.65, 17.4)) * .3)
        q = ez(t, 15.3, 17.6); camera(vm((-.3, -2.0, 1.45), (-.24, -.95, 1.42), q), vm((-.05, .6, 1.2), (-.03, .9, 1.24), q), 34, 0, t)
    return pose
def s_dead():
    skin_world(.2); dining(); lights(); a, k, g, u = who("hero"), who("khalti"), who("grandma"), who("uncle"); s = spoon(); b = tr(couscous((0, 0, 0), .06, .05, .07, 900, 2, None, 0)); [setattr(o, "hide_render", True) for o in b.children_recursive if o.name.split(".")[0] in ("veg", "veg2", "lm", "bn", "ft", "pep")]; pic("rugf", "carpet.png", (-.95, -1.3, .012), (.95, 1.1, .012), "z", r=.95); kb_ = kneel(k); area((0, -1.2, 2.7), (0, .2, 0), 1.2, 60, (1, .9, .76))
    def pose(t):
        pk = kf(t, [(18.45, 0), (18.6, 1), (18.95, 1), (19.05, 0)]); f = ez(t, 20.95, 21.25); a.root((0, -.95, .13), 0, (-pi / 2, 0)); up = V((0, 0, 1))
        for sd, q in (("L", 1), ("R", -1)): a.leg(sd, V((q * .16, -.98, .1)), pole=(q * .5, 0, 1), toe=0, pitch=-pi / 2 + .25, local=False); a.arm(sd, V((q * (.42 + .05 * f), -.02 + .1 * f, .08 + .22 * f)), pole=(q, 0, .3), f=(q * .4, -1, .05 + .4 * f), n=(0, 0, -1 if q > 0 else -1), curl=.3, local=False)
        a.head(.1 + .15 * pk, 0, .08); hd = a.H("head"); a.eyes(hd + (V((.5, -.6, 1.2)) if f < .5 else V((-.35, -.1, .5)))); a.face(jaw=.38 + .25 * f - .25 * ez(t, 21.4, 21.55), lid=.95 * (1 - max(.8 * pk, f)) - .12 * f, brow=.3 + 1.2 * f + .5 * pk)
        k.root((-.36, .62, -.5), .45); kb_.location, kb_.rotation_euler = (-.36, .62, 0), (0, 0, .45); m = hd + V((-.02, -.07, .13)); cry = ez(t, 19.35, 19.6) * (1 - ez(t, 20.75, 21.0)); k.spine(.3 + .14 * f - .15 * cry, .05 * sin(t * 4) * cry)
        k.arm("L", vm((.2, -.32, 1.12), (.27, -.2, 1.62), cry) , pole=(1, .3, -.6), f=(.1, -.4, .9), n=(-.4, -.6, .1), curl=.2); w = vm(k.at((-.2, -.32, 1.1 + .45 * cry)), m + V((-.13, -.03, .1)), f); k.arm("R", w, pole=(-1, -.2, .2), f=(.7, .1, -.3) if f > .5 else (.4, .2, .8), n=(.2, .1, -.9) if f > .5 else (.3, -.9, 0), curl=1.1, thumb=.7, local=False); hold(k, "R", s, 0, .075, .03, vm((.3, .1, .9), (.8, -.05, -.45), f)); tipp = s.location + s.rotation_quaternion @ V((0, .003, -.122)); b.location = (0, 0, -1); s_g.location = tipp
        k.lookat(vm(hd, (.1, -1.6, 2.0), cry * .6), .8 - .4 * f); f > .5 and k.eyes(hd); k.face(jaw=min(1, talk(t, (19.45, 20.6), (20.69, 21.65)) * 1.7 + .12 * cry), smile=1.1 * f, frown=1.1 * cry, brow=1.7 * (1 - f) + .6, lid=.3 * cry)
        for h, x, yw, o in ((g, -.72, .2, 0), (u, .36, -.15, 1.2)): h.root((x, 1.3, 0), yw); h.stand(); h.spine(.12); nod = .16 * sin((t + o) * 4); o or [h.arm(sd, (q_ * .13, -.02, .72), pole=(0, 1, 0), f=(0, 0, -1), n=(-q_, 0, 0)) for sd, q_ in (("L", 1), ("R", -1))]; o and h.arm("L", (.1, -.24, 1.22), pole=(1, .3, -.6), f=(-.6, -.1, .6), n=(-.3, .9, 0), curl=.3); o and h.arm("R", (-.22, -.05, .9), f=(0, -.1, -1), n=(1, 0, 0)); h.head(nod * .9, .35, 0); h.face(frown=.9, brow=.4)
        z_, d_ = ez(t, 19.3, 19.62), ez(t, 20.82, 21.1); L_ = vm(vm((.2, -2.1, 1.75), (.17, -1.9, 1.68), ez(t, 17.8, 19.4)), vm((-.02, -1.05, 1.28), (-.05, -.95, 1.26), ez(t, 19.5, 20.9)), z_); A_ = vm((-.02, .3, .62), (-.27, .5, .82), z_); camera(vm(L_, (.05, -1.2, 1.2), d_), vm(A_, (-.12, .4, .42), d_), 32 + 3 * z_, 0, t)
    global s_g; s_g = cloud(120, .009, 7); return pose
def outside():
    wl = rough("ww", (.88, .85, .78), .06, 1.2); bl = pmat("blu", (.03, .16, .5), .4, coat=.3); st = pmat("stn", (.74, .62, .42), .8)
    box("pav", (-6, -7, -.05), (6, 1.3, 0), tiled("pave", "pave.png", .62, .55), bev=0)
    for lo, hi in (((-5, 0), (-.62, 4.4)), ((.62, 0), (5, 4.4)), ((-.62, 0), (.62, .95)), ((-.62, 2.3), (.62, 4.4))): box("w", (lo[0], 1.2, lo[1]), (hi[0], 1.4, hi[1]), wl, bev=0)
    box("si", (-.74, 1.08, .88), (.74, 1.4, .97), st, bev=.01); box("li", (-.74, 1.12, 2.3), (.74, 1.4, 2.42), st, bev=.01); box("ro", (-5, 1.05, 4.3), (5, 1.4, 4.45), bl); box("in", (-1.6, 3.2, 0), (1.6, 3.3, 3), pmat("inw", (.75, .5, .25), .8), bev=0); area((0, 2.4, 2.8), (0, 2.2, 1), 1, 40, (1, .8, .5))
    SH_ = []
    for s in (1, -1): SH_.append(em("sh", (s * .64, 1.18, 0))); r = SH_[-1]; r.rotation_euler = (0, 0, s * -.25); [box("shs", (min(0, s * .56), -.03, .99), (max(0, s * .56), .01, 2.28), bl, r)]; [box("shl", (min(s * .06, s * .5), -.045, 1.08 + .115 * q), (max(s * .06, s * .5), -.03, 1.14 + .115 * q), pmat("blu2", (.05, .24, .62), .4), r, .004) for q in range(10)]
    R = random.Random(4); flowers([(-1.9 + R.gauss(0, .35), 1.1 + R.uniform(-.12, .06), 2.6 + R.gauss(0, .5)) for _ in range(230)], .07, [(.8, .06, .35), (.75, .1, .45), (.08, .28, .06)], 3); palm((2.6, .4, 0), 4.6, 2, .3)
    return SH_
def tuck(a, t, w=1, up=0):
    """arms out, feet up in front: a ball with a man in it"""
    a.root((0, 0, 0)); [a.leg(sd, (g * (.27 + .04 * sin(t * 17 + g)), -.24 + .06 * sin(t * 15 + 3 * g), .24 + .04 * sin(t * 19 + 2 * g)), pole=(g * .5, -1, .2), toe=g * .3, pitch=-.35) for sd, g in (("L", 1), ("R", -1))]
    [a.arm(sd, vm((g * (.7 - .06 * w), -.12 + .1 * sin(t * 16 + g), 1.3 + .1 * w * sin(t * 21 + 2 * g)), (g * .32, -.3, 1.78), up), pole=(g, .3, -.5), f=vm((g, -.1, .4), (g * .1, -.2, 1), up), n=(0, -1, 0), curl=.1, thumb=0) for sd, g in (("L", 1), ("R", -1))]; swell(a, 1)
HT, HH = .5, .36
def hop(p):
    """rolls by bouncing: belly, back, belly... -> height of the centre, roll"""
    f = p % 1; return BR + HH * 4 * f * (1 - f), pi / 2 + pi * p
def s_win():
    skin_world(.1); clouds(); sun(4.5, (.5, -.75, .7)); outside(); n0, a, k = who("hero"), fat(who("hero")), who("khalti"); l = tr(ladle()); c = [cloud(160, .06, i) for i in range(4)]
    for o in c: o.data.materials[0] = pmat("dust", (.85, .78, .66), .9)
    def pose(t):
        u = t - 21.96; J = .5
        if u < .36: q = u / J; n0.root((.0, mix(1.55, .05, q), .37 * (1 - q) + .3 * sin(pi * q) ** 2), 0, (-.25 + .5 * q, 0)); n0.spine(.2 + .5 * (1 - ez(q, .25, .7))); [n0.leg(sd, (g * .14, -.38 + .5 * (g < 0) * q, mix(.6, .17, ez(q, .15, 1))), toe=0, pitch=.2) for sd, g in (("L", 1), ("R", -1))]; [n0.arm(sd, (g * .3, -.36, 1.3), pole=(g, .4, -.2), f=(g * .4, -.3, 1), n=(0, -1, 0), curl=.1) for sd, g in (("L", 1), ("R", -1))]; n0.lookat((.1, -6, 1.4), .8); a.root((0, 0, -20))
        else:
            n0.root((0, 0, -20)); tuck(a, t); swell(a, 1 + .12 * math.exp(-(u - .4) * 14) * sin((u - .4) * 50) if u > .42 else mix(.35, 1, ez(u, .34, .46))); hit = .66
            if u < hit: v = (u - .36) / (hit - .36); c_ = V((0, mix(.44, -.35, v), mix(1.28, BR, v * v))); ro, sq = .1 * (1 - v), 1
            else: v = (u - hit); w = min(1, v / .13); sq = 1 - .3 * sin(pi * w) if v < .13 else 1 + .1 * math.exp(-(v - .13) * 9); v2 = max(0, v - .1); c_ = V((.35 * v2, -.35 - 2.2 * v2, BR * sq + 4.6 * v2 - 5.2 * v2 * v2)); ro = 7.5 * v2 * v2
            ballpose(a, c_, ro, 0, 0, sq); a.sc = sq
        [h.face(jaw=.55 + .15 * sin(t * 20) + .2 * (u > .4), brow=1.7, lid=-.15, frown=0) for h in (n0, a)]
        for i, o in enumerate(c): q = pi / 2 * i + .6; v = u - .68; o.location = (cos(q) * (.3 + 1.6 * v), -.35 + sin(q) * (.25 + 1.2 * v), .04 + 1.2 * v - 3.2 * v * v) if v > 0 else (0, 0, -2)
        w = bk(t, 22.5, 22.8, 1.1); k.root((-.26, 1.95 - .36 * w, .1 - .5 * (1 - w)), .1); k.spine(.35 * w); k.arm("L", (.3, -.32, 1.02), pole=(1, .3, .2), f=(0, -1, 0), n=(0, 0, -1), curl=.4); wv = .12 * sin(t * 12); k.arm("R", (-.25 + wv, -.3, 1.5), pole=(-1, .3, -.4), f=(.1, -.2, 1), n=(.5, -.8, 0), curl=1.25, thumb=.7); hold(k, "R", l, .2, axis=(wv * 2, -.2, 1)); k.lookat((0, -2, 1.2), .7); k.face(jaw=.3 + .2 * abs(sin(t * 12)), brow=1.5)
        z_ = quake(t, 21.96 + .67, .05); camera(vm((.1, -4.1, 1.2), (-.05, -4.5, 1.3), ez(t, 22.2, 23.2)), vm((0, .8, 1.35), (.05, .4, 1.15), ez(t, 22.1, 22.7)) + V((0, 0, z_)), 38, 0, t, .012)
    return pose
def s_roll():
    skin_world(.65); street(); clouds(); sun(4.5, (.75, -.45, .65)); a, u = fat(who("hero")), who("uncle"); c, ch = cat((0, 0, 0), 0); tr(c, ch); c.scale = (1.25,) * 3; T0_ = 563 / 24; UY = 3.7
    def pose(t):
        v = t - T0_; p = v / HT + .5; z, ro = hop(p); y = 8.3 - pi * BR / HT * v; tuck(a, t); a.head(.2 * sin(t * 9), 0, 0); a.face(jaw=.7, brow=1.7, lid=-.15); ballpose(a, (.55, y, z - .12), ro, -.06)
        cz = .24 * 1.25; yc = y + 2.1; pc = v * 2.9 / (pi * cz); fc = pc % 1; R_ = Matrix.Rotation(pi / 2 + pi * pc, 4, "X"); C_ = V((-.02, yc, cz + .22 * 4 * fc * (1 - fc) * .7)); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = R_.to_quaternion(); c.location = C_ - R_.to_3x3() @ V((0, 0, cz)); ch.rotation_euler = (.1, 0, 0)
        tc = T0_ + (8.3 + 2.1 - UY) / (pi * BR / HT); li = ez(t, tc - .42, tc - .2) * (1 - ez(t, tc + .22, tc + .42)); u.root((-.42, UY, 0), pi / 2); u.spine(-.05 * li); u.leg("R", (-.1, 0, 0), toe=-.15); u.leg("L", (.1, -.3 * li, .62 * li), toe=.15, pitch=-.15 * li); u.arm("L", (.1, -.24, 1.22), pole=(1, .3, -.6), f=(-.6, -.1, .6), n=(-.3, .9, 0), curl=.3); u.arm("R", (-.24, -.03, .88), f=(0, -.1, -1), n=(1, 0, 0))
        fo = kf(t, [(tc - .45, 0), (tc - .3, 1), (tc + .3, 1), (tc + .55, 0)]); u.lookat(vm((.55, max(1.6, min(7, y)), .8), (0, max(2.6, min(5.5, yc)), .3), fo), .85); u.face(lid=.35 + blink(t, .4) * .6, brow=.1)
        cy = kf(t, [(T0_, y if v < .01 else 8.1), (T0_ + 1.45, 3.9), (T0_ + 3.1, 3.55)]); camera((4.7, cy + .15, .95), (0, cy, .82), 38, 0, t, .012)
    return pose
def s_chase():
    skin_world(.65); street(); clouds(); sun(4.5, (.55, -.75, .6)); a, k = fat(who("hero")), who("khalti"); l = tr(ladle()); p = tr(potbig((0, 0, 0), .85)); T0_, T1_ = 636 / 24, 28.62; vy = pi * BR / HT; X = 2.3; g = tr(em("dummy"))
    def pose(t):
        v = t - T0_; e = T1_ - t; tuck(a, t, 1, 0); a.head(.15 * sin(t * 9), 0, 0); a.face(jaw=.8, brow=1.8, lid=-.2)
        if e > 0: pp = 4 + .5 - e / HT; y0_ = 0; z, ro = hop(pp + 0); ro = pi / 2 + pi * pp; y = -1.72 + vy * .62 * e; ballpose(a, (X + .5 * ez(e, 0, .45), y, z - .12 + .25 * ez(t, T1_ - .3, T1_)), ro)
        else: ballpose(a, (X, -1.72 + .25 * -e * 24 * .2, .86), pi / 2 + pi * 4.5 - .0)
        ph = t * 1.9; b_ = .05 * abs(sin(ph * 2 * pi)); yk = 2.0 - .5 * v; k.root((X - .36 - .1 * ez(e, .5, 0), yk, -.12 + b_), .1, (.14, 0)); k.spine(.12, .1 * sin(ph * 2 * pi)); k.walk(ph, .2, .1, .07); k.hide('wool_pants'); pt = k.at((.14, -.34, .95 + .02 * sin(ph * 4 * pi))); p.location = pt; p.rotation_euler = (0, .12 * sin(ph * 2 * pi), 0); k.arm("L", (.36, -.32, 1.03), pole=(1, .3, -.4), f=(-.6, -.7, .1), n=(-.7, .4, 0), curl=.6); wv = .1 * sin(t * 14); k.arm("R", (-.3 + wv, -.22, 1.62), pole=(-1, .3, -.3), f=(.1, -.3, 1), n=(.6, -.7, 0), curl=1.25, thumb=.7); hold(k, "R", l, .2, axis=(wv * 2, -.25, 1))
        k.lookat((X, -2, .9), .7); k.face(jaw=talk(t, (26.65, 27.35), (27.5, 28.65)) * 1.5, brow=1.5, smile=.4, lid=-.1); sh_ = quake(t, T1_, .09); camera((X, -3.05, 1.12), (X - .02, 2, 1.0 + sh_), 34, sh_ * .6, t, .015)
    return pose
def s_back():
    skin_world(.1); clouds(); sun(4.5, (.5, -.75, .7)); S_ = outside(); a = fat(who("hero")); T0_ = 690 / 24; [tr(o) for o in S_]
    def pose(t):
        v = t - T0_; q = v / .54; tuck(a, t, 1, 1); a.head(0, -.2, 0); a.face(jaw=.9, brow=1.8, lid=-.2); q_ = min(1.45, q); c_ = V((.0, mix(-2.9, 1.3, q_), mix(.9, 1.62, q_) + 1.1 * q_ * (1 - q_) if q_ < 1 else 1.62 - 4 * (q_ - 1))); ballpose(a, c_, -4 * pi * min(1, q) * 1.0, 0)
        for o, s_ in zip(S_, (1, -1)): b = bk(t, T0_ + .72, T0_ + .84, .6) if t > T0_ + .72 else 0; o.rotation_euler = (0, 0, s_ * -.25 + s_ * (.25 - pi) * -1 * min(1.0, b) * -1)
        sh_ = quake(t, T0_ + .83, .04); camera((.05, -4.4, 1.2), (.03, .4, 1.35 + sh_), 38, 0, t, .012)
    return pose
def s_sit():
    setting(); dishes(); a, k = fat(who("hero")), who("khalti"); l = tr(ladle()); T0_ = 714 / 24; m = tr(couscous((-.02, -.08, 3), .26, .33, .2)); lathe("plate2", [(0, 0), (.12, 0), (.2, .025), (.197, .03), (.12, .008), (0, .008)], bpy.data.materials["porc"], None, 64, (-.02, -.08, .74)); s2 = pmat("plr", (.05, .22, .3), .45); chair(.3, 1.0, 0, s2)
    def pose(t):
        v = t - T0_; hit = .22; tuck(a, t if v < .5 else T0_ + .5, 0, 0); lu = ez(t, T0_ + 1.72, T0_ + 1.86); e_ = kf(t, [(T0_ + .62, 0), (T0_ + .8, 1), (T0_ + 1.5, 1), (T0_ + 1.66, 2)])
        [a.arm(sd, (g * .6, -.3, 1.45 - .26 * ez(v, .3, .55)), pole=(g, .2, -.2), f=(-g * .5 * ez(v, .3, .55), -.5, .8 - 1.4 * ez(v, .3, .55)), n=(-g * .5, .8, -.3), curl=.2) for sd, g in (("L", 1), ("R", -1))]
        z = BR + .36 + (3.2 * (1 - v / hit) * (1 - v / hit) * .35 + 1.0 * (1 - v / hit) if v < hit else 0); w = v - hit; sq = 1 - .28 * math.exp(-w * 8) * cos(w * 26) if w > 0 else 1.06
        a.head(-.5 * (e_ if e_ < 1 else 2 - e_), .05 - .55 * lu, 0); a.face(jaw=.1 + .55 * (v < .45) + .6 * lu, brow=.6 + 1.1 * lu, lid=(.3 - .5 * lu) + blink(t, .3), frown=.5 * (1 - lu)); a.eyes(None, 0, -.5 * lu); ballpose(a, (.3, .98, (BR * sq + .36) if w > 0 else z), 0, 0, 0, sq); a.sc = sq
        k.root((-.5, .6, 0), .45); k.spine(.16 + .06 * ez(v, .7, .9)); k.stand(.12); k.arm("L", (.12, -.36, 1.0), pole=(1, .3, -.6), f=(.1, -.9, .3), n=(-.2, .1, 1), curl=.15); k.arm("R", (-.22, -.26, 1.3 + .02 * sin(t * 9)), pole=(-1, .3, -.7), f=(.25, -.45, .85), n=(.8, -.3, 0), curl=1.25, thumb=.7); hold(k, "R", l, .2, axis=(-.1, -.15, 1)); k.lookat(a.H("head") + V((-.1, -.35, .05)), .75, roll=.1 * sin(t * 3)); k.face(**{**KS, "jaw": talk(t, (30.38, 31.35)) * .8, "lid": -.1 + blink(t, .9)})
        d = t - (T0_ + 1.95); m.location.z = 2.35 - 2.2 * d if d > 0 else 3.4; camera(vm((.03, -2.5, 1.46), (.02, -2.35, 1.44), ez(t, T0_, 32)), (-.05 + quake(t, T0_ + hit, .02), .2, 1.13 + quake(t, T0_ + hit, .04)), 40, 0, t)
    return pose
# ================================================================== bake + render
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
pose = globals()["s_" + name](); S = bpy.context.scene; S.render.resolution_percentage = SC; S.render.fps = FPS; S.render.use_motion_blur = SM > 12; S.render.motion_blur_shutter = .4; S.render.use_persistent_data = True; S.render.image_settings.file_format = "PNG"; S.cycles.use_adaptive_sampling = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 12
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; os.makedirs(OUT, exist_ok=True); PQ = {}
want = list(range(F0, F1 + 1, STEP)); need = sorted({g for f in want for g in (f - 1, f, f + 1)}); TR = list(dict.fromkeys(TR))
for f in need:
    pose(max(S0, min(S1 - 1, f)) / FPS)
    for h in HU: h.key(f); [b.keyframe_insert('value', frame=f) for b in getattr(h, 'bk', [])]; hasattr(h, 'bk') and (setattr(h.r, 'scale', (1 / h.sc ** .5, 1 / h.sc ** .5, h.sc)), h.r.keyframe_insert('scale', frame=f))
    for o in TR:
        if o.rotation_mode == "QUATERNION":
            q = o.rotation_quaternion.copy()
            if o in PQ and PQ[o].dot(q) < 0: q.negate()
            o.rotation_quaternion = q; PQ[o] = q; o.keyframe_insert("rotation_quaternion", frame=f)
        else: o.keyframe_insert("rotation_euler", frame=f)
        o.keyframe_insert("location", frame=f)
        if o.type == "CAMERA": o.data.keyframe_insert("lens", frame=f)
    for o in SCL: o.keyframe_insert("scale", frame=f)
for f in want: S.frame_set(f); S.render.filepath = os.path.join(OUT, f"f{f:04d}.png"); bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
