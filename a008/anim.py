"""the weird reel: a camel in the fridge. blender -b -P anim.py -- anim <outdir> <scale%> <samples> <first> <last> [step]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT, SC, SM, F0, F1 = A[1], int(A[2]), int(A[3]), int(A[4]), int(A[5]); STEP = int(A[6]) if len(A) > 6 else 1; FPS = 24
FR = [("open", 0), ("reveal", 44), ("shfa", 97), ("moz", 150), ("la", 185), ("shoe", 226), ("mic1", 264), ("mic2", 296), ("street", 329), ("drv", 388), ("nope", 447), ("swap", 488), ("rev", 534), ("wed", 579), ("fok", 633), ("salon", 685), ("cop", 747), ("him", 799), ("cmoz", 879), ("end", 930)]
name, S0, S1 = next((n, a, FR[i + 1][1]) for i, (n, a) in enumerate(FR[:-1]) if a <= F0 < FR[i + 1][1]); assert F1 < S1, (name, S1)
pi, sin, cos = math.pi, math.sin, math.cos; HU, TR = [], []
cl = lambda x, a=0., b=1.: max(a, min(b, x)); mix = lambda a, b, k: a + (b - a) * k
def ez(t, a, b): x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x)
def bk(t, a, b, s=1.6): x = cl((t - a) / (b - a)) - 1; return 1 + (s + 1) * x ** 3 + s * x * x
def vm(a, b, k): return V(a).lerp(V(b), k)
def kf(t, ks):
    """[(time, value or tuple)] eased"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: k = ez(t, a, b); return tuple(vm(x, y, k)) if isinstance(x, tuple) else mix(x, y, k)
    return ks[-1][1]
def talk(t, *sp): return max([(.18 + .5 * abs(sin(t * 15.5 + 1)) * (.6 + .4 * sin(t * 7.3))) if a <= t <= b else 0 for a, b in sp] + [0])
def blink(t, o=0): return .95 if (t + o) % 2.6 < .11 else 0
def who(n, shoe="L"):
    h = Human(n); HU.append(h)
    if n == "hero": h.hide("shoe"); [h.hide("shoe" + c, False) for c in shoe]; "R" in shoe or sock(h)
    return h
def sock(h):
    """the shoeless foot: a white sock, the big toe looks out"""
    v = [q.co for q in h.ob["hero_shoeR"].data.vertices]; y0, y1, z0 = min(c.y for c in v), max(c.y for c in v), min(c.z for c in v); av = lambda L: sum(L, V()) / len(L); lo = [c for c in v if c.z < z0 + .06]; H_, T_ = av([c for c in lo if c.y > y1 - .06]), av([c for c in lo if c.y < y0 + .07]); d = (T_ - H_); d.z = 0; L = d.length; d.normalize(); s_ = V((-d.y, d.x, 0)); g = lambda a, z, e=0: tuple(V((H_.x, H_.y, z0)) + d * a + s_ * e + V((0, 0, z)))
    w = pmat("sockw", (.86, .85, .8), .95); b = pmat("sockb", (.75, .06, .05), .95); k = pmat("toeskin", (.62, .36, .25), .5, sss=.1); A = h.b["foot.R"].head_local; top = V((A.x, A.y + .01, z0 + .17)); O = [blob("sock", [(g(.0, .042), .036, g(.09, .042), .04, 1), (g(.07, .045), .042, g(L + .0, .034), .031, 1.25), (g(.0, .045), .038, top, .038, 1), (g(.07, .055), .04, top, .036, 1)], w, None, .007, 6)]
    e = min((1, -1), key=lambda q: abs(g(L, .03, q * .03)[0])); O += [ell("toe", g(L + .028, .032, e * .02), (.017, .017, .016), k, None), ell("nail", g(L + .037, .042, e * .02), (.009, .009, .005), pmat("nailm", (.8, .55, .47), .3), None)]
    bpy.context.view_layer.update(); B = h.b["foot.R"]
    for o in O: m = o.matrix_world.copy(); o.parent, o.parent_type, o.parent_bone = h.r, "BONE", "foot.R"; o.matrix_parent_inverse = (h.r.matrix_world @ B.matrix_local @ Matrix.Translation((0, B.length, 0))).inverted(); o.matrix_basis = m
    h.sk = O
def idle(h, t, o=0, L=(.24, -.04, .93), R=(-.24, -.04, .93)):
    for sd, p, g in (("L", L, 1), ("R", R, -1)): h.arm(sd, V(p) + V((0, .008 * sin(t * 2 + o), .004 * sin(t * 2.6 + o))), pole=(g * .5, .8, -.2), f=(0, -.12, -1), n=(-g, 0, 0), curl=.3)
def sit(h, x, y, yaw, seat, floor=0, lean=0, fx=.12, fy=-.44, sc=.1):
    h.root((x, y, seat + sc - h.hipz), yaw); h.spine(lean)
    for sd, g in (("L", 1), ("R", -1)): h.leg(sd, (g * fx, fy, floor - h.pos.z), toe=g * .15)
def seat_hands(h, z0, dy=-.3, w=.13):
    for sd, g in (("L", 1), ("R", -1)): h.arm(sd, (g * w, dy, z0 - h.pos.z), pole=(g * .8, .4, -.3), f=(-g * .1, -1, -.25), n=(0, 0, -1), curl=.2)
CAMO = None
def camera(loc, at, lens=30, roll=0, t=0, shake=.006):
    global CAMO
    if CAMO is None: CAMO = cam(loc, at, lens); CAMO.rotation_mode = "QUATERNION"; TR.append(CAMO)
    n = V((sin(t * 1.7) + .5 * sin(t * 3.9 + 1), cos(t * 1.3), sin(t * 2.1 + 2))) * shake; loc, at = V(loc) + n, V(at) + n * .4
    q = (at - loc).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)
    if CAMO.rotation_quaternion.dot(q) < 0: q.negate()
    CAMO.location, CAMO.rotation_quaternion, CAMO.data.lens = loc, q, lens
def tr(*o): TR.extend(o); return o[0]
def world(col, st, ex=.35, sm=None): setup(1080, 1920, SM, col, st); bpy.context.scene.view_settings.exposure = ex
def night(): world((.2, .32, .7), .8, .55)
def the_cap(h):
    m = pmat("wool", (.09, .1, .12), .9); hb = h.r.data.bones["head"]; bpy.context.view_layer.update(); r = em("capr", (0.0000, -0.0466, 1.6967)); o = lathe("cap", [(1.05, 0), (1.1, .02), (1.12, .045), (.95, .075), (.5, .09), (.01, .093)], m, r); o.scale = (0.0796, 0.1042, 1.1); ell("brim", (0, -0.1042 - .006, -.004), (.074, .052, .008), m, r, (.22, 0, 0)); r.rotation_euler = (.06, 0, 0)
    bpy.context.view_layer.update(); w = r.matrix_world.copy(); r.parent, r.parent_type, r.parent_bone = h.r, "BONE", "head"; h.r.data.pose_position = "REST"; bpy.context.view_layer.update(); r.matrix_world = w; h.r.data.pose_position = "POSE"
def shoe_prop(h):
    o = h.ob["hero_shoeR"].copy(); o.data = o.data.copy(); o.modifiers.clear(); o.parent = None; bpy.context.scene.collection.objects.link(o); o.hide_render = False; o.matrix_world = Matrix(); bm = bmesh.new(); bm.from_mesh(o.data); zz = [v.co.z for v in bm.verts]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > min(zz) + .093], context="VERTS"); bm.to_mesh(o.data); bm.free(); q_ = o.modifiers.new("so", "SOLIDIFY"); q_.thickness = .003; vs = o.data.vertices; c = V([(min(v.co[i] for v in vs) + max(v.co[i] for v in vs)) / 2 for i in range(3)]); c.z = min(v.co.z for v in vs); o.data.transform(Matrix.Translation(-c)); r = em("shoe"); o.parent = r; h.shoe_c = c; return r
def fridge_camel(): G = camel((.5, 0, 0)); tr(*camel_track(G)); return G
def straw_from(c, G):
    """red straw from the carton to the mouth, rebuilt by hooks on each frame"""
    o = wire([(0, 0, 0)] * 4, .006, pmat("straw", (.9, .06, .05), .3)); STR.append((o, c, G)); return o
STR = []
def straw_pose():
    for o, c, G in STR:
        if isinstance(G, Human):
            m = (G.H("levator05.L") + G.H("levator05.R")) / 2 + (G.W("head").to_quaternion() @ G.b["head"].matrix_local.to_quaternion().inverted()) @ V((0, -.02, -.012)); a = c.matrix_world; p = [a @ V((0, 0, .2)), a @ V((0, -.005, .27)), (a @ V((0, -.01, .33)) + m) / 2 + V((0, -.02, .0)), m]
            for b, q in zip(o.data.splines[0].bezier_points, p): b.co = q; b.keyframe_insert("co", frame=CUR[0]); b.keyframe_insert("handle_left", frame=CUR[0]); b.keyframe_insert("handle_right", frame=CUR[0])
            continue
        r = G["root"]; h = G["head"]; R = Matrix.LocRotScale(r.location, r.rotation_euler, r.scale) @ Matrix.LocRotScale(h.location, h.rotation_euler, None); m = R @ V((.43, .02, -.125)); a = c.matrix_world.to_translation() if c.parent else c.location; p = [V(a) + V((0, 0, .2)), V(a) + V((0, -.015, .36)), (V(a) + V((0, -.03, .4)) + m) / 2 + V((0, 0, .02)), m]
        for b, q in zip(o.data.splines[0].bezier_points, p): b.co = q; b.keyframe_insert("co", frame=CUR[0]); b.keyframe_insert("handle_left", frame=CUR[0]); b.keyframe_insert("handle_right", frame=CUR[0])
CUR = [0]
# ================================================================== shots (t = seconds of the reel)
def s_open():
    K = kitchen(0); G = fridge_camel(); c = milk((.215, .1, .945)); straw_from(c, G); h = who("hero", "LR"); tr(K["door"]); night(); area((.45, .35, 1.8), (-.1, -1, 1.5), .5, 5, (.85, .95, 1))
    def pose(t):
        a = bk(t, .12, .85, .9); K["door"].rotation_euler = (0, 0, math.radians(3 + 112 * a)); camel_pose(G, t, look=.1, chew=.5, lid=.35)
        h.root((.3 - .06 * ez(t, .1, .8), -1.0, 0), pi); h.spine(.06 + .06 * ez(t, .9, 1.4)); h.stand()
        dg = math.radians(3 + 112 * a); hd = V((X1 - .86 * cos(dg) + .13 * sin(dg) * -1 * 0, -.86 * sin(dg) - .1, 1.42))
        g = V((-.05, -.42, 1.3)); h.arm("L", vm((.0, -.17, 1.4), (-.33, -.62, 1.15), ez(t, .1, .6)), pole=(0, 0, -1), f=(.2, .9, .3), n=(.3, 1, 0), curl=.5, local=False) if 0 else idle(h, t)
        h.arm("R", (-.12, -.33 + .1 * ez(t, .2, .8), 1.28 - .1 * ez(t, .5, 1)), pole=(-1, .2, -.5), f=(.3, -.8, .5), n=(.4, -1, 0), curl=.3); w = ez(t, .95, 1.2)
        h.lookat((.55, .05, 1.5), .9); h.face(jaw=.75 * w, lid=.55 * (1 - w) + blink(t, .6) * (t < .9), brow=1.0 * w)
        camera((.16, .64, 1.53), (.33, -.9, 1.44), 17, 0, t); S.view_settings.exposure = .1
    return pose
def s_reveal():
    K = kitchen(108); G = fridge_camel(); c = milk((.215, .1, .945)); straw_from(c, G); h = who("hero", "LR"); night()
    def pose(t):
        u = t - 44 / 24; k = ez(t, 3.1, 3.5); camel_pose(G, t, look=-.16 + .2 * k, chew=1 - .8 * k, lid=.42 - .22 * k, pitch=.12 - .02 * k)
        h.root((-.56, -.5, 0), 1.08); h.spine(-.05 - .05 * ez(t, 1.9, 2.3)); h.stand(); h.arm("L", (.2, -.44 + .06 * sin(t * 1.5), 1.08), pole=(.6, .5, -.6), f=(.1, -.9, .25), n=(-.6, 0, -.7), curl=.35); h.arm("R", (-.25, -.05, .95), pole=(-.5, .8, -.2), f=(0, -.2, -1), n=(1, 0, 0), curl=.35)
        h.lookat((.6, -.2, 1.45), 1); h.face(jaw=.55 + .1 * sin(t * 3), brow=1, lid=blink(t, .1)); q = ez(t, 1.8, 4.0); camera(vm((-.02, -2.35, .85), (.1, -1.98, 1.02), q), vm((.03, 0, 1.12), (.12, 0, 1.2), q), 27, 0, t)
    return pose
def s_shfa():
    K = kitchen(108); G = fridge_camel(); c = milk((.215, .1, .945)); straw_from(c, G); h = who("hero", "LR"); night()
    def pose(t):
        n = kf(t, [(5.55, 0), (5.8, 1), (6.15, .25)]); m = kf(t, [(5.85, 0), (6.05, 1), (6.25, .3)]); camel_pose(G, t, look=-.3, chew=.6 * (t < 5.6), lid=.35, pitch=.1 + .3 * m)
        h.root((-.42, -.52, 0), 1.75); h.spine(.03 + .28 * n); h.stand(); p = ez(t, 4.6, 5.3); h.arm("R", vm((-.24, -.1, .95), (-.0, -.17, 1.3), p), pole=(-1, 0, -.5), f=vm((0, -.2, -1), (.95, -.05, .25), p), n=vm((1, 0, 0), (0, 1, 0), p), curl=.15); h.arm("L", (.25, -.03, .93), f=(0, -.12, -1), n=(-1, 0, 0), curl=.3)
        h.lookat((.62, -.25, 1.5), .9, pitch=.18 * n); h.face(jaw=talk(t, (5.62, 6.12)), smile=.9 * ez(t, 4.8, 5.4), lid=.25 + .5 * n, brow=.4); camera(vm((-.02, -2.5, 1.32), (.02, -2.3, 1.38), ez(t, 4.0, 6.3)), (.1, 0, 1.36), 31, 0, t)
    return pose
def beach():
    sand = rough("sand", (.82, .66, .42), .12, 2.5); vs = [(x * .5 - 12, y * .5 - 8, (.07 * sin(x * .8) * cos(y * .6) + .025 * sin(x * 2.3 + y)) * min(1, abs(x * .5 - 11.6) / 2.5 if y * .5 - 8 < 2.5 else 1) - max(0, y * .5 - 8 - 2.5) * .075) for y in range(80) for x in range(50)]; me = bpy.data.meshes.new("sand"); me.from_pydata(vs, [], [(y * 50 + x, y * 50 + x + 1, y * 50 + x + 51, y * 50 + x + 50) for y in range(79) for x in range(49)]); me.materials.append(sand); [setattr(p, "use_smooth", True) for p in me.polygons]; bpy.context.scene.collection.objects.link(bpy.data.objects.new("sand", me))
    sea = pmat("sea", (.0, .28, .36), .08, coat=.5); t_ = sea.node_tree; b = next(n for n in t_.nodes if n.type == "BSDF_PRINCIPLED"); n = t_.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 26; u = t_.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .5; u.inputs["Distance"].default_value = .12; tc = t_.nodes.new("ShaderNodeTexCoord"); t_.links.new(tc.outputs["Object"], n.inputs["Vector"]); n.inputs["Scale"].default_value = 1.6; t_.links.new(n.outputs[0], u.inputs["Height"]); t_.links.new(u.outputs[0], b.inputs["Normal"]); box("sea", (-60, 9.5, -.5), (60, 200, -.22), sea, bev=0); box("foam", (-60, 9.2, -.5), (60, 9.9, -.21), pmat("foam", (.95, .97, .97), .6), bev=0)
    for k, (x, y, hh) in enumerate(((-2.6, 3.5, 6), (2.9, 4.5, 6.5), (-4.6, 7, 6), (4.9, 7.5, 5.5), (1.5, 8.2, 5.5), (-1.3, 8.6, 6))): palm((x, y, -.1), hh, k + 3, 1.2)
    w = pmat("post", (.3, .17, .08), .8); sg = em("sg", (.75, 1.9, -.05)); sg.rotation_euler = (0, .04, -.18); [box("p", (x - .04, -.04, -.2), (x + .04, .04, 1.55), w, sg) for x in (-.6, .6)]; box("bd", (-.85, -.075, 1.1), (.85, -.03, 1.72), w, sg); pic("mz", "moz.png", (-.82, -.08, 1.12), (.82, -.08, 1.7), "-y", sg)
    st = em("case"); tr(st); le = pmat("leath", (.35, .13, .04), .45, coat=.3); box("cs", (-.09, -.27, -.5), (.09, .27, -.12), le, st, .03); [box("cb", (-.095, y - .02, -.505), (.095, y + .02, -.115), pmat("strap", (.75, .55, .25), .5), st, .005) for y in (-.15, .15)]; wire([(0, -.09, -.12), (0, -.08, -.03), (0, .08, -.03), (0, .09, -.12)], .012, pmat("hn", (.1, .04, .02), .5), st)
    world((.3, .55, 1), 1.0, .3); clouds(); sun(4.6, (-.6, -.7, .8))
    return st
def s_moz():
    st = beach(); h = who("hero", "LR")
    def pose(t):
        u = t - 150 / 24; ph = u * 1.05 + .1; h.root((-.42, .55 - 1.35 * u, .02), .08); h.spine(.04, .03 * sin(ph * 2 * pi)); dz = h.walk(ph, .33, .12); h.root0.translation.z += dz * .5; h.c = {}; h.walk(ph, .33, .12)
        s = sin(ph * 2 * pi); h.arm("R", (-.27, -.02 + .1 * s, .93), pole=(-.4, 1, 0), f=(0, -.05, -1), n=(1, 0, 0), curl=1.35, thumb=.9); h.arm("L", (.26, -.05 - .2 * s, .98), pole=(.3, 1, 0), f=(0, -.3, -1), n=(-1, 0, 0), curl=.4)
        p = h.palm("R", .09, .02); st.location = p + V((0, 0, .03)); st.rotation_euler = (.12 * s, 0, .08); h.head(.25 * sin(u * 2.5), -.05); h.eyes(yaw=.2 * sin(u * 2.5)); h.face(lid=.35, smile=.5); camera((.3, -3.7 - .5 * u, 1.55), (.1, 0, 1.2), 26, 0, t)
    return pose
def s_la():
    K = kitchen(108); G = fridge_camel(); c = milk((.215, .1, .945)); h = who("hero", "LR"); night(); area((-.7, -2.4, 1.9), (-.4, -.8, 1.5), .8, 22, (1, .85, .65))
    def pose(t):
        r = ez(t, 7.72, 7.88); w = .3 * sin((t - 7.75) * 15) * (1 - ez(t, 8.9, 9.3)); camel_pose(G, t, look=-.12 + .2 * sin((t - 8) * 11) * (8.0 < t < 9.2), chew=0, lid=.35)
        h.root((-.4, -.6, 0), .1); h.spine(.06 + .05 * r); h.stand(); h.arm("R", vm((-.24, -.1, 1.0), (-.21 + .05 * w, -.4, 1.42), r), pole=(-1, .2, -.8), f=V((-w * .9, -.12, 1)), n=(0, -1, -.1), curl=(.02, 1.55, 1.6, 1.6), thumb=1.0); h.arm("L", (.25, -.03, .93), f=(0, -.12, -1), n=(-1, 0, 0), curl=.3)
        h.head(-.35 * w, .02); h.eyes((-.2, -2.6, 1.45)); h.face(jaw=talk(t, (7.75, 8.1), (8.2, 9.3)), frown=1, lid=.15 + blink(t, .9)); camera(vm((-.1, -2.75, 1.4), (-.12, -2.5, 1.45), ez(t, 7.7, 9.6)), (-.02, 0, 1.4), 29, 0, t)
    return pose
def s_shoe():
    """on one leg, he pulls the shoe off his own foot"""
    K = kitchen(108); G = fridge_camel(); h = who("hero", "L"); sh = tr(shoe_prop(h)); sh.rotation_mode = "QUATERNION"; night(); area((-1.7, -2.3, 1.9), (-.8, -.6, .9), .9, 34, (1, .85, .65))
    def pose(t):
        up = ez(t, 9.42, 9.78); pull = ez(t, 10.36, 10.52); lift = ez(t, 10.52, 10.85); wob = .05 * sin(t * 13) * up * (1 - lift); tug = .012 * sin(t * 34) * ez(t, 9.95, 10.05) * (1 - pull); camel_pose(G, t, look=-.42, chew=.5, lid=.3)
        h.root((-.86, -.6, -.02), 1.15, (0, wob)); h.spine(.62 * up - .5 * lift + .04 * sin(t * 13) * up, .0, 0); h.leg("L", (.06, 0, .02), toe=.1)
        f0 = vm((-.1, 0, .02), (-.1, -.36 - tug, .74 + tug), up); f1 = vm(f0, (-.1, -.26, .62), pull); ft = vm(f1, (-.1, -.05, .02 + .05 * (1 - ez(t, 10.75, 10.93))), ez(t, 10.6, 10.93)); h.leg("R", ft, pole=(-.15, -1, .3), pitch=.25 * up * (1 - lift))
        F = h.W("foot.R") @ h.b["foot.R"].matrix_local.inverted() @ Matrix.Translation(h.shoe_c); fq = F.to_quaternion(); fw = (fq @ V((0, -1, 0))).normalized(); on = F.translation
        off = vm(on + fw * .17 + V((0, 0, .06)), h.at((.0, -.42, 1.14)), lift); p = vm(on, off, pull); sh.location = p; q = fq.slerp(fq @ Quaternion((1, 0, 0), .5), lift); sh.rotation_quaternion = q
        off_ = pull > .18
        for o, hid in [(o, not off_) for o in h.sk + list(sh.children)] + [(h.ob["hero_shoeR"], off_)]: o.hide_render = hid; o.keyframe_insert("hide_render", frame=CUR[0])
        a = ez(t, 9.55, 9.9); sl = q @ V((1, 0, 0)); heel, toe = p - (q @ V((0, -1, 0))) * .11, p + (q @ V((0, -1, 0))) * .07
        L0, R0 = h.at((.26, -.08, .97)), h.at((-.26, -.08, .97)); up_ = q @ V((0, 0, 1)); nw = q @ V((0, -1, 0))
        h.arm("L", vm(L0, toe + sl * .06 + up_ * .085 - nw * .085, a), pole=h.d((.7, .3, -.6)), f=vm(h.d((0, -.2, -1)), nw * .75 - sl * .35 - up_ * .3, a), n=vm(h.d((-1, 0, 0)), -up_ - sl * .35, a), curl=.3 + .35 * a, thumb=.3, local=False)
        h.arm("R", vm(R0, vm(heel, p - nw * .06, lift) - sl * .11 + up_ * .05, a), pole=h.d((-.8, .3, -.5)), f=vm(h.d((0, -.2, -1)), sl * .85 + nw * .2 - up_ * .35, a), n=vm(h.d((1, 0, 0)), nw * .5 + sl * .3 - up_ * .1, a), curl=.3 + .45 * a, thumb=.3, local=False)
        h.lookat(p, .8); h.face(frown=.9, lid=.3 + blink(t, .35), jaw=.12 * (t > 9.95) * (t < 10.5)); camera(vm((-.75, -2.75, .82), (-.72, -2.5, .92), ez(t, 9.4, 10.9)), (-.5, 0, .84), 28, 0, t)
    return pose
def s_mic1():
    K = kitchen(108); G = fridge_camel(); M = microwave(); h = who("hero", "L"); sh = tr(shoe_prop(h)); tr(M["door"]); night(); area((-1.6, -1.6, 2.2), (-.6, 0, 1.1), .8, 30, (1, .85, .65)); M["dig"].body = "0:00"; M["lamp"].data.energy = 1.2
    def pose(t):
        o = bk(t, 9.75, 10.2, .7) * (1 - ez(t, 12.02, 12.3)); M["door"].rotation_euler = (0, 0, -math.radians(112) * o); camel_pose(G, t, look=-.42, chew=.4, lid=.3)
        h.root((-.33, -.42, 0), pi + .15); up = ez(t, 10.3, 10.85); inn = ez(t, 11.35, 11.8); out = ez(t, 11.92, 12.25); h.spine(.05 + .14 * inn - .1 * out, 0, -.1 * inn); h.stand()
        p = vm(vm((-.62, -.55, 1.0), (-.62, -.3, 1.36), up), (-.77, .3, 1.06), inn); a = vm(p, (-.62, -.1, 1.12), out); h.arm("L", a, pole=(-.6, -.6, -.8), f=(-.25, .8, -.35 - .3 * inn), n=(-.2, -.35, -1), curl=.75 - .5 * out, thumb=.4, local=False)
        h.arm("R", (-.26, -.06, .95), f=(0, -.12, -1), n=(1, 0, 0), curl=.3); q = V((-.78, .37, .968)); sh.location = vm(h.palm("L", .1, .05) - V((0, 0, .055)), q, ez(t, 11.75, 11.88)); sh.rotation_euler = (0, 0, mix(2.6, 2.2, inn))
        h.lookat(sh.location if t < 12.1 else (-.66, .2, 1.05), .85); h.face(frown=.8, lid=.25 + blink(t, .3)); camera(vm((-1.62, -1.42, 1.62), (-1.45, -1.3, 1.52), ez(t, 9.6, 12.3)), (-.42, .05, 1.2), 29, 0, t)
    return pose
def s_mic2():
    K = kitchen(108); M = microwave(); h = who("hero", "L"); sh = tr(shoe_prop(h)); tr(M["plate"]); h.root((3, 3, -9)); h.stand(); HU.clear(); [setattr(o, "hide_render", True) for o in h.ob.values()]; G = camel((0, 0, 0), -pi / 2); tr(*camel_track(G)); night(); M["lamp"].data.energy = 5; area((-1.2, -1.4, 1.7), (-.6, 0, 1.05), .6, 12, (1, .85, .65))
    def pose(t):
        a = max(0, t - 12.45) * 2.4; M["plate"].rotation_euler = (0, 0, a); sh.location = (-.78, .4, .973); sh.rotation_euler = (0, 0, a + .5); k = bk(t, 12.78, 13.25, .8)
        G["root"].location = (mix(.75, -.2, k), .04, -.3); camel_pose(G, t, look=.35, chew=.3, lid=.22, pitch=.14); G["head"].rotation_euler[0] = .12
        camera(vm((-.6, -.95, 1.17), (-.6, -.85, 1.16), ez(t, 12.3, 13.7)), (-.62, .2, 1.1), 30, 0, t, .003)
    return pose
def s_street():
    street(); K = van(); r = tr(K["root"]); tr(*K["wh"], K["wheel"]); h = who("hero", "L"); d = who("driver"); car(6.2, 8, (.6, .05, .04)); car(6.2, 14, (.75, .55, .05)); world((.4, .6, 1), 1.0, .35); clouds(); sun(4.8, (.5, -.65, .8))
    def pose(t):
        k = cl((t - 13.7) / 2.0); y = 3.5 + 20 * (1 - k) ** 2.2; pit = -.018 * ez(t, 15.0, 15.5) * (1 - ez(t, 15.65, 15.85)); r.location = (1.35, y, -.12); r.rotation_euler = (-pit * 1.5, 0, 0); [setattr(w, "rotation_euler", (y / .35, 0, 0)) for w in K["wh"]]; drive(d, (1.35, y, -.12), t, K, look=(-1, y - 3, 1.5))
        g = ez(t, 14.55, 14.95); u = min(t, 14.75) - 13.7; ph = u * 1.15 + .05; h.root((-1.15 + .35 * ez(t, 13.7, 14.8), 2.3 - 1.4 * u, 0), .25 + 1.15 * ez(t, 14.6, 15.0)); h.spine(.05)
        if t < 14.75: h.walk(ph, .3, .1)
        else: h.stand(.11)
        s = sin(ph * 2 * pi) * (1 - g); up = V((.34, -.32, 1.72 + .05 * sin(t * 13) * (t > 14.9) * (t < 15.6))); h.arm("L", vm((.26, -.05 - .2 * s, .98), up, g), pole=(.5, .6, -.5), f=vm((0, -.3, -1), (.1, -.25, 1), g), n=vm((-1, 0, 0), (0, -1, -.2), g), curl=.25); h.arm("R", (-.26, -.05 + .2 * s, .98), pole=(-.3, 1, 0), f=(0, -.3, -1), n=(1, 0, 0), curl=.4)
        h.lookat((1.2, y - 2.3, 1.5), .9 * g); h.face(lid=.2, jaw=.3 * g); camera(vm((-1.75, -2.5, .72), (-1.6, -2.2, .85), ez(t, 13.7, 16.1)), (-.15, 3, 1.35), 25, 0, t)
    return pose
def drive(d, o, t, K=None, look=None, side=.42, hands=True, steer=0):
    """someone in a front seat of the van whose root is at o"""
    ox, oy, oz = o; sit(d, ox + side, oy - .36, 0, oz + .93, oz + .62, -.06, .1, -.5)
    if hands:
        for sd, g in (("L", 1), ("R", -1)): a = (0.35 if g > 0 else pi - .35) + steer; d.arm(sd, (ox + side + .19 * cos(a), oy - .985 + .02, oz + 1.2 + .19 * sin(a) * .9 - .02), pole=(g, .3, -.7), f=(-g * .35, -.6, .75), n=(-g * .3, -.9, -.4), curl=1.0, thumb=.6, local=False)
    if look is not None: d.lookat(look)
def front(st):
    street(); K = van(); K["root"].location = (1.35, 3.5, -.12); tr(K["wheel"]); h = who("hero", "L"); d = who("driver"); world((.4, .6, 1), 1.0, .4); clouds(); sun(4.8, (.5, -.65, .8)); area((1.35, 2.35, 1.75), (1.35, 3.1, 1.3), .7, 42, (1, .93, .82)); [bpy.data.objects.remove(o) for o in bpy.data.objects if o.name.startswith("rmir")]
    return K, h, d, (1.35, 3.5, -.12)
def fcam(t, a, b, k=0): u = ez(t, a, b); camera(vm((1.35, -.25, 1.62), (1.35, .15, 1.6), u), (1.35, 3, 1.5), 43, 0, t, .008)
def pax(h, o, t, side=-.42): ox, oy, oz = o; sit(h, ox + side, oy - .36, 0, oz + .93, oz + .62, -.04, .1, -.5); seat_hands(h, oz + 1.08, -.3)
def s_drv():
    K, h, d, o = front(0)
    def pose(t):
        pax(h, o, t); h.lookat((1.8, 2.9, 1.55), ez(t, 16.2, 16.6)); h.face(jaw=talk(t, (17.15, 18.15)), brow=.5 * ez(t, 17, 17.3), lid=.1 + blink(t, .4)); p = ez(t, 17.0, 17.3); h.arm("R", vm((.8, 2.75, .98), (.86, 2.6, 1.36), p), pole=(-.6, .3, -1), f=(.35, -.5, .8), n=(.2, -.2, .9), curl=.2, local=False)
        k = ez(t, 17.75, 18.45); drive(d, o, t, K); d.lookat(vm((1.75, -3, 1.45), (.9, 2.85, 1.55), k), 1); d.face(lid=.42 - .3 * k, frown=.6, brow=.5 * k); fcam(t, 16.1, 18.6)
    return pose
def s_nope():
    K, h, d, o = front(0)
    def pose(t):
        pax(h, o, t); h.lookat((1.8, 2.9, 1.55)); h.face(lid=.1 + blink(t, .2), brow=.7 * ez(t, 19.3, 19.6), jaw=.15); drive(d, o, t, K); s = .28 * sin((t - 18.7) * 9) * (1 - ez(t, 19.3, 19.6)); d.lookat((.95, 2.8, 1.5), .8); d.head(s); p = ez(t, 19.2, 19.45); d.arm("R", vm((1.6, 2.5, 1.12), (1.45, 2.66, 1.38), p), pole=(-.7, .2, -1), f=(0, .05, 1), n=(-.15, 1, 0), curl=(.02, 1.5, 1.6, 1.6), thumb=1, local=False); d.face(jaw=talk(t, (18.95, 19.95)), lid=.25, frown=.3); fcam(t, 17, 19.2)
    return pose
def s_swap():
    K, h, d, o = front(1); the_cap(h)
    def pose(t):
        st = .06 * sin(t * 3); K["wheel"].rotation_euler = (math.radians(65), 0, st); drive(h, o, t, K, steer=st); y = kf(t, [(20.35, 0.), (20.75, -.9), (21.15, -.9), (21.5, 0.), (22.2, 0.)]); h.head(y, .05 * ez(t, 21.5, 21.8)); h.eyes(yaw=y * .35 if t < 21.4 else 0); h.face(lid=.0 + blink(t, .75), brow=1, jaw=.35 * (t < 21.4))
        pax(d, o, t); d.lookat(vm((2.2, 2.6, 1.5), (.95, -3, 1.45), ez(t, 21.4, 21.7)), .8); d.face(lid=.5, smile=.8); p = ez(t, 21.0, 21.25); q = .05 * sin((t - 21.2) * 14) * (t > 21.2); d.arm("L", vm((1.05, 3.0, .98), (1.1, 2.5, 1.33 + q), p), pole=(.5, .3, -1), f=(.05, -1, .1), n=(0, 0, -1), curl=(.05, 1.4, 1.5, 1.5), thumb=.8, local=False); fcam(t, 20.4, 22.2)
    return pose
def s_rev():
    street(); K = van(); r = tr(K["root"]); tr(*K["wh"]); h = who("hero", "L"); the_cap(h); d = who("driver"); u_ = who("uncle"); box("end2", (-8, -26, 0), (16, -24, 9.2), rough("endw2", (.86, .7, .45), .06, 1.5), bev=0); [box("ew", (-6.4 + 2.3 * k, -24.02, z), (-5.4 + 2.3 * k, -23.95, z + 1.4), pmat("ewd", (.03, .16, .45), .4), bev=0) for k in range(9) for z in (1.2, 4.1, 6.9)]; car(6.2, 2, (.6, .05, .04)); world((.4, .6, 1), 1.0, .35); clouds(); sun(4.8, (.45, .6, .85))
    def pose(t):
        u = t - 534 / 24; y = -9 + 9.5 * u + 1.2 * u * u; sw = .09 * sin(u * 5.5); r.location = (1.5 + .38 * sin(u * 5.5 - 1.2), y, -.12); r.rotation_euler = (.008 * sin(u * 23), .02 * sin(u * 11), -sw); [setattr(w, "rotation_euler", (y / .35, 0, 0)) for w in K["wh"]]; o = tuple(r.location); drive(h, o, t, K); h.head(-1.2); pax(d, o, t); d.head(.3)
        yy = 7.3; k = ez(t, 22.75, 23.3); u_.root((-.72 - .5 * bk(t, 22.9, 23.25), yy, .16 * sin(pi * cl((t - 22.9) / .35))), .75 + 1.6 * k * .8); u_.spine(-.12 * ez(t, 22.9, 23.2)); u_.leg("L", (.12, -.02, 0), toe=.2); u_.leg("R", (-.12, 0, 0), toe=-.2); g = ez(t, 22.85, 23.1)
        for sd, s in (("L", 1), ("R", -1)): u_.arm(sd, vm((s * .26, -.05, .8), (s * .42, -.3, 1.45), g), pole=(s, .4, -.5), f=vm((0, -.1, -1), (s * .5, -.3, .9), g), n=(-s * .5, -1, 0), curl=.2)
        u_.lookat((1.5, min(y, 11), 1.4), .9); u_.face(jaw=.8 * g, brow=g, lid=blink(t)); camera(vm((-.45, 11.6, .8), (-.4, 11.9, .9), k), vm((.55, 3, 1.35), (.35, 5, 1.3), k), 26, .03 * sin(u * 9), t, .012)
    return pose
def s_wed():
    yard(); K = van(); r = tr(K["root"]); tr(*K["wh"]); h = who("hero", "L"); the_cap(h); b = who("bride"); G = [(who("uncle"), -.35 + .6, 3.9, .1), (who("aunt"), 2.35, 3.0, -.5), (who("girl"), 1.65, 3.7, -.25), (who("cousin"), .95, 3.9, 0)]; world((.32, .3, .62), .75, .55); area((2.6, -4.6, 3.2), (.2, -.4, 1.2), 1.6, 190, (1, .78, .52)); area((-4, -3, 4), (-1, 0, 1), 2, 120, (.5, .6, 1)); area((1.2, 1.6, 3.3), (1.2, 3.6, 1), 1.5, 90, (1, .8, .55))
    ky = tr(em("keys")); met = pmat("km", (.8, .8, .82), .2, metal=1); bpy.ops.mesh.primitive_torus_add(major_radius=.026, minor_radius=.0035); q = bpy.context.object; q.data.materials.append(met); q.parent, q.rotation_euler = ky, (pi / 2, 0, 0); [box("key", (-.009 + .012 * i, -.002 + .005 * i, -.115), (.009 + .012 * i, .002 + .005 * i, -.028), met, ky, .002) for i in range(-1, 2)]; box("tag", (-.022, .012, -.14), (.022, .02, -.05), pmat("tag", (.9, .1, .05), .4), ky, .004); ky.scale = (1.5,) * 3
    def pose(t):
        k = cl((t - 24.0) / 1.05); y = .15 - 8.5 * (1 - k) ** 2; x = -1.18; r.location = (x, y, 0); r.rotation_euler = (.02 * ez(t, 24.8, 25.0) * (1 - ez(t, 25.05, 25.25)), 0, 0); [setattr(w, "rotation_euler", (y / .35, 0, 0)) for w in K["wh"]]; o = (x, y, 0); L = ez(t, 25.0, 25.3); g = ez(t, 25.6, 25.85)
        drive(h, o, t, K); h.root((x + .42 + .1 * L, y - .36, .93 + .1 - h.hipz), .75 * L); h.spine(.1 * L, .0, .2 * L); [h.leg(sd, (x + .42 + s * .1, y - .84, .64), pole=(0, -1, .6), local=False) for sd, s in (("L", 1), ("R", -1))]; kp = V((.3, -.72, 1.42)); h.arm("L", vm((x + .6, y - .95, 1.26), kp, L), pole=(.3, .3, -1), f=(.95, -.1, .05), n=(0, 0, -1), curl=(.7, .9, 1, 1), thumb=.8, local=False); h.arm("R", (x + .24, y - .95, 1.26), pole=(-.6, .2, -1), f=(.2, -.7, .6), n=(.2, -.9, -.3), curl=1, local=False)
        h.lookat((.75, -.75, 1.55), L); h.face(jaw=talk(t, (25.15, 26.05)), smile=.6, brow=.4, lid=blink(t, .4)); b.root((.86, -.72, 0), -pi / 2 + .28); b.spine(.0); b.stand(); bh = vm((.62, -.86, 1.0), (.42, -.75, 1.24), g); b.arm("R", bh, pole=(.3, -.5, -1), f=(-.85, .1, .35), n=(-.1, 0, 1), curl=.3 + .5 * ez(t, 25.9, 26.05), local=False); b.arm("L", (.2, -.16, 1.05), pole=(1, .4, -.3), f=(-.7, -.5, 0), n=(0, 0, 1), curl=.4)
        b.lookat((-.2, -.7, 1.5), 1); b.face(jaw=.5 * ez(t, 24.6, 24.9) * (1 - .5 * g), brow=1, lid=blink(t, 1.2)); dr = ez(t, 25.88, 26.0); p = h.palm("L", .1, .03) - V((0, 0, .02)); ky.location = vm(p, b.palm("R", .08, .04) + V((0, 0, .1)), dr); ky.rotation_euler = (.1 * sin(t * 13), .25 * sin(t * 11) * (1 - dr), .8)
        for i, (c, X, Y, yw) in enumerate(G):
            c.root((X, Y, .03 * abs(sin(t * 7 + i))), yw); c.stand(); w = .5 + .5 * sin(t * 14 + i)
            for sd, s in (("L", 1), ("R", -1)): c.arm(sd, (s * (.05 + .1 * w), -.36, 1.28 * c.hipz / .93), pole=(s, 0, -.8), f=(-s * .1, -.45, 1), n=(-s, -.1, 0), curl=.1)
            c.lookat((0, -.5, 1.4), .8); c.face(smile=1, jaw=.4 * abs(sin(t * 5 + i)))
        camera(vm((1.25, -4.3, 1.35), (.75, -2.75, 1.5), ez(t, 24.9, 25.7)), vm((.1, 0, 1.35), (.3, -.5, 1.42), ez(t, 24.9, 25.7)), 27, 0, t)
    return pose
def s_fok():
    K = kitchen(0, food=True); h = who("hero", "L"); tr(K["door"], K["milk"]); night()
    def pose(t):
        a = bk(t, 26.4, 26.95, .8); K["door"].rotation_euler = (0, 0, math.radians(18 + 92 * a)); camera(vm((-.1, -2.65, .95), (-.08, -2.35, 1.1), ez(t, 26.4, 28.5)), (-.02, 0, 1.18), 26, 0, t)
        h.root((-.52, -.5, 0), 1.0 - .85 * ez(t, 27.45, 27.75)); h.stand(); k = ez(t, 27.45, 27.75); h.arm("L", vm((.12, -.45, 1.12), (.22, -.32, 1.32), k), pole=(1, .3, -.7), f=vm((.1, -.9, .2), (-.75, -.45, .15), k), n=vm((-.5, 0, -.8), (-.1, .8, -.3), k), curl=mix(.3, 1.5, k), thumb=-.35 * k + .1); h.arm("R", (-.25, -.05, .94), f=(0, -.12, -1), n=(1, 0, 0), curl=.3)
        if k < .5: h.lookat((.45, .2, 1.3), .9 * (1 - k))
        else: h.head(-.05, .0); h.eyes((0, -2.3, 1.2))
        h.face(smile=1.2 * ez(t, 27.0, 27.4), lid=.2 + blink(t, .1), brow=.6)
    return pose
def dance(h, t, x, y, yaw, o=0, kind=0):
    b = (t * 2.05 + o) * 2 * pi; h.root((x + .05 * sin(b / 2), y, -.05 - .035 * cos(b)), yaw + .3 * sin(b / 4)); h.spine(.02, .1 * sin(b / 2), .12 * sin(b / 2)); [h.leg(sd, (s * .13, .03 * s * sin(b / 2), -h.pos.z + .05 * max(0, s * sin(b / 2))), toe=s * .2) for sd, s in (("L", 1), ("R", -1))]; H = h.hipz / .93
    for sd, s in (("L", 1), ("R", -1)):
        if kind == 0: h.arm(sd, (s * (.38 + .05 * sin(b / 2)), -.18, (1.68 + .06 * sin(b + s)) * H), pole=(s, .2, -.4), f=(s * .2 * sin(b), -.2, 1), n=(-s, -.3, 0), curl=.2)
        elif kind == 1: w = .5 + .5 * sin(b); h.arm(sd, (s * (.045 + .1 * w), -.34, 1.36 * H), pole=(s, 0, -.8), f=(0, -.4, 1), n=(-s, 0, 0), curl=.08)
        else: h.arm(sd, (s * .5, -.2, (1.32 + .1 * s * sin(b / 2)) * H), pole=(s * .3, .3, -1), f=(s * .8, -.2, .5), n=(0, -.4, 1), curl=.2)
    h.head(.1 * sin(b / 2), -.05, .12 * sin(b / 2)); h.face(smile=1, jaw=.45 * abs(sin(b / 4 + o)), brow=.6, lid=.2)
def drum(d, t, x, y, yaw, D):
    sit(d, x, y, yaw, .44, 0, .12); b = t * 4.1 * 2 * pi; D.location = d.at((0, -.42, .5 - d.pos.z)); D.rotation_euler = (-1.15, 0, yaw)
    for sd, s in (("L", 1), ("R", -1)): d.arm(sd, (s * .13, -.44 , .74 - d.pos.z + .06 * max(0, sin(b / 2 + (0 if s > 0 else pi)))), pole=(s, .2, -.4), f=(-s * .5, -.6, -.35), n=(0, -.2, -1), curl=.12)
    d.head(.1 * sin(b / 8), .12 + .06 * sin(b / 4)); d.face(smile=1, lid=.6)
def party(t, P, D):
    dance(P["bride"], t, 1.12, -1.75, -.15, .1, 0); dance(P["cousin"], t, -1.5, -1.6, .25, .3, 0); dance(P["girl"], t, -.62, -2.75, 2.6, .5, 1); drum(P["driver"], t, 1.85, -.85, -.5, D)
def s_salon():
    salon(); h = who("hero", "L"); P = {n: who(n) for n in ("bride", "cousin", "girl", "driver", "uncle", "aunt", "grandma")}; D = tr(darbouka((0, 0, 0))); st = pmat("stool", (.2, .1, .05), .5); box("stl", (1.65, -1.05, 0), (2.05, -.65, .42), st, bev=.03); C = confetti(130); tr(*C); world((.6, .5, .45), .35, .45)
    def pose(t):
        confetti_pose(C, t); party(t, P, D); sit(h, 0, .22, 0, .47); seat_hands(h, .64); h.head(0, .02); h.eyes((0, -4, 1.2)); h.face(lid=.42 + blink(t, .5))
        sit(P["uncle"], -.62, .22, .15, .47); u = P["uncle"]; w = .5 + .5 * sin(t * 13); [u.arm(sd, (s * (.05 + .1 * w), -.34, 1.2), pole=(s, 0, -.8), f=(0, -.45, 1), n=(-s, 0, 0), curl=.08) for sd, s in (("L", 1), ("R", -1))]; u.lookat((-.8, -2, 1.3), .7); u.face(smile=1, jaw=.3)
        sit(P["aunt"], .62, .22, -.35, .47, sc=.12); a = P["aunt"]; seat_hands(a, .66); a.arm("R", (-.1, -.15, a.hipz + .62), pole=(-1, 0, -.4), f=(.35, -.2, .9), n=(0, 1, -.1), curl=.1); a.lookat((1.2, -1.7, 1.4), .6); a.face(jaw=.95 * abs(sin(t * 22)) * .5 + .4, lid=.5)
        g = P["grandma"]; g.root((-.98, -.62, 0), .25); g.stand(.08); g.spine(.08, .08 * sin(t * 6.4)); [g.arm(sd, (s * .13, -.02, .72), pole=(0, 1, 0), f=(0, 0, -1), n=(-s, 0, 0)) for sd, s in (("L", 1), ("R", -1))]; g.head(.2, 0, .1 * sin(t * 6.4)); g.face(smile=1)
        k = ez(t, 29.05, 29.95); camera(vm((0, -1.35, 1.24), (.0, -5.4, 2.05), k), vm((0, .2, 1.12), (0, -.6, 1.05), k), mix(34, 25, k), 0, t)
    return pose
def night_camel(at, yaw):
    """the same camel, woken up: dressing gown and nightcap"""
    G = camel(at, yaw); r = G["root"]; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.parent and (o.parent in G["legs"])]
    ro = pmat("robe", (.05, .09, .3), .85); b_ = next(n for n in ro.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b_.inputs["Sheen Weight"].default_value = .4; tm = pmat("robet", (.75, .6, .3), .7)
    o = lathe("robe", [(.44, -r.location.z + .02), (.43, .2), (.4, .5), (.34, .74), (.345, .8), (.33, .98), (.26, 1.1), (.185, 1.17), (.165, 1.2)], ro, r, 96, (.08, .3, 0)); me = o.data
    for v in me.vertices: a = math.atan2(v.co.y, v.co.x); k = 1 + .035 * sin(a * 11) * cl((.85 - v.co.z) / .5); v.co.x *= k; v.co.y *= k * .95
    lathe("belt", [(.352, .735), (.368, .75), (.368, .8), (.352, .815)], tm, r, 64, (.08, .3, 0)); lathe("col", [(.21, 1.12), (.235, 1.15), (.215, 1.19), (.17, 1.215)], tm, r, 64, (.09, .285, 0))
    wire([(.08, -.065, .78), (.04, -.09, .66), (.03, -.095, .5)], .014, tm, r); wire([(.08, -.065, .78), (.13, -.09, .68), (.15, -.095, .55)], .014, tm, r); wire([(.09, .06, 1.17), (.085, -.02, .98), (.08, -.045, .8)], .013, tm, r)
    H = G["head"]; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.parent == H and o.name.split(".")[0] == "h"]
    c = pmat("ncap", (.1, .2, .5), .85); w = pmat("ncapw", (.8, .68, .42), .95); P = [((-.02, 0, .13), .098), ((-.035, 0, .2), .085), ((-.075, .01, .27), .062), ((-.14, .03, .3), .043), ((-.2, .05, .27), .03), ((-.235, .06, .2), .02)]
    n = neck_curve([p for p, _ in P], [q for _, q in P], c, H); [lathe("ns", [(R_ + .001, 0), (R_ + .004, .006), (R_, .02)], w, H, 40, (x_, y_, z_)) for R_, x_, y_, z_ in ((.094, -.025, 0, .17), (.083, -.038, .001, .208))]; lathe("nb", [(.095, .0), (.112, .005), (.116, .025), (.108, .045), (.095, .05)], w, H, 48, (-.02, 0, .118)); ell("pom", (-.24, .062, .17), (.04, .04, .04), w, H); return G
def fridge_man(h, t, k=0):
    """he lives in there now: on the drawer, knees up, milk in hand"""
    sit(h, .53, .34, 0, .43, .0, .16, .1, -.42); h.arm("R", (-.2, -.24, .48 + .93 - h.hipz + .0), pole=(-1, .1, -.6), f=(.6, -.7, -.1), n=(.2, 0, -1), curl=.35)
def s_cop():
    K = kitchen(0); h = who("hero", "L"); mk = tr(milk()); G = night_camel((.4, -1.12, .1), pi); tr(*camel_track(G)); STR.append((wire([(0, 0, 0)] * 4, .006, pmat("straw", (.9, .06, .05), .3)), mk, h)); tr(K["door"]); night(); area((.45, .35, 1.8), (-.1, -1, 1.5), .5, 6, (.85, .95, 1))
    def pose(t):
        a = bk(t, 32.0, 32.6, .9); dg = 3 + 112 * a; K["door"].rotation_euler = (0, 0, math.radians(dg)); w = ez(t, 32.75, 32.95); camel_pose(G, t, look=-.12 * (1 - w) + .02, pitch=.14 - .1 * w, chew=0, lid=.5 * (1 - w) + .02); G["jaw"].rotation_euler = (0, .08 + .42 * w, 0); G["root"].location.y = -1.3 + .22 * ez(t, 31.9, 32.6)
        fridge_man(h, t); man_drink(h, mk, t); h.lookat((.3, -1.2, 1.5), .75 * ez(t, 32.5, 32.75) + .05); h.face(lid=.3 + blink(t, .2), brow=.2, jaw=0)
        camera((.12, .68, 1.27), (.47, -.9, 1.33), 16, 0, t); S.view_settings.exposure = .1
    return pose
def man_drink(h, mk, t, up=0):
    z = h.H("head").z; m = V((.53 - .06, -.02 - .03 * up, z - .37 + .1 * up)); mk.location = m; mk.rotation_euler = (0, 0, .15)
    h.arm("L", m + V((.115, .055, .09)), pole=(1, .2, -.7), f=(-.75, -.6, .05), n=(-.6, .5, 0), curl=.75, thumb=.4, local=False)
def s_him():
    K = kitchen(108); h = who("hero", "L"); mk = tr(milk()); G = night_camel((-.5, -.8, .1), 1.95); tr(*camel_track(G)); STR.append((wire([(0, 0, 0)] * 4, .006, pmat("straw", (.9, .06, .05), .3)), mk, h)); night(); area((-1.5, -2.2, 2.0), (-.3, -.7, 1.5), .8, 20, (1, .85, .65))
    def pose(t):
        see = ez(t, 34.15, 34.3); n = kf(t, [(35.75, 0), (36.0, 1), (36.35, .2)]); camel_pose(G, t, look=-.1, pitch=.1 + .34 * n, chew=0, lid=.25 + .4 * n); G["jaw"].rotation_euler = (0, mix(.42 * (1 - ez(t, 34.9, 35.2)), .4, talk(t, (35.5, 36.35))) if t > 35.4 else .42 * (1 - ez(t, 34.9, 35.2)), 0)
        fridge_man(h, t); man_drink(h, mk, t, ez(t, 36.0, 36.25)); h.lookat(vm((.5, -2.2, 1.1), (-.35, -.65, 1.55), see), .85, pitch=.18 * kf(t, [(36.1, 0), (36.3, 1), (36.5, .3)])); h.face(lid=.35 - .3 * see * (1 - ez(t, 35.6, 35.9)) + blink(t, .5), brow=.9 * see, jaw=0)
        q = ez(t, 33.3, 35.4); camera(vm((.32, -1.9, 1.16), (-.06, -2.95, 1.3), q), vm((.42, 0, 1.08), (-.06, 0, 1.22), q), mix(31, 28, q), 0, t)
    return pose
def s_cmoz():
    st = beach(); G = camel((-.42, .35, -.1), .2); tr(*camel_track(G)); r = G["root"]; H = G["head"]; wd = pmat("chw", (.42, .22, .09), .5, coat=.3); c1, c2 = pmat("ch1", (.9, .87, .8), .8), pmat("ch2", (.85, .16, .08), .8)
    for i in range(7):
        x = -.42 + .12 * i; m = c2 if i % 2 else c1; box("cs", (x, .02, .37), (x + .12, .7, .4), m, r, bev=0); b = box("cbk", (x, -.012, 0), (x + .12, .012, .75), m, r, bev=0); b.location = (0, .7, .38); b.rotation_euler = (-.3, 0, 0)
    for x in (-.45, .45): wire([(x, -.02, -.0), (x, .02, .4), (x, .7, .4), (x, .95, 1.2)], .022, wd, r); wire([(x, .75, .0), (x, .4, .39)], .022, wd, r); box("arm", (x - .04, .05, .6), (x + .04, .75, .63), wd, r); wire([(x, .1, .4), (x, .1, .6)], .018, wd, r)
    [setattr(o, "hide_render", True) for o in bpy.data.objects if o.parent == H and o.name.split(".")[0] == "h"]
    sg = pmat("sung", (.008, .008, .01), .05, coat=1); fr = pmat("sunf", (.85, .3, .03), .3, coat=.6)
    for s in (1, -1): ell("lens", (.2, s * .082, .068), (.02, .062, .05), sg, H, (0, 0, s * .45)); ell("lensf", (.194, s * .082, .068), (.019, .071, .059), fr, H, (0, 0, s * .45)); wire([(.19, s * .13, .075), (.1, s * .15, .09), (-.02, s * .125, .1)], .007, fr, H)
    wire([(.215, -.03, .08), (.225, 0, .088), (.215, .03, .08)], .008, fr, H)
    hs = pmat("straw_h", (.78, .55, .24), .8); hb = pmat("hband", (.7, .04, .05), .6); hat = lathe("hat", [(.27, .0), (.275, .01), (.2, .03), (.115, .025), (.11, .05), (.1, .12), (.07, .145), (.01, .15)], hs, H, 64, (-.03, 0, .135)); hat.rotation_euler = (0, -.14, 0); q = lathe("hatb", [(.118, .027), (.116, .06)], hb, H, 64, (-.03, 0, .135)); q.rotation_euler = (0, -.14, 0)
    st.location = (.42, .3, .5); st.rotation_euler = (0, 0, pi / 2 - .25); mk = milk((.4, .3, .385)); mk.rotation_euler = (0, 0, .2); straw_from(mk, G)
    def pose(t):
        k = t - 36.6; camel_pose(G, t, look=.12 + .1 * sin(k * 2.2), pitch=.06, chew=.7, lid=.3); camera(vm((.12, -3.5, 1.2), (.05, -2.75, 1.22), ez(t, 36.6, 38.7)), vm((.1, 0, 1.12), (.0, 0, 1.12), ez(t, 36.6, 38.7)), 28, 0, t)
    return pose
# ================================================================== bake + render
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
CUT_F = F0; pose = globals()["s_" + name](); S = bpy.context.scene; S.render.resolution_percentage = SC; S.render.fps = FPS; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .4; S.render.use_persistent_data = True; S.render.image_settings.file_format = "PNG"; S.cycles.use_adaptive_sampling = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 12
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; os.makedirs(OUT, exist_ok=True)
want = list(range(F0, F1 + 1, STEP)); need = sorted({g for f in want for g in (f - 1, f, f + 1)})
for f in need:
    CUR[0] = f; pose(max(S0, min(S1 - 1, f)) / FPS if f < S0 else f / FPS)
    for h in HU: h.key(f)
    for o in TR:
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
        if o.type == "CAMERA": o.data.keyframe_insert("lens", frame=f)
    if STR: bpy.context.view_layer.update(); straw_pose()
for f in want:
    if name == "mic2":
        c = next(o for o in bpy.data.objects if o.type == "FONT").data; c.body = "0:00" if f / 24 < 12.47 else "3:00" if f / 24 < 13.05 else "2:59"
    S.frame_set(f); S.render.filepath = os.path.join(OUT, f"f{f:04d}.png"); bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
