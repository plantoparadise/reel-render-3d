"""mazelou ya7kiw, Hamadi version (cast and sets live in ../a011). blender -b -P anim.py -- anim <outdir> <scale%> <samples> <first> <last> [step]"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "a011"))
from dar10 import *
from mathutils import Euler
A = sys.argv[sys.argv.index("--") + 1:]; OUT, SC, SM, F0, F1 = A[1], int(A[2]), int(A[3]), int(A[4]), int(A[5]); STEP = int(A[6]) if len(A) > 6 else 1; FPS = 24
FR = [("call", 0), ("wait", 56), ("town", 124), ("h1", 186), ("bac", 235), ("h2", 289), ("build", 342), ("h3", 398), ("wed", 478), ("h4", 551), ("win", 624), ("end", 754)]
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
def recol(o, c, k=.9):
    """same cloth, other colour"""
    for i, m in enumerate(o.data.materials):
        m = m.copy(); o.data.materials[i] = m; t = m.node_tree; q = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None); L_ = q and list(q.inputs["Base Color"].links)
        if not q: continue
        if L_: h_ = t.nodes.new("ShaderNodeMix"); h_.data_type = "RGBA"; h_.blend_type = "COLOR"; h_.inputs[0].default_value = k; t.links.new(L_[0].from_socket, h_.inputs[6]); h_.inputs[7].default_value = (*c, 1); t.links.new(h_.outputs[2], q.inputs["Base Color"])
        else: q.inputs["Base Color"].default_value = (*c, 1)
def mum():
    k = who("khalti"); recol(k.ob["hood"], (.85, .42, .03)); recol(next(o for n, o in k.ob.items() if "sweater" in n), (.02, .16, .1), 1); return k
def lap(h, seat=.47):
    """her legs under the dress when she sits, in body axes (floor z 0, hips above the seat)"""
    for n in ("skirt", "apron", "belt", "waist"): h.ob[n].hide_render = True
    h.hide("wool_pants"); sm = h.ob["skirt"].data.materials[0]; r = em("lap"); z = seat + .1; B = [((0, .02, z + .13), .135, (0, .03, z + .02), .165, .85), ((-.1, .03, z), .14, (.1, .03, z), .14, 1)]
    for g in (1, -1): B += [((g * .09, 0, z), .125, (g * .12, -.44, z - .02), .095, 1), ((g * .12, -.44, z - .02), .1, (g * .12, -.44, .14), .1, 1)]
    B += [((0, -.1, z - .01), .11, (0, -.42, z - .03), .09, 1), ((0, -.43, z - .1), .1, (0, -.43, .15), .1, 1)]
    o = blob("lapb", B, sm, r, .012, 10); me = o.data
    for v in me.vertices: c = v.co; k = cl((z - .05 - c.z) / .3); v.co = c + v.normal * .012 * k * sin(math.atan2(c.y + .43, c.x) * 12 + c.z * 6)
    return tr(r)
def beard(h, L, col=(.03, .02, .015), w=1.0):
    """from the cheeks to the chin, then hanging L metres"""
    m = rough("beard%.2f" % L, col, .35, 60, .8); my = (h.b["levator05.L"].head_local + h.b["levator05.R"].head_local) / 2; c = V((0, my.y + .02, my.z - .042)); B = []
    for g in (1, -1): B += [((g * .066, c.y + .062, c.z + .05), .012, (g * .05, c.y + .026, c.z + .006), .019, 1), ((g * .05, c.y + .026, c.z + .006), .019, (0, c.y - .002, c.z - .008), .024, 1)]
    if L > .02:
        n = max(2, int(L / .12)); P = [V((.012 * sin(i * 1.3) * min(1, L), c.y - .012 - .075 * min(1, i / max(1, n * .25)) * min(1, L * 2.2), c.z - .01 - L * i / n)) for i in range(n + 1)]; W_ = [w * (.03 + .035 * min(1, L * 1.5) * sin(pi * min(1, (i / n) * .8 + .15))) * (1 if i < n else .35) for i in range(n + 1)]
        B += [(tuple(P[i]), W_[i], tuple(P[i + 1]), W_[i + 1], .5) for i in range(n)]
    o = blob("beard", B, m, None, .006, 3); me = o.data
    for v in me.vertices: q = v.co; v.co = q + v.normal * (.0035 * sin(q.x * 420 + 3 * sin(q.z * 22)) + .002 * sin(q.x * 900 + q.z * 40))
    boneit(h, o, "head"); return o
def fall(L, col, bend=None):
    """the long part of the beard: hangs from the chin in front of the body (origin = chin, faces -Y); bend = how far out before it drops"""
    m = rough("fallm", col, .3, 45, .8); n = 26; B = []; o_ = .13 if bend is None else bend; P = [V((.016 * sin(i * .55) * i / n, -.012 - o_ * min(1, i / 5) ** .8, .012 - L * i / n)) for i in range(n + 1)]; R_ = [.034 + .045 * sin(pi * min(1, (i / n) * .85 + .12)) * (1 - .55 * (i / n) ** 3) for i in range(n + 1)]
    B = [(tuple(P[i]), R_[i], tuple(P[i + 1]), R_[i + 1], .5) for i in range(n)]; o = blob("fall", B, m, None, .008, 3); me = o.data
    for v in me.vertices: q = v.co; w = min(1, max(0, .05 - q.z) / .1); v.co = q + v.normal * w * (.006 * sin(q.x * 260 + 2.5 * sin(q.z * 14)) + .003 * sin(q.x * 700 + q.z * 30))
    return tr(o)
def chin(h):
    q = (h.b["levator05.L"].head_local + h.b["levator05.R"].head_local) / 2; return h.W("head") @ h.b["head"].matrix_local.inverted() @ (q + V((0, .012, -.05)))
WHITE, GREY = (.8, .79, .76), (.3, .29, .28)
def aged(h, c):
    """hair, moustache and eyebrows go grey / white, strands stay visible"""
    print('PARTS', [(n, o.type) for n, o in h.ob.items()], flush=True)
    for n, o in h.ob.items():
        if o.type == "ARMATURE" or not getattr(o.data, "materials", None) or not (any(k in n for k in ("short04", "eyebrow", "mous")) or any(m and "mous" in m.name.lower() for m in o.data.materials) or o.type == "CURVE"): continue
        for i, m in enumerate(o.data.materials):
            m = m.copy(); o.data.materials[i] = m; t = m.node_tree; q = next((x for x in t.nodes if x.type == "BSDF_PRINCIPLED"), None)
            if not q: continue
            L_ = list(q.inputs["Base Color"].links)
            if L_ and "short04" in n:
                b = t.nodes.new("ShaderNodeRGBToBW"); r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(L_[0].from_socket, b.inputs[0]); t.links.new(b.outputs[0], r.inputs[0]); r.color_ramp.elements[0].color = (*[x * .55 for x in c], 1); r.color_ramp.elements[1].position = .12; r.color_ramp.elements[1].color = (*c, 1); t.links.new(r.outputs[0], q.inputs["Base Color"])
            else: [t.links.remove(l) for l in L_]; q.inputs["Base Color"].default_value = (*c, 1)
def specs(h):
    """old man's round glasses, glued to the head"""
    m = pmat("specs", (.05, .03, .02), .3, coat=.6); L = h.b["eye.L"].head_local; R = h.b["eye.R"].head_local; f = min(v.co.y for v in h.ob[h.name].data.vertices if abs(v.co.z - L.z) < .012 and abs(v.co.x - L.x) < .012) - .012; z = L.z - .004
    P = []
    for e in (L, R): P.append(wire([(e.x + .0245 * cos(i * pi / 14), f, z + .0215 * sin(i * pi / 14)) for i in range(29)], .0017, m))
    g = abs(L.x); P.append(wire([(-g + .024, f, z + .003), (0, f - .003, z + .007), (g - .024, f, z + .003)], .0016, m)); P += [wire([(s_ * (g + .0245), f, z + .003), (s_ * .074, f + .02, z + .004), (s_ * .08, L.y + .075, z + .004)], .0014, m) for s_ in (1, -1)]
    for o in P: boneit(h, o, "head")
def chechia(h):
    e = h.b["eye.L"].head_local; hi = max(v.co.z for v in h.ob[h.name].data.vertices); o = lathe("chechia", [(1.03, 0), (1.04, .02), (1.0, .085), (.94, .1), (.5, .106), (.01, .107)], rough("chef", (.42, .01, .013), .08, 90), None, 48); global HATREST; o.scale = (.082, .1, .72); o.location = (0, e.y + .095, hi - .048); o.rotation_euler = (-.12, 0, 0); bpy.context.view_layer.update(); HATREST = o.matrix_world.copy(); boneit(h, o, "head"); return o
def cane():
    r = em("cane"); m = pmat("canew", (.2, .08, .03), .35, coat=.5); wire([(0, 0, -.86), (0, 0, -.03)] + [(0, -.045 + .045 * cos(a), -.03 + .045 * sin(a)) for a in (.5, 1.1, 1.7, 2.3, 2.9, 3.4)], .0105, m, r); ell("cat", (0, 0, -.855), (.014, .014, .02), pmat("rub", (.02, .02, .02), .8), r); return tr(r)
def phone(lit=0):
    r = em("phone"); box("phs", (-.033, -.0058, -.07), (.033, -.0045, .07), pmat("phsc", (.1, .55, .95), .2, emit=1.6 if lit else .5), r, 0); box("ph", (-.037, -.005, -.075), (.037, .005, .075), pmat("phb", (.02, .02, .025), .2, coat=1), r, .006); box("phc", (-.039, .001, -.077), (.039, .0075, .077), pmat("phcase", (.75, .06, .1), .5), r, .007); r.rotation_mode = "QUATERNION"; return tr(r)
def call(h, ph, sd="L"):
    """phone at her ear, for good"""
    g = 1 if sd == "L" else -1; ear = h.H("head") + h.d((g * .088, -.03, .05)); h.arm(sd, ear + h.d((g * .055, -.03, -.1)), pole=h.d((g, -.5, -.9)), f=h.d((-.05 * g, .15, 1)), n=h.d((-g, -.1, 0)), curl=(.35, .45, .5, .55), thumb=.4, local=False)
    z = V(h.d((0, .32, 1))).normalized(); y = V(h.d((g, 0, 0))).normalized(); x = y.cross(z); ph.location = ear + h.d((g * .012, -.03, -.035)); ph.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
def sofa(x=-.35, y=1.2):
    r = em("sofa", (x, y, 0)); f = rough("sofaf", (.36, .05, .06), .12, 14); g = pmat("sofag", (.75, .5, .16), .45); wd = pmat("sofaw", (.16, .065, .025), .35, coat=.4)
    box("s1", (-1.0, -.42, .12), (1.0, .42, .34), f, r, .05); [box("s2", (-.98 + .98 * k, -.45, .32), (-.01 + .98 * k, .3, .48), f, r, .06) for k in (0, 1)]; box("s3", (-1.0, .22, .34), (1.0, .46, .92), f, r, .09)
    for s_ in (1, -1): box("s4", (s_ * 1.05 - .11, -.44, .12), (s_ * 1.05 + .11, .44, .66), f, r, .08); box("s5", (s_ * .95 - .04, -.38, 0), (s_ * .95 + .04, -.3, .13), wd, r)
    for x_, c, a in ((-.72, g, .25), (.76, g, -.3)): o = box("cu", (-.2, -.07, -.2), (.2, .07, .2), c, r, .065); o.location = (x_, .02, .7); o.rotation_euler = (-.25, a, 0)
    return r
def salon():
    skin_world(.15); dining(); sofa(); pic("rugs", "carpet.png", (-1.7, -.9, .012), (1.1, .75, .012), "z", r=.95); area((2.2, -1.8, 2.3), (0, .4, .9), 1.5, 115, (1, .86, .66)); area((-1.6, -2.8, 2.3), (0, .5, 1), 1.4, 65, (.78, .87, 1)); area((.1, .9, 2.8), (.2, 1.6, 1.2), 1.0, 26, (1, .82, .56))
def paper():
    r = em("paper"); box("pp", (-.075, -.001, -.105), (.075, .001, .105), pmat("papw", (.9, .88, .8), .8), r, 0); [box("pl", (-.055, -.0025, .055 - .018 * i), (.055 - .02 * (i % 3), -.001, .059 - .018 * i), pmat("papk", (.1, .1, .14), .8), r, 0) for i in range(6)]; o = lathe("pst", [(.014, 0), (.024, 0), (.024, .001), (.014, .001)], pmat("papr", (.1, .15, .65), .7), r, 40, (.03, -.0015, -.07)); o.rotation_euler = (pi / 2, 0, 0); r.rotation_mode = "QUATERNION"; return tr(r)
def helmet(h):
    m = pmat("helm", (.9, .55, .02), .3, coat=.6); e = h.b["eye.L"].head_local; hi = max(v.co.z for v in h.ob[h.name].data.vertices); o = lathe("helm", [(1.32, -.012), (1.34, -.006), (1.12, .004), (1.1, .05), (.92, .1), (.5, .13), (.01, .138)], m, None, 48); o.scale = (.085, .108, 1); o.location = (0, e.y + .088, hi - .075); boneit(h, o, "head"); return o
def dusty(h, c=(.62, .6, .56), k=.6):
    for n, o in h.ob.items():
        if "shirt" in n or "pants" in n: recol(o, c, k)
def mini(s_):
    h = who("hero"); h.mini = s_; return h
def kid(n, s_, hs):
    """child proportions: small body, big head"""
    h = who(n); h.mini, h.hs = s_, hs; P = h.r.pose.bones; P["head"].scale = (hs / KX, hs / KZ, hs / KX); return h
KX, KZ = 1.12, .72   # wide and short: a child's body
def plain(o, c):
    for i, m in enumerate(o.data.materials):
        m = m.copy(); o.data.materials[i] = m; q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); [m.node_tree.links.remove(l) for l in list(q.inputs["Base Color"].links)]; q.inputs["Base Color"].default_value = (*c, 1)
def childbody(h):
    """straight little smock: no waist, flat front"""
    o = next(o for n, o in h.ob.items() if "sweater" in n); sh = h.b["upperarm01.L"].head_local; M = o.matrix_world; zs = [(M @ v.co).z for v in o.data.vertices]; z0 = min(zs); I = M.inverted(); yc = sh.y + .0
    for v in o.data.vertices:
        c = M @ v.co; k = cl((sh.z - .01 - c.z) / .06) * cl((abs(sh.x) + .015 - abs(c.x)) / .03)
        if k <= 0: continue
        a = math.atan2((c.y - yc) / .115, c.x / .16); u = cl((sh.z - c.z) / max(.01, sh.z - z0)); q = V((cos(a) * (.15 - .02 * u), yc + sin(a) * (.105 - .01 * u), c.z)); v.co = I @ c.lerp(q, k)
    for n in ("apron", "belt"): h.ob[n].hide_render = True
    h.hide("wool_pants")
def sucette(h):
    q = (h.b["levator05.L"].head_local + h.b["levator05.R"].head_local) / 2; y = min(v.co.y for v in h.ob[h.name].data.vertices if abs(v.co.z - q.z) < .008 and abs(v.co.x) < .01) - .003; z = q.z - .003; m = pmat("suc", (.02, .42, .8), .3, coat=.7); w = pmat("sucw", (.95, .75, .1), .3, coat=.7)
    P = [ell("suc1", (0, y, z), (.027, .004, .019), m, None), ell("suc2", (0, y - .007, z), (.011, .006, .011), w, None), wire([(.013 * cos(i * pi / 10), y - .014, z - .012 + .013 * sin(i * pi / 10)) for i in range(21)], .0028, w)]
    for o in P: boneit(h, o, "head")
def kidcall(h, ph, sd="R", u=1):
    """same phone call as grandma, big-head version (before shrink)"""
    g = 1 if sd == "L" else -1; e = (h.at((g * .1, -.4, 1.02))).lerp(h.H("head") + h.d((g * .092 * h.hs, -.03 * h.hs, .05 * h.hs)), u); h.arm(sd, e + h.d((g * .05, -.02, -.1)), pole=h.d((g, -.5, -.9)), f=h.d((-.05 * g, .15, 1)), n=h.d((-g, -.1, 0)), curl=(.35, .45, .5, .55), thumb=.4, local=False)
    z = V(h.d((0, .32, 1))).normalized(); y = V(h.d((g, 0, 0))).normalized(); x = y.cross(z); p = e + h.d((g * .014, -.03, -.03)); c = h.H("head"); b = (c - h.pos) * h.mini; q = (p - c) * h.mini; ph.location = h.pos + V((b.x * KX + q.x * .97, b.y * KX + q.y, b.z * KZ + q.z)); ph.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
def shrink(h):
    """after posing: the whole little man scaled about his feet"""
    h.root0 = Matrix.Translation(h.pos) @ Matrix.Scale(h.mini, 4) @ Matrix.Translation(-h.pos) @ h.root0; h.c = {}
def alley():
    HG = []
    tint(.62); area((0, -2.6, 3.4), (0, .8, 2.3), 1.2, 60, (1, .9, .78)); clouds(); sun(4.2, (.25, -.8, .62)); wl = rough("ww", (.88, .85, .78), .06, 1.2); bl = pmat("blu", (.03, .16, .5), .4, coat=.3); st = pmat("stn", (.74, .62, .42), .8); inw = pmat("inw", (.75, .5, .25), .8)
    box("pav", (-1.2, -7, -.05), (1.2, 9, 0), tiled("pave", "pave.png", .62, .55), bev=0); Y0, Y1, Z0, Z1 = .1, 1.35, 1.95, 3.25
    for g in (1, -1):
        x0, x1 = sorted((g * .8, g * .85)); X = lambda a, b: tuple(sorted((g * a, g * b)))
        for lo, hi in (((-7, 0), (Y0, 5.2)), ((Y1, 0), (9, 5.2)), ((Y0, 0), (Y1, Z0)), ((Y0, Z1), (Y1, 5.2))): box("w", (x0, lo[0], lo[1]), (x1, hi[0], hi[1]), wl, bev=0)
        a_, b_ = X(.73, .87); box("si", (a_, Y0 - .1, Z0 - .07), (b_, Y1 + .1, Z0 + .015), st, bev=.01); box("li", (a_, Y0 - .1, Z1), (b_, Y1 + .1, Z1 + .1), st, bev=.01); a_, b_ = X(.85, 3.2); box("in", (a_, 1.9, 1), (b_, 2.0, 4), inw, bev=0); box("inf", (a_, -1, 1.05), (b_, 2, 1.1), inw, bev=0); a_, b_ = X(3.1, 3.2); box("inb", (a_, -1, 1), (b_, 2, 4), inw, bev=0); a_, b_ = X(.85, 3.2); box("inc", (a_, -1, 3.7), (b_, 2, 3.75), inw, bev=0); area((g * 1.9, .2, 3.3), (g * 1.15, .7, 2.6), .7, 26, (1, .8, .55))
        for y_, s_ in ((Y1, 1),):
            W_ = 1.21 if g == -1 else .6
            h_ = em("hinge", (g * .78, y_ + s_ * .02, 0)); a_, b_ = X(-.03, .015); a_, b_ = sorted((g * -.03, g * .015)); yy = (0, W_); box("shs", (a_, yy[0], Z0 + .03), (b_, yy[1], Z1 - .02), bl, h_); a2, b2 = sorted((g * -.045, g * -.03)); [box("shl", (a2, yy[0] + .06, Z0 + .12 + .115 * q), (b2, yy[1] - .06, Z0 + .18 + .115 * q), pmat("blu2", (.05, .24, .62), .4), h_, .004) for q in range(10)]
            if g == -1: HG.append((tr(h_), s_))
    box("end", (-3, 9, 0), (3, 9.3, 4.2), rough("endw", (.86, .7, .42), .06, 1.5), bev=0); box("dr", (-.45, 8.93, 0), (.45, 9.0, 2.0), bl); palm((.4, 10.5, 0), 6.5, 3, .3)
    wire([(-.8, 2.6, 4.0), (0, 2.6, 3.86), (.8, 2.6, 4.0)], .006, pmat("rope", (.6, .55, .45), .8))
    for i, c in enumerate(((.75, .1, .08), (.9, .88, .82), (.05, .25, .5), (.85, .5, .08))): box("cl", (-.62 + .32 * i, 2.59, 3.42 - .06 * (i % 2)), (-.38 + .32 * i, 2.6, 3.9 - .02 * (i in (1, 2))), pmat("clm%d" % i, c, .85), None, 0)
    return HG
def shush(h, sd="R", u=1, p0=None):
    g = 1 if sd == "L" else -1; m = (h.H("levator05.L") + h.H("levator05.R")) / 2; o = (h.W("head").to_quaternion() @ h.b["head"].matrix_local.to_quaternion().inverted()) @ V((0, -1, 0)); T = m + o * .045 + V((0, 0, -.165)) + h.d((g * .02, 0, 0)); T = T if p0 is None else V(p0).lerp(T, u); h.arm(sd, T, pole=h.d((g, -.2, -.9)), f=(0, 0, 1), n=h.d((-g, .25, 0)), curl=(.02, 1.5, 1.5, 1.5), thumb=.9, local=False)
# ================================================================== the reel
BC2 = None
def when(o, f, on):
    """object appears / disappears at frame f"""
    for ff, v in ((f - 1, on), (f, not on)): o.hide_render = v; o.keyframe_insert("hide_render", frame=ff)
def swap(o, on=None, off=None):
    o.hide_render = on is not None; o.keyframe_insert("hide_render", frame=S0 - 2)
    for f, v in ((on, False), (off, True)):
        if f is not None: o.hide_render = v; o.keyframe_insert("hide_render", frame=f)
    for fc in curves(o): [setattr(q, "interpolation", "CONSTANT") for q in fc.keyframe_points]
def curves(o):
    a = o.animation_data.action
    try: return [c for c in a.fcurves if c.data_path == "hide_render"]
    except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves if c.data_path == "hide_render"]
def gab(t, o=0): return .14 + .42 * abs(sin(t * 9.7 + o)) * (.45 + .55 * abs(sin(t * 3.1 + o * 2)))
# ================================================================== a011h: Hamadi's version (new props, gags, rising tea)
LV = {1: .012, 2: .13, 3: .24, 4: .31}
def w01(*k):
    """time map: new second -> old second"""
    def f(t):
        for (a, x), (b, y) in zip(k, k[1:]):
            if t < b or b == k[-1][0]: return x + (y - x) * (t - a) / (b - a)
    return f
WARP = dict(town=w01((5.1667, 4.2), (7.1, 5.58), (7.4, 5.87), (7.75, 6.12)), bac=w01((9.79, 8.05), (11.5, 9.28), (12.05, 9.83)), h3=w01((16.58, 13.8), (17.2, 14.5), (17.6, 15.4), (17.95, 16.62), (18.3, 16.9), (18.88, 17.5), (19.95, 18.7)),
    wed=w01((19.9, 18.92), (21.4, 20.0), (21.95, 20.5), (22.27, 20.68), (22.97, 21.38)), h4=w01((22.95, 21.42), (23.9, 22.1), (24.72, 22.5), (25.1, 22.9), (26.0, 24.1)), win=w01((26.0, 24.32), (26.35, 24.42), (27.0, 25.0), (27.5, 25.7), (27.8, 26.05), (28.6, 27.0167), (31.5, 29.9167)))
DW = 38   # frames between the new and the old clock in the last shot
def tint(ex):
    skin_world(ex); q = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND"); q.inputs[1].default_value = .75
def teapot():
    r = em("pot"); m = pmat("potm", (.02, .16, .55), .2, coat=1); g = pmat("potg", (.8, .55, .16), .25, metal=1)
    lathe("pb", [(0, -.075), (.055, -.075), (.082, -.03), (.075, .02), (.045, .055), (.03, .06), (0, .06)], m, r, 40); lathe("pl", [(.034, .058), (.03, .074), (.008, .084), (.011, .095), (0, .102)], g, r, 32); wire([(-.075, 0, -.03), (-.115, 0, .0), (-.142, 0, .055)], .011, m, r); wire([(.05, 0, .04), (.11, 0, .05), (.125, 0, .0), (.078, 0, -.045)], .008, g, r); return tr(r)
def tea_m():
    m = pmat("tea", (.36, .1, .008), .06, coat=1); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Alpha"].default_value = .86; return m
def ducky(s=1.0):
    r = em("duck"); y = pmat("dk", (.95, .55, .01), .3, coat=.7, sss=.1); o = pmat("dko", (.9, .16, .01), .35, coat=.5); k = pmat("dkk", (.01, .01, .01), .1, coat=1)
    blob("db", [((0, .03, .045), .062, (0, -.03, .045), .058, .95), ((0, .08, .06), .034, (0, .115, .095), .012, .8), ((0, -.035, .08), .036, (0, -.045, .13), .046, 1)], y, r, .008, 6); [ell("dw", (g * .058, .02, .055), (.014, .042, .026), y, r, (0, 0, g * .15)) for g in (1, -1)]; ell("dbk", (0, -.096, .122), (.022, .024, .008), o, r); [ell("de", (g * .02, -.082, .146), (.0075, .005, .009), k, r) for g in (1, -1)]; r.scale = (s,) * 3; return tr(r)
def slip():
    """a mother's plastic slipper"""
    r = em("slip"); m = pmat("slp", (.85, .03, .2), .35, coat=.6); w = pmat("slw", (.95, .9, .85), .5); blob("so", [((0, -.085, 0), .045, (0, -.02, 0), .043, 1), ((0, -.02, 0), .04, (0, .1, 0), .036, 1)], m, r, .008, 4).scale = (1, 1, .26)
    vs = []; n = 14; [vs.append((.046 * cos(a) * k, y, .052 * sin(a) + .002)) for y, k in ((-.09, .92), (-.02, 1.05)) for a in [pi * i / n for i in range(n + 1)]]; me = bpy.data.meshes.new("st"); me.from_pydata(vs, [], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]); me.materials.append(m); [setattr(p, "use_smooth", True) for p in me.polygons]; q = bpy.data.objects.new("st", me); bpy.context.scene.collection.objects.link(q); q.parent = r; s = q.modifiers.new("s", "SOLIDIFY"); s.thickness = .006; ell("fl", (0, -.055, .058), (.014, .014, .008), w, r); return tr(r)
def nest(h):
    """he waited so long that a bird moved in"""
    e = h.b["eye.L"].head_local; hi = max(v.co.z for v in h.ob[h.name].data.vertices); r = em("nest"); R = random.Random(4); ms = [pmat("stw%d" % i, c, .9) for i, c in enumerate(((.42, .24, .08), (.6, .4, .16), (.25, .13, .05)))]
    for i in range(110):
        a = R.uniform(0, 2 * pi); rr = R.uniform(.075, .112); z = R.uniform(-.02, .035); L_ = R.uniform(.25, .7); wire([((rr + R.uniform(-.008, .012)) * cos(a + L_ * j / 3), (rr + R.uniform(-.008, .012)) * sin(a + L_ * j / 3), z + R.uniform(-.01, .01)) for j in range(4)], .0028, ms[i % 3], r)
    ell("nb", (0, 0, -.005), (.09, .09, .02), ms[2], r); bl = pmat("bird", (.03, .32, .75), .6); wh = pmat("birdw", (.95, .8, .6), .7); k = pmat("bk", (.01, .01, .01), .1, coat=1); b = em("bird", (0, .0, .055), r)
    blob("bb", [((0, .03, 0), .034, (0, -.015, .012), .04, 1), ((0, .05, .0), .016, (0, .115, .03), .009, 1), ((0, -.022, .04), .028, (0, -.028, .062), .033, 1)], bl, b, .007, 5); ell("bw", (0, -.036, .012), (.026, .022, .028), wh, b); ell("bbk", (0, -.068, .062), (.007, .018, .006), pmat("beak", (.95, .45, .02), .4), b); [ell("be", (g * .018, -.052, .073), (.007, .005, .0075), k, b) for g in (1, -1)]
    r.location = (0, e.y + .088, hi + .012); boneit(h, r, "head"); return r, tr(b)
def passport():
    r = em("pas"); box("pc", (-.075, .0, -.105), (.075, .012, .105), pmat("pasg", (.004, .06, .022), .5, coat=.3), r, .004); box("pp", (-.071, .002, -.101), (.077, .010, .101), pmat("pasp", (.9, .87, .78), .8), r, 0); pic("pas", "passport.png", (-.073, -.0008, -.102), (.073, -.0008, .102), "-y", r, .5); r.rotation_mode = "QUATERNION"; return tr(r)
POT = V((-.86, .52, .93))
def flood(st):
    """the tea nobody stops: returns its pose function"""
    tm = tea_m(); lv = LV[st]; wd = pmat("stl", (.2, .085, .03), .35, coat=.4); lathe("stool", [(0, .5), (.17, .5), (.18, .515), (.17, .53), (0, .53)], wd, None, 40, (-.72, .3, 0)); [wire([(-.72 + .06 * cos(a), .3 + .06 * sin(a), .5), (-.72 + .15 * cos(a), .3 + .15 * sin(a), 0)], .012, wd) for a in (.5, 2.6, 4.7)]
    lathe("gls", [(0, .53), (.026, .53), (.034, .62), (.031, .62), (.024, .536), (0, .536)], glass("gl", (.8, .9, .9), .14), loc=(-.72, .3, 0)); lathe("gt", [(0, .536), (.024, .536), (.032, .622), (.02, .628), (0, .63)], tm, loc=(-.72, .3, 0)); po = teapot(); s1 = tr(lathe("sm", [(.0045, 0), (.0055, 1)], tm, None, 12)); SCL.append(s1); s2 = [wire([(-.72 + .034 * cos(a), .3 + .034 * sin(a), .622), (-.72 + .04 * cos(a), .3 + .04 * sin(a), .56), (-.72 + .1 * cos(a), .3 + .1 * sin(a), .533), (-.72 + .184 * cos(a), .3 + .184 * sin(a), .5), (-.72 + .19 * cos(a), .3 + .19 * sin(a), 0)], .007, tm) for a in (3.6, 4.5, 5.6)]
    D = []; W_ = None
    if st == 1: lathe("pud", [(0, .02), (.36, .02), (.42, .0135)], tm, None, 60, (-.66, .1, 0)).scale = (1.15, 1, 1)
    else:
        n, x0, x1, y0, y1 = 90, -2.1, 2.6, -3.55, 1.66; vs = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, .006 * sin(i * .8 + 1.3 * sin(j * .35)) + .005 * sin(j * 1.05 + i * .3)) for i in range(n + 1) for j in range(n + 1)]; fs = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]; me = bpy.data.meshes.new("wat"); me.from_pydata(vs, [], fs); me.materials.append(tm); [setattr(p, "use_smooth", True) for p in me.polygons]; W_ = bpy.data.objects.new("wat", me); bpy.context.scene.collection.objects.link(W_); tr(W_)
        D = [(ducky(1.15), -.15, -.55, 0, .5)] if st == 2 else [(ducky(1.3), -.62, -.55, 0, .5), (ducky(1.1), .92, -.15, 2, -.7), (slip(), -.05, -.75, 1, 2.2)] if st == 3 else [(ducky(1.35), -.5, -.62, 0, .6), (ducky(1.1), -.15, -.95, 2, -.4), (ducky(.9), -.95, -.35, 4, .9)]
    def pose(t, k):
        z = k.pos.z; RZ = Euler((0, -.62, .5)).to_matrix(); p = V((-.72, .3, .98)) - RZ @ V((-.142, 0, .055)); p.z = .98 + .012 * sin(t * 6.3); p.x += .004 * sin(t * 5); h = p + RZ @ V((.125, 0, .0)); k.arm("R", h + V((.02, .085, .03)), pole=(-1, .2, -.3), f=(-.25, -.9, -.2), n=(-.6, .1, -.7), curl=1.15, thumb=.7, local=False)
        po.location = p; po.rotation_euler = (0, -.62, .5); m = po.rotation_euler.to_matrix() @ V((-.142, 0, .055)) + p; s1.location = (m.x, m.y, .625); s1.scale = (1, 1, max(.01, m.z - .625)); s1.rotation_euler = (0, 0, 0)
        if W_: W_.location = (.03 * sin(t * 1.4), .02 * sin(t), lv + .006 * sin(t * 2.6)); W_.scale = (1, 1, 1)
        for o, x, y, q, yw in D: o.location = (x + .05 * sin(t * .9 + q) + .05 * (t % 7) * (1 if q == 0 else -.6), y + .03 * sin(t * .7 + q), lv - (.008 if o.name.startswith("duck") else -.004) + .008 * sin(t * 3 + q)); o.rotation_euler = (.09 * sin(t * 2.7 + q), .1 * sin(t * 2.2 + q), yw + .25 * sin(t * .8 + q))
    pose.mouth = po; return pose
def stool_aim(po): pass
def s_call():
    """khalti rings on HIS phone, mum's hand is faster"""
    salon(); tint(.3); k = mum(); lp = lap(k); ph = phone(1); a = who("hero"); SN = .86
    def pose(t):
        sit(k, -.4, 1.1, .12 + .1 * (1 - ez(t, SN, SN + .3)), .47, lean=-.02, sc=.1); lp.location, lp.rotation_euler = (-.4, 1.1, 0), (0, 0, .12)
        a.root((.42, .66, 0), -.4); a.spine(.05 + .05 * ez(t, SN, SN + .15), .02 * sin(t * 3)); a.stand(.12); sk = .008 * sin(t * 75) * (t < SN) * (1 if t % .45 < .3 else 0)
        see = ez(t, SN + .05, SN + .2); a.arm("R", vm((-.16 + sk, -.36, 1.24), (-.2, -.38, 1.2), see), pole=(-1, .3, -.6), f=vm((.0, -.55, .85), (-.1, -.9, .3), see), n=vm((0, .85, .5), (0, .2, 1), see), curl=mix(.75, .15, see), thumb=.4); a.arm("L", vm((.26, -.03, .96), (.36, -.3, 1.2), see), pole=(1, .4, -.4), f=vm((-.1, -.2, -1), (.5, -.7, .4), see), n=vm((-1, 0, 0), (-.2, .1, 1), see), curl=.25)
        f, n = a.hand("R"); p0 = a.H("wrist.R") + f * .1 + n * .025 if t < SN else V(pose.p0); pose.p0 = tuple(p0); q0 = Quaternion((0, 0, 1), -.35) @ Quaternion((1, 0, 0), -.25)
        a.lookat(vm(p0, k.H("head") + V((.05, 0, .05)), see), .8); a.face(brow=.5 + 1.2 * see, jaw=.12 + .5 * see * (1 - ez(t, 1.5, 1.8)), lid=blink(t, .3) * (1 - see), smile=.7 * (1 - see), frown=.3 * see)
        j = ez(t, SN + .02, SN + .3); k.lookat(vm(p0, (-.5, -3, 1.5), j), .7, roll=.1 * j + .06 * sin(t * 5) * j); call(k, ph, "L"); ep, eq = ph.location.copy(), ph.rotation_quaternion.copy()
        if j < 1:
            g = ez(t, SN - .26, SN); W = k.H("wrist.L"); rest = k.at((.2, -.36, .75 - k.pos.z)); r0 = p0 + V((-.09, -.02, -.03)); T = rest.lerp(r0, g) if t < SN else r0.lerp(W, j); k.arm("L", T, pole=(1, .1, -.8), f=vm((1, -.2, .25), (.1, .1, 1), j), n=vm((.1, .9, .2), (-1, -.1, 0), j), curl=mix(.1, .5, ez(t, SN - .04, SN + .04)), thumb=.4, local=False); ph.location = p0.lerp(ep, j) if t >= SN else p0; q = q0.copy(); q0.dot(eq) < 0 and q.negate(); ph.rotation_quaternion = q.slerp(eq, j)
        c = sin(t * 9) * j; k.arm("R", (-.26 - .05 * c, -.42, .95 + .12 * j + .06 * c - k.pos.z), pole=(-1, .2, -.6), f=(-.3, -.8, .5), n=(.3, -.5, .6), curl=.25); k.face(jaw=.1 + gab(t) * 1.3 * j, brow=.9 + .4 * sin(t * 4) * j, smile=1, lid=blink(t, .7))
        q = ez(t, 0, .8); z = (t - .8) / 1.5 if t > .8 else 0; camera(vm(vm((.08, -1.6, 1.4), (.02, -1.95, 1.35), q), (.0, -1.85, 1.33), z), vm((.08, .7, 1.3), (-.03, .8, 1.14), q), 36, 0, t)
    return pose
def s_wait():
    """he waits with his hand out... the answer comes out of the phone"""
    salon(); tint(.3); k = mum(); lp = lap(k); ph = phone(); a = who("hero"); sl = slip(); SCL.append(sl); HIT = 4.0; st = [tr(ell("star", (0, 9, 0), (.02, .006, .02), pmat("str", (1, .7, .05), .3, emit=2.5), None)) for _ in range(5)]
    def pose(t):
        h = ez(t, HIT, HIT + .06); b = ez(t, HIT + .55, HIT + .95); H_ = h * (1 - b); sit(k, -.4, 1.1, .12, .47, lean=-.06 + .02 * sin(t * 2.1), side=.03 * sin(t * 1.6), sc=.1); lp.location, lp.rotation_euler = (-.4, 1.1, 0), (0, 0, .12); gg = ez(t, HIT + .1, HIT + .3); k.head(.05 + .07 * sin(t * 1.9), -.05 + .05 * sin(t * 2.7) - .1 * gg, .1 + .05 * sin(t * 2.3)); call(k, ph, "L"); s = sin(t * 9); k.arm("R", (-.28 - .05 * s, -.42, 1.03 + .06 * s - k.pos.z), pole=(-1, .2, -.6), f=(-.3, -.8, .5), n=(.3, -.5, .6), curl=.25); k.eyes((-.4, -3, 1.6)); k.face(jaw=gab(t) * 1.2 + .15 * gg, brow=.9 + .4 * sin(t * 4), smile=1, lid=blink(t, .7) + .3 * gg)
        a.root((.44 + .05 * H_, .62, 0), -.5 + .35 * H_); a.spine(.04 - .22 * H_, .02 * sin(t * 3) + .12 * H_); a.stand(.12); tap = .035 * abs(sin(t * 8)) * (1 - h)
        a.arm("R", vm((-.24, -.42, 1.2 + tap), (-.36, -.3, 1.42), H_), pole=(-1, .3, -.6), f=vm((-.45, -.85, .1), (-.4, -.3, .9), H_), n=vm((0, .1, 1), (.2, -1, 0), H_), curl=.12); a.arm("L", vm((.25, -.02, .97), (.4, -.2, 1.35), H_), pole=(1, .5, -.2), f=vm((-.3, -.5, -.6), (.3, -.3, .9), H_), n=vm((-.8, .4, 0), (0, -1, 0), H_), curl=.4)
        lk = ez(t, 2.9, 3.05) * (1 - ez(t, 3.55, 3.65)); T = vm(vm(k.H("head") + V((0, 0, .05)), (.05, -3, 1.45), lk), (.0, -3, 1.5), b); a.lookat(T, .8); H_ > .01 and a.rot("head", Quaternion((0, 0, 1), .85 * H_) @ Quaternion((0, 1, 0), .25 * H_)); a.face(brow=.7 + .5 * lk + .6 * b, smile=.8 * (1 - h), lid=max(blink(t, .3) * (1 - h), .95 * h * (1 - b)), jaw=.55 * H_ + .12 * b, frown=.6 * b)
        w = ph.location + V((.03, -.03, .02)); f = a.H("head") + V((-.09, -.07, .07)); u = cl((t - 3.72) / (HIT - 3.72)); v = t - HIT
        if t < 3.72: sl.location = (0, 9, 0); sl.scale = (.01,) * 3
        elif v < 0: sl.location = w.lerp(f, u ** 1.3) + V((0, -.16 * sin(u * pi), .1 * sin(u * pi))); sl.scale = (.2 + 1.35 * min(1, u * 1.6),) * 3; sl.rotation_euler = (1.2 + 9 * (1 - u), .3, 1.3 * u)
        elif v < .07: sl.location = f; sl.rotation_euler = (1.2, .3, 1.3); sl.scale = (1.75, 1.55, 1.1)
        else: v -= .07; sl.location = V((f.x - .25 * v, f.y - .8 * v, max(.03, f.z + 1.1 * v - 4.9 * v * v))); sl.scale = (1.55,) * 3; q_ = min(v, .72); sl.rotation_euler = (1.2 - 1.2 * q_ / .72 + 6.28 * q_ / .72, .3 - .3 * q_ / .72, 1.3)
        c = a.H("head") + V((0, 0, .2))
        for i, o in enumerate(st): an = t * 6 + i * 1.257; o.location = c + V((.19 * cos(an), .19 * sin(an), .02 * sin(an * 2))) if t > HIT + .1 else (0, 9, 0); o.rotation_euler = (0, t * 5 + i, 0)
        q = ez(t, 2.33, 3.6); p = ez(t, HIT - .02, HIT + .12); kk = quake(t, HIT, .03); camera(vm(vm((.0, -1.85, 1.35), (.05, -1.6, 1.35), q), (.22, -1.45, 1.42), p) + V((0, 0, kk)), vm(vm((.0, .8, 1.16), (.06, .8, 1.2), q), (.2, .7, 1.3), p), 36, 0, t)
    return pose
def tower(i, m):
    """one storey, origin at its floor"""
    r = em("fl%d" % i); W, wd, tr_, bl, dk = m; h = 1.25; box("bw", (-1.0, -.7, 0), (1.0, .9, h), W[i], r, .01); box("sl", (-1.12, -.85, h), (1.12, 1.0, h + .12), tr_, r, .01)
    if i == 0: box("dr", (-.28, -.74, 0), (.28, -.68, .95), bl, r, .01); box("df", (-.36, -.72, 0), (.36, -.69, 1.03), tr_, r, .01); [ell("kn", (.18, -.75, .5), (.02, .02, .02), pmat("knb", (.8, .55, .16), .3, metal=1), r)]
    for g in (1, -1): x = g * .66; box("wn", (x - .19, -.73, .42), (x + .19, -.68, .95), bl, r, .01); [box("ws", (x - .16, -.745, .47 + .075 * q), (x + .16, -.725, .51 + .075 * q), tr_ if 0 else dk, r, .003) for q in range(6)]; box("wsl", (x - .25, -.8, .36), (x + .25, -.68, .41), tr_, r, .005)
    if i: box("bal", (-.32, -1.02, .06), (.32, -.7, .12), tr_, r, .01); [wire([(-.3 + .1 * q, -1.0, .1), (-.3 + .1 * q, -1.0, .45)], .008, dk, r) for q in range(7)]; wire([(-.32, -1.0, .45), (.32, -1.0, .45)], .012, dk, r); box("bd", (-.24, -.73, .12), (.24, -.68, 1.0), bl, r, .01)
    SCL.append(r); return tr(r)
def s_build():
    """from the foundations to the roof: the house grows under his feet"""
    tint(.35); clouds(); sun(4.2, (.5, -.8, .7)); box("g", (-14, -12, -.1), (14, 24, 0), rough("sand", (.72, .5, .28), .2, 2.5), bev=0); wl = rough("ww", (.88, .85, .78), .06, 1.2); bl = pmat("blu", (.03, .2, .6), .4, coat=.3); dk = pmat("blu2", (.06, .3, .75), .4); tr_ = pmat("trm", (.93, .9, .84), .7)
    for x0, y, x1, h in ((-6.5, 9, -3, 3.2), (3.2, 10, 7, 4.4), (-2.2, 14, 2.4, 2.6)): box("h", (x0, y, 0), (x1, y + 3, h), wl, bev=0); [box("hw", (x0 + .5 + 1.2 * q, y - .04, h * .4), (x0 + 1.2 + 1.2 * q, y + .02, h * .4 + .9), bl) for q in range(2)]
    palm((2.7, 5.5, 0), 5.2, 3, .4); palm((-3.1, 6.5, 0), 6.4, 5, -.4); area((-2.4, -4.4, 3.2), (0, .3, 2.2), 2.4, 240, (1, .92, .8)); br = rough("brq", (.7, .2, .06), .18, 7, .8)
    F = [tower(i, ([wl, rough("wy", (.95, .6, .2), .06, 1.2), rough("wp", (.85, .4, .32), .06, 1.2)], None, tr_, bl, dk)) for i in range(3)]; T = (15.62, 15.9, 16.14); a = who("hero"); helmet(a); dusty(a, k=.35)
    rf = em("roof"); [wire([(x, y, 0), (x + .02, y, .5)], .012, pmat("rb", (.25, .09, .04), .7, metal=.4), rf) for x in (-.92, .92) for y in (-.6, .8)]; SCL.append(tr(rf)); B = []; R = random.Random(8)
    for i in range(34): o = em("br"); box("bq", (-.13, -.07, -.05), (.13, .07, .05), br, o, .006); B.append((tr(o), T[i % 3] + R.uniform(-.02, .03), R.uniform(0, 2 * pi), R.uniform(1.2, 2.6), R.uniform(1, 3.2), R.uniform(3, 9)))
    pile = [box("pq", (-1.5 + .28 * (i % 3), -1.1 + .16 * (i // 9), .1 * (i // 3 % 3)), (-1.24 + .28 * (i % 3), -.96 + .16 * (i // 9), .1 * (i // 3 % 3) + .095), br, None, .006) for i in range(18)]; tw = em("trow"); wire([(0, 0, 0), (0, 0, .11)], .012, pmat("thd", (.4, .18, .05), .5), tw); box("tb", (-.05, -.003, -.17), (.05, .003, -.02), pmat("tst", (.7, .7, .72), .25, metal=1), tw, .002); tw.rotation_mode = "QUATERNION"; tr(tw)
    def pose(t):
        z = 0; last = 0
        for i, o in enumerate(F):
            u = bk(t, T[i], T[i] + .16, 2.4) if t > T[i] else 0; o.location = (0, .5, z); o.scale = (1 + .12 * (1 - u) * (u > 0), 1 + .12 * (1 - u) * (u > 0), max(.001, u)) if u > 0 else (.001,) * 3; z += 1.37 * u; last = T[i] if t > T[i] else last
        rf.location = (0, .5, z); rf.scale = (1, 1, max(.001, bk(t, 16.3, 16.42, 2.5) if t > 16.3 else .001)); J = .16 * sin(cl((t - last) / .26) * pi) if last else 0; e = ez(t, 16.2, 16.34); b = abs(sin(t * 11)) * (1 - e); q = 1 - ez(t, 14.95, 15.2)
        a.root((-.75 * q, mix(-.3, .1, 1 - q) if q < 1 else -.3, z + J), .25 * sin(t * 9) * (1 - e) - .4 * q); a.spine(.3 * (1 - e), .06 * sin(t * 11) * (1 - e)); a.stand(.15) if q in (0, 1) else a.walk(q * 1.5, .3, .1); a.pos.z != 0 and [a.leg(sd, (g * .15, -.02 - .1 * J, -.0), toe=g * .18) for sd, g in (("L", 1), ("R", -1))]
        a.arm("R", vm((-.24, -.42, .95 + .32 * b), (-.42, -.1, 1.75), e), pole=(-1, .3, -.4), f=vm((.3, -.8, .1), (-.2, 0, 1), e), n=vm((.7, 0, -.4), (.2, -1, 0), e), curl=1.1, thumb=.7); a.arm("L", vm((.26, -.4, 1.02 + .2 * (1 - b)), (.42, -.1, 1.75), e), pole=(1, .3, -.4), f=vm((-.3, -.8, .1), (.2, 0, 1), e), n=vm((-.7, 0, -.4), (-.2, -1, 0), e), curl=mix(.4, 1.3, e)); hold(a, "R", tw, 0, .075, .03, a.d(vm((.2, .8, .7), (0, .2, 1), e)))
        a.lookat(vm((0, -1.6, z + .8), (0, -5, z + 1.5), e), .6); a.face(brow=1.0 + .6 * e, smile=.3 + e, jaw=.1 + .45 * e, lid=blink(t, .4) * (1 - e))
        for o, b0, an, v, up, sp in B: s = t - b0; o.location = (v * cos(an) * s + .8 * cos(an), .2 + v * sin(an) * s - .5, max(-.3, z * .3 + .3 + up * s - 4.9 * s * s)) if 0 < s < 1 else (0, 30, -3); o.rotation_euler = (sp * s, .7 * sp * s, an)
        kk = sum(quake(t, x + .1, .035) for x in T); q = ez(t, 15.55, 16.35); camera(vm((.1, -4.1, 1.35), (.7, -8.4, 2.6), q) + V((0, 0, kk)), vm((-.05, 0, 1.0), (0, .2, 2.95), q), mix(38, 37, q), 0, t)
    return pose
def mumpose(k, lp, ph, t, waves=(), hush=()):
    """on the phone, for ever: she never looks at him, one hand sends him away"""
    sit(k, -.4, 1.1, .12, .47, lean=-.06 + .02 * sin(t * 2.1), side=.03 * sin(t * 1.6), sc=.1); lp.location, lp.rotation_euler = (-.4, 1.1, 0), (0, 0, .12); call(k, ph, "L")
    w = max([ez(t, a, a + .16) * (1 - ez(t, b, b + .22)) for a, b in waves] + [0]); s = sin(t * 17) * w; z0 = k.pos.z; g = sin(t * 4.3); rest = V((.2 + .05 * g, -.42 - .03 * sin(t * 3.7), .92 + .05 * abs(sin(t * 5.1)) - z0)); out = V((.4 + .04 * s, -.68, 1.17 + .03 * s - z0))
    getattr(k, "tea", None) and k.tea(t, k)
    k.head(-.08 + .09 * sin(t * 1.9), -.03 + .06 * sin(t * 2.7), .1 + .07 * sin(t * 2.3)); k.eyes((-.4, -3, 1.6)); k.face(jaw=gab(t) * 1.25, brow=.9 + .4 * sin(t * 2.2), smile=.9, lid=blink(t, .7))
def stroll(h, t, t0, t1, p0, p1, yaw=-.12, st=.42, hold_=()):
    """walks in from p0 to p1, then turns to the camera"""
    p0, p1 = V(p0), V(p1); d = p1 - p0; L = d.length; u = cl((t - t0) / (t1 - t0)); u = u if u < .7 else .7 + .3 * (1 - (1 - (u - .7) / .3) ** 1.6) if u < 1 else 1; hd = math.atan2(d.x, -d.y); e = ez(t, t1 - .14, t1 + .1); on = t < t1 - .02
    h.root(p0 + d * u + V((0, 0, .015 * abs(sin(u * L / (4 * st) * 2 * pi)) if on else 0)), mix(hd, yaw, e)); ph = u * L / (4 * st) + .25
    if on: h.spine(.1); h.walk(ph, st * .9, .13); s = sin(ph * 2 * pi); [sd in hold_ or h.arm(sd, (g * .25, -.05 - g * .26 * s, 1.0 + .04 * abs(s)), pole=(g * .4, 1, -.2), f=(0, -.5, -.8), n=(-g, 0, 0), curl=.7) for sd, g in (("L", 1), ("R", -1))]
    else: h.stand(.1)
    return on
def slump(h, t, a, b=None):
    """his shoulders fall"""
    return ez(t, a, a + .25) * (1 - (ez(t, b, b + .2) if b else 0))
def board(h):
    """graduation cap, glued to the head; returned object can be popped by scale"""
    e = h.b["eye.L"].head_local; hi = max(v.co.z for v in h.ob[h.name].data.vertices); r = em("board"); m = pmat("brd", (.015, .015, .022), .6); lathe("bcap", [(.98, -.01), (1.0, .05), (.9, .07), (0, .07)], m, r).scale = (.08, .1, 1); box("bsq", (-.135, -.135, .066), (.135, .135, .076), m, r, .003)
    y = pmat("tas", (.85, .55, .06), .5); ell("btn", (0, 0, .08), (.012, .012, .008), y, r); wire([(0, 0, .08), (.07, -.07, .082), (.13, -.13, .075), (.137, -.139, .02), (.137, -.139, -.04)], .004, y, r); lathe("tsl", [(.004, 0), (.013, -.06), (0, -.06)], y, r, 12, (.137, -.139, -.035)); r.location = (0, e.y + .088, hi - .05); r.rotation_euler = (-.1, 0, .25); boneit(h, r, "head"); return r
def scroll():
    r = em("scroll"); o = lathe("sc1", [(0, -.13), (.021, -.13), (.021, .13), (.015, .13), (.015, .1), (0, .1)], pmat("papw", (.9, .86, .74), .8), r); lathe("sc2", [(.0225, -.013), (.0225, .013)], pmat("ribn", (.75, .02, .04), .4), r); [ell("sb", (s * .02, -.024, 0), (.018, .006, .011), pmat("ribn", (.75, .02, .04), .4), r, (0, s * .3, 0)) for s in (1, -1)]; r.rotation_mode = "QUATERNION"; return tr(r)
def grip(h, sd, o, axis, fwd=.08, out=.03, sl=0): hold(h, sd, o, 0, fwd, out, axis); o.location = o.location + V(axis).normalized() * sl
def glasshero(st):
    a = who("hero"); st > 2 and aged(a, GREY if st == 3 else WHITE); st > 1 and specs(a); return a
def s_town():
    tint(.45); pl = rough("plb", (.72, .76, .72), .07, 1.5); wd = pmat("wood", (.2, .085, .03), .35, coat=.4); box("fl", (-3, -4, -.05), (3, 1.4, 0), checker("chk", (.62, .6, .54), (.4, .42, .4), .5), bev=0); box("wb", (-3, 1.3, 0), (3, 1.4, 3.3), pl, bev=0); box("wbt", (-3, 1.28, 0), (3, 1.3, 1.05), pmat("dado", (.06, .2, .3), .45), bev=0); box("ce", (-3, -4, 3.2), (3, 1.4, 3.25), pl, bev=0)
    pic("sg", "jawez.png", (-1.15, 1.26, 2.32), (.55, 1.26, 2.74), "-y"); box("nb", (.7, 1.22, 2.34), (1.24, 1.3, 2.64), pmat("nbk", (.02, .02, .025), .4)); pic("nu", "num.png", (.73, 1.215, 2.37), (1.21, 1.215, 2.61), "-y")
    box("ct", (.2, -.5, 0), (.62, 1.28, 1.0), wd); box("ctt", (.15, -.55, 1.0), (.67, 1.28, 1.04), pmat("ctop", (.75, .72, .64), .25, coat=.6)); rd = random.Random(2)
    for s_ in range(3): [box("pl_", (.3 + rd.uniform(-.02, .02), .25 + .33 * s_ + rd.uniform(-.02, .02), 1.04 + .012 * i), (.52 + rd.uniform(-.02, .02), .5 + .33 * s_ + rd.uniform(-.02, .02), 1.05 + .012 * i), pmat("ppr%d" % (i % 3), ((.88, .85, .76), (.8, .72, .5), (.7, .8, .85))[i % 3], .8), None, .002) for i in range((14, 26, 19)[s_])]
    ck = em("ck", (-1.45, 1.27, 2.5)); o = lathe("ck", [(0, 0), (.2, 0), (.2, .04), (.18, .045), (.175, .03), (0, .03)], pmat("ckc", (.86, .84, .76), .4), ck); o.rotation_euler = (pi / 2, 0, 0); hm, hh = em("hm", (-1.45, 1.225, 2.5)), em("hh", (-1.45, 1.225, 2.5)); box("a", (-.006, -.002, 0), (.006, .002, .145), pmat("ckb", (.02, .02, .02), .4), hm, 0); box("a", (-.008, -.002, 0), (.008, .002, .095), pmat("ckb", (.02, .02, .02), .4), hh, 0); tr(hm, hh)
    area((0, -2.6, 3.0), (0, .2, 1.1), 1.8, 150, (.95, .97, 1)); area((-2.4, -1.5, 2.6), (0, .2, 1.1), 1.2, 60, (1, .85, .65))
    a, c, u, g = who("hero"), who("cousin"), who("uncle"), who("grandma"); pa = passport(); ns, bi = nest(a); n0 = ns.scale.copy(); SCL.append(ns); st_ = em("stamp"); lathe("s1", [(0, 0), (.032, 0), (.032, .018), (.012, .03), (.012, .06), (.02, .08), (.012, .1), (0, .102)], wd, st_); tr(st_)
    def pose(t):
        hm.rotation_euler = (0, t * 48, 0); hh.rotation_euler = (0, t * 4, 0); T = 5.58; ns.scale = n0 * max(.001, bk(t, 5.2, 5.32, 2.6) if t > 5.2 else 0); bi.location = (0, 0, .055 + .02 * abs(sin(t * 9))); bi.rotation_euler = (0, 0, .5 * sin(t * 6)); tk = ez(t, 5.72, 5.95)
        a.root((-.2, .05, 0), pi / 2 - .25); a.spine(.1 * (1 - tk), .03 * sin(t * 3)); a.stand(.1); im = 1 - ez(t, 5.4, 5.6)
        a.arm("R", vm((-.12, -.42, 1.09 + .012 * abs(sin(t * 20)) * im), (-.2, -.34, 1.38), tk), pole=(-1, .2, -.5), f=vm((.1, -1, -.05), (.1, -.4, .9), tk), n=vm((0, 0, -1), (.5, .5, 0), tk), curl=.3); a.arm("L", (.2, -.4, 1.1), pole=(1, .2, -.5), f=(-.1, -1, -.05), n=(0, 0, -1), curl=.2)
        a.lookat(vm(c.H("head") if t > 4.17 and c.c else (.8, .1, 1.6), (.1, -3, 1.5), tk), .8); a.face(brow=.4 + tk, frown=.8 * (1 - tk), lid=.4 * (1 - tk) + blink(t, .2), smile=1.2 * tk, jaw=.3 * tk)
        d = kf(t, [(5.3, 0), (T - .1, 1), (T, -.0), (5.75, .15)]) ; c.root((.98, .1, 0), -pi / 2 + .25); c.spine(.12); c.stand(.12); H = V((.42, -.12, 1.06 + .34 * d)); c.arm("R", H + V((.02, .0, .1)), pole=c.d((-1, .4, .2)), f=(-.6, -.2, -.5), n=(-.3, 0, -.8), curl=1.1, thumb=.7, local=False); st_.location = H; c.arm("L", (.22, -.34, 1.1), pole=(1, .3, -.4), f=(-.5, -1, 0), n=(0, 0, -1), curl=.25); c.lookat((.42, -.1, 1.0), .6); c.face(lid=.45, frown=.4)
        f, n = a.hand("R"); pg = a.H("wrist.R") + f * .12 + n * .02; pa.location = vm((.42, -.12, 1.046), pg, tk); pa.rotation_quaternion = Quaternion((1, 0, 0), -pi / 2 * (1 - tk)) @ Quaternion((0, 0, 1), .0)
        for h, x, y, o in ((u, -.85, .3, 0), (g, -1.42, .15, 2)): h.root((x, y, 0), pi / 2 - .5); h.spine(.06, .06 * sin(t * 2.6 + o)); h.stand(.11); idle(h, t, o); h.lookat((.9, -.6, 1.4), .6, roll=.1 * sin(t * 2 + o)); h.face(lid=.55, frown=.4)
        q = (t - 4.17) / 2; camera(vm((-.1, -3.3, 1.5), (.2, -2.95, 1.5), q), vm((-.1, .1, 1.36), (.24, .1, 1.36), q), 32, 0, t)
    return pose
def back(st, t0, t1, slumpat, waves, prop=None, ST=1):
    """he walks back into the same living room, she has not moved"""
    salon(); tint(.3); k = mum(); lp = lap(k); ph = phone(); a = glasshero(st); X = prop and prop(a); k.tea = flood(ST)
    def pose(t, end=None):
        mumpose(k, lp, ph, t, waves); on = stroll(a, t, t0, t1, (1.55, .5, 0), (.44, .62, 0)); s = slump(a, t, slumpat)
        if not on: a.spine(.0 + .2 * s, .03 * s); a.stand(.1); idle(a, t)
        a.lookat(k.H("head") + V((.05, -.1, .06)) if on else vm(k.H("head") + V((.35, -.75, .1)), (.05, -3, 1.35), s), .7); a.face(brow=1.3 - 1.6 * s, frown=.9 * s, lid=.4 * s + blink(t, .1), smile=.9 * (1 - s), jaw=.12 * (1 - s)); s > .6 and a.eyes((.05, -3, 1.4))
        return on, s
    return pose, a, k, X
def homecam(t, a, b, z=.35): q = (t - a) / (b - a); camera((-.04, -2.75 + z * q, 1.27), (-.09, .5, 1.02), 36, 0, t)
def s_h1():
    P, a, k, (pa, (ns, bi)) = back(1, 7.75, 8.42, 8.8, [], lambda a: (passport(), nest(a)))
    def pose(t):
        on, s = P(t); a.arm("L", vm((.2, -.42, 1.36), (.2, -.3, 1.02), s), pole=(1, .2, -.6), f=(-.3, -.4, .85), n=(-.4, .9, 0), curl=.5); f, n = a.hand("L"); pa.location = a.H("wrist.L") + f * .13 + n * .02; pa.rotation_quaternion = Quaternion((0, 0, 1), a.yaw * .5) @ Quaternion((1, 0, 0), .5 * s); bi.location = (0, 0, .055 + .012 * abs(sin(t * 7))); bi.rotation_euler = (0, 0, .6 * sin(t * 4)); homecam(t, 7.75, 9.8)
    return pose
def s_h2():
    P, a, k, X = back(1, 12.04, 12.7, 13.15, [], lambda a: (scroll(), board(a), specs(a)), 2)
    def pose(t):
        on, s = P(t); a.arm("L", vm((.26, -.3, 1.62), (.22, -.28, .98), s), pole=(1, .3, -.5), f=(-.1, -.5, .8), n=(-.6, -.5, .1), curl=1.1, thumb=.7); grip(a, "L", X[0], a.d((.8, -.1, .35))); homecam(t, 12.04, 14.25)
    return pose
def books():
    """desk piles that grow one book at a time"""
    R = random.Random(6); B = []; C = ((.5, .06, .05), (.05, .2, .42), (.08, .3, .16), (.7, .42, .06), (.3, .1, .3), (.8, .76, .66)); z = {-1: .76, 1: .76}
    for i in range(22):
        s = -1 if i % 2 else 1; h = R.uniform(.035, .06); o = em("bk", (s * .52 + R.uniform(-.03, .03), -.02 + R.uniform(-.02, .02), z[s])); box("b1", (-.13, -.095, .003), (.13, .095, h - .003), pmat("pgs", (.86, .82, .7), .9), o, 0); m = pmat("bc%d" % (i % 6), C[i % 6], .5, coat=.2); box("b2", (-.137, -.1, 0), (.137, .1, .005), m, o, .001); box("b3", (-.137, -.1, h - .005), (.137, .1, h), m, o, .001); box("b4", (-.137, -.103, 0), (.137, -.095, h), m, o, .002); o.rotation_euler = (0, 0, R.uniform(-.2, .2)); z[s] += h; B.append((o, o.location.copy(), 8.1 + i * .052)); tr(o)
    return B
def s_bac():
    tint(.2); pl = rough("plaster", (.3, .42, .62), .1, 1.6); wd = pmat("wood", (.2, .085, .03), .35, coat=.4); box("fl", (-2.5, -4, -.05), (2.5, 1.4, 0), wd, bev=0); box("wb", (-2.5, 1.2, 0), (2.5, 1.3, 3), pl, bev=0); box("dk", (-.8, -.3, .72), (.8, .3, .76), wd); box("dkf", (-.78, -.26, 0), (.78, -.23, .72), pmat("wood2", (.28, .13, .05), .35, coat=.4)); box("wn", (-.95, 1.17, 1.5), (-.25, 1.2, 2.35), pmat("wnf", (.85, .8, .7), .5)); box("wg", (-.9, 1.16, 1.55), (-.3, 1.175, 2.3), pmat("ngt", (.01, .02, .08), .2), bev=0); ell("mo", (-.48, 1.15, 2.1), (.06, .008, .06), pmat("moon", (1, .95, .8), emit=3), None)
    ck = em("ck", (.45, 1.18, 2.05)); o = lathe("ck", [(0, 0), (.17, 0), (.17, .04), (.15, .045), (.148, .03), (0, .03)], pmat("ckc", (.86, .84, .76), .4), ck); o.rotation_euler = (pi / 2, 0, 0); hm, hh = em("hm", (.45, 1.135, 2.05)), em("hh", (.45, 1.135, 2.05)); box("a", (-.005, -.002, 0), (.005, .002, .12), pmat("ckb", (.02, .02, .02), .4), hm, 0); box("a", (-.007, -.002, 0), (.007, .002, .08), pmat("ckb", (.02, .02, .02), .4), hh, 0); tr(hm, hh)
    area((.45, -.9, 1.9), (0, .3, 1.1), .5, 34, (1, .75, .42)); area((-1.8, -2.4, 2.4), (0, .3, 1), 1.4, 45, (.5, .65, 1)); area((1.6, .8, 2.6), (0, .4, 1.3), .7, 30, (.6, .7, 1))
    a = who("hero"); specs(a); bd = board(a); bs = bd.scale.copy(); SCL.append(bd); B = books(); sc = scroll(); pn = em("pen"); wire([(0, 0, 0), (0, 0, .15)], .0045, pmat("pnm", (.05, .12, .6), .3, coat=.5), pn); pn.rotation_mode = "QUATERNION"; tr(pn); box("cop", (-.17, -.22, .76), (.17, .0, .768), pmat("cop", (.92, .9, .84), .8), None, .002); O = confetti(90, (-1.1, 1.1), (-.9, .8), 3); tr(*O)
    def pose(t):
        J = ez(t, 9.28, 9.45); hp = .1 * sin(cl((t - 9.3) / .4) * pi) + .05 * sin(cl((t - 9.7) / .25) * pi); hm.rotation_euler = (0, t * 26, 0); hh.rotation_euler = (0, t * 26 / 12, 0)
        for o, p, b in B: o.location = p + V((0, 0, .9 * (1 - cl((t - b) / .12)) ** 1.5 if t < b + .12 else 0)) if t > b else V((p.x, 3, 6))
        a.root((0, .36, mix(.55 - a.hipz, 0, J) + hp), 0); a.spine(.42 * (1 - J) - .06 * J, .03 * sin(t * 6) * (1 - J)); [a.leg(sd, (g * .12, -.2 * (1 - J), -a.pos.z + hp), toe=g * .15) for sd, g in (("L", 1), ("R", -1))]; z = -a.pos.z
        w = V((.02 * sin(t * 38), .012 * sin(t * 23), 0)); a.arm("R", (V((-.08 + .12 * ((t * 1.7) % 1), -.47, .82 + z)) + w).lerp(V((-.36, -.12, 1.72)), J), pole=(-1, .4, -.3), f=vm((.3, -.8, -.4), (-.1, -.1, 1), J), n=vm((.6, 0, -.7), (.2, -1, 0), J), curl=mix(.9, 1.2, J), thumb=.7); a.arm("L", V((.2, -.4, .83 + z)).lerp(V((.36, -.12, 1.76)), J), pole=(1, .4, -.3), f=vm((-.5, -.8, -.1), (.1, -.1, 1), J), n=vm((0, 0, -1), (-.2, -1, 0), J), curl=mix(.2, 1.1, J), thumb=.6)
        a.lookat(vm((0, -.1, .78), (0, -3, 1.65), J), .75); a.face(frown=1 - J, brow=1.4 * J, smile=1.0 * J, jaw=.55 * J, lid=.15 * (1 - J))
        f, n = a.hand("R"); pp = a.H("wrist.R") + f * .1 + n * .02; pn.location = pp - V((0, 0, .05)) if J < .5 else (0, 3, 6); pn.rotation_quaternion = Quaternion((1, .3, 0), .5); grip(a, "L", sc, (.9, 0, .3)) if J > .3 else setattr(sc, "location", (0, 3, 6.5))
        q = bk(t, 9.42, 9.62, 2.5) if t > 9.42 else .001; bd.scale = bs * max(.001, q); confetti_pose(O, t, 9.3 - .0); t < 9.36 and [setattr(o, "location", (o.location.x, 3, 6)) for o in O]
        q = ez(t, 8.0, 9.25); camera(vm(vm((.35, -2.2, 1.5), (.2, -1.75, 1.4), q), (.0, -2.45, 1.5), J), vm((0, .1, 1.08), (0, .2, 1.36), J), 40, 0, t)
    return pose
def s_h3():
    P, a, k, X = back(3, 13.8, 14.5, 17.62, [(17.75, 18.8)], lambda a: (helmet(a), dusty(a, k=.35)), 3)
    dust = [tr(grains([(random.Random(i * 99 + j).gauss(0, .035), random.Random(i * 77 + j).gauss(0, .035), random.Random(i * 55 + j).gauss(0, .05)) for j in range(160)], .0028, pmat("dst", (.7, .68, .62), .9))) for i in range(6)]
    def pose(t):
        on, s = P(t); hope = ez(t, 15.5, 15.8) * (1 - ez(t, 17.55, 17.72)); up = ez(t, 16.6, 16.85) * (1 - ez(t, 17.55, 17.72)); at = V(a.pos)
        if not on:
            [a.arm(sd, vm(vm((g * .25, -.04, .95), (g * .2, -.36, 1.25), hope), (g * .34, -.16, 1.75), up), pole=(g, .4, -.4), f=vm((0, -.3, -.9), (-g * .2, -.4, .9), max(hope, .01)), n=(-g * .7, -.4 * up, .2), curl=.3 + .9 * up) for sd, g in (("L", 1), ("R", -1))]; a.root0 = Matrix.Translation(V((0, 0, .05 * abs(sin((t - 16.6) * 8)) * up))) @ a.root0; a.c = {}
        a.lookat(vm(k.H("head") + V((.3, -1.0, .42)), (.05, -3, 1.35), s), .7); a.face(brow=.3 + 1.2 * hope - .3 * s, frown=.9 * s, lid=.35 * s + blink(t, .1), smile=1.1 * hope, jaw=.4 * up + .1 * hope); s > .6 and a.eyes((.05, -3, 1.4))
        for i, o in enumerate(dust): u = (t - 14.05 - .13 * i); o.location = V((1.0 - .13 * i, .5, 1.25 + .1 * (i % 3) - .5 * u * u - .25 * u)) if 0 < u < 1.4 else (0, 5, -3); o.rotation_euler = (u, 2 * u, 0)
        q = ez(t, 15.2, 15.6) * (1 - ez(t, 17.5, 17.62)); q2 = (t - 13.8) / 5; b = vm((.02, -2.6, 1.25), (.02, -2.3, 1.25), q2); camera(vm(b, (.03, -1.65, 1.3), q), vm((0, .5, 1.02), (-.05, .8, 1.2), q), 38, 0, t)
    return pose
def kids():
    K = [kid("hero", .6, 1.6), kid("khalti", .55, 1.6), kid("hero", .4, 1.95)]; recol(K[1].ob["hood"], (.9, .12, .35)); childbody(K[1]); plain(next(o for n, o in K[1].ob.items() if "sweater" in n), (.75, .16, .28)); plain(next(o for n, o in K[0].ob.items() if "shirt" in n), (.03, .28, .6)); plain(next(o for n, o in K[2].ob.items() if "shirt" in n), (.9, .55, .04)); chechia(K[2]); sucette(K[2]); return K
def s_wed():
    tint(.6); yard(); area((2.4, -2.4, 3.0), (.6, 1.6, 1.1), 1.6, 170, (1, .8, .55)); area((-2.2, -1.6, 2.8), (.6, 1.6, 1), 1.6, 80, (.6, .7, 1)); area((1.0, 1.9, 3.3), (.75, 1.8, 1), 1.0, 40, (1, .8, .55))
    a, w = who("hero"), who("bride"); aged(a, GREY); specs(a); K = kids(); O = confetti(120, (-.9, 2.4), (-.4, 2.4), 5); tr(*O); mb = pmat("bow", (.02, .02, .03), .4, coat=.4); nk = a.b["neck01"].head_local; fy = min(v.co.y for n_, o_ in a.ob.items() if 'shirt' in n_ for v in o_.data.vertices if abs(v.co.z - nk.z + .055) < .04 and abs(v.co.x) < .04) + .018; r = em("bow"); [ell("bw", (s_ * .04, fy - .03, nk.z - .055), (.038, .012, .022), mb, r, (0, s_ * .15, 0)) for s_ in (1, -1)]; ell("bw", (0, fy - .034, nk.z - .055), (.012, .012, .012), mb, r); boneit(a, r, "neck01")
    PZ = ((1.28, .72, 0), (.72, .5, 0), (.24, .72, 0)); full = (.6, .55, .4)
    def pose(t):
        g = ez(t, 19.0, 19.3); hop_ = lambda b: .09 * abs(sin(cl((t - b) / .3) * pi)); a.root((.42, 1.55, 0), .1); a.stand(.1); a.spine(-.04, .05 * sin(t * 5)); idle(a, t); a.arm("R", (-.34, -.2, 1.6 + .06 * sin(t * 12)), pole=(-1, .3, -.4), f=(0, -.2, 1), n=(.1, -1, 0), curl=.2); pd = ez(t, 20.0, 20.2)
        a.lookat(vm((.5, -3, 1.6), (.7, .4, .7), pd), .8); a.face(smile=1 - .4 * pd, brow=.7 + .8 * pd, jaw=.2 + .3 * pd, lid=blink(t)); w.root((1.08, 1.6, 0), -.12); w.stand(.1); idle(w, t, 1); w.lookat(vm((.8, -3, 1.6), (.8, .4, .7), pd), .8, roll=.08 * sin(t * 4)); w.face(smile=.8, brow=.6)
        for i, (h, p) in enumerate(zip(K, PZ)):
            b = (20.02, 20.22, 20.42)[i]; small = .5 * bk(t, b, b + .16, 2.2) if t > b else 0; gr = bk(t, 20.68 + .05 * i, 20.98 + .05 * i, 1.8) if t > 20.68 else 0; h.mini = max(.004, full[i] * (small + (1 - .5) * gr)); h.root(p, (-.2, .0, .15)[i]); h.stand(.12); h.spine(0, .08 * sin(t * 6 + i)); idle(h, t, i, (.26, -.2, 1.1), (-.26, -.2, 1.1)); h.lookat((.7, -2.5, 1.1), .6); h.face(brow=1.2, smile=.8 if i < 2 else 0, jaw=.2 if i < 2 else 0); shrink(h)
        confetti_pose(O, t); q = ez(t, 19.7, 20.3); camera(vm((.75, -1.7, 1.55), (.75, -2.15, 1.25), q), vm((.76, 1.5, 1.4), (.76, 1.2, .98), q), 34, 0, t)
    return pose
def s_h4():
    salon(); tint(.3); k = mum(); lp = lap(k); k.tea = flood(4); ring = tr(lathe("ring", [(.13 + .045 * cos(q * pi / 8), .045 * sin(q * pi / 8)) for q in range(17)], pmat("rng", (.95, .25, .03), .3, coat=.6), None, 48)); ph = phone(); a = glasshero(4); chechia(a); cn = cane(); w = who("bride"); K = kids(); kp = phone(); kp.scale = (.75,) * 3
    def pose(t):
        mumpose(k, lp, ph, t, [(22.1, 22.9)]); u = cl((t - 21.42) / .8); x = mix(.62, .34, u); on = u < 1; L = ez(t, 22.95, 23.12)
        a.root((x, .5, .01 * abs(sin(u * 9))), -.12 - .5 * (1 - ez(t, 22.0, 22.3))); a.spine(.42 + .03 * sin(u * 9)); a.walk(u * .75 + .25, .12, .05) if on else a.stand(.12); idle(a, t); a.arm("R", (-.2, -.4, .86), pole=(-1, .3, -.5), f=(0, -1, -.35), n=(.1, -.3, -1), curl=1.0, thumb=.6); f, n = a.hand("R"); p = a.H("wrist.R") + f * .075 + n * .03; cn.location = (p.x, p.y + .02, .875 + .03 * abs(sin(u * 9))); cn.rotation_euler = (0, 0, a.yaw)
        a.lookat(vm(k.H("head") + V((.05, -.1, .05)), (.74, -.35, .75), L), .75); a.face(brow=.2 + 1.3 * L, frown=.8 * (1 - L), lid=.35 * (1 - L) + blink(t, .2), jaw=.1 + .5 * L); w.root((.98, .95, 0), -.25); w.stand(.1); idle(w, t); w.lookat(vm(k.H("head"), (.74, -.2, .75), L), .75); w.face(frown=.6 * (1 - L), brow=1.2 * L, lid=.1 + blink(t, 1), jaw=.3 * L)
        for h, p, y in zip(K, ((1.0, .1, 0), (.72, -.2, 0), (.4, -.42, 0)), (-.25, -.12, -.05)): h.root(p, y); h.stand(.12)
        b0, g0, t0 = K; b0.spine(0, .05 * sin(t * 3)); idle(b0, t); b0.head(.35 - .9 * L, .1 * L, .1 * sin(t * 2)); b0.eyes((-.4, 1, .8)); b0.face(brow=.5, frown=.7, lid=blink(t, 1.7))
        c = ez(t, 22.55, 22.85); g0.spine(0, .06 * sin(t * 4) * c); g0.head(.1 * c + .06 * sin(t * 2.5), .3 * (1 - c) - .03, -.1 * c); g0.eyes((-.2, -3, .9)) if c > .5 else g0.eyes((.7, -.6, .3)); kidcall(g0, kp, "R", c); g0.arm("L", vm((.12, -.3, 1.0), (.24 + .04 * sin(t * 9), -.36, 1.12 + .05 * sin(t * 7)), c), pole=(1, .2, -.6), f=(.4, -.8, .4), n=(-.2, -.6, .5), curl=.25); g0.face(jaw=gab(t, 1) * c, brow=1.2 * c, smile=.9 * c, lid=blink(t, .9))
        t0.spine(0, .07 * sin(t * 5)); idle(t0, t, 1, (.2, -.25, .98), (-.2, -.25, .98)); t0.head(.5 * L, -.12, .1 * sin(t * 3)); t0.eyes((.1, -3.9, 1.3)) if L < .5 else t0.eyes((1.2, -.3, .7)); t0.face(brow=1.2, lid=-.1 + blink(t, 2))
        for h in K: shrink(h)
        ring.location = (.4, -.42, LV[4] + .015 + .008 * sin(t * 3)); ring.rotation_euler = (.05 * sin(t * 3), .05 * sin(t * 2.4), 0)
        q = ez(t, 22.62, 23.0); camera(vm((.26, -3.45, 1.25), (.66, -2.0, .98), q), vm((.27, .4, .96), (.7, -.1, .74), q), 38, 0, t)
    return pose
def s_win():
    TP = 28.3; hinge = alley(); k, m = who("khalti"), mum(); [h.hide(n) for h in (k, m) for n in ("flats", "wool_pants", "skirt", "apron")]; [setattr(h.ob["khalti"], "hide_render", False) for h in (k, m)]; a = who("hero"); aged(a, WHITE); specs(a); hat = chechia(a); HM = hat.matrix_basis.copy(); p1, p2 = phone(), phone(); F = int(TP * 24) + DW
    hat2 = hat.copy(); bpy.context.scene.collection.objects.link(hat2); hat2.parent = None; hat2.matrix_parent_inverse = Matrix(); hat2.rotation_mode = "QUATERNION"; hat2.scale = hat.scale; tr(hat2); swap(hat, off=F + 3); swap(hat2, on=F + 3); [swap(o, on=F + 5) for n, o in a.ob.items() if "harem" in n or "shoe" in n]; puff = tr(grains([(random.Random(j).gauss(0, .16), random.Random(j + 999).gauss(0, .16), random.Random(j + 5555).gauss(0, .1)) for j in range(420)], .006, pmat("dst", (.45, .16, .02), .15, coat=1))); SCL.append(puff)
    tm = tea_m(); n_, m_ = 60, 40; cv = lambda u: V((.25 * u + .42 * u * .5, 0, .05 * sin(min(1, u * 3) * pi) - 2.12 * max(0, u - .12) ** 1.8)); rp = random.Random(5); RP = [rp.uniform(-1, 1) for _ in range(m_)]; vs = []
    for i in range(n_ + 1):
        u = i / n_; c_ = cv(u); w_ = .40 + .10 * u
        for j in range(m_): a_ = 2 * pi * j / m_; r_ = 1 + .17 * RP[j] + .09 * sin(u * 26 + 5 * RP[j]) + .05 * sin(u * 57 + j); vs.append((c_.x + (.075 + .05 * u) * r_ * cos(a_), w_ * sin(a_) * (.9 + .1 * r_), c_.z + (.035 * r_ * cos(a_) if u < .2 else 0)))
    me = bpy.data.meshes.new("fallt"); me.from_pydata(vs, [], [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(n_) for j in range(m_)]); me.materials.append(tm); [setattr(p, "use_smooth", True) for p in me.polygons]; fl = bpy.data.objects.new("fallt", me); bpy.context.scene.collection.objects.link(fl); spl = [tr(grains([(rp.gauss(0, .22), rp.gauss(0, .3), abs(rp.gauss(0, .13))) for _ in range(130)], .011, tm)) for _ in range(5)]; pu_ = lathe("pd", [(0, .02), (.6, .02), (.7, .002)], tm, None, 60); tr(pu_); SCL.append(pu_); tr(fl); SCL.append(fl); DK = [ducky(1.5) for _ in range(4)]
    def body(t):
        ln = ez(t, 24.6, 25.0); j = ez(t, 26.25, 26.4); fr = ez(t, 27.25, 27.4); f = cl((t - TP) / .5)
        if t < TP + .02:
            a.root((mix(-1.3, -.93, ln), .42, .88), pi / 2 - .75); br = ez(t, 25.0, 25.5) * (1 - ez(t, 25.6, 25.8)); a.spine(.55 * ln - .16 * br - .1 * j + .25 * ez(t, 27.9, TP)); a.stand(.1); pu = 1 - ez(t, 24.45, 24.75); [a.arm(sd, vm((g * .28, -.42, 1.0), (g * .34, -.5 + .42 * (1 - ez(t, 24.44, 24.6)), 1.42), pu), pole=(g, .5, .2), f=vm((0, -1, -.2), (0, -.2, 1), pu), n=(0, 0 - pu, -1 + pu), curl=.2) for sd, g in (("L", 1), ("R", -1))]; pu < .02 and [a.arm(sd, P_, pole=(-.2, g * .6, .7), f=(1, -.25, -.12), n=(0, 0, -1), curl=.15, local=False) for sd, g, P_ in (("L", 1, (-.8, .92, 2.03)), ("R", -1, (-.8, .17, 2.03)))]
            a.lookat(vm(vm((.35, -2, 2.6 + .5 * br), (.75, .5, 2.55), ez(t, 25.75, 26.0)), (.02, -2.6, 2.4), fr), .8); a.face(brow=.5 + 1.2 * j, lid=.9 * br + blink(t) * (1 - br), jaw=.1 + .12 * br + .55 * j * (1 - ez(t, 27.6, 27.9)), smile=.9 * (1 - j), frown=.0)
        else:
            q = min(1, f * 1.1); an = .5 + 2.3 * q * q * (3 - 2 * q); y = pi / 2 - .35; P = V((-.86 + .42 * ez(t, TP, TP + .35), .4, 2.12 + .1 * sin(q * pi) - 5.5 * max(0, t - TP - .22) ** 2)); R = Matrix.Rotation(y, 3, "Z") @ Matrix.Rotation(an, 3, "X"); a.root(P - R @ V((0, 0, 1.0)), y, (an, 0)); [a.arm(sd, (g * (.4 + .1 * sin(t * 30)), -.2, 1.75 + .12 * sin(t * 26 + g)), pole=(g, .5, 0), f=(0, -.2, 1), n=(0, -1, 0), curl=.1) for sd, g in (("L", 1), ("R", -1))]; [a.leg(sd, (g * .16, -.1 - .15 * g * sin(t * 20), .12), toe=0) for sd, g in (("L", 1), ("R", -1))]; a.face(brow=1.6, jaw=.7, lid=-.1)
    def pose(t):
        op = bk(t, 24.42, 24.75, 1.2) if t > 24.42 else 0
        for h_, s_ in hinge: h_.rotation_euler = (0, 0, s_ * 3.1 * (1 - op))
        body(TP + .01); H = a.W("head") @ a.b["head"].matrix_local.inverted() @ (hat.matrix_parent_inverse.inverted() if False else Matrix()); H = H @ HATREST; l, qn, sc = H.decompose(); u = t - (F + 3 - DW) / 24; hv = .06 * sin(min(1, u / .3) * pi / 2) if u > 0 else 0; dr = max(0, u - .62); hat2.location = l + V((.0, 0, hv - 4.9 * dr * dr)); hat2.rotation_quaternion = Quaternion((0, 0, 1), max(0, u) * 1.5) @ qn
        body(t); pf = cl((t - 28.98) / .6); puff.location = (-.2, .3, .75 + .5 * pf - 3.2 * max(0, t - 29.45) ** 2) if t > 28.98 else (0, 20, -5); puff.scale = (.4 + 2.2 * pf,) * 3
        g = ez(t, 28.62, 28.85); fl.location = (-.86, .72, 2.0) if g > 0 else (0, 20, -9); fl.scale = (max(.05, g), .4 + .6 * g + .02 * sin(t * 31), max(.05, g + .012 * sin(t * 37)))
        for i, o in enumerate(spl): v = (t - 28.95 + .09 * i) % .45; o.location = (-.38, .62, 1.0 * v * 2 - 4.9 * v * v) if t > 28.95 else (0, 20, -9); o.rotation_euler = (0, 0, i * 1.3 + int((t - 28.95 + .09 * i) / .45))
        pg = ez(t, 28.8, 29.9); pu_.location = (-.1, .55, 0) if pg > 0 else (0, 20, -9); pu_.scale = (max(.01, 1.15 * pg), max(.01, 1.9 * pg), 1)
        for i, d in enumerate(DK):
            v = (t - 28.72 - .17 * i) / .55
            if v <= 0: d.location = (0, 20, -9)
            elif v < 1: d.location = V((-.86, .72 + (-.25, .2, -.05, .3)[i], 2.05)) + cv(v); d.rotation_euler = (2.5 * v, 0, .6 + i)
            else: x = v - 1; d.location = (-.4 + .35 * x, .72 + (-.25, .2, -.05, .3)[i] - .7 * x, .03 + .25 * abs(sin(x * 4)) * math.exp(-x * 2)); d.rotation_euler = (.3 * sin(x * 8), 0, .6 + i)
        sh = ez(t, 27.08, 27.24) * (1 - ez(t, 28.05, 28.25)); lk = ez(t, 28.4, 28.55) * (1 - ez(t, 29.35, 29.5)); mi = ez(t, 26.35, 26.6)
        for h, x, y, z, yw, sd, p, o in ((k, .99, .8, 1.1, -pi / 2 + .55, "R", p1, 0), (m, mix(-1.7, -.97, mi), 1.12, 1.1, pi / 2 - .6, "L", p2, 2)):
            other = "L" if sd == "R" else "R"; g = 1 if other == "L" else -1; h.root((x, y, z), yw); h.spine(.45 + .03 * sin(t * 2 + o)); h.stand(.1); h.lookat(vm(vm((0, -2.2, 2.35), (-.7, .1, 2.45) if o == 0 else (-.45, -.1, 2.45), sh), (-.5, .2, .4), lk), .7, roll=.06 * sin(t * 2.3 + o)); call(h, p, sd); rest = (g * (.33 + .03 * sin(t * 5 + o)), -.5, .98 + .05 * sin(t * 4.1 + o)); h.arm(other, rest, pole=(g, .2, -.6), f=(.4 * g, -.8, .4), n=(-.2 * g, -.6, .5), curl=.25); sh > .02 and shush(h, other, sh, h.at(rest)); tk = (1 - sh) * (1 - lk); h.face(frown=sh, brow=mix(.9, -.2, sh) + .8 * lk, jaw=gab(t, o) * tk + .05, smile=.9 * tk, lid=blink(t, o))
        q = kf(t, [(24.36, 0), (24.9, .12), (25.7, .2), (26.05, 1)]); z = ez(t, 27.0, 28.0) * .1; kk = quake(t, 28.98, .035); camera(vm((.12, -1.75, 2.45), (.02, -2.75, 2.3), q) + V((0, z * 2, kk)), vm((-.72, .45, 2.5), (.02, .8, 2.2), q), 33, 0, t)
    return pose
# ================================================================== bake + render
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
pose = globals()["s_" + name](); S = bpy.context.scene; S.render.resolution_percentage = SC; S.render.fps = FPS; S.render.use_motion_blur = SM > 12; S.render.motion_blur_shutter = .4; S.render.use_persistent_data = True; S.render.image_settings.file_format = "PNG"; S.cycles.use_adaptive_sampling = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 12
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; os.makedirs(OUT, exist_ok=True); PQ = {}
want = list(range(F0, F1 + 1, STEP)); need = sorted({g for f in want for g in (f - 1, f, f + 1)}); TR = list(dict.fromkeys(TR))
for f in need:
    pose((WARP.get(name) or (lambda x: x))(max(S0, min(S1 - 1, f)) / FPS))
    for h in HU: h.key(f); [b.keyframe_insert('value', frame=f) for b in getattr(h, 'bk', [])]; hasattr(h, 'bk') and (setattr(h.r, 'scale', (1 / h.sc ** .5, 1 / h.sc ** .5, h.sc)), h.r.keyframe_insert('scale', frame=f))
    for h in HU:
        if hasattr(h, 'mini'): h.r.scale = (h.mini * KX, h.mini * KX, h.mini * KZ) if hasattr(h, 'hs') else (h.mini,) * 3; h.r.keyframe_insert('scale', frame=f)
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
