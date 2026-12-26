"""a camel from scratch. +X = ahead, Z up, metres. camel() -> dict(root, neck/head rig)"""
import bpy, math, random
from mathutils import Vector
V = Vector
def pmat(name, c, r=.7, coat=0, sss=0, emit=0, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Coat Weight"].default_value = coat; b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def fur():
    m = pmat("camelfur", (.5, .3, .15), .85); N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); b.inputs["Sheen Weight"].default_value = .5
    tc = N.new("ShaderNodeTexCoord"); n1 = N.new("ShaderNodeTexNoise"); n2 = N.new("ShaderNodeTexNoise"); mp = N.new("ShaderNodeMapping"); r = N.new("ShaderNodeValToRGB"); bp = N.new("ShaderNodeBump")
    n1.inputs["Scale"].default_value = 3.5; n1.inputs["Detail"].default_value = 5; mp.inputs["Scale"].default_value = (30, 150, 40); n2.inputs["Scale"].default_value = 3; n2.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], n1.inputs["Vector"]); L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n2.inputs["Vector"]); L.new(n1.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .3, (.3, .155, .065, 1), .72, (.6, .39, .2, 1)
    L.new(r.outputs[0], b.inputs["Base Color"]); L.new(n2.outputs[0], bp.inputs["Height"]); bp.inputs["Strength"].default_value = .4; bp.inputs["Distance"].default_value = .02; L.new(bp.outputs[0], b.inputs["Normal"])
    return m
def blob(name, balls, m, parent, res=.022, smooth=8):
    """union of ellipsoid chains: balls = [(p0, r0, p1, r1, squash y)] -> voxel remesh"""
    vs, fs = [], []
    for p0, r0, p1, r1, sq in balls:
        p0, p1 = V(p0), V(p1); d = p1 - p0; n = max(2, int(d.length / (min(r0, r1) * .3)) + 1)
        for k in range(n):
            u = k / (n - 1); c = p0 + d * u; r = r0 + (r1 - r0) * u; b0 = len(vs)
            for i in range(9):
                a = math.pi * i / 8
                for j in range(14):
                    q = 2 * math.pi * j / 14; vs.append(c + V((r * math.sin(a) * math.cos(q), r * sq * math.sin(a) * math.sin(q), r * math.cos(a))))
            for i in range(8):
                for j in range(14): fs.append((b0 + i * 14 + j, b0 + (i + 1) * 14 + j, b0 + (i + 1) * 14 + (j + 1) % 14, b0 + i * 14 + (j + 1) % 14))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    rm = o.modifiers.new("r", "REMESH"); rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", res, True
    s = o.modifiers.new("s", "SMOOTH"); s.factor, s.iterations = .5, smooth
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me2; me2.materials.clear(); me2.materials.append(m)
    for p in me2.polygons: p.use_smooth = True
    o.parent = parent; return o
_S = {}
def ell(name, loc, sc, m, parent, rot=(0, 0, 0)):
    """ellipsoid; all of one material share a mesh (thousands of these)"""
    if m.name not in _S:
        import bmesh; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=20, radius=1); me = bpy.data.meshes.new("ball"); b.to_mesh(me); b.free(); me.materials.append(m)
        for p in me.polygons: p.use_smooth = True
        _S[m.name] = me
    o = bpy.data.objects.new(name, _S[m.name]); bpy.context.scene.collection.objects.link(o); o.location, o.scale, o.rotation_euler, o.parent = loc, sc, rot, parent; return o
def em(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location, o.parent = loc, parent; return o
def head(F, parent):
    """origin = where the neck meets the skull; muzzle along +X"""
    h = em("camel_head", (0, 0, 0), parent); G = {"head": h}
    blob("skull", [((-.02, 0, 0), .115, (.1, 0, .035), .125, .9), ((.1, 0, .03), .12, (.27, 0, -.03), .088, .82), ((.27, 0, -.03), .088, (.4, 0, -.06), .082, .92),
        ((.1, .07, .075), .05, (.17, .075, .065), .042, 1), ((.1, -.07, .075), .05, (.17, -.075, .065), .042, 1), ((.05, 0, .1), .06, (-.05, 0, .1), .07, 1.1),
        ((.4, .034, -.075), .056, (.45, .03, -.1), .045, .9), ((.4, -.034, -.075), .056, (.45, -.03, -.1), .045, .9)], F, h, .011, 5)
    j = G["jaw"] = em("camel_jaw", (.08, 0, -.075), h)
    blob("jawm", [((0, 0, 0), .06, (.2, 0, -.045), .052, .95), ((.2, 0, -.045), .052, (.335, 0, -.062), .044, 1.1)], F, j, .011, 5)
    lip = pmat("lip", (.2, .1, .075), .5, coat=.25); dark = pmat("nos", (.02, .012, .01), .6)
    ell("inm", (.3, 0, -.115), (.13, .045, .016), dark, h); ell("tongue", (.22, 0, -.02), (.1, .034, .015), pmat("tng", (.65, .2, .22), .35, coat=.4), j)
    teeth = pmat("teeth", (.82, .74, .5), .35, coat=.4)
    for s in (1, -1):
        ell("nostril", (.462, s * .038, -.052), (.012, .006, .024), dark, h, (.5 * s, .5, .35 * s))
        for k in range(3): ell("tooth", (.3 + .0 * k, s * (.008 + k * .014), -.018 - .002 * k), (.008, .0075, .018), teeth, j)
        e = G["eye%d" % s] = em("eye", (.145, s * .098, .065), h); ell("ball", (0, 0, 0), (.036, .03, .036), pmat("ceye", (.035, .016, .008), .05, coat=1), e)
        l = G["lid%d" % s] = em("lid", (.145, s * .098, .065), h)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20); o = bpy.context.object; o.data.materials.append(F); o.parent, o.scale = l, (.044, .037, .044)
        import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context="VERTS"); bm.to_mesh(o.data); bm.free()
        for p in o.data.polygons: p.use_smooth = True
        for k in range(15):  # the famous lashes
            a = math.radians(-65 + 130 * k / 14); c = bpy.data.curves.new("lash", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .0017, 1; sp = c.splines.new("BEZIER"); sp.bezier_points.add(1)
            p0 = V((.042 * math.sin(a), s * .037 * math.cos(a), -.002)); d = V((math.sin(a) * .8, s * math.cos(a), 0)).normalized()
            for bpnt, co, rr in zip(sp.bezier_points, (p0, p0 + d * .034 + V((0, 0, -.012))), (1, .15)): bpnt.co, bpnt.radius = co, rr; bpnt.handle_left_type = bpnt.handle_right_type = "AUTO"
            sp.bezier_points[0].handle_right_type = "FREE"; sp.bezier_points[0].handle_right = p0 + d * .018 + V((0, 0, -.014)); c.materials.append(dark); q = bpy.data.objects.new("lash", c); bpy.context.scene.collection.objects.link(q); q.parent = l
        r = G["ear%d" % s] = em("ear", (-.045, s * .085, .125), h); ell("earo", (0, s * .02, .05), (.022, .034, .062), F, r, (-.45 * s, -.3, 0)); ell("eari", (.014, s * .021, .05), (.014, .022, .046), dark, r, (-.45 * s, -.3, 0))
    rnd = random.Random(1)
    tuft = pmat("tuft", (.17, .085, .035), .9)
    for k in range(260):
        a, q = rnd.uniform(0, 6.28), rnd.random() ** .5; p = V((-.03 + .075 * q * math.cos(a), .075 * q * math.sin(a), .158 - .03 * q * q)); c = bpy.data.curves.new("h", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", .0028, 0
        sp = c.splines.new("POLY"); sp.points.add(2)
        for i, (u, w) in enumerate(((0, 1), (.6, .8), (1, .1))): sp.points[i].co = (*(p + V((-.03 * u * u + rnd.uniform(-.014, .014) * u, p.y * .5 * u + rnd.uniform(-.014, .014) * u, .055 * u))), 1); sp.points[i].radius = w
        c.materials.append(tuft); o = bpy.data.objects.new("h", c); bpy.context.scene.collection.objects.link(o); o.parent = h
    return G
def neck_curve(pts, radii, F, parent=None):
    c = bpy.data.curves.new("neck", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u, c.use_fill_caps = "3D", 1, 10, 24, True; s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for b, p, r in zip(s.bezier_points, pts, radii): b.co, b.radius = p, r; b.handle_left_type = b.handle_right_type = "AUTO"
    c.materials.append(F); o = bpy.data.objects.new("neck", c); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
