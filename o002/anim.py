"""O002 Clio vs louage. usage: blender -b -P anim.py -- anim <out dir> <scale%> <samples> <first> <last>   (24 fps, a chunk stays inside one shot)
   or  -- still <out dir> <scale%> <samples> f1,f2,...   each frame builds its own shot"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mods import *
from mathutils import Quaternion as Q
CUT = [round(t * 24) for t in (0, 2.44, 3.30, 5.52, 7.18, 8.86, 10.58, 12.04, 14.08, 16.0, 19.27, 21.07, 23.83, 24.87, 26.57, 28.55, 32.53, 34.11, 37.67, 40.25, 42.67, 49.59)]
SH = 8 / 24; CUT = [c + 8 * (k > 5) for k, c in enumerate(CUT)]; CUT[-1] = 1165   # the longer "quatre roues motrices" pushes everything after it by 8 frames
exp = math.exp
def ss(a, b, t): x = max(0, min(1, (t - a) / (b - a))) if b != a else float(t >= a); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def mixv(a, b, k): return V(a) * (1 - k) + V(b) * k
def hit(t, t0, a=1, d=7, w=26): u = t - t0; return 0 if u < 0 else a * exp(-d * u) * cos(w * u)
def drop(t, t0, h=5, d=.3): u = (t0 - t) / d; return 0 if u <= 0 else h * min(u, 1.4) ** 1.0 * (1 if u < 1.4 else 1)
def key(o, f, loc=None, rot=None, sc=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if sc is not None: o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc; o.keyframe_insert("scale", frame=f)
def show(o, f, on):
    for q in [o, *o.children_recursive]: q.hide_render = not on; q.keyframe_insert("hide_render", frame=f)
def val(d, p, f, v): setattr(d, p, v); d.keyframe_insert(p, frame=f)
def soft(name, c, e, a=1.0, pw=1.6):
    """a glow / puff: an emitting ball that fades to nothing at its edge"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); o, em_, tp, mx, lw, iv, p, mu = [N.new("ShaderNode" + k) for k in ("OutputMaterial", "Emission", "BsdfTransparent", "MixShader", "LayerWeight", "Math", "Math", "Math")]
    em_.inputs[0].default_value = (*c, 1); em_.inputs[1].default_value = e; lw.inputs[0].default_value = .5; iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; p.operation = "POWER"; p.inputs[1].default_value = pw; mu.operation = "MULTIPLY"; mu.inputs[1].default_value = a
    L.new(lw.outputs["Facing"], iv.inputs[1]); L.new(iv.outputs[0], p.inputs[0]); L.new(p.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], mx.inputs[0]); L.new(tp.outputs[0], mx.inputs[1]); L.new(em_.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def glow(name, at, r, c, e, parent=None, a=.95, pw=4): o = ell(name, at, (r,) * 3, soft(name + "m", c, e, a, pw), parent); o.visible_shadow = False; o.visible_diffuse = False; return o
class Rider(Human):
    """a person who belongs to a car: posed in the car's own space, moves with it"""
    def __init__(s, n, car): super().__init__(n); s.r.parent = car
    def key(s, f):
        r = s.r; m = s.root0; r.rotation_mode = "XYZ"; r.location = m.translation; r.rotation_euler = m.to_euler(); r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
        for n in s.used:
            p = r.pose.bones[n]; q = s.q.get(n, Q()).copy()
            if q.dot(p.rotation_quaternion) < 0: q.negate()
            p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=f)
        for kb in s.kb: kb.value = max(0, min(1, s.sm)); kb.keyframe_insert("value", frame=f)
def turbo(parent):
    g = em("turbo", (0, 0, 0), parent); al = pmat("tal", (.72, .73, .76), .28, metal=1); hot = pmat("thot", (.5, .26, .12), .35, metal=1); red = pmat("tred", (.8, .02, .02), .3, metal=.6, coat=1); dk = pmat("tdk", (.02, .02, .02), .5)
    for y, m, s in ((-.17, al, 1), (.2, hot, -1)):
        c = bpy.data.curves.new("snail", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .1, 8; p = c.splines.new("POLY"); n = 44; p.points.add(n)
        for i in range(n + 1): u = min(1, i / 38); a = -2 * pi * u; r = .17 + .08 * u; k = max(0, i - 38) * .035; p.points[i].co = (s * r * cos(a), y, .33 + r * sin(a) - k, 1); p.points[i].radius = .35 + .75 * u
        c.materials.append(m); c.use_fill_caps = True; o = bpy.data.objects.new("snail", c); bpy.context.scene.collection.objects.link(o); o.parent = g
        q = lathe("hub", [(0, -.07), (.24, -.07), (.24, .07), (0, .07)], m, g, 40, (0, y, .33)); q.rotation_euler = (pi / 2, 0, 0)
    q = lathe("in", [(.13, 0), (.15, .16), (.2, .2), (.19, .21), (.14, .17), (.115, 0)], red, g, 48, (0, -.22, .33)); q.rotation_euler = (pi / 2, 0, 0); q = lathe("cen", [(0, -.1), (.1, -.1), (.1, .1), (0, .1)], dk, g, 32, (0, .02, .33)); q.rotation_euler = (pi / 2, 0, 0)
    w = em("imp", (0, -.33, .33), g); ell("nut", (0, 0, 0), (.035, .05, .035), al, w)
    for i in range(9): a = 2 * pi * i / 9; b = box("bl", (.02, -.012, -.02), (.135, .012, .035), al, w, .003); b.rotation_euler = (.5, a, 0)
    g["w"] = 1; return g, w
def bonnet(K):
    """cut the bonnet out of the body so it opens, with a real engine bay under it"""
    r = K["root"]; q = next(o for o in r.children if o.type == "MESH" and o.data.materials[0].name.startswith("cpaint")); pick = [p.index for p in q.data.polygons if p.center.z > .74 and -1.72 < p.center.y < -.86 and abs(p.center.x) < .665 and p.normal.z > .6]
    h = em("bonnet", (0, -.86, .97), r); o = q.copy(); o.data = q.data.copy(); bpy.context.scene.collection.objects.link(o); keep = set(pick)
    for ob, inv in ((o, False), (q, True)):
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.index in keep) == inv], context="FACES"); bm.to_mesh(ob.data); bm.free()
    o.data.transform(Matrix.Translation((0, .86, -.97))); o.parent, o.location, o.name = h, (0, 0, 0), "bonnetskin"; sd = o.modifiers.new("t", "SOLIDIFY"); sd.thickness, sd.offset = .02, -1
    dk, al, bl, rd = pmat("bay", (.03, .03, .034), .6), pmat("bayal", (.6, .61, .64), .35, metal=1), pmat("baybk", (.012, .012, .014), .3, coat=.5), pmat("bayrd", (.7, .02, .02), .35, coat=.6); g = em("bayg", (0, 0, 0), r)
    box("tray", (-.62, -1.66, .3), (.62, -.88, .4), dk, g); box("fw", (-.64, -.9, .4), (.64, -.87, .92), dk, g); box("fr", (-.4, -1.68, .4), (.4, -1.64, .72), dk, g); [box("wl", (s * .63 - .012, -1.6, .4), (s * .63 + .012, -.88, .78), dk, g) for s in (1, -1)]
    box("blk", (-.1, -1.42, .4), (.42, -1.0, .66), al, g, .03); box("cov", (-.07, -1.36, .66), (.39, -1.06, .72), bl, g, .025); [lathe("cap", [(0, 0), (.028, 0), (.028, .03), (0, .03)], rd, g, 20, (.02 + .11 * i, -1.21, .72)) for i in range(4)]
    box("bat", (-.56, -1.1, .4), (-.3, -.92, .66), bl, g, .015); box("batt", (-.56, -1.1, .655), (-.3, -.92, .675), rd, g, .006); [wire([(-.52 + .08 * i, -1.02, .67), (-.3, -1.05, .74), (-.05, -1.12, .7)], .009, m, g) for i, m in ((0, rd), (2, bl))]; wire([(.4, -1.5, .5), (.3, -1.52, .66), (0, -1.5, .7), (-.2, -1.45, .62)], .03, bl, g); return h
def v12(parent):
    g = em("v12", (0, 0, 0), parent)
    for o in load("moteur.glb", 1.25, 0): o.parent = g; [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.6)
    return g
def mirror(parent):
    g = em("retro", (0, 0, 0), parent); bk = pmat("mbk", (.012, .012, .014), .35, coat=.6); mm = pmat("mglass", (.95, .96, .97), .0, metal=1)
    b = box("mb", (-.165, -.03, -.078), (.165, 0, .078), bk, g, .022); q = box("mr", (-.153, .0005, -.066), (.153, .003, .066), mm, g, .001); return g
def chicha(parent, at=(0, 0, 0)):
    """water pipe: glass vase, brass stem, tray, clay bowl, foil, coals"""
    g = em("chicha", at, parent); au = pmat("chau", (.83, .55, .16), .22, metal=1, coat=.4); gl = pmat("chgl", (.03, .16, .5), .06, coat=1); ri = pmat("chri", (.9, .62, .15), .25, metal=1); cl = pmat("chcl", (.5, .16, .07), .6); fo = pmat("chfo", (.8, .8, .82), .3, metal=1)
    lathe("cv", [(0, 0), (.07, 0), (.078, .02), (.074, .06), (.05, .11), (.03, .15), (.026, .18), (0, .18)], gl, g, 48); [lathe("cr", [(a, z), (a + .004, z + .004), (a, z + .008)], ri, g, 40) for a, z in ((.0775, .02), (.0715, .065), (.033, .14))]
    lathe("cs", [(.03, .17), (.034, .185), (.018, .2), (.012, .24), (.024, .262), (.012, .284), (.01, .33), (.022, .346), (.01, .362), (.01, .4), (0, .4)], au, g, 32); lathe("ct", [(0, .392), (.07, .388), (.078, .398), (.076, .402), (0, .397)], au, g, 40)
    lathe("cb", [(0, .4), (.016, .4), (.018, .43), (.036, .455), (.038, .478), (0, .478)], cl, g, 32); lathe("cf", [(.0385, .468), (.041, .472), (.039, .483), (0, .486)], fo, g, 32)
    for i, (x, y) in enumerate(((.012, .01), (-.014, .006), (.002, -.016))): q = box("coal", (x - .011, y - .011, .486), (x + .011, y + .011, .504), pmat("coal", (1, .16, .02), .8, emit=16), g, .004); q.rotation_euler = (0, 0, i)
    g["port"] = 1; return g
def hose(parent, a, b, mid):
    """the pipe's hose + mouthpiece; b = where he holds it"""
    m = pmat("hosem", (.42, .015, .03), .55); au = bpy.data.materials["chau"]; o = wire([a, mid[0], mid[1], b], .0105, m, parent); return o
SEAT = .43
PAX = [("cousin", .10, .13, .1), ("aunt", -.52, .13, .1), ("khalti", -.16, 1.05, .2), ("girl", .52, 1.05, .28)]
class Scene:
    def __init__(s, i):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        s.i, s.f0, s.f1 = i, CUT[i], CUT[i + 1]; s.sh = SH if i > 5 else 0; s.t0, s.t1 = s.f0 / 24 - s.sh, s.f1 / 24 - s.sh; dusk(.75); s.E = autoroute(); s.v = 33
        s.C = clio(); s.L = hiace(); s.hero = Rider("hero", s.C["root"]); s.cam = cam((0, 0, 0), (0, -1, 0), 30); s.cam.rotation_mode = "XYZ"; s.cam.data.sensor_fit = "VERTICAL"; s.cam.data.sensor_height = 36; s.fl = [glow("hflash", (g * .635, -2.76, .82), .62, (1, .95, .86), 4, s.L["root"], .9, 8) for g in (1, -1)]; s.prev = None
        fillr = area((-4, -7, 5), (0, 0, 1), 5, 200, (1, .86, .72)); fillr.parent = None; q = area((.30, -.86, 1.27), (.43, .0, 1.1), .25, 9, (1, .82, .66)); q.parent = s.C["root"]; q.visible_camera = False; q.visible_glossy = False
    def frames(s): return range(s.f0 - 1, s.f1 + 1)
    def drive(s, f, v=None, slip=1.0, roll=1.1):
        v = v or s.v; t = f / 24 - s.sh; key(s.E, f, loc=(0, v * (t - (s.t0 + s.t1) / 2), 0))
        for K, k in ((s.C, slip), (s.L, 1)):
            for w in K["wh"]: key(w, f, rot=((f - s.f0) * roll * k, 0, 0))
    def car(s, K, f, x, y, z=0, pitch=0, roll=0, yaw=0, piv=(0, 1.29, .3), jit=1):
        t = f / 24; p = V(piv); R = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-pitch, 3, "X") @ Matrix.Rotation(roll, 3, "Y"); z += jit * (.006 * sin(t * 23 + x) + .004 * sin(t * 37)); key(K["root"], f, loc=V((x, y, z)) + p - R @ p, rot=R.to_euler())
    def look(s, f, loc, at, lens=30, shake=0):
        t = f / 24; loc = V(loc) + V((sin(t * 41) + sin(t * 67), sin(t * 53), sin(t * 47) + sin(t * 71))) * .012 * shake; e = (V(at) - loc).to_track_quat("-Z", "Y").to_euler("XYZ", s.prev or s.cam.rotation_euler); s.prev = e.copy(); key(s.cam, f, loc=loc, rot=e); s.cam.data.lens = lens * 1.16; s.cam.data.keyframe_insert("lens", frame=f)
    def flash(s, f, on, z=.45): [key(o, f, sc=[max(on, .02) * x for x in (z,) * 3]) for o in s.fl]; [val(s.L["hl%d" % g], "energy", f, 60 + 1100 * on) for g in (1, -1)]
    def driver(s, f, **k):
        """the Clio's man: wheel in both hands. look= world-ish point in car space, face words"""
        h = s.hero; t = f / 24; st = k.pop("steer", .04 * sin(t * 5)); sit(h, .43, .02, 0, SEAT, .24 + SEAT - .5, k.pop("lean", -.1), .1, -.5); wave = k.pop("hand", None)
        grip(h, "L", (.43, -.5, .9), .3 + st, .19)
        if wave is None: grip(h, "R", (.43, -.5, .9), pi - .3 + st, .19)
        else: h.arm("R", wave[0], pole=(-.8, .3, -.8), f=wave[1], n=wave[2], curl=wave[3] if len(wave) > 3 else .15, thumb=.1, local=False)
        lk = k.pop("at", None); yw, pt, rl = k.pop("yaw", 0), k.pop("pitch", 0), k.pop("roll", 0)
        if lk is not None: h.lookat(lk, .85, pt, rl)
        else: h.head(yw, pt, rl)
        h.face(**k); h.key(f)
    def crew(s, uncle=True):
        s.kl = area((.2, -1.85, 1.42), (.45, -.85, 1.6), .25, 13, (1, .8, .6)); s.kl.parent = s.L["root"]; s.kl.visible_camera = s.kl.visible_glossy = False; s.d = Rider("driver", s.L["root"]); s.u = Rider("uncle", s.L["root"]); s.px = [(Rider(n, s.L["root"]), x, y, z) for n, x, y, z in PAX]; s.pax(s.f0 - 1)
        s.ch = chicha(s.L["root"], (-.42, -1.33, 1.02)); s.ho = None; s.sm = puffs(s, 16, 9, "chsm", (.86, .84, .84), .5, .075)
        for o, *_ in s.sm: o.parent = s.L["root"]
        rl = area((0, .1, 1.93), (0, .5, 1.2), .7, 9, (1, .82, .62)); rl.parent = s.L["root"]; rl.visible_camera = rl.visible_glossy = False
    def pax(s, f, k=0, t=0):
        for i, (h, x, y, z) in enumerate(s.px):
            sw = k * sin(t * 2 * pi + i * .4); b = k * (.5 + .5 * sin(t * 4 * pi)); sit(h, x, y, 0, .87 + z, .43 + z, .02 * b, .07, -.4); h.spine(0, .09 * sw, 0)
            for sd, g in (("L", 1), ("R", -1)): h.arm(sd, V((x + g * .08, y - .36, 1.09 + z)) + V((-g * .05, 0, .3 + .05 * b)) * float(k > .5 and i % 2 == 0), pole=(g, .4, -.3), f=(-g, -.3, .8 * float(k > .5 and i % 2 == 0)), n=(-g * .3, .6, -.6), curl=.2, local=False)
            if i == 0:
                [h.arm(sd, (x + g * .07, y - .34, 1.06 + z), pole=(g, .4, -.3), f=(-g, -.3, 0), n=(0, .3, -1), curl=.3, local=False) for sd, g in (("L", 1), ("R", -1))]; br = .5 + .5 * sin(t * 2 * pi * .45); h.head(.12, -.40 - .05 * br, .34); h.face(lid=1, jaw=.55 + .4 * br, brow=.2); h.key(f); continue
            h.head(.1 * sin(i * 2) + .1 * sw, .03 + .15 * b, .16 * sw); h.face(smile=.7, lid=.2 + .3 * k, jaw=.4 * b * (i % 2)); h.key(f)
    def hosing(s, f):
        """rebuild the hose end from his hand: 4 control points, keyed"""
        g = s.ch.location + V((.03, -.01, .19)); e = s.u.palm("R", .07, .03)
        if not s.ho:
            s.ho = wire([(0, 0, 0)] * 4, .0105, pmat("hosem", (.42, .015, .03), .55), s.L["root"]); s.mp = lathe("mp", [(0, -.03), (.012, -.03), (.013, .02), (.007, .05), (.006, .10), (0, .10)], bpy.data.materials["chau"], s.L["root"], 20)
        P = (g, g + V((.05, -.07, -.05)), mixv(g, e, .55) + V((.02, -.08, -.13)), e)
        for q, p in zip(s.ho.data.splines[0].bezier_points, P): q.handle_left_type = q.handle_right_type = "AUTO"; q.co = p; q.keyframe_insert("co", frame=f)
        n = s.ho.data.splines[0].bezier_points
        for i in range(4):
            tg = (V(P[min(3, i + 1)]) - V(P[max(0, i - 1)])) / 6; n[i].handle_left_type = n[i].handle_right_type = "FREE"; n[i].handle_left = V(P[i]) - tg; n[i].handle_right = V(P[i]) + tg; n[i].keyframe_insert("handle_left", frame=f); n[i].keyframe_insert("handle_right", frame=f)
        m = s.u.H("head") + V((0, -.12, -.02)); d_ = (m - e).normalized(); key(s.mp, f, loc=e, rot=d_.to_track_quat("Z", "Y").to_euler())
    def ldriver(s, f, y=0, sing=0, sip=0, wave=0, calm=1):
        d = s.d; t = f / 24; b = .5 + .5 * sin(t * 2 * pi * 2.1); sit(d, .475, -.80, 0, .87, .43, -.05, .11, -.46); grip(d, "L", (.477, -1.29, 1.29), .2 + .1 * sin(t * 6.6) * sing, .19)
        if wave: d.arm("R", (.16, -1.25, 1.60 + .03 * sin(t * 14)), pole=(-.8, .3, -.8), f=(0, -.2, 1), n=(0, -1, 0), curl=.08, thumb=.1, local=False)
        else: grip(d, "R", (.477, -1.29, 1.29), pi - .2, .19)
        d.head(.12 * sing * sin(t * 6.6), .03 - .1 * sing * b, .16 * sing * sin(t * 6.6)); d.face(jaw=.7 * sing * b, lid=.35 + .5 * sing, brow=sing, smile=.6); d.key(f)
        s.smoker(f, -.50, .08)
        c = V((-.98, -.72, 1.52))   # his smoke streams out of the open window
        for o, ph, a, b, k in s.sm: w = (t / 1.1 + ph) % 1; key(o, f, loc=c + V((-.10 - .42 * w + .08 * a, 3.4 * w * k, .30 * w + .12 * b * w)), sc=.5 * k * (.12 + w) * (1 - w) ** .7); o.visible_shadow = False
    def smoker(s, f, x, draw=1.0, blow=0.0, beat=0.0, still=False):
        """chicha man: hose in the right hand, draw = mouthpiece at his lips"""
        u = s.u; t = f / 24; sit(u, x, -.80, 0, .87, .43, .0, .1, -.46); u.spine(0, .03 * beat, 0); mo = u.H("head") + V((0, -.135, 0)); h = mixv((x - .10, -1.17, 1.30), (mo.x - .07, mo.y - .085, mo.z - .085), draw)
        u.arm("R", h, pole=(-.9, .1, -.8), f=(.55, .25, .8), n=(.75, .1, -.4), curl=.95, thumb=.6, local=False); u.arm("L", (x + .10, -1.16, 1.09), pole=(1, .4, -.3), f=(-.6, -.7, 0), n=(0, .3, -1), curl=.3, local=False)
        u.head(.08 * beat, .02 - .22 * blow - .06 * draw, .06 * beat); u.face(jaw=.22 * blow + .06 * draw, lid=.5 + .35 * blow, brow=.5 * blow, smile=.5 * (1 - blow)); u.key(f); return u
def sh_open(s, t, f):  # 0-2.44  cruising, then the louage arrives like a rocket
    y = lerp(62, 5.9, ss(1.72, 2.14, t) ** 1.0) + hit(t, 2.14, -.45, 6, 16); s.drive(f); s.car(s.C, f, LX, 0); s.car(s.L, f, LX - .1, y, pitch=hit(t, 2.14, -.05, 5, 18)); s.flash(f, float(t > 1.5 and int(t * 9) % 2 == 0))
    s.look(f, mixv((-2.9, -6.3, .75), (-2.6, -5.6, .62), ss(0, 2.4, t)), mixv((.32, -.4, 1.12), (.25, .5, 1.12), ss(1.8, 2.2, t)), 30, .4 + 2 * max(0, hit(t, 2.14, 1, 5, 0))); sc = ss(2.1, 2.25, t)
    s.driver(f, yaw=lerp(.14 * sin(t * 4.2), .1, sc), roll=.1 * sin(t * 4.2) * (1 - sc), pitch=-.06 * sc, smile=.8 * (1 - sc), jaw=.6 * sc, brow=sc, lid=.45 * (1 - sc) - .2 * sc)
def mirror_shot(big, wink=0, crazy=0):
    def fn(s, t, f):
        if f == s.f0 - 1:
            s.g = mirror(s.C["root"])
            for o in [s.C["root"], *s.C["root"].children_recursive]: o.visible_glossy = False
            for o in s.hero.ob.values(): o.visible_glossy = False; o.hide_render = True
            for o in s.g.children: o.visible_glossy = False
            area((.4, .3, 1.35), (0, -.4, 1.2), .25, 5, (1, .75, .55)).parent = s.C["root"]
        s.drive(f, 33 + 20 * crazy); u = (t - s.t0) / (s.t1 - s.t0); y = big - .6 * u; s.car(s.C, f, LX, 0, jit=1 + crazy); s.car(s.L, f, LX, y, jit=1); on = float(int((t - s.t0) * 7.5) % 2 == 0); s.flash(f, on, .3)
        c = V((LX + .10, .42, 1.13)); m = V((LX + .0, -.42 + .0, 1.2)); tgt = V((LX, y - 2.4, 1.24)); n = ((c - m).normalized() + (tgt - m).normalized()).normalized(); e = n.to_track_quat("Y", "Z").to_euler(); key(s.g, f, loc=m - V((LX, 0, 0)), rot=(e.x + .004 * sin(t * 50) * (1 + 2 * crazy), e.y, e.z + .003 * sin(t * 43) * (1 + 2 * crazy)))
        s.look(f, c - V((0, .1 * u, 0)), m - V((0, 0, .03)), 46, .12 + .3 * crazy); s.ldriver(f, calm=1, wave=0)
    fn.crew = True; return fn
def sh_75(s, t, f):  # 3.30-5.52  run away? with 75 hp? forget it
    s.drive(f, 36); s.car(s.C, f, LX, 0); s.car(s.L, f, LX - .1, 5.3 - .35 * ss(3.3, 5.5, t)); s.flash(f, float(int(t * 8) % 2 == 0 and t < 4.1)); a = ss(3.4, 3.6, t) - ss(4.0, 4.15, t); n = ss(5.0, 5.12, t); no = n * sin((t - 5.05) * 24) * .32
    s.look(f, mixv((LX + .60, -2.1, 1.5), (LX + .56, -1.75, 1.42), ss(3.3, 5.5, t)), (LX + .33, .15, 1.13), 34, .4); s.driver(f, yaw=-.45 * a + no, pitch=-.1 * a + .1 * n, jaw=.55 * a, brow=1 - n, lid=-.2 * (1 - n) + .35 * n, frown=.8 * n)
def sh_turbo(s, t, f):  # 5.52-7.18  bonnet pops, the turbo drops into the engine bay, bonnet shuts
    if f == s.f0 - 1: s.hd = bonnet(s.C); s.tb, s.tw = turbo(s.C["root"]); s.tb.scale = (.62,) * 3; q = area((-.5, -2.3, 1.9), (0, -1.2, .6), .5, 26, (1, .9, .78)); q.parent = s.C["root"]; q.visible_camera = q.visible_glossy = False
    T0, S = 6.0, 6.86; z = drop(t, T0, 1.9, .34); s.drive(f, 38 + 12 * ss(6.5, 7, t)); s.car(s.C, f, LX, -.5 * ss(6.8, 7.15, t), z=hit(t, T0, -.06) + hit(t, S, -.03), pitch=hit(t, T0, -.05) + .04 * ss(6.86, 7.0, t)); s.car(s.L, f, LX - .1, 6.2); s.flash(f, 0)
    op = ss(5.5, 5.68, t) + max(0, hit(t, 5.68, .06, 7, 24)) - ss(6.7, S, t); key(s.hd, f, rot=(-1.0 * max(0, op), 0, 0)); key(s.tb, f, loc=(-.27, -1.33, .5 - .16 * ss(6.62, 6.8, t) + z + max(0, hit(t, T0, .04, 5, 20))), rot=(.12 + .5 * z, 0, .9 * z)); key(s.tw, f, rot=(0, f * 1.3, 0)); 
    k = ss(6.62, 6.95, t); s.look(f, mixv(mixv((-1.75, -3.55, 1.85), (-1.45, -3.15, 1.62), ss(5.5, 6.6, t)), (-2.1, -4.7, .95), k), mixv((LX - .12, -1.15, .84), (LX, -.7, .95), k), 33, .3 + 4 * max(0, hit(t, T0, 1, 6, 0), .5 * hit(t, S, 1, 6, 0)))
    j = ss(6.0, 6.1, t); s.driver(f, brow=j, jaw=.6 * j * (1 - ss(6.5, 6.7, t)), smile=ss(6.4, 6.7, t), pitch=-.12 * j)
def puffs(s, n, seed=1, name="smk", c=(.62, .52, .5), e=.62, al=.2):
    R = random.Random(seed); return [(ell("pf", (0, 0, -9), (.3,) * 3, soft(name, c, e, al, 1.6), None), R.uniform(0, 1), R.uniform(-1, 1), R.uniform(0, 1), R.uniform(.7, 1.3)) for _ in range(n)]
def blow(P, f, t, src, life=.7, v=(0, 5, .8), size=.55, on=1, spread=.35):
    for o, ph, a, b, k in P:
        u = (t / life + ph) % 1; p = V(src(a)) + V(v) * u * life * k + V((a * spread * u, 0, b * .4 * u)); key(o, f, loc=p, sc=max(.001, on * k * size * (.18 + u) * (1 - u) ** .5)); o.visible_shadow = False
def sh_spin(s, t, f):  # 7.18-8.86  front wheels spin on the spot
    if f == s.f0 - 1: s.P = puffs(s, 46)
    key(s.E, f, loc=(0, 5 * (t - 8), 0)); [key(w, f, rot=((f - s.f0) * (1.35 if w.location.y < 0 else .16), 0, 0)) for w in s.C["wh"]]; [key(w, f, rot=((f - s.f0) * .16, 0, 0)) for w in s.L["wh"]]
    s.car(s.C, f, LX, 0, z=.012 * sin(t * 70), yaw=.03 * sin(t * 9), jit=2); s.car(s.L, f, LX - .1, lerp(7.5, 5.0, ss(7.2, 8.4, t)), pitch=hit(t, 8.3, -.04)); s.flash(f, float(int(t * 7) % 2 == 0 and t > 8.1))
    blow(s.P, f, t, lambda a: (LX - (.72 if a < .3 else -.72), -1.05, .12), .75, (-.35, 2.3, .55), .85); s.look(f, mixv((-2.6, -4.0, .55), (-2.3, -3.6, .45), ss(7.2, 8.8, t)), (LX - .1, -.8, .95), 24, .8); s.driver(f, jaw=.7, brow=1, steer=.25 * sin(t * 18), lean=.05)
def sh_4x4(s, t, f):  # 8.86-10.58
    if f == s.f0 - 1:
        s.P = puffs(s, 40); s.old = [(w.location.copy(), [[m for m in q.data.materials] for q in w.children]) for w in s.C["wh"]]; s.arch = wheels(s.C); s.new = [w.location.copy() for w in s.C["wh"]]; s.split = splitter(s.C["root"])
    T0 = 10.17; k = ss(T0 - .1, T0, t) * (1 + hit(t, T0, .28, 7, 24)); go = ss(9.0, 9.5, t); s.drive(f, 34)
    for w, (o, _), n in zip(s.C["wh"], s.old, s.new): key(w, f, loc=mixv(o, n, k), sc=(lerp(1, 1.55, k), lerp(1, 1.17, k), lerp(1, 1.17, k)))
    for a in s.arch: show(a, f, k > .4); key(a, f, sc=max(.05, .6 + .4 * k) if k <= 1 else 1)
    show(s.split, f, k > .5); s.car(s.C, f, LX, 0, z=.05 * k + hit(t, T0, .07) + .10 * go * (1 - go) * 4, pitch=.05 * go * (1 - go) * 4); s.car(s.L, f, LX - .1, 5.6 + 1.5 * go * (1 - k)); s.flash(f, 0)
    blow(s.P, f, t, lambda a: (LX - (.72 if a < 0 else -.72), 1.35 if a * 7 % 1 > .5 else -1.1, .1), .5, (0, 7, .6), .55, on=1 - ss(9.2, 9.7, t)); s.look(f, mixv((-3.4, -3.0, .55), (-2.9, -4.3, .5), ss(8.86, 10.8, t)), (LX - .05, -.8, .95), 24, .4 + 3 * max(0, hit(t, T0, 1, 6, 0))); s.driver(f, smile=1, yaw=.1 * sin(t * 6), lid=.1)
def full(s, tb=True, wing=False, en=None):
    wheels(s.C); splitter(s.C["root"])
    if wing: s.wing = tablewing(s.C["root"])
    if en: s.en = v12(s.C["root"]); s.en.location = en
BANG = [12.36 + d for d in (0, .13, .25, .42, .55, .72, .98, 1.08, 1.2, 1.29, 1.42, 1.5, 1.61)]
def sh_pops(s, t, f):  # 12.04-14.08
    if f == s.f0 - 1:
        full(s); ch = pmat("tip", (.55, .56, .6), .18, metal=1); s.bang = []
        for x in (-.42, .42): q = lathe("tip", [(.075, 0), (.085, .02), (.085, .26), (.07, .26), (.068, .02)], ch, s.C["root"], 40, (x, 2.2, .3)); q.rotation_euler = (pi / 2, 0, 0); s.bang += [(flame(s.C["root"], (x, 2.16, .3), 1.9, .13, ((.25, .4, 1), (1, .30, .04)), "pop"), glow("blast", (x, 2.32, .3), .5, (1, .42, .1), 1.6, s.C["root"], .5, 2.2), x)]
    s.drive(f, 38); b = 0; 
    for fl, gl, x in s.bang:
        a = max([exp(-(t - q) * 13) * (1 if (i + (x > 0)) % 3 else .45) for i, q in enumerate(BANG) if t >= q - .02] or [0]); a = a if a > .05 else .001; key(fl, f, sc=(a ** .5 * .9 + .001, a, a ** .5 * .9 + .001)); key(gl, f, sc=.30 * a ** .5); b = max(b, a)
        for q in fl.children:
            if q.type == "LIGHT": val(q.data, "energy", f, 45 * a)
    s.car(s.C, f, LX, 0, z=.05 + .03 * b, pitch=-.02 * b, yaw=.02 * sin(t * 6)); s.car(s.L, f, LX, 40); s.flash(f, 0); s.look(f, mixv((-2.1, 5.3, .62), (-1.3, 4.9, .5), ss(12, 14, t)), (LX, 1.2, .82), 30, .3 + 2.2 * b); s.driver(f, smile=1)
def sh_proud(s, t, f):  # 14.08-16.0  loud... but not one more horse: the louage is still right there
    if f == s.f0 - 1: full(s)
    s.drive(f, 36); s.car(s.C, f, LX, 0, z=.05); y = lerp(9.5, 5.2, ss(14.75, 15.15, t)); s.car(s.L, f, LX - .1, y, pitch=hit(t, 15.15, -.03)); s.flash(f, float(t > 15.0 and int(t * 8) % 2 == 0)); p = 1 - ss(14.85, 15.0, t); n = ss(15.0, 15.15, t); b = sin(t * 2 * pi * 2.2)
    s.look(f, mixv((LX + .78, -2.2, 1.52), (LX + .70, -1.95, 1.45), ss(14.1, 16, t)), (LX + .22, .25, 1.10), 29, .3); s.driver(f, smile=.9 * p, lid=.55 * p - .25 * n, pitch=.16 * b * p, roll=.12 * b * p, brow=n, jaw=.5 * n, yaw=-.5 * n * (ss(15.05, 15.2, t) - ss(15.6, 15.75, t)))
def sh_v12(s, t, f):  # 16.0-19.27  drops on the bonnet, blocks the view, jumps to the boot
    if f == s.f0 - 1: full(s, tb=False, en=(0, 0, 0))
    T0, J, K_ = 16.62, 18.5, 19.02; z = drop(t, T0, 4, .34); s.drive(f, 34); a, b = V((0, -1.25, .9)), V((0, 1.42, .72)); k = ss(J, K_, t) if t < K_ else 1; k = max(0, min(1, (t - J) / (K_ - J))); p = a * (1 - k) + b * k + V((0, 0, 4 * 1.55 * k * (1 - k) + z + (max(0, hit(t, T0, .08, 5, 20)))))
    key(s.en, f, loc=p, rot=(2 * pi * k, 0, .4 * z)); s.car(s.C, f, LX, 0, z=.05 + hit(t, T0, -.1) + hit(t, K_, -.08), pitch=hit(t, T0, -.09) - .05 * ss(T0, T0 + .1, t) * (1 - ss(J, J + .1, t)) + hit(t, K_, .1) + .05 * ss(K_, K_ + .08, t), piv=(0, 0, .3)); s.car(s.L, f, LX - .1, 6.3); s.flash(f, 0)
    m = ss(17.2, 18.4, t); bl = ss(17.3, 17.5, t) - ss(18.5, 18.6, t); s.look(f, mixv(mixv((-2.2, -5.7, 1.35), (-1.9, -4.8, 1.45), m), (-4.6, -3.4, 1.7), ss(18.35, 18.95, t)), mixv((LX, -.3, 1.25), (LX, .1, 1.35), ss(18.4, 18.9, t)), 30, .4 + 4 * max(0, hit(t, T0, 1, 6, 0), hit(t, K_, 1, 6, 0)))
    s.driver(f, roll=.45 * bl * sin((t - 17.3) * 5.5), yaw=.3 * bl * sin((t - 17.3) * 5.5), jaw=.6 * ss(16.6, 16.7, t) * (1 - bl), brow=1, lid=-.2, lean=-.1 + .12 * bl)
def sh_wheelie(s, t, f):  # 19.27-21.07
    if f == s.f0 - 1: full(s, tb=False, en=(0, 1.42, .72)); s.P = puffs(s, 24)
    u = ss(19.75, 20.7, t); a = .62 * u + .035 * sin(t * 13) * u; s.drive(f, 40); s.car(s.C, f, LX, 0, z=.05, pitch=a, yaw=.03 * sin(t * 5) * u); s.car(s.L, f, LX - .1, 7.4); s.flash(f, 0)
    blow(s.P, f, t, lambda q: (LX - (.8 if q < 0 else -.8), 1.4, .1), .5, (0, 6, .5), .6, on=.25 + .75 * u); s.look(f, mixv((-4.6, -3.6, .75), (-4.9, -3.9, .6), u), (LX - .1, mixv((0, .2, 0), (0, .15, 0), u).y, lerp(1.1, 1.7, u)), 28, .6 + u); s.driver(f, jaw=.95 * u, brow=1, lid=-.3, lean=-.2, pitch=-.15 * u, steer=.3 * u * sin(t * 16))
def sh_wing(s, t, f):  # 21.07-23.83  the wedding table pushes it back down
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.P = puffs(s, 26, 3, "spark", (1, .5, .12), 14, .9)
    T0 = 21.75; z = drop(t, T0, 4.5, .4); dn = ss(22.55, 22.8, t); a = .5 * (1 - dn) + .03 * sin(t * 13) * (1 - dn); s.drive(f, 44); s.car(s.C, f, LX, 0, z=.05 + hit(t, T0, -.05) - .035 * dn + hit(t, 22.8, -.05), pitch=a + hit(t, T0, .05) + hit(t, 22.8, -.05)); s.car(s.L, f, LX - .1, 8.5); s.flash(f, 0); key(s.wing, f, loc=(0, 1.95, 1.62 + z), rot=(0, .5 * z * .1, .12 * z))
    on = 1.0 if 22.78 < t < 23.3 else 0
    blow(s.P, f, t, lambda q: (LX + q * .8, -1.9, .12), .3, (0, 9, 1.2), .07, on=on, spread=2); s.look(f, mixv(mixv((-3.6, 6.6, 2.5), (-3.3, 6.2, 2.2), ss(21, 22.5, t)), (-4.5, -4.4, 1.0), ss(22.45, 22.95, t)) + V((-3.2, 0, 0)) * (1 - (2 * ss(22.45, 22.95, t) - 1) ** 2), mixv((LX, .6, 1.4), (LX, .5, 1.0), ss(22.45, 22.95, t)), 28, .5 + 4 * max(0, hit(t, T0, 1, 6, 0), hit(t, 22.8, 1, 6, 0))); s.driver(f, jaw=.8 * (1 - dn), smile=dn, brow=1, lid=-.2)
def sh_350(s, t, f):  # 23.83-24.87
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72))
    u = ss(23.83, 24.8, t); s.drive(f, 88, roll=1.3); s.car(s.C, f, LX, lerp(.8, -.5, u), z=.015, yaw=.012 * sin(t * 31)); s.car(s.L, f, LX - .1, 60); s.flash(f, 0); s.look(f, (-1.5, -4.5, .42), (LX + .22, -.4, .95), lerp(21, 25, u), 2.2); s.driver(f, jaw=.55, smile=.9, brow=1, lid=-.3, lean=.05, pitch=.1)
def sh_jet(s, t, f):  # 26.57-28.55
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.j = jet(s.C["root"]); s.fm = flame(s.j)
    T0, I = 27.32, 27.9; z = drop(t, T0, 5, .42); g = ss(I, I + .1, t); s.drive(f, 60); s.car(s.C, f, LX, -1.0 * ss(I + .05, 28.5, t), z=.015 + hit(t, T0, -.13), pitch=.03 * g, jit=1 + 2 * g); s.car(s.L, f, LX - .1, 10.5); s.flash(f, float(int(t * 8) % 2 == 0)); key(s.j, f, loc=(0, -.05, 2.3 + z), rot=(0, 0, .25 * z * .3)); q = max(.001, g * (1 + .1 * sin(t * 60) + .06 * sin(t * 97))); key(s.fm, f, sc=(max(.001, g), q, max(.001, g)))
    for o in s.fm.children:
        if o.type == "LIGHT": val(o.data, "energy", f, 700 * g)
    s.look(f, mixv((-5.4, -5.2, 1.7), (-5.0, -5.6, 1.25), ss(26.6, 28.5, t)), (-.1, .75 - 1.0 * ss(I + .05, 28.5, t), 1.65), 27, .5 + 4 * max(0, hit(t, T0, 1, 6, 0)) + 2 * g); s.driver(f, jaw=.9 * ss(27.3, 27.4, t), brow=1, lid=-.3, pitch=-.2 * ss(26.9, 27.1, t) * (1 - g))
def cabin_set(s, lo):
    s.cup = cup(s.L["root"])
    for q in s.L["root"].children:
        if q.name.split(".")[0] == "shell":
            bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[p for p in bm.faces if (lambda c: c.y < -1.41 and c.z > 1.285 and abs(c.x) < .79)(p.calc_center_median())], context="FACES"); bm.to_mesh(q.data); bm.free()
        if "interior_metal" in q.name: q.hide_render = True
        if q.name.split(".")[0] in ("card", "wire"): [setattr(z, "hide_render", True) for z in [q, *q.children]]
    dg = bpy.context.evaluated_depsgraph_get(); inv = s.L["root"].matrix_world; zs = []
    for x, y in ((-.02, -1.36), (.06, -1.36), (-.1, -1.36), (-.02, -1.30), (-.02, -1.44)):
        hz = [q for q in s.L["root"].children_recursive if q.type == "MESH" and "interior" in q.name]
        for q in hz:
            ok, p_, n_, i_ = q.ray_cast(q.matrix_local.inverted() @ V((x, y, 1.6)), V((0, 0, -1)))
            if ok: zs.append(round((q.matrix_local @ p_).z, 3))
    print("DASH", zs); zt = 1.331; s.ch.location = (-.03, -1.45, zt + .012); s.ch.scale = (.84,) * 3
    rug = pmat("rug", (.45, .02, .03), .95); ry = pmat("rugy", (.85, .5, .08), .9); g_ = em("rugr", (-.03, -1.45, zt), s.L["root"]); box("rg", (-.26, -.13, -.012), (.26, .11, .012), rug, g_, .006); [box("rl", (-.255, y_, -.011), (.255, y_ + .012, .0135), ry, g_, .001) for y_ in (-.11, -.06, .05, .085)]; [ell("tf", (-.25 + .02 * i, -.14, -.012), (.004, .018, .006), ry, g_) for i in range(26)]
    s.ma = []; s.lamps = [area((lo.x + x, lo.y - 1.5, 1.8), (lo.x + x * .8, lo.y - .4, 1.5), .4, 6, c) for x, c in ((.55, (1, .78, .55)), (-.55, (1, .7, .5)))]; s.led = [area((lo.x + x, lo.y - .95, 1.8), (lo.x, lo.y, 1.5), .3, 0, c) for x, c in ((-.8, (1, .08, .5)), (.8, (.1, .35, 1)))]
    for q in s.L["root"].children:
        if q.name.split(".")[0] in ("rs", "lw", "lwb"): q.hide_render = True
    [setattr(q, k, False) for q in s.lamps + s.led for k in ("visible_camera", "visible_glossy")]; s.kl.data.energy = 2; s.eyes_ = 1; s.eye = em("eye", (.215, -1.38, 1.99), s.L["root"]); st = pmat("string", (.5, .05, .05), .6); wire([(0, 0, .1), (0, 0, -.1)], .003, st, s.eye)
    for r, c, y in ((.055, (.02, .08, .55), 0), (.038, (.9, .92, .95), -.006), (.024, (.2, .55, .85), -.011), (.012, (.01, .01, .02), -.016)): ell("ey", (0, y, -.13), (r * .75, .008, r * .75), pmat("eye%d" % int(r * 1000), c, .1, coat=1), s.eye)
    for i in range(7): ell("tas", ((i - 3) * .005, 0, -.2), (.003, .003, .035), st, s.eye)
def sh_cabin(s, t, f):  # 28.55-32.53  another planet in here
    lo = V((LX, 7, 0))
    if f == s.f0 - 1: cabin_set(s, lo)
    s.drive(f, 33); s.car(s.C, f, LX, -9); s.car(s.L, f, LX, 7, jit=.8); s.flash(f, 0); sing = ss(30.75, 30.9, t); sip = ss(29.65, 29.85, t) - ss(30.45, 30.7, t); b = t * 2 * pi * 2.0; bob = .5 + .5 * sin(b)
    key(s.eye, f, rot=(.2 * sin(t * 5), .25 * sin(t * 4.3), .3 * sin(t * 2))); d = s.d; sit(d, .475, -.80, 0, .87, .43, -.05 + .03 * sing * bob, .11, -.46); sw = sing * sin(b / 2); d.spine(0, .1 * sw, 0); grip(d, "L", (.477, -1.29, 1.29), .2 + .25 * sw, .19); mo = d.H("head") + V((0, -.135, .0)); r0, r1 = V((.20, -1.2, 1.36)), V((mo.x - .13, mo.y - .06, mo.z - .075)); w = mixv(r0, r1, sip) + V((0, 0, .05 * sing * bob))
    d.arm("R", w, pole=(-.9, .2, -.7), f=mixv((.5, -.5, .4), (.85, .15, .45), sip), n=(.6, .3, .1) if sip < .5 else (.3, .6, .2), curl=.9, thumb=.5, local=False); key(s.cup, f, loc=d.palm("R", .075, .035) - V((0, 0, .045)), rot=(.7 * sip, .2 * sip, 0)); d.head(.1 + .12 * sw, -.05 - .16 * sing * bob - .12 * sip, .2 * sw); d.face(jaw=.85 * sing * abs(sin(b * .75)) + .12 * sip, lid=.25 + .7 * sing + .5 * sip, brow=max(sing, sip * .5), smile=.7); d.key(f)
    dr = ss(28.7, 28.95, t) - ss(29.45, 29.6, t) + ss(31.25, 31.45, t) - ss(31.85, 32.0, t); bl = ss(29.6, 29.75, t) - ss(30.55, 30.75, t) + ss(32.0, 32.12, t); s.smoker(f, -.30, dr, bl, sw); s.pax(f, sing, t); u = s.u; mo = u.H("head") + V((0, -.15, -.01))
    for o, ph, a_, b_, k in s.sm:
        q = 0
        for T1, T2 in ((29.62, 30.45), (32.02, 33.0)):
            t1 = T1 + ph * (T2 - T1); w = (t - t1) / 1.5
            if 0 < w < 1: q = max(.0011, .30 * k * (.08 + w) * (1 - w) ** .6); p = mo + V((-.12 * w + .14 * a_ * w, -.30 * w ** .8, .10 * w + .34 * w * w + .10 * b_ * w))
        key(o, f, loc=p if q else mo, sc=q or .001); o.visible_shadow = False
    s.hosing(f)
    for i, h in enumerate(s.ma): sit(h, -.06, -.76, 0, .87, .43, 0, .06, -.4); [h.arm(sd, (-.06 + g * .07, -1.12, 1.08 + .05 * sing * bob), pole=(g, .4, -.3), f=(-g, -.3, 0), n=(0, .6, -.6), curl=.4, local=False) for sd, g in (("L", 1), ("R", -1))]; h.head(.2 * sw * (-1) ** i, .05 + .22 * sing * bob, .22 * sw); h.face(smile=.8, lid=.3 + .3 * sing, jaw=.3 * sing * bob); h.key(f)
    p = int(t * 4) % 2; val(s.led[0].data, "energy", f, sing * (30 if p else 4)); val(s.led[1].data, "energy", f, sing * (4 if p else 34)); s.look(f, lo + mixv((.10, -2.20, 1.66), (.12, -2.04, 1.63), ss(28.6, 32.4, t)), lo + V((.09, -.8, 1.50)), 20.5, .25 + .5 * sing * bob)
sh_cabin.crew = True
def sh_wait(s, t, f):  # 32.53-34.11  the penny drops
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.j = jet(s.C["root"]); s.fm = flame(s.j)
    s.drive(f, 40); s.car(s.C, f, LX, 0, z=.015); s.car(s.L, f, LX - .1, 6.0); s.flash(f, float(int(t * 7) % 2 == 0)); m = ss(32.95, 33.05, t) - ss(33.45, 33.6, t); sh = ss(33.6, 33.72, t); key(s.fm, f, sc=(.35, .25 + .03 * sin(t * 60), .35))
    s.look(f, mixv((LX + .58, -2.0, 1.47), (LX + .5, -1.4, 1.33), ss(32.5, 34.0, t)), (LX + .36, .15, 1.14), 35, .15); s.driver(f, yaw=-.5 * m, pitch=-.1 * m, jaw=.3 * m + .25 * sh, brow=1 - .3 * sh, lid=-.25 * (1 - sh) + .25 * sh, smile=.7 * sh, roll=.15 * sh)
def sh_pass(s, t, f):  # 34.11-37.67  indicator, move right, he goes by
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.j = jet(s.C["root"]); s.fm = flame(s.j); s.ind = [glow("blink", (-.62, -1.78, .66), .3, (1, .36, .02), 3, s.C["root"]), glow("blink", (-.66, 1.75, .8), .3, (1, .36, .02), 3, s.C["root"])]
    s.drive(f, 33); key(s.fm, f, sc=(.35, .22 + .03 * sin(t * 60), .35)); m = ss(34.75, 35.75, t); g = ss(35.35, 37.6, t); x = lerp(LX, RX, m); s.car(s.C, f, x, .3 * m, yaw=-.09 * sin(pi * m), roll=.02 * sin(pi * m)); y = lerp(6.0, -9.5, g ** 1.15); s.car(s.L, f, LX, y, pitch=.02 * ss(35.3, 35.8, t)); s.flash(f, float(t < 34.6 and int(t * 7) % 2 == 0) or float(36.1 < t < 36.5 and int(t * 9) % 2 == 0))
    on = 1 if ((t - 34.15) % .42) < .21 and t < 36.2 else .02; [key(o, f, sc=.3 * on) for o in s.ind]; s.ldriver(f, sing=.9, wave=1 if t > 35.6 else 0)
    s.look(f, mixv((-4.2, -9.4, 2.2), (-2.9, -10.6, 1.7), ss(34.1, 36.6, t)) + V((0, -1.6 * ss(36.2, 37.6, t), 0)), mixv((-.6, .6, 1.0), (-1.5, .2, 1.05), m), 31, .3); s.driver(f, yaw=lerp(-.25 * m, .75, ss(35.7, 36.0, t)) * (1 - ss(36.9, 37.2, t)), smile=.8, jaw=.2 * ss(35.9, 36.1, t))
sh_pass.crew = True
def shades(s):
    """black sunglasses, built in the head's own space (facing -Y, origin between the eyes)"""
    g = em("shades", (0, 0, 0), s.L["root"]); k = pmat("shd", (.004, .004, .005), .08, coat=1); au = pmat("shg", (.85, .55, .14), .2, metal=1)
    for x in (1, -1):
        me = bpy.data.meshes.new("sl"); P = [(.006, .015), (.058, .017), (.061, .004), (.052, -.021), (.034, -.027), (.016, -.021), (.007, -.004)]; n = len(P); vs = [(x * a, -.002 + .16 * a * a * 3, b) for a, b in P] + [(x * a, .004 + .16 * a * a * 3, b) for a, b in P]
        me.from_pydata(vs, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(k); o = bpy.data.objects.new("sl", me); bpy.context.scene.collection.objects.link(o); o.parent = g; q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = .002, 3
        wire([(x * .058, .001, .012), (x * .073, .03, .012), (x * .079, .10, .004)], .0028, au, g)
    box("br", (-.010, -.003, .009), (.010, .003, .015), au, g, .001); return g
def wear(s, f, up=0.0, tilt=0.0):
    """put the shades on the driver's nose; up = metres above it, tilt = slid down the nose"""
    d = s.d; R = d.W("head").to_quaternion() @ d.b["head"].matrix_local.to_quaternion().inverted(); e = (d.H("eye.L") + d.H("eye.R")) / 2
    key(s.sg, f, loc=e + R @ V((0, -.034, .002 - .012 * tilt)) + V((0, 0, up)), rot=(R @ aa_(.35 * tilt + 5 * up)).to_euler())
def aa_(a): return Q((1, 0, 0), a)
def bossman(s, f, y=0, lean=0.0, steer=0.0, head=(0, 0, 0), arm=None, out=None, **face):
    """the louage driver in race mode. arm = right hand pose, out = left hand pose, else both on the wheel; lean = body into the bend (+ = to his left)"""
    d = s.d; sit(d, .475 + face.pop("dx", 0), -.80, 0, .87, .43, face.pop("fwd", -.05), .11, -.46); d.spine(0, lean, 0)
    if out: d.arm("L", out[0], pole=out[3] if len(out) > 3 else (.6, .5, -.8), f=out[1], n=out[2], curl=out[4] if len(out) > 4 else .15, thumb=.1, local=False)
    else: grip(d, "L", (.477, -1.29, 1.29), .2 + steer, .19)
    if arm: d.arm("R", arm[0], pole=(-.9, .2, -.7), f=arm[1], n=arm[2], curl=arm[3], thumb=arm[4] if len(arm) > 4 else .1, local=False)
    else: grip(d, "R", (.477, -1.29, 1.29), pi - .2 + steer, .19)
    d.head(*head); d.face(**face); d.key(f)
def crowd(s, f, t, lean, up=0.0):
    """everybody thrown the same way in the bend; the cousin never wakes up; the aunties enjoy the ride"""
    for i, (h, x, y, z) in enumerate(s.px):
        l = lean * (1.25 if i == 0 else 1); sit(h, x, y, 0, .87 + z, .43 + z, 0, .07, -.4); h.spine(0, .75 * l, 0); hi = up if i in (2, 3) else 0; b = .04 * sin(t * 17 + i * 2)
        for sd, g in (("L", 1), ("R", -1)):
            p = mixv((x + g * .07, y - .34, 1.07 + z), h.H("head") + V((g * .21 + .05 * l, -.14, .04 + b)), hi); h.arm(sd, p, pole=(g, .4, -.3), f=mixv((-g, -.3, .01), (g * .15, -.1, 1), hi), n=mixv((0, .3, -1), (0, -1, 0), hi), curl=.25, local=False)
        if i == 0: h.head(.12, -.38, .5 * l + .1); h.face(lid=1, jaw=.6 + .3 * sin(t * 2.8), brow=.2)
        else: h.head(.1, .02, .55 * l); h.face(smile=.9, jaw=.75 * hi + .1, brow=.8 * hi, lid=.1)
        h.key(f)
def strip(s):
    """the sun strip a man like this has on his windscreen"""
    q = pic("strip", "boss.png", (-.62, 0, -.075), (.62, 0, .075), "-y", s.L["root"], .5); q.location = (0, -1.655, 1.775); q.rotation_euler = (-.86, 0, 0); return q
def sh_race(s, t, f):  # 37.67-40.25  the driver thinks this is a race
    lo = V((LX, 7, 0)); T0 = 37.67
    if f == s.f0 - 1: cabin_set(s, lo); s.sg = shades(s)
    u = t - T0; sw = sin(u * 2 * pi / 1.25 + .5) * (1 - .65 * ss(1.35, 1.75, u)); s.drive(f, 52); key(s.E, f, loc=(1.1 * sw, 52 * (t - (s.t0 + s.t1) / 2), 0)); s.car(s.C, f, LX, -30); s.car(s.L, f, LX, 7, jit=1.6, roll=.05 * sw, piv=(0, 0, .3)); s.flash(f, 0)
    g = ss(1.15, 1.42, u); sh = ss(1.62, 1.85, u); tp = .5 + .5 * sin((u - 1.62) * 2 * pi * 2.1); co = ss(1.75, 1.95, u)
    s.eye.location = (.62, -1.38, 1.99); key(s.eye, f, rot=(.1, 1.0 * sw, .3 * sw)); key(s.cup, f, loc=(-.03, -1.0, .2))
    cz = V((.37, -1.13, 1.40)); arm = (cz + V((0, -.07 * tp, .01 * tp)), (.25, .95, .10), (.5, -.1, -.8), (.03, .95, .95, .95), .5) if sh > .5 else None
    bossman(s, f, lean=.22 * sw, steer=-1.15 * sw * (1 - .6 * co), head=(lerp(.12 * sw, -.16, co), lerp(.10, -.10, co), .22 * sw + .10 * co), arm=arm, jaw=.55 * (1 - g) * abs(sw), lid=lerp(-.25, .1, g), frown=.8 * (1 - g), brow=co, smile=.95 * g, fwd=lerp(.12, -.08, g))
    if sh > .02 and arm is None: pass
    wear(s, f, up=.55 * max(0, (1.36 - u) / .5) if u < 1.36 else max(0, hit(u, 1.36, .012, 9, 26)))
    if u < .86: s.sg.location.z += 0
    s.driver(f); crowd(s, f, t, .30 * sw, up=1); s.smoker(f, -.30, 1 - ss(.2, .4, u) + ss(1.7, 1.9, u), 0, .6 * sw); uu = s.u; uu.key(f); s.ch.rotation_euler = (0, 0, 0); key(s.ch, f, rot=(0, .16 * sw, 0))
    for o, ph, a_, b_, k in s.sm: key(o, f, loc=(0, 0, -5), sc=.001)
    s.hosing(f); p = int(t * 6) % 2; val(s.led[0].data, "energy", f, 26 if p else 5); val(s.led[1].data, "energy", f, 5 if p else 30)
    s.look(f, lo + mixv((.10, -2.14, 1.64), (.50, -1.86, 1.60), ss(1.05, 1.6, u)), lo + mixv((.09, -.8, 1.50), (.47, -.8, 1.53), ss(1.05, 1.6, u)), 21, .5 + .8 * abs(sw) * (1 - co) + 2 * max(0, hit(u, 1.36, 1, 7, 0)))
sh_race.crew = True
def openwin(s):
    """his window is down"""
    for q in s.L["root"].children:
        if q.name.split(".")[0] == "shell":
            bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 1.30), plane_no=(0, 0, 1)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 1.78), plane_no=(0, 0, 1)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -.76, 0), plane_no=(0, 1, 0))
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -1.88, 1.31), plane_no=(0, 1, -1.2)); C = lambda f_: f_.calc_center_median(); bmesh.ops.delete(bm, geom=[p for p in bm.faces if C(p).x > .72 and 1.30 < C(p).z < 1.78 and C(p).y < -.76 and C(p).y - 1.2 * (C(p).z - 1.31) > -1.88], context="FACES"); bm.to_mesh(q.data); bm.free()
def sh_two(s, t, f):  # 40.25-42.67  on two wheels, arm out: move right, the boss is passing
    T0 = 40.25
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.j = jet(s.C["root"]); s.fm = flame(s.j); s.P = puffs(s, 44); s.sg = shades(s); strip(s); openwin(s)
    u = t - T0; r = ss(.25, .8, u) * (1 + .05 * sin(u * 11)) - max(0, hit(u, .8, .06, 5, 14)); a = .40 * r; s.drive(f, 40); key(s.fm, f, sc=(.35, .22 + .03 * sin(t * 60), .35)); s.car(s.C, f, RX, 3.4 + .9 * u); x = lerp(-.9, -.25, ss(0, 1.2, u)) + .12 * sin(u * 5); y = lerp(9.5, .6, ss(0, 1.5, u))
    s.car(s.L, f, x, y, roll=a, yaw=.12 * sin(u * 3.4 + .4), piv=(.84, 0, 0), jit=1); s.flash(f, float(u < .7 and int(t * 9) % 2 == 0))
    blow(s.P, f, t, lambda q: (x + .84 + q * .1, y + (1.0 if q > 0 else -1.6), .1), .7, (.5, 5.5, .7), .8, on=ss(.2, .5, u)); wv = sin(u * 2 * pi * 2.3)
    bossman(s, f, dx=.13, lean=.22 - .10 * r, steer=.35 * sin(u * 9), head=(.55, -.02, -.28 * r), out=((1.36, -.98, 1.60 + .09 * wv), (.35, -.35, .9 + .3 * wv), (-.5, -.85, .1), (.4, .6, -1)), smile=1, jaw=.35 + .3 * abs(wv), brow=.9); wear(s, f)
    s.driver(f, yaw=.6, jaw=.7, brow=1, lid=-.3); s.smoker(f, -.50, .6); crowd(s, f, t, -.22 * r, up=ss(.2, .5, u))
    for o, ph, q, b, k in s.sm: key(o, f, loc=(0, 0, -5), sc=.001)
    s.look(f, mixv((3.0, -7.0, .62), (2.75, -5.7, .95), ss(0, 2.2, u)), mixv((-1.2, 1.5, 1.2), (-.42, .2, 1.33), ss(0, 1.4, u)), 29, .5 + 1.5 * ss(.7, 1.3, u) * (1 - ss(1.5, 2.2, u)))
sh_two.crew = True
def sh_boss(s, t, f):  # 42.67-48.2  he leans out and shows himself; the question comes up over him
    T0 = 42.67
    if f == s.f0 - 1:
        full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.j = jet(s.C["root"]); s.fm = flame(s.j); s.sg = shades(s); strip(s); openwin(s); q = area((2.6, -3.0, 1.9), (.7, -.9, 1.5), .8, 42, (1, .82, .62)); q.parent = s.L["root"]; q.visible_camera = q.visible_glossy = False
    u = t - T0; s.drive(f, 36); key(s.fm, f, sc=(.35, .22 + .03 * sin(t * 60), .35)); s.car(s.C, f, RX, 11.5); s.car(s.L, f, LX - .2, 0, yaw=.02 * sin(u * 2.2), roll=.012 * sin(u * 4)); s.flash(f, 0); b = u * 2 * pi * 101 / 60 / 2; bob = sin(b); k = ss(.35, .7, u)
    lo = ss(1.25, 1.5, u) - ss(2.0, 2.3, u)   # slides the shades down, looks at us, back up
    ptg = ss(1.3, 1.5, u) - ss(2.6, 2.8, u); bossman(s, f, dx=.13, lean=.46 + .03 * bob, steer=.1 * bob, head=(lerp(.2, .62, k), .03 + .10 * lo + .05 * abs(bob), .10 * bob), out=(mixv((1.10, -1.02, 1.335), (1.30, -1.22, 1.40 + .02 * bob), ptg), mixv((.12, -1, -.1 + .12 * abs(bob)), (.42, -1, .03), ptg), mixv((-.1, .1, -1), (-.8, -.3, -.5), ptg), (.8, .6, -.4), (.12 * (1 - ptg), .12 + .8 * ptg, .12 + .83 * ptg, .12 + .83 * ptg)), smile=1, brow=.4 + .6 * lo, jaw=.12 + .12 * abs(bob), lid=.1 * (1 - lo), fwd=.02); wear(s, f, tilt=lo)
    s.driver(f, brow=1); s.smoker(f, -.50, .5 + .5 * sin(u * 2)); crowd(s, f, t, .10 * bob, up=0)
    for o, ph, q, b_, k_ in s.sm: key(o, f, loc=(0, 0, -5), sc=.001)
    s.look(f, mixv((2.75, -4.4, 1.42), (2.35, -3.0, 1.54), ss(0, 3, u)), mixv((.55, -.7, 1.38), (.84, -.85, 1.45), ss(0, 3, u)), 31, .25)
sh_boss.crew = True
SHOTS = [sh_open, mirror_shot(8.4), sh_75, sh_turbo, sh_spin, sh_4x4, mirror_shot(7.6), sh_pops, sh_proud, sh_v12, sh_wheelie, sh_wing, sh_350, mirror_shot(6.8, crazy=1), sh_jet, sh_cabin, sh_wait, sh_pass, sh_race, sh_two, sh_boss]
assert len(SHOTS) == len(CUT) - 1, (len(SHOTS), len(CUT))
def build(i, sc, sm):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; s = Scene(i); fn = SHOTS[i]
    crew = getattr(fn, "crew", False); i in (7, 12) or s.crew()
    for f in s.frames(): (crew or i in (7, 12) or s.ldriver(f)); fn(s, f / 24 - s.sh, f)
    S = bpy.context.scene; S.render.fps = 24; S.render.resolution_percentage = sc; c = S.cycles; c.samples = sm; c.max_bounces = 5; c.transparent_max_bounces = 20; c.use_adaptive_sampling = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.use_persistent_data = True; S.render.image_settings.file_format = "PNG"; return s
if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]; out, sc, sm = A[1], int(A[2]), int(A[3]); os.makedirs(out, exist_ok=True); fr = [int(x) for x in A[4].split(",")] if A[0] == "still" else list(range(int(A[4]), int(A[5]) + 1)); cur = None
    for f in fr:
        i = max(k for k, c in enumerate(CUT[:-1]) if c <= f)
        if i != cur: build(i, sc, sm); cur = i
        S = bpy.context.scene; S.frame_set(f); S.render.filepath = os.path.join(out, f"{f:04d}.png"); bpy.ops.render.render(write_still=True); print("FRAME", f, "shot", i, flush=True)
