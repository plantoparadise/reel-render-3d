"""Toyota Hiace low roof (H200) louage, modelled from scratch: lofted shell, everything on it painted by position. Front = -Y, metres."""
from auto import *
PROF = [(-2.70, .44), (-2.715, .56), (-2.70, .665), (-2.672, .74), (-2.65, .86), (-2.60, .97), (-2.50, 1.09), (-2.36, 1.19), (-2.2, 1.275), (-1.95, 1.49), (-1.68, 1.72), (-1.43, 1.925), (-1.32, 1.985), (-1.12, 2.02), (-.6, 2.045), (.2, 2.055), (1.2, 2.045), (1.75, 2.02), (1.98, 1.975), (2.09, 1.86), (2.14, 1.62), (2.185, 1.2), (2.21, .7), (2.212, .5)]
WID = [(.26, .885), (.36, .92), (.6, .94), (.95, .945), (1.22, .935), (1.5, .895), (1.8, .85), (2.05, .81)]
AXY = (-1.67, .98); WR = .345


def interp(T, x):
    if x <= T[0][0]: return T[0][1]
    for (a, b), (c, d) in zip(T, T[1:]):
        if x <= c: return b + (d - b) * (x - a) / (c - a)
    return T[-1][1]


def smooth(P, n):
    """Catmull-Rom through the profile, n points per step"""
    Q = [P[0]] + P + [P[-1]]; O = []
    for i in range(1, len(Q) - 2):
        for k in range(n):
            t = k / n; O.append(tuple(.5 * (2 * Q[i][j] + (Q[i + 1][j] - Q[i - 1][j]) * t + (2 * Q[i - 1][j] - 5 * Q[i][j] + 4 * Q[i + 1][j] - Q[i + 2][j]) * t * t + (3 * Q[i][j] - Q[i - 1][j] - 3 * Q[i + 1][j] + Q[i + 2][j]) * t ** 3) for j in (0, 1)))
    return O + [P[-1]]


def section(y, zt):
    """right half of a slice: floor -> side -> shoulder -> middle of the roof"""
    u = max(0, (-2.2 - y) / .5); v = max(0, (y - 1.87) / .345); plan = (1 - .165 * u ** 2.7) * (1 - .07 * v ** 2.5); w = lambda z: interp(WID, z) * plan
    zb = .26; r = min(.13, (zt - zb) * .5); O = [(0, zb)] + [(w(zb) * k, zb) for k in (.5, .96)]
    O += [(w(zb + (zt - r - zb) * i / 26), zb + .012 + (zt - r - zb - .012) * i / 26) for i in range(27)]; wr = w(zt - r)
    O += [(wr - r * 1.15 * (1 - math.cos(a)), zt - r + r * .93 * math.sin(a)) for a in [math.pi / 2 * i / 12 for i in range(1, 13)]]; x1 = O[-1][0]; z1 = O[-1][1]
    return O + [(x1 * (1 - i / 10), z1 + (zt - z1) * (1 - (1 - i / 10) ** 2)) for i in range(1, 11)]


def paint():
    m = pmat("hiace", (.8, .8, .77), .3, coat=.8); t = m.node_tree; N, L = t.nodes, t.links; b = bsdf(m); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); x, y, z = sp.outputs
    def f(op, *a):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate(a):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    AND = lambda *a: a[0] if len(a) == 1 else f("MULTIPLY", a[0], AND(*a[1:])); gt = lambda a, k: f("GREATER_THAN", a, k); lt = lambda a, k: f("LESS_THAN", a, k)
    def OR(*a): return a[0] if len(a) == 1 else f("MAXIMUM", a[0], OR(*a[1:]))
    NOT = lambda a: f("SUBTRACT", 1, a); ax = f("ABSOLUTE", x)
    def rect(u, v, u0, u1, v0, v1, r=.06):
        p, q = [f("MAXIMUM", f("SUBTRACT", f("ABSOLUTE", f("SUBTRACT", w, (lo + hi) / 2)), (hi - lo) / 2 - r), 0) for w, lo, hi in ((u, u0, u1), (v, v0, v1))]; return lt(f("SQRT", f("ADD", f("MULTIPLY", p, p), f("MULTIPLY", q, q))), r)
    line = lambda w, c, h=.0045: lt(f("ABSOLUTE", f("SUBTRACT", w, c)), h)
    side = gt(ax, .7); front = f("SUBTRACT", y, f("MULTIPLY", f("SUBTRACT", z, 1.27), 1.2)); sl = f("ADD", y, f("MULTIPLY", f("SUBTRACT", z, 1.29), .5))
    def dwin(e): return AND(side, rect(y, z, -2.6, -.74 + e, 1.285 - e, 1.80 + e, .05), gt(front, -1.93 - 1.4 * e))
    def w1(e): return AND(side, rect(y, z, -.9, .50 + e, 1.30 - e, 1.80 + e, .05), gt(sl, -.33 - 1.2 * e))
    def w2(e): return AND(side, rect(y, z, .62 - e, 1.93 + e, 1.30 - e, 1.80 + e, .07))
    door = dwin(0); band = OR(w1(0), w2(0)); frame = AND(OR(w1(.045), w2(.045)), NOT(band)); dfr = AND(dwin(.022), NOT(door))
    wind = AND(rect(x, y, -.80, .80, -2.17, -1.42, .07), gt(z, 1.2)); wfr = AND(rect(x, y, -.825, .825, -2.2, -1.39, .08), gt(z, 1.2), NOT(wind)); rear = AND(gt(y, 1.95), rect(x, z, -.7, .7, 1.27, 1.8, .1)); win = OR(door, band, rear)
    bars = AND(band, OR(line(y, .12, .006), line(y, 1.28, .006)))
    stripe = OR(AND(side, rect(y, z, -2.03, 2.14, .835, 1.0, .002)), AND(lt(ax, .075), lt(y, -1.6), gt(z, .95))); thin = AND(side, gt(y, 50))
    black = OR(AND(lt(y, -2.18), lt(z, .69)), AND(gt(y, 1.88), lt(z, .54)), lt(z, .31)); nose = lt(y, -2.42); chrome = AND(nose, rect(x, z, -.548, .548, .694, .929, .002)); grille = AND(nose, OR(rect(x, z, -.53, .53, .862, .90, .006), rect(x, z, -.53, .53, .762, .81, .006), rect(x, z, -.5, .5, .40, .58, .03)))
    slats = AND(nose, rect(x, z, -.49, .49, .41, .57, .02), OR(line(z, .455, .006), line(z, .49, .006), line(z, .525, .006))); fogh = AND(nose, rect(ax, z, .585, .765, .40, .53, .02))
    top = f("SUBTRACT", z, f("MULTIPLY", f("SUBTRACT", ax, .52), .06)); inn = f("SUBTRACT", ax, f("MULTIPLY", f("SUBTRACT", z, .69), -.12)); head = AND(lt(y, -2.17), gt(inn, .535), gt(z, .69), lt(top, .925))
    fine = lambda w, c0, h: AND(head, line(w, c0, h)); cellb = OR(fine(ax, .725, .006), fine(ax, .865, .004)); lip = AND(head, OR(gt(top, .915), lt(z, .70), lt(inn, .547), gt(y, -2.185)))
    vo = N.new("ShaderNodeTexVoronoi"); vm = N.new("ShaderNodeMapping"); vm.inputs["Scale"].default_value = (70, 60, 24); L.new(tc.outputs["Object"], vm.inputs[0]); L.new(vm.outputs[0], vo.inputs["Vector"]); vo.inputs["Scale"].default_value = 1; vs_ = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], vs_.inputs[0]); fac = vs_.outputs[0]
    dd = f("ADD", f("POWER", f("DIVIDE", f("SUBTRACT", ax, .635), .058), 2), f("POWER", f("DIVIDE", f("SUBTRACT", z, .805), .058), 2)); core = AND(head, f("EXPONENT", f("MULTIPLY", dd, -1))); d2 = f("ADD", f("POWER", f("DIVIDE", f("SUBTRACT", ax, .795), .045), 2), f("POWER", f("DIVIDE", f("SUBTRACT", z, .80), .05), 2)); core2 = AND(head, f("EXPONENT", f("MULTIPLY", d2, -1))); shut = AND(lt(y, -2.18), OR(line(z, .972, .0035), line(z, .69, .003))); tail = AND(gt(y, 2.02), gt(ax, .78), rect(ax, z, .76, 1.2, .66, 1.24, .03))
    seam = AND(side, gt(z, .33), OR(AND(line(y, -.66), lt(z, 1.88)), AND(line(y, .56), lt(z, 1.88)), AND(line(front, -2.03, .006), gt(z, 1.27)), AND(line(y, -2.03), lt(z, 1.27), gt(z, .33)), AND(line(y, -2.18), gt(z, .31), lt(z, .972)), AND(line(z, 1.88), gt(y, -1.4), lt(y, .56)), AND(line(z, 1.05), gt(y, .56), lt(y, 2.1))))
    col = N.new("ShaderNodeRGB"); col.outputs[0].default_value = (.8, .8, .77, 1); c = col.outputs[0]
    def over(k, C):
        nonlocal c; n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; L.new(k, n.inputs[0]); L.new(c, n.inputs[6]); n.inputs[7].default_value = (*C, 1); c = n.outputs[2]
    for k, C in ((stripe, (.62, .01, .01)), (thin, (.62, .01, .01)), (seam, (.03, .03, .03)), (black, (.022, .022, .025)), (chrome, (.72, .72, .70)), (grille, (.012, .012, .014)), (slats, (.3, .31, .33)), (fogh, (.6, .61, .62)), (frame, (.33, .34, .36)), (dfr, (.012, .012, .014)), (wfr, (.012, .012, .014)), (win, (.008, .012, .016)), (bars, (.05, .05, .055)), (wind, (.02, .03, .035)), (shut, (.03, .03, .03)), (tail, (.6, .012, .01))): over(k, C)
    L.new(c, b.inputs["Base Color"]); gls = OR(win, wind, tail); L.new(f("ADD", f("SUBTRACT", .32, f("MULTIPLY", gls, .28)), f("MULTIPLY", black, .3)), b.inputs["Roughness"]); L.new(f("MULTIPLY", chrome, .85), b.inputs["Metallic"]); L.new(f("SUBTRACT", .85, f("MULTIPLY", black, .8)), b.inputs["Coat Weight"])
    L.new(f("SUBTRACT", f("SUBTRACT", 1, f("MULTIPLY", wind, .8)), f("MULTIPLY", win, .5)), b.inputs["Alpha"]); pass
    L.new(c, b.inputs["Emission Color"]); L.new(f("ADD", f("MULTIPLY", tail, 1.0), 0.0), b.inputs["Emission Strength"]); return m


def soft_(name, c, e):
    """a glow that fades at its edge"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); o, em_, tp, mx, lw, iv, p = [N.new("ShaderNode" + k) for k in ("OutputMaterial", "Emission", "BsdfTransparent", "MixShader", "LayerWeight", "Math", "Math")]
    em_.inputs[0].default_value = (*c, 1); em_.inputs[1].default_value = e; lw.inputs[0].default_value = .5; iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; p.operation = "POWER"; p.inputs[1].default_value = 2; L.new(lw.outputs["Facing"], iv.inputs[1]); L.new(iv.outputs[0], p.inputs[0]); L.new(p.outputs[0], mx.inputs[0]); L.new(tp.outputs[0], mx.inputs[1]); L.new(em_.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m


def hiace():
    r = em("louage"); K = {"root": r, "wh": []}; m = paint(); S = smooth(PROF, 9); vs, fs = [], []; n = len(section(0, 2.2))
    ring = 2 * n - 2
    for y, zt in S: h = section(y, zt); vs += [(px, y, pz) for px, pz in h] + [(-px, y, pz) for px, pz in h[-2:0:-1]]
    for i in range(1, len(S)): fs += [((i - 1) * ring + j, (i - 1) * ring + (j + 1) % ring, i * ring + (j + 1) % ring, i * ring + j) for j in range(ring)]
    fs += [tuple(range(ring - 1, -1, -1)), tuple((len(S) - 1) * ring + j for j in range(ring))]
    me = bpy.data.meshes.new("shell"); me.from_pydata(vs, [], fs); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new("shell", me); bpy.context.scene.collection.objects.link(o)
    rub = pmat("hrub", (.02, .02, .022), .65); cuts = []
    for y in AXY:
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.425, depth=3, location=(0, y, .36), rotation=(0, math.pi / 2, 0)); c = bpy.context.object; bpy.ops.object.transform_apply(); c.data.materials.append(rub); cuts.append(c); q = o.modifiers.new("c", "BOOLEAN"); q.operation, q.object, q.solver = "DIFFERENCE", c, "EXACT"; q.material_mode = "TRANSFER"
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; o.parent = r; [bpy.data.objects.remove(c) for c in cuts]; [setattr(p, "use_smooth", True) for p in me.polygons]; me.set_sharp_from_angle(angle=.6)
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(o.data); T = BVHTree.FromBMesh(bm); bm.free(); Z0, Z1, NU, NV = .696, .966, 40, 10
    def lamp(s_, u, v, off, pad=0):
        """a point of the headlight: u = grille -> corner, v = bumper -> bonnet, off = out of the body"""
        z = Z0 - pad + (Z1 - Z0 + 2 * pad) * v; a = V((s_ * (.555 - pad), -2.69, z)); c = V((s_ * .50, -2.185 + pad, z)); d0 = (V((a.x, a.y, 0)) - V((c.x, c.y, 0))).normalized(); a0, a1 = math.atan2(d0.x * s_, -d0.y), math.pi / 2; t = a0 + (a1 - a0) * u; d = V((s_ * math.sin(t), -math.cos(t), 0)); h = T.ray_cast(c, d)[0]; return h + d * off
    def patch(s_, off, pad=0): return [tuple(lamp(s_, i / NU, j / NV, off, pad)) for i in range(NU + 1) for j in range(NV + 1)]
    quads = [(i * (NV + 1) + j, (i + 1) * (NV + 1) + j, (i + 1) * (NV + 1) + j + 1, i * (NV + 1) + j + 1) for i in range(NU) for j in range(NV)]; house = pmat("lhouse", (.20, .21, .23), .25, metal=.9); lens = []
    for s_ in (1, -1):
        P0, P1 = patch(s_, .03), patch(s_, -.085); n0 = len(P0); rim = [(i, i + 1) for i in range(NV)] + [(i * (NV + 1) + NV, (i + 1) * (NV + 1) + NV) for i in range(NU)] + [(NU * (NV + 1) + j + 1, NU * (NV + 1) + j) for j in range(NV - 1, -1, -1)] + [((i + 1) * (NV + 1), i * (NV + 1)) for i in range(NU - 1, -1, -1)]
        cm = bpy.data.meshes.new("pocket"); cm.from_pydata(P0 + P1, [], quads + [tuple(n0 + k for k in q[::-1]) for q in quads] + [(a, b, b + n0, a + n0) for a, b in rim]); bm = bmesh.new(); bm.from_mesh(cm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(cm); bm.free(); cm.materials.append(house); c = bpy.data.objects.new("pocket", cm); bpy.context.scene.collection.objects.link(c); q = o.modifiers.new("p", "BOOLEAN"); q.operation, q.object, q.solver = "DIFFERENCE", c, "EXACT"; q.material_mode = "TRANSFER"
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; bpy.data.objects.remove(c)
        lm = bpy.data.meshes.new("lens"); lm.from_pydata(patch(s_, .003, -.0025), [], quads); lm.materials.append(glass("hlens", (.93, .96, 1), .10)); [setattr(p, "use_smooth", True) for p in lm.polygons]; l_ = bpy.data.objects.new("lens", lm); bpy.context.scene.collection.objects.link(l_); l_.parent = r; l_.visible_shadow = False; lens.append(l_)
    [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.6)
    ch = pmat("hchr", (.75, .76, .78), .15, metal=1); W = {}
    for k, p in {"FR": (-.8, AXY[0]), "FL": (.8, AXY[0]), "BR": (-.8, AXY[1]), "BL": (.8, AXY[1])}.items(): W[k] = em("lw", (*p, WR), r)
    K["wh"] = list(W.values())
    for q in load("ducato.glb", 4.99):   # wheels, seats, dash and steering wheel of the free Ducato
        k = next((k for k in W if k + "_wheel" in q.name), None)
        if k: q.data.transform(Matrix.Translation((.91 if "R" == k[1] else -.91, 1.54 if k[0] == "F" else -1.46, -.349))); q.parent = W[k]; [(setattr(bsdf(m).inputs["Base Color"], "default_value", (.07, .072, .078, 1)), [m.node_tree.links.remove(l) for l in list(bsdf(m).inputs["Base Color"].links)]) for m in q.data.materials if m and any(k_ in m.name.lower() for k_ in ("rim", "metal", "wheel", "varnish", "disk", "disc"))]; print("WHEELMAT", [m.name for m in q.data.materials])
        elif "interior" in q.name or "driving_wheel" in q.name: q.data.transform(Matrix.Translation((0, -.28, -.05)) @ Matrix.Diagonal((.86, .9, .93, 1))); q.parent = r
        else: bpy.data.objects.remove(q); continue
        [setattr(p, "use_smooth", True) for p in q.data.polygons]; q.data.set_sharp_from_angle(angle=.55)
    for q in [q for q in r.children if "interior" in q.name]:   # louages have no wall behind the driver: open cabin, two more rows of seats
        bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[p for p in bm.faces if "sits" not in q.name and min(v.co.y for v in p.verts) > -.7], context="FACES"); bm.to_mesh(q.data); bm.free()
        if "sits" in q.name:
            for dy, dz in ((.95, .10), (1.85, .2)): o = bpy.data.objects.new("rseat", q.data); bpy.context.scene.collection.objects.link(o); o.parent, o.location = r, (0, dy, dz)
    for s in (1, -1):
        box("mir", (s * 1.07 - .13, -1.95, 1.25), (s * 1.07 + .12, -1.80, 1.47), rub, r, .07); box("mg", (s * 1.07 - .1, -1.799, 1.28), (s * 1.07 + .09, -1.794, 1.44), ch, r, .002); wire([(s * .88, -1.8, 1.3), (s * 1.02, -1.87, 1.33)], .025, rub, r)
        for y in (-.84, -.5): box("hnd", (s * .94 - .012, y - .09, 1.09), (s * .94 + .022, y + .06, 1.125), rub, r, .012)
        
        refl, dkb = pmat("refl", (.93, .94, .96), .06, metal=1), pmat("bezel", (.05, .052, .058), .35, coat=.5)
        for u, R_, k in ((.19, .102, 0), (.54, .086, 1), (.82, .062, 2)):   # low beam, high beam, indicator
            p = lamp(s, u, .5, -.012); p2 = lamp(s, u + .02, .5, -.012); g = em("bowl", p, r); tn = (p2 - p); nrm = V((tn.y, -tn.x, 0)) * (1 if s > 0 else -1); nrm = nrm if nrm.y < 0 else -nrm; nrm = (nrm.normalized() * (.55 if k < 2 else 1) + V((0, -1, 0)) * (.45 if k < 2 else 0)).normalized(); g.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
            lathe("bw", [(0, -.058)] + [(R_ * i / 10, -.058 + .055 * (i / 10) ** 2) for i in range(1, 11)], refl, g, 48); lathe("bz", [(R_, -.004), (R_ + .002, .004), (R_ + .010, .004), (R_ + .012, -.03)], ch if k < 2 else dkb, g, 48)
            if k == 0: ell("lb", (0, 0, -.03), (.024, .024, .02), pmat("lowb", (1, .95, .85), .2, emit=30), g); ell("lh", (0, 0, -.036), (.055, .055, .012), soft_("halo", (1, .93, .8), 5), g)
            if k == 1: ell("lb", (0, 0, -.03), (.017, .017, .02), pmat("highb", (.75, .8, .85), .1, emit=.02), g)
            if k == 2: ell("lb", (0, 0, -.03), (.02, .02, .022), pmat("indb", (1, .38, .04), .2, emit=.6, coat=1), g)
        K["hl%d" % s] = beam((s * .66, -2.60, .831), r); 0
        x0 = s * .3; wire([(x0 - .28, -2.255, 1.255), (x0 + .02, -2.2, 1.32), (x0 + .3, -2.225, 1.29)], .01, rub, r)
    for z, h in ((.835, .02), (.735, .022)): box("bar", (-.53, -2.70, z - h), (.53, -2.64, z + h), pmat("gbar", (.55, .56, .58), .22, metal=1), r, .01)
    for a, b_, w in ((.105, .07, .010), (.037, .062, .0075), (.062, .023, .0075)): e = em("lg", (0, -2.735, .875), r); wire([(a * math.cos(i * math.pi / 8), 0, b_ * math.sin(i * math.pi / 8) + (.022 if a == .062 else 0)) for i in range(17)], w, ch, e)
    w = pmat("lsg", (.85, .85, .82), .45); cd = em("card", (-.30, -1.90, 1.315), r); box("cardb", (-.25, .002, 0), (.25, .008, .17), w, cd, .002); q = pic("lw", "louage.png", (-.24, 0, .01), (.24, 0, .16), "-y", cd, .5); cd.rotation_euler = (-.42, 0, -.06); area_ = None
    pic("lpl", "pl_louage.png", (-.27, -2.735, .565), (.27, -2.735, .677), "-y", r, .4); pic("lpl2", "pl_louage.png", (-.27, 2.228, .85), (.27, 2.228, .96), "+y", r, .4)
    for s, A in ((1, "+x"), (-1, "-x")): pic("dst", "dest.png", (s * .965, .85, .72), (s * .965, 1.0 + .0 + .0 + .0 + .0, .72), A, r) if False else None
    return K
