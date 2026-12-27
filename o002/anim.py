"""O002 Clio vs louage. usage: blender -b -P anim.py -- anim <out dir> <scale%> <samples> <first> <last>   (24 fps, a chunk stays inside one shot)
   or  -- still <out dir> <scale%> <samples> f1,f2,...   each frame builds its own shot"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mods import *
from mathutils import Quaternion as Q
CUT = [round(t * 24) for t in (0, 2.44, 3.30, 5.52, 7.18, 8.86, 10.58, 12.04, 14.08, 16.0, 19.27, 21.07, 23.83, 24.87, 26.57, 28.55, 32.53, 34.11, 37.67, 44.59)]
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
def v12(parent):
    g = em("v12", (0, 0, 0), parent)
    for o in load("moteur.glb", 1.25, 0): o.parent = g; [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.6)
    return g
def mirror(parent):
    g = em("retro", (0, 0, 0), parent); bk = pmat("mbk", (.012, .012, .014), .35, coat=.6); mm = pmat("mglass", (.95, .96, .97), .0, metal=1)
    b = box("mb", (-.165, -.03, -.078), (.165, 0, .078), bk, g, .022); q = box("mr", (-.153, .0005, -.066), (.153, .003, .066), mm, g, .001); return g
PAX = [("cousin", .19, .13, .1), ("aunt", -.52, .13, .1), ("khalti", -.16, 1.05, .2), ("girl", .52, 1.05, .28)]
class Scene:
    def __init__(s, i):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        s.i, s.f0, s.f1 = i, CUT[i], CUT[i + 1]; s.t0, s.t1 = s.f0 / 24, s.f1 / 24; dusk(.75); s.E = autoroute(); s.v = 33
        s.C = clio(); s.L = hiace(); s.hero = Rider("hero", s.C["root"]); s.cam = cam((0, 0, 0), (0, -1, 0), 30); s.cam.rotation_mode = "XYZ"; s.cam.data.sensor_fit = "VERTICAL"; s.cam.data.sensor_height = 36; s.fl = [glow("hflash", (g * .635, -2.76, .82), .6, (1, .93, .8), 3, s.L["root"]) for g in (1, -1)]; s.prev = None
        fillr = area((-4, -7, 5), (0, 0, 1), 5, 260, (1, .8, .62)); fillr.parent = None; q = area((.30, -.86, 1.27), (.43, .0, 1.1), .25, 9, (1, .82, .66)); q.parent = s.C["root"]; q.visible_camera = False; q.visible_glossy = False
    def frames(s): return range(s.f0 - 1, s.f1 + 1)
    def drive(s, f, v=None, slip=1.0, roll=1.1):
        v = v or s.v; t = f / 24; key(s.E, f, loc=(0, v * (t - (s.t0 + s.t1) / 2), 0))
        for K, k in ((s.C, slip), (s.L, 1)):
            for w in K["wh"]: key(w, f, rot=((f - s.f0) * roll * k, 0, 0))
    def car(s, K, f, x, y, z=0, pitch=0, roll=0, yaw=0, piv=(0, 1.29, .3), jit=1):
        t = f / 24; p = V(piv); R = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(-pitch, 3, "X") @ Matrix.Rotation(roll, 3, "Y"); z += jit * (.006 * sin(t * 23 + x) + .004 * sin(t * 37)); key(K["root"], f, loc=V((x, y, z)) + p - R @ p, rot=R.to_euler())
    def look(s, f, loc, at, lens=30, shake=0):
        t = f / 24; loc = V(loc) + V((sin(t * 41) + sin(t * 67), sin(t * 53), sin(t * 47) + sin(t * 71))) * .012 * shake; e = (V(at) - loc).to_track_quat("-Z", "Y").to_euler("XYZ", s.prev or s.cam.rotation_euler); s.prev = e.copy(); key(s.cam, f, loc=loc, rot=e); s.cam.data.lens = lens * 1.1; s.cam.data.keyframe_insert("lens", frame=f)
    def flash(s, f, on, z=.45): [key(o, f, sc=[max(on, .02) * x for x in (z,) * 3]) for o in s.fl]; [val(s.L["hl%d" % g], "energy", f, 900 + 5000 * on) for g in (1, -1)]
    def driver(s, f, **k):
        """the Clio's man: wheel in both hands. look= world-ish point in car space, face words"""
        h = s.hero; t = f / 24; st = k.pop("steer", .04 * sin(t * 5)); sit(h, .43, .02, 0, .5, .24, k.pop("lean", -.1), .1, -.5); wave = k.pop("hand", None)
        grip(h, "L", (.43, -.5, .9), .3 + st, .19)
        if wave is None: grip(h, "R", (.43, -.5, .9), pi - .3 + st, .19)
        else: h.arm("R", wave[0], pole=(-.8, .3, -.8), f=wave[1], n=wave[2], curl=wave[3] if len(wave) > 3 else .15, thumb=.1, local=False)
        lk = k.pop("at", None); yw, pt, rl = k.pop("yaw", 0), k.pop("pitch", 0), k.pop("roll", 0)
        if lk is not None: h.lookat(lk, .85, pt, rl)
        else: h.head(yw, pt, rl)
        h.face(**k); h.key(f)
    def crew(s, uncle=True):
        s.kl = area((.2, -1.85, 1.42), (.45, -.85, 1.6), .25, 13, (1, .8, .6)); s.kl.parent = s.L["root"]; s.kl.visible_camera = s.kl.visible_glossy = False; s.d = Rider("driver", s.L["root"]); s.u = Rider("uncle", s.L["root"]); s.px = [(Rider(n, s.L["root"]), x, y, z) for n, x, y, z in PAX]; s.pax(s.f0 - 1)
        rl = area((0, .1, 1.93), (0, .5, 1.2), .7, 9, (1, .82, .62)); rl.parent = s.L["root"]; rl.visible_camera = rl.visible_glossy = False
    def pax(s, f, k=0, t=0):
        for i, (h, x, y, z) in enumerate(s.px):
            sw = k * sin(t * 2 * pi + i * .4); b = k * (.5 + .5 * sin(t * 4 * pi)); sit(h, x, y, 0, .87 + z, .43 + z, .02 * b, .07, -.4); h.spine(0, .09 * sw, 0)
            for sd, g in (("L", 1), ("R", -1)): h.arm(sd, V((x + g * .08, y - .36, 1.09 + z)) + V((-g * .05, 0, .3 + .05 * b)) * float(k > .5 and i % 2 == 0), pole=(g, .4, -.3), f=(-g, -.3, .8 * float(k > .5 and i % 2 == 0)), n=(-g * .3, .6, -.6), curl=.2, local=False)
            h.head(.1 * sin(i * 2) + .1 * sw, .03 + .15 * b, .16 * sw); h.face(smile=.7, lid=.2 + .3 * k, jaw=.4 * b * (i % 2)); h.key(f)
    def ldriver(s, f, y=0, sing=0, sip=0, wave=0, calm=1):
        d = s.d; t = f / 24; b = .5 + .5 * sin(t * 2 * pi * 2.1); sit(d, .475, -.80, 0, .87, .43, -.05, .11, -.46); grip(d, "L", (.477, -1.29, 1.29), .2 + .1 * sin(t * 6.6) * sing, .19)
        if wave: d.arm("R", (.16, -1.25, 1.60 + .03 * sin(t * 14)), pole=(-.8, .3, -.8), f=(0, -.2, 1), n=(0, -1, 0), curl=.08, thumb=.1, local=False)
        else: grip(d, "R", (.477, -1.29, 1.29), pi - .2, .19)
        d.head(.12 * sing * sin(t * 6.6), .03 - .1 * sing * b, .16 * sing * sin(t * 6.6)); d.face(jaw=.7 * sing * b, lid=.35 + .5 * sing, brow=sing, smile=.6); d.key(f)
        u = s.u; sit(u, -.50, -.80, 0, .87, .43, .02, .1, -.46); u.head(.35, .25, .4 + .04 * sin(t * 3)); u.face(lid=1, jaw=.3); u.key(f)
def sh_open(s, t, f):  # 0-2.44  cruising, then the louage arrives like a rocket
    y = lerp(62, 5.9, ss(1.72, 2.14, t) ** 1.0) + hit(t, 2.14, -.45, 6, 16); s.drive(f); s.car(s.C, f, LX, 0); s.car(s.L, f, LX - .1, y, pitch=hit(t, 2.14, -.05, 5, 18)); s.flash(f, float(t > 1.5 and int(t * 9) % 2 == 0))
    s.look(f, mixv((-2.9, -6.3, .75), (-2.6, -5.6, .62), ss(0, 2.4, t)), mixv((.15, -.25, 1.05), (.15, .9, 1.12), ss(1.8, 2.2, t)), 30, .4 + 2 * max(0, hit(t, 2.14, 1, 5, 0))); sc = ss(2.1, 2.25, t)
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
def sh_turbo(s, t, f):  # 5.52-7.18
    if f == s.f0 - 1: s.tb, s.tw = turbo(s.C["root"]); s.tb.scale = (1.5,) * 3
    T0 = 6.0; z = drop(t, T0, 3.6, .34); s.drive(f, 38 + 12 * ss(6.4, 7, t)); s.car(s.C, f, LX, -1.2 * ss(6.4, 7.1, t), z=hit(t, T0, -.09), pitch=hit(t, T0, -.07) + .05 * ss(6.4, 6.6, t)); s.car(s.L, f, LX - .1, 6.2); s.flash(f, 0)
    key(s.tb, f, loc=(0, -1.33, .93 + z + max(0, hit(t, T0, .05, 5, 20))), rot=(.12, 0, .5 * z)); key(s.tw, f, rot=(0, f * 1.3, 0)); s.look(f, mixv((-2.3, -5.4, 1.5), (-1.8, -5.0, 1.1), ss(5.5, 7.1, t)), (LX, -.5 - .7 * ss(6.4, 7.1, t), 1.15), 30, .4 + 4 * max(0, hit(t, T0, 1, 6, 0)))
    j = ss(6.0, 6.1, t); s.driver(f, brow=j, jaw=.6 * j * (1 - ss(6.5, 6.7, t)), smile=ss(6.4, 6.7, t), pitch=-.12 * j)
def puffs(s, n, seed=1, name="smk", c=(.62, .52, .5), e=.62, al=.2):
    R = random.Random(seed); return [(ell("pf", (0, 0, -9), (.3,) * 3, soft(name, c, e, al, 1.6), None), R.uniform(0, 1), R.uniform(-1, 1), R.uniform(0, 1), R.uniform(.7, 1.3)) for _ in range(n)]
def blow(P, f, t, src, life=.7, v=(0, 5, .8), size=.55, on=1, spread=.35):
    for o, ph, a, b, k in P:
        u = (t / life + ph) % 1; p = V(src(a)) + V(v) * u * life * k + V((a * spread * u, 0, b * .4 * u)); key(o, f, loc=p, sc=max(.001, on * k * size * (.18 + u) * (1 - u) ** .5)); o.visible_shadow = False
def sh_spin(s, t, f):  # 7.18-8.86  front wheels spin on the spot
    if f == s.f0 - 1: s.tb, s.tw = turbo(s.C["root"]); s.tb.scale = (1.5,) * 3; s.tb.location = (0, -1.33, .93); s.P = puffs(s, 46)
    key(s.E, f, loc=(0, 5 * (t - 8), 0)); [key(w, f, rot=((f - s.f0) * (1.35 if w.location.y < 0 else .16), 0, 0)) for w in s.C["wh"]]; [key(w, f, rot=((f - s.f0) * .16, 0, 0)) for w in s.L["wh"]]
    key(s.tw, f, rot=(0, f * 1.3, 0)); s.car(s.C, f, LX, 0, z=.012 * sin(t * 70), yaw=.03 * sin(t * 9), jit=2); s.car(s.L, f, LX - .1, lerp(7.5, 5.0, ss(7.2, 8.4, t)), pitch=hit(t, 8.3, -.04)); s.flash(f, float(int(t * 7) % 2 == 0 and t > 8.1))
    blow(s.P, f, t, lambda a: (LX - (.72 if a < .3 else -.72), -1.05, .12), .75, (-.35, 2.3, .55), .85); s.look(f, mixv((-2.6, -4.0, .55), (-2.3, -3.6, .45), ss(7.2, 8.8, t)), (LX - .1, -.8, .95), 24, .8); s.driver(f, jaw=.7, brow=1, steer=.25 * sin(t * 18), lean=.05)
def sh_4x4(s, t, f):  # 8.86-10.58
    if f == s.f0 - 1:
        s.tb, s.tw = turbo(s.C["root"]); s.tb.scale = (1.5,) * 3; s.tb.location = (0, -1.33, .93); s.P = puffs(s, 40); s.old = [(w.location.copy(), [[m for m in q.data.materials] for q in w.children]) for w in s.C["wh"]]; s.arch = wheels(s.C); s.new = [w.location.copy() for w in s.C["wh"]]; s.split = splitter(s.C["root"])
    T0 = 9.85; k = ss(T0 - .1, T0, t) * (1 + hit(t, T0, .28, 7, 24)); go = ss(9.0, 9.5, t); s.drive(f, 34)
    for w, (o, _), n in zip(s.C["wh"], s.old, s.new): key(w, f, loc=mixv(o, n, k), sc=(lerp(1, 1.55, k), lerp(1, 1.17, k), lerp(1, 1.17, k)))
    for a in s.arch: show(a, f, k > .4); key(a, f, sc=max(.05, .6 + .4 * k) if k <= 1 else 1)
    show(s.split, f, k > .5); key(s.tw, f, rot=(0, f * 1.3, 0)); s.car(s.C, f, LX, 0, z=.05 * k + hit(t, T0, .07) + .10 * go * (1 - go) * 4, pitch=.05 * go * (1 - go) * 4); s.car(s.L, f, LX - .1, 5.6 + 1.5 * go * (1 - k)); s.flash(f, 0)
    blow(s.P, f, t, lambda a: (LX - (.72 if a < 0 else -.72), 1.35 if a * 7 % 1 > .5 else -1.1, .1), .5, (0, 7, .6), .55, on=1 - ss(9.2, 9.7, t)); s.look(f, mixv((-3.4, -3.0, .55), (-2.9, -4.3, .5), ss(8.86, 10.5, t)), (LX - .05, -.8, .95), 24, .4 + 3 * max(0, hit(t, T0, 1, 6, 0))); s.driver(f, smile=1, yaw=.1 * sin(t * 6), lid=.1)
def full(s, tb=True, wing=False, en=None):
    wheels(s.C); splitter(s.C["root"])
    if tb: s.tb, s.tw = turbo(s.C["root"]); s.tb.scale = (1.5,) * 3; s.tb.location = (0, -1.33, .93)
    if wing: s.wing = tablewing(s.C["root"])
    if en: s.en = v12(s.C["root"]); s.en.location = en
BANG = [12.36 + d for d in (0, .13, .25, .42, .55, .72, .98, 1.08, 1.2, 1.29, 1.42, 1.5, 1.61)]
def sh_pops(s, t, f):  # 12.04-14.08
    if f == s.f0 - 1:
        full(s); ch = pmat("tip", (.55, .56, .6), .18, metal=1); s.bang = []
        for x in (-.42, .42): q = lathe("tip", [(.075, 0), (.085, .02), (.085, .26), (.07, .26), (.068, .02)], ch, s.C["root"], 40, (x, 2.2, .3)); q.rotation_euler = (pi / 2, 0, 0); s.bang += [(flame(s.C["root"], (x, 2.16, .3), 2.6, .24, ((.3, .4, 1), (1, .33, .05)), "pop"), glow("blast", (x, 2.35, .3), .5, (1, .5, .16), 2.6, s.C["root"]), x)]
    s.drive(f, 38); b = 0; key(s.tw, f, rot=(0, f * 1.3, 0))
    for fl, gl, x in s.bang:
        a = max([exp(-(t - q) * 13) * (1 if (i + (x > 0)) % 3 else .45) for i, q in enumerate(BANG) if t >= q - .02] or [0]); a = a if a > .05 else .001; key(fl, f, sc=(a ** .5 * .9 + .001, a, a ** .5 * .9 + .001)); key(gl, f, sc=.42 * a ** .5); b = max(b, a)
        for q in fl.children:
            if q.type == "LIGHT": val(q.data, "energy", f, 260 * a)
    s.car(s.C, f, LX, 0, z=.05 + .03 * b, pitch=-.02 * b, yaw=.02 * sin(t * 6)); s.car(s.L, f, LX, 40); s.flash(f, 0); s.look(f, mixv((-2.1, 5.3, .62), (-1.3, 4.9, .5), ss(12, 14, t)), (LX, 1.2, .82), 30, .3 + 2.2 * b); s.driver(f, smile=1)
def sh_camel(s, t, f):  # 14.08-16.0  loud, but not one more horse: a camel overtakes
    if f == s.f0 - 1: full(s); s.G = camel(scale=1.25)
    s.drive(f, 24); key(s.tw, f, rot=(0, f * 1.3, 0)); u = ss(14.1, 15.9, t); s.car(s.C, f, LX, 0, z=.05); s.car(s.L, f, LX - .1, 6.0); s.flash(f, float(t > 15 and int(t * 7) % 2 == 0)); G = s.G; p = t * 2 * pi * 3.0; y = lerp(3.4, -2.3, u); lk = ss(14.8, 15.05, t) - ss(15.6, 15.8, t); camel_pose(G, t, look=1.0 * lk, pitch=.05, lid=.45, up=.03 * sin(2 * p))
    G["root"].location = (-1.75, y, .05 + .14 * abs(sin(p))); G["root"].rotation_euler = (.12 * sin(p * 2), .05 * sin(p), 0)
    for k, q in enumerate(G["legs"]): q.rotation_euler = (.85 * sin(p + k * pi), 0, 0)
    for o in camel_track(G): o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    s.look(f, mixv((-3.3, -6.1, 1.25), (-3.0, -6.4, 1.15), u), (-.55, -.1, 1.12), 31, .5); s.driver(f, yaw=-.75 * ss(14.7, 14.95, t), jaw=.5 * ss(14.9, 15.1, t), brow=ss(14.9, 15.1, t), lid=-.2)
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
    u = ss(23.83, 24.8, t); s.drive(f, 88, roll=1.3); s.car(s.C, f, LX, lerp(.8, -.5, u), z=.015, yaw=.012 * sin(t * 31)); s.car(s.L, f, LX - .1, 60); s.flash(f, 0); s.look(f, (-1.5, -4.3, .42), (LX + .05, -.3, .95), lerp(21, 25, u), 2.2); s.driver(f, jaw=.55, smile=.9, brow=1, lid=-.3, lean=.05, pitch=.1)
def sh_jet(s, t, f):  # 26.57-28.55
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.j = jet(s.C["root"]); s.fm = flame(s.j)
    T0, I = 27.32, 27.9; z = drop(t, T0, 5, .42); g = ss(I, I + .1, t); s.drive(f, 60); s.car(s.C, f, LX, -1.0 * ss(I + .05, 28.5, t), z=.015 + hit(t, T0, -.13), pitch=.03 * g, jit=1 + 2 * g); s.car(s.L, f, LX - .1, 10.5); s.flash(f, float(int(t * 8) % 2 == 0)); key(s.j, f, loc=(0, -.05, 2.3 + z), rot=(0, 0, .25 * z * .3)); q = max(.001, g * (1 + .1 * sin(t * 60) + .06 * sin(t * 97))); key(s.fm, f, sc=(max(.001, g), q, max(.001, g)))
    for o in s.fm.children:
        if o.type == "LIGHT": val(o.data, "energy", f, 700 * g)
    s.look(f, mixv((-5.4, -5.2, 1.7), (-5.0, -5.6, 1.25), ss(26.6, 28.5, t)), (-.1, .75 - 1.0 * ss(I + .05, 28.5, t), 1.65), 27, .5 + 4 * max(0, hit(t, T0, 1, 6, 0)) + 2 * g); s.driver(f, jaw=.9 * ss(27.3, 27.4, t), brow=1, lid=-.3, pitch=-.2 * ss(26.9, 27.1, t) * (1 - g))
def sh_cabin(s, t, f):  # 28.55-32.53  another planet in here
    lo = V((LX, 7, 0))
    if f == s.f0 - 1:
        s.cup = cup(s.L["root"])
        for q in s.L["root"].children:
            if q.name.split(".")[0] == "shell":
                bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[p for p in bm.faces if (lambda c: c.y < -1.41 and c.z > 1.285 and abs(c.x) < .79)(p.calc_center_median())], context="FACES"); bm.to_mesh(q.data); bm.free()
            if q.name.split(".")[0] in ("card", "wire"): [setattr(z, "hide_render", True) for z in [q, *q.children]]
        s.ma = []; s.lamps = [area((lo.x + x, lo.y - 1.5, 1.8), (lo.x + x * .8, lo.y - .4, 1.5), .4, 17, c) for x, c in ((.55, (1, .78, .55)), (-.55, (1, .7, .5)))]; s.led = [area((lo.x + x, lo.y - .95, 1.8), (lo.x, lo.y, 1.5), .3, 0, c) for x, c in ((-.8, (1, .08, .5)), (.8, (.1, .35, 1)))]
        for q in s.L["root"].children:
            if q.name.split(".")[0] in ("rs", "lw", "lwb"): q.hide_render = True
        [setattr(q, k, False) for q in s.lamps + s.led for k in ("visible_camera", "visible_glossy")]; s.kl.data.energy = 5; s.eye = em("eye", (.13, -1.38, 1.90), s.L["root"]); st = pmat("string", (.5, .05, .05), .6); wire([(0, 0, .1), (0, 0, -.1)], .003, st, s.eye)
        for r, c, y in ((.055, (.02, .08, .55), 0), (.038, (.9, .92, .95), -.006), (.024, (.2, .55, .85), -.011), (.012, (.01, .01, .02), -.016)): ell("ey", (0, y, -.13), (r * .75, .008, r * .75), pmat("eye%d" % int(r * 1000), c, .1, coat=1), s.eye)
        for i in range(7): ell("tas", ((i - 3) * .005, 0, -.2), (.003, .003, .035), st, s.eye)
    s.drive(f, 33); s.car(s.C, f, LX, -9); s.car(s.L, f, LX, 7, jit=.8); s.flash(f, 0); sing = ss(30.75, 30.9, t); sip = ss(29.65, 29.85, t) - ss(30.45, 30.7, t); b = t * 2 * pi * 2.0; bob = .5 + .5 * sin(b)
    key(s.eye, f, rot=(.2 * sin(t * 5), .25 * sin(t * 4.3), .3 * sin(t * 2))); d = s.d; sit(d, .475, -.80, 0, .87, .43, -.05 + .03 * sing * bob, .11, -.46); sw = sing * sin(b / 2); d.spine(0, .1 * sw, 0); grip(d, "L", (.477, -1.29, 1.29), .2 + .25 * sw, .19); mo = d.H("head") + V((0, -.135, .0)); r0, r1 = V((.20, -1.2, 1.36)), V((mo.x - .13, mo.y - .06, mo.z - .075)); w = mixv(r0, r1, sip) + V((0, 0, .05 * sing * bob))
    d.arm("R", w, pole=(-.9, .2, -.7), f=mixv((.5, -.5, .4), (.85, .15, .45), sip), n=(.6, .3, .1) if sip < .5 else (.3, .6, .2), curl=.9, thumb=.5, local=False); key(s.cup, f, loc=d.palm("R", .075, .035) - V((0, 0, .045)), rot=(.7 * sip, .2 * sip, 0)); d.head(.1 + .12 * sw, -.05 - .16 * sing * bob - .12 * sip, .2 * sw); d.face(jaw=.85 * sing * abs(sin(b * .75)) + .12 * sip, lid=.25 + .7 * sing + .5 * sip, brow=max(sing, sip * .5), smile=.7); d.key(f)
    u = s.u; sit(u, -.09, -.78, 0, .87, .43, .02, .07, -.42); u.spine(0, .13 + .03 * sw, 0); [u.arm(sd, (-.07 + g * .07, -1.15, 1.1), pole=(g, .4, -.3), f=(-g, -.3, 0), n=(0, .6, -.6), curl=.4, local=False) for sd, g in (("L", 1), ("R", -1))]; u.head(.35, .22 + .1 * sing * bob, .35 + .08 * sw); u.face(lid=1, jaw=.35 + .1 * sin(t * 3)); u.key(f); s.pax(f, sing, t)
    for i, h in enumerate(s.ma): sit(h, -.06, -.76, 0, .87, .43, 0, .06, -.4); [h.arm(sd, (-.06 + g * .07, -1.12, 1.08 + .05 * sing * bob), pole=(g, .4, -.3), f=(-g, -.3, 0), n=(0, .6, -.6), curl=.4, local=False) for sd, g in (("L", 1), ("R", -1))]; h.head(.2 * sw * (-1) ** i, .05 + .22 * sing * bob, .22 * sw); h.face(smile=.8, lid=.3 + .3 * sing, jaw=.3 * sing * bob); h.key(f)
    p = int(t * 4) % 2; val(s.led[0].data, "energy", f, sing * (70 if p else 8)); val(s.led[1].data, "energy", f, sing * (8 if p else 80)); s.look(f, lo + mixv((.16, -2.12, 1.66), (.24, -1.92, 1.63), ss(28.6, 32.4, t)), lo + V((.2, -.8, 1.545)), 22, .25 + .5 * sing * bob)
sh_cabin.crew = True
def sh_wait(s, t, f):  # 32.53-34.11  the penny drops
    if f == s.f0 - 1: full(s, tb=False, wing=True, en=(0, 1.42, .72)); s.j = jet(s.C["root"]); s.fm = flame(s.j)
    s.drive(f, 40); s.car(s.C, f, LX, 0, z=.015); s.car(s.L, f, LX - .1, 6.0); s.flash(f, float(int(t * 7) % 2 == 0)); m = ss(32.95, 33.05, t) - ss(33.45, 33.6, t); sh = ss(33.6, 33.72, t); key(s.fm, f, sc=(.35, .25 + .03 * sin(t * 60), .35))
    s.look(f, mixv((LX + .58, -2.0, 1.47), (LX + .5, -1.4, 1.33), ss(32.5, 34.0, t)), (LX + .36, .15, 1.14), 35, .15); s.driver(f, yaw=-.5 * m, pitch=-.1 * m, jaw=.3 * m + .25 * sh, brow=1 - .3 * sh, lid=-.25 * (1 - sh) + .25 * sh, smile=.7 * sh, roll=.15 * sh)
def sh_pass(s, t, f):  # 34.11-37.67  indicator, move right, he goes by
    if f == s.f0 - 1: s.ind = [glow("blink", (-.62, -1.78, .66), .3, (1, .36, .02), 3, s.C["root"]), glow("blink", (-.66, 1.75, .8), .3, (1, .36, .02), 3, s.C["root"])]
    s.drive(f, 33); m = ss(34.75, 35.75, t); g = ss(35.35, 37.6, t); x = lerp(LX, RX, m); s.car(s.C, f, x, .3 * m, yaw=-.09 * sin(pi * m), roll=.02 * sin(pi * m)); y = lerp(6.0, -9.5, g ** 1.15); s.car(s.L, f, LX, y, pitch=.02 * ss(35.3, 35.8, t)); s.flash(f, float(t < 34.6 and int(t * 7) % 2 == 0) or float(36.1 < t < 36.5 and int(t * 9) % 2 == 0))
    on = 1 if ((t - 34.15) % .42) < .21 and t < 36.2 else .02; [key(o, f, sc=.3 * on) for o in s.ind]; s.ldriver(f, sing=.9, wave=1 if t > 35.6 else 0)
    s.look(f, mixv((-4.2, -9.4, 2.2), (-2.9, -10.6, 1.7), ss(34.1, 36.6, t)) + V((0, -1.6 * ss(36.2, 37.6, t), 0)), mixv((-.6, .6, 1.0), (-1.5, .2, 1.05), m), 31, .3); s.driver(f, yaw=lerp(-.25 * m, .75, ss(35.7, 36.0, t)) * (1 - ss(36.9, 37.2, t)), smile=.8, jaw=.2 * ss(35.9, 36.1, t))
sh_pass.crew = True
def sh_end(s, t, f):  # 37.67-41.3  peace... and another one
    if f == s.f0 - 1: pass
    y = lerp(62, 5.9, ss(38.0, 38.45, t)) + hit(t, 38.45, -.45, 6, 16); s.drive(f); s.car(s.C, f, LX, 0); s.car(s.L, f, LX - .1, y, pitch=hit(t, 38.45, -.05, 5, 18)); s.flash(f, float(37.8 < t < 39.6 and int(t * 9) % 2 == 0)); sc = ss(38.45, 38.6, t)
    s.look(f, mixv((-2.5, -5.4, .72), (-2.9, -6.3, .75), ss(37.7, 41, t)), mixv((.15, -.25, 1.05), (.15, .9, 1.12), ss(38.05, 38.45, t)), 30, .4 + 2 * max(0, hit(t, 38.45, 1, 5, 0))); s.driver(f, yaw=.14 * sin(t * 4.2) * (1 - sc) - .1 * sc, smile=.8 * (1 - sc), lid=.45 * (1 - sc) - .1 * sc, frown=sc, jaw=.35 * sc, pitch=-.06 * sc)
SHOTS = [sh_open, mirror_shot(8.4), sh_75, sh_turbo, sh_spin, sh_4x4, mirror_shot(7.6), sh_pops, sh_camel, sh_v12, sh_wheelie, sh_wing, sh_350, mirror_shot(6.8, crazy=1), sh_jet, sh_cabin, sh_wait, sh_pass, sh_end]
assert len(SHOTS) == len(CUT) - 1, (len(SHOTS), len(CUT))
def build(i, sc, sm):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"; s = Scene(i); fn = SHOTS[i]
    crew = getattr(fn, "crew", False); i in (7, 12) or s.crew()
    for f in s.frames(): (crew or i in (7, 12) or s.ldriver(f)); fn(s, f / 24, f)
    S = bpy.context.scene; S.render.fps = 24; S.render.resolution_percentage = sc; c = S.cycles; c.samples = sm; c.max_bounces = 5; c.transparent_max_bounces = 20; c.use_adaptive_sampling = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.use_persistent_data = True; S.render.image_settings.file_format = "PNG"; return s
if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]; out, sc, sm = A[1], int(A[2]), int(A[3]); os.makedirs(out, exist_ok=True); fr = [int(x) for x in A[4].split(",")] if A[0] == "still" else list(range(int(A[4]), int(A[5]) + 1)); cur = None
    for f in fr:
        i = max(k for k, c in enumerate(CUT[:-1]) if c <= f)
        if i != cur: build(i, sc, sm); cur = i
        S = bpy.context.scene; S.frame_set(f); S.render.filepath = os.path.join(out, f"{f:04d}.png"); bpy.ops.render.render(write_still=True); print("FRAME", f, "shot", i, flush=True)
