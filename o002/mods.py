"""the crazy parts of the Clio, and people at the wheel"""
from hiace import *
from hum import Human
pi, sin, cos = math.pi, math.sin, math.cos


def wheels(K, k=1.17, wide=1.55):
    """fat tyres on gold rims + wide arches; returns the parts to hide before the upgrade"""
    gold = pmat("gold", (.85, .5, .07), .2, metal=1, coat=.6); wh = flake("arch", (.62, .018, .012)); O = []
    for w in K["wh"]:
        s = 1 if w.location.x > 0 else -1; w.location.x += s * .1; w.location.z = .3 * k; w.scale = (wide, k, k)
        for q in w.children:
            for i, m in enumerate(q.data.materials):
                if m.name.startswith("crim"): q.data.materials[i] = gold
        me = bpy.data.meshes.new("arch"); vs, fs = [], []; n = 22
        for i in range(n + 1):
            a = pi * (-.04 + 1.08 * i / n); c, z = cos(a), sin(a); ro, ri = .47, .385
            vs += [(s * .74, w.location.y + ro * 1.1 * c, .33 + ro * 1.02 * z), (s * .93, w.location.y + (ri + .045) * c, .33 + (ri + .045) * z), (s * .95, w.location.y + ri * c, .33 + ri * z), (s * .74, w.location.y + ri * c, .33 + ri * z)]
            if i: b = 4 * i; fs += [(b - 4 + j, b - 4 + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
        fs += [(0, 1, 2, 3), tuple(4 * n + j for j in (3, 2, 1, 0))]; me.from_pydata(vs, [], fs); me.materials.append(wh); o = bpy.data.objects.new("arch", me); bpy.context.scene.collection.objects.link(o); o.parent = K["root"]; q = o.modifiers.new("b", "BEVEL"); q.width, q.segments, q.limit_method = .015, 3, "ANGLE"; [setattr(p, "use_smooth", True) for p in me.polygons]; me.set_sharp_from_angle(angle=.7); O.append(o)
    return O


def splitter(r):
    c = pmat("carbon", (.015, .015, .017), .3, coat=.7); y = pmat("lipy", (.9, .6, .02), .4); g = em("split", (0, 0, 0), r)
    box("sp", (-.93, -2.12, .12), (.93, -1.5, .15), c, g, .01); box("spy", (-.935, -2.13, .118), (.935, -2.1, .153), y, g, .004); [box("sk", (s * .9 - .03, -.95, .13), (s * .9 + .03, .95, .17), c, g, .008) for s in (1, -1)]; [wire([(s * .55, -2.05, .15), (s * .5, -1.86, .42)], .009, bpy.data.materials["rail"], g) for s in (1, -1)]
    box("df", (-.75, 1.7, .14), (.75, 2.12, .17), c, g, .01); [box("fin", (x - .01, 1.65, .1), (x + .01, 2.14, .3), y, g, .003) for x in (-.6, -.36, -.12, .12, .36, .6)]; return g


def tablewing(r):
    """a rear wing as big as a wedding table, already laid"""
    c = pmat("carbon", (.015, .015, .017), .3, coat=.7); cloth = pmat("cloth", (.88, .87, .83), .75); gold = pmat("gold2", (.85, .55, .12), .22, metal=1); red = pmat("rose", (.7, .02, .05), .6); ch = pmat("china", (.92, .92, .9), .15, coat=1); g = em("wing", (0, 1.95, 1.62), r)
    for s in (1, -1): box("st", (s * .55 - .02, -.12, -.72), (s * .55 + .02, .02, .02), c, g, .008); box("ep", (s * 1.42 - .015, -.52, -.22), (s * 1.42 + .015, .52, .2), c, g, .01); box("epy", (s * 1.42 - .018, -.52, .17), (s * 1.42 + .018, .52, .203), gold, g, .003)
    box("bd", (-1.4, -.44, 0), (1.4, .44, .05), c, g, .015); box("cl", (-1.36, -.46, .045), (1.36, .46, .062), cloth, g, .006); [box("cld", (-1.36, y - .006, -.13), (1.36, y + .006, .06), cloth, g, .004) for y in (-.462, .462)]
    bott = pmat("gaz", (.03, .012, .006), .06, coat=1); capm = pmat("cap", (.75, .02, .02), .3, coat=.6)
    for x in (-1.05, -.35, .35, 1.05):
        for s in (1, -1):
            lathe("pl", [(0, 0), (.07, 0), (.12, .018), (.117, .022), (.07, .007), (0, .007)], ch, g, loc=(x, s * .27, .064)); lathe("plg", [(.112, .0185), (.121, .0205), (.12, .0235), (.112, .022)], gold, g, loc=(x, s * .27, .064)); lathe("gl", [(0, 0), (.028, 0), (.004, .006), (.004, .07), (.03, .1), (.034, .15), (.031, .15), (.026, .102), (0, .08)], glass("wg", (.85, .95, .95), .22), g, 24, (x + .17, s * .2, .064))
    for x, y in ((-.7, .04), (.7, -.05), (.12, .1)): lathe("bt", [(0, 0), (.04, 0), (.042, .16), (.016, .225), (.015, .27), (0, .27)], bott, g, 24, (x, y, .064)); lathe("bc", [(0, .268), (.018, .268), (.018, .285), (0, .285)], capm, g, 16, (x, y, .064))
    lathe("vase", [(0, 0), (.05, 0), (.035, .06), (.06, .13), (.055, .13), (0, .05)], gold, g, 24, (-.12, 0, .064)); R = random.Random(2); [ell("fl", (-.12 + R.uniform(-.09, .09), R.uniform(-.09, .09), .23 + R.uniform(-.02, .07)), (.035,) * 3, red if i % 3 else cloth, g) for i in range(16)]
    for x in (-.52, .52): lathe("cs", [(0, 0), (.05, 0), (.012, .015), (.01, .16), (.022, .17), (0, .17)], gold, g, 20, (x, 0, .064)); lathe("cn", [(0, .17), (.01, .17), (.01, .33), (0, .33)], cloth, g, 12, (x, 0, .064)); ell("fm", (x, 0, .42), (.009, .009, .022), pmat("candle", (1, .6, .18), .5, emit=25), g)
    return g


JF = .02   # the front strut stands on the roof, well behind the windscreen
def roof(r, x, y):
    """height of the car's own body at (x, y), car space"""
    z = []; dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    for q in r.children:
        if q.type == "MESH" and q.data.materials and q.data.materials[0].name.startswith("cpaint"):
            me = q.data; M = q.matrix_basis; a = V((x, y, 3)); from_ = M.inverted() @ a
            from mathutils.bvhtree import BVHTree
            T = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); h = T.ray_cast(from_, V((0, 0, -1)))[0]
            if h: z.append((M @ h).z)
    print("ROOF", round(x, 2), round(y, 2), [round(v, 3) for v in z]); return max(z) - .008 if z else 1.38


def jet(r):
    """airliner engine on roof straps"""
    g = em("jet", (0, -.05, 2.3), r); ms = load("jet.glb", 2.7, -pi / 2); zc = max(bounds(o)[1].z for o in ms) / 2
    for o in ms: o.data.transform(Matrix.Translation((0, 0, -zc))); o.parent = g; [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.6)
    y = pmat("strap", (.9, .55, .02), .6); m = bpy.data.materials["rail"]
    for yy in (JF, .55):
        for s in (1, -1): wire([(s * .46, yy, roof(r, s * .46, yy - .05) - 2.3), (s * .42, yy, -.35)], .035, m, g); zf = roof(r, s * .46, yy - .05) - 2.3; box("foot", (s * .46 - .075, yy - .11, zf - .012), (s * .46 + .075, yy + .11, zf + .022), m, g, .008); [lathe("bolt", [(0, 0), (.014, 0), (.014, .014), (0, .014)], y, g, 6, (s * .46 + .045 * q, yy + .07 * w, zf + .022)) for q in (1, -1) for w in (1, -1)]
        wire([(.56 * cos(a), yy, .56 * sin(a)) for a in [-.75 + (2 * pi - 1.64 - .0) * i / 24 * 1 for i in range(25)]], .022, y, g)
    nac = pmat("nac", (.8, .81, .83), .22, metal=.9, coat=.5); q = lathe("nac", [(.5, -.55), (.53, -.6), (.56, -.55), (.6, -.3), (.6, .2), (.55, .55), (.53, .55), (.57, .2), (.54, -.3), (.5, -.55)], nac, g, 64); q.rotation_euler = (-pi / 2, 0, 0); q.location = (0, -.72, 0); return g


def flame(g, at=(0, 1.35, 0), L=4.2, r0=.34, col=((.25, .35, 1), (1, .38, .08)), name="fire"):
    """exhaust plume: nested soft cones, blue core to orange tail"""
    f = em("flame", at, g)
    for k, (a, e) in enumerate(((1, 3), (.6, 9), (.28, 40))):
        m = bpy.data.materials.new(name + str(k)); m.use_nodes = True; t = m.node_tree; N, Lk = t.nodes, t.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); em_ = N.new("ShaderNodeEmission"); tp = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); al = N.new("ShaderNodeMapRange"); lw = N.new("ShaderNodeLayerWeight"); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; iv = N.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1
        Lk.new(tc.outputs["Generated"], sp.inputs[0]); Lk.new(sp.outputs[2], r.inputs[0]); r.color_ramp.elements[0].color = (*col[0], 1); r.color_ramp.elements[1].color = (*col[1], 1); r.color_ramp.elements[1].position = .75; Lk.new(r.outputs[0], em_.inputs[0]); em_.inputs[1].default_value = e
        lw.inputs[0].default_value = .35; Lk.new(lw.outputs["Facing"], iv.inputs[1]); al.inputs[1].default_value, al.inputs[2].default_value, al.inputs[3].default_value, al.inputs[4].default_value = 0, 1, .95, 0; Lk.new(sp.outputs[2], al.inputs[0]); Lk.new(al.outputs[0], mu.inputs[0]); Lk.new(iv.outputs[0], mu.inputs[1]); Lk.new(mu.outputs[0], mx.inputs[0]); Lk.new(tp.outputs[0], mx.inputs[1]); Lk.new(em_.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], out.inputs[0])
        q = lathe("fl", [(r0 * a * (1 + .25 * sin(u * 3) - u) * (1 if u < 1 else 0) + .004, u * L * (.55 + .45 * a)) for u in [i / 24 for i in range(25)]], m, f, 32); q.rotation_euler = (-pi / 2, 0, 0); q.visible_shadow = False
    l = bpy.data.lights.new("jl", "POINT"); l.energy, l.color, l.shadow_soft_size = 500, (1, .55, .3), .3; o = bpy.data.objects.new("jl", l); bpy.context.scene.collection.objects.link(o); o.parent, o.location = f, (0, .9, 0); return f


def sit(h, x, y, yaw, seat, floor=0, lean=0, fx=.12, fy=-.44, sc=.1):
    h.root((x, y, seat + sc - h.hipz), yaw); h.spine(lean); [h.leg(sd, (g * fx, fy, floor - h.pos.z), toe=g * .15) for sd, g in (("L", 1), ("R", -1))]


def grip(h, sd, c, ang, rad, tilt=.45):
    """a hand on the steering wheel: c = its centre (world), ang = where on the rim"""
    g = 1 if sd == "L" else -1; h.arm(sd, V(c) + V((rad * cos(ang), .1 + rad * sin(ang) * tilt * .8, rad * sin(ang) - .03)), pole=(g, .3, -.7), f=(-g * .35, -.7, .6), n=(-g * .3, -.8, -.5), curl=1.0, thumb=.6, local=False)


def cup(parent=None):
    g = em("cup", (0, 0, 0), parent); lathe("cp", [(0, 0), (.026, 0), (.036, .085), (.038, .087), (.035, .089), (.025, .004), (0, .004)], pmat("cupm", (.9, .88, .82), .5), g, 32); lathe("cf", [(0, .076), (.0345, .076)], pmat("coffee", (.09, .035, .012), .15, coat=1), g, 32); lathe("cbd", [(.0301, .03), (.0338, .06), (.0342, .06), (.0305, .03)], pmat("cupb", (.62, .02, .02), .5), g, 32); return g
