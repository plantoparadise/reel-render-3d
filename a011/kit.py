"""set toolbox of the weird reel"""
import sys, os, math, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix, Quaternion
from camel import *
from hum import Human
V = Vector
def box(name, lo, hi, m, parent=None, bev=.008):
    lo, hi = V(lo), V(hi); me = bpy.data.meshes.new(name); import bmesh; b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    for v in b.verts: v.co = V([(lo[i] + hi[i]) / 2 + v.co[i] * (hi[i] - lo[i]) for i in range(3)])
    b.to_mesh(me); b.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); o.parent = parent
    if bev: q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = bev, 3
    return o
def tiled(name, img, size, r=.25, tintc=None):
    m = pmat(name, (1, 1, 1), r); t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(os.path.join(HERE, img)); i.projection, i.projection_blend = "BOX", .0
    g = t.nodes.new("ShaderNodeNewGeometry"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size,) * 3; t.links.new(g.outputs["Position"], mp.inputs[0]); t.links.new(mp.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], b.inputs["Base Color"]); return m
def wire(pts, r, m, parent=None):
    c = bpy.data.curves.new("wire", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 4; s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for b, p in zip(s.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    c.materials.append(m); o = bpy.data.objects.new("wire", c); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def area(loc, at, size, e, c):
    l = bpy.data.lights.new("a", "AREA"); l.size, l.energy, l.color = size, e, c; o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat("-Z", "Y").to_euler(); return o
def cam(loc, at, lens):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o; return o
def setup(w, h, n, sky, st):
    S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = n; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, h, 100
    q = bpy.data.worlds.new("w"); S.world = q; q.use_nodes = True; b = q.node_tree.nodes["Background"]; b.inputs[0].default_value = (*sky, 1); b.inputs[1].default_value = st; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Punchy"
