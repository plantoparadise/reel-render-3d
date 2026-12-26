"""people of the weird reel: own FK/IK, one pose per frame. World metres, Z up, a person faces -Y at yaw 0."""
import bpy, math, os
from mathutils import Vector as V, Matrix, Quaternion as Q
HERE = os.path.dirname(os.path.abspath(__file__))
def aa(ax, a): return Q(V(ax).normalized(), a)
class Human:
    def __init__(s, name, tag=""):
        with bpy.data.libraries.load(os.path.join(HERE, f"cast_{name}.blend")) as (src, dst): dst.objects = [o for o in src.objects]
        s.ob = {}
        for o in dst.objects: bpy.context.scene.collection.objects.link(o); s.ob[o.name.split(".")[0]] = o
        s.r = r = next(o for o in dst.objects if o.type == "ARMATURE"); s.name = name
        for o in dst.objects:   # the shirt's relief map has hard black edges: dark ragged seams
            if "t-shirt" in o.name and o.type == "MESH":
                for m in o.data.materials:
                    for n in m.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED": [m.node_tree.links.remove(l) for l in list(n.inputs["Normal"].links)]
        s.b = {b.name: b for b in r.data.bones}; s.rel, s.par = {}, {}
        for n, b in s.b.items(): s.par[n] = b.parent.name if b.parent else None; s.rel[n] = (b.parent.matrix_local.inverted() if b.parent else Matrix()) @ b.matrix_local
        for p in r.pose.bones: p.rotation_mode = "QUATERNION"
        s.used = set(); s.ank = s.b["foot.L"].head_local.z; s.root0 = Matrix(); s.reset()
        s.len = lambda a, c: (s.b[a].head_local - s.b[c].head_local).length
        s.hipz = s.b["upperleg01.L"].head_local.z
        s.kb = []; s.sm = 0; L = {g: s.b["levator05." + ("L" if g > 0 else "R")].head_local for g in (1, -1)}
        for k, o in s.ob.items():
            if o.type != "MESH" or not (k == name or "eyebrow" in k): continue
            o.shape_key_add(name="Basis"); kb = o.shape_key_add(name="smile"); s.kb.append(kb); W = o.matrix_world.copy()
            for i, v in enumerate(o.data.vertices):
                c = v.co; g = 1 if c.x > 0 else -1; m = L[g]; x = abs(c.x)
                if k == name:
                    if abs(c.z - m.z) > .09 or c.y > m.y + .07: continue
                    a = math.exp(-((x - abs(m.x)) / .013) ** 2 - ((c.z - m.z - .002) / .013) ** 2); e = math.exp(-((x - .042) / .02) ** 2 - ((c.z - m.z - .032) / .016) ** 2); lp = math.exp(-(x / .02) ** 2 - ((c.z - m.z - .004) / .01) ** 2)
                    if name == "khalti":   # soft round smile: the whole lip line bends like a U, corners go out more than up, cheeks fill
                        w = abs(m.x); u = min(x / w, 1.0); fade = 1 if x <= w else math.exp(-((x - w) / .011) ** 2); zf = math.exp(-((c.z - m.z) / .017) ** 2); up = (.006 * u * u - .0013) * fade * zf; ck = math.exp(-((x - .038) / .017) ** 2 - ((c.z - m.z - .03) / .015) ** 2)
                        kb.data[i].co = c + V((g * (.0045 * u * fade * zf + .002 * ck), .002 * u * fade * zf - .005 * ck, up + .003 * ck)); continue
                    kb.data[i].co = c + V((g * (.0075 * a + .002 * e), .004 * a - .0045 * e, .0105 * a + .004 * e - .0022 * lp))
                else: kb.data[i].co = c + V((0, 0, .0075 * max(0, 1 - x / .045) - .0035 * max(0, (x - .035) / .02)))
    def reset(s): s.q, s.c = {}, {}
    def W(s, n):
        if n not in s.c:
            p = s.par[n]; s.c[n] = (s.W(p) if p else s.root0) @ s.rel[n] @ s.q.get(n, Q()).to_matrix().to_4x4()
        return s.c[n]
    def H(s, n): return s.W(n).translation.copy()
    def rot(s, n, R):
        """turn a bone (and what hangs on it) by world rotation R about its head"""
        p = s.par[n]; A = ((s.W(p) if p else s.root0) @ s.rel[n]).to_quaternion(); s.q[n] = A.inverted() @ (R @ s.W(n).to_quaternion()); s.used.add(n); s.c = {}
    def root(s, pos, yaw=0, tilt=(0, 0)):
        """pos = floor point under the body (z<0 lowers the hips); tilt = whole body fwd / side"""
        s.reset(); s.pos, s.yaw = V(pos), yaw; s.root0 = Matrix.Translation(V(pos)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y"); return s
    def d(s, v): return Matrix.Rotation(s.yaw, 3, "Z") @ V(v)          # body direction -> world
    def at(s, v): return s.pos + s.d(v)                                 # body point -> world
    def spine(s, fwd=0, side=0, twist=0):
        for n in ("spine05", "spine04", "spine03", "spine02", "spine01"): s.rot(n, aa(s.d((1, 0, 0)), fwd / 5) @ aa(s.d((0, 1, 0)), side / 5) @ aa((0, 0, 1), twist / 5))
    def head(s, yaw=0, pitch=0, roll=0):
        """yaw>0 = to its left (+X), pitch>0 = down"""
        for n, k in (("neck01", .2), ("neck02", .15), ("neck03", .15), ("head", .5)): s.rot(n, aa((0, 0, 1), yaw * k) @ aa(s.d((1, 0, 0)), pitch * k) @ aa(s.d((0, 1, 0)), roll * k))
    def lookat(s, p, k=1.0, pitch=0, roll=0):
        v = Matrix.Rotation(-s.yaw, 3, "Z") @ (V(p) - s.H("head") - V((0, 0, .06))); y = math.atan2(v.x, -v.y); pt = -math.atan2(v.z, math.hypot(v.x, v.y))
        s.head(max(-1.25, min(1.25, y * k)), max(-.7, min(.7, pt * k)) + pitch, roll); s.eyes(p)
    def eyes(s, p=None, yaw=0, pitch=0):
        for e in ("eye.L", "eye.R"):
            if p is not None:
                f = s.W("head").to_quaternion() @ s.b["head"].matrix_local.to_quaternion().inverted() @ V((0, -1, 0)); t = (V(p) - s.H(e)).normalized(); R = f.rotation_difference(t); ax, an = R.to_axis_angle(); an = (an + math.pi) % (2 * math.pi) - math.pi; s.rot(e, Q(ax, max(-.5, min(.5, an))))
            else: s.rot(e, aa((0, 0, 1), yaw) @ aa(s.d((1, 0, 0)), pitch))
    def ik(s, a, b, e, tgt, pole):
        A, t = s.H(a), V(tgt); L1, L2 = s.len(a, b), s.len(b, e); D = t - A; d = max(abs(L1 - L2) + .01, min(D.length, (L1 + L2) * .998)); u = D.normalized(); t = A + u * d
        x = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(0, L1 * L1 - x * x)); p = V(pole); p = (p - u * p.dot(u)).normalized(); E = A + u * x + p * h
        s.rot(a, (s.H(b) - A).rotation_difference(E - A)); s.rot(b, (s.H(e) - E).rotation_difference(t - E))
    def arm(s, sd, tgt, pole=None, f=None, n=None, curl=.25, thumb=.2, local=True):
        """tgt = wrist; f = where the fingers point, n = where the palm looks; local = in body axes"""
        for bn in list(s.q):   # a new pose starts from a relaxed arm, never on top of the last one
            if bn.endswith("." + sd) and bn.startswith(("upperarm", "lowerarm", "wrist", "finger")): del s.q[bn]
        s.c = {}
        g = 1 if sd == "L" else -1; w = (lambda v: s.d(v)) if local else V; T = s.at(tgt) if local else V(tgt)
        s.ik("upperarm01." + sd, "lowerarm01." + sd, "wrist." + sd, T, w(pole) if pole is not None else s.d((g * .5, .5, -1)))
        if f is not None:
            fc, nc = s.hand(sd); f = w(f).normalized(); n = w(n if n is not None else (0, 0, -1)); n = (n - f * n.dot(f)).normalized()
            m = lambda a, b: Matrix((a, b, a.cross(b))).transposed(); R = (m(f, n) @ m(fc, nc).transposed()).to_quaternion()
            ax = (s.H("wrist." + sd) - s.H("lowerarm02." + sd)).normalized(); tw = 2 * math.atan2(V((R.x, R.y, R.z)).dot(ax), R.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
            s.rot("lowerarm02." + sd, aa(ax, tw * .6)); fc, nc = s.hand(sd); s.rot("wrist." + sd, (m(f, n) @ m(fc, nc).transposed()).to_quaternion())
        s.curl(sd, curl, thumb)
    def hand(s, sd):
        w = s.H("wrist." + sd); f = (s.H("finger3-1." + sd) - w).normalized(); q = s.H("finger2-1." + sd) - s.H("finger5-1." + sd); n = f.cross(q) if sd == "L" else q.cross(f); return f, (n - f * n.dot(f)).normalized()
    def curl(s, sd, k, thumb=.2):
        """k = one number or 4 (index..little)"""
        ks = (k,) * 4 if isinstance(k, (int, float)) else k; f, n = s.hand(sd); ax = f.cross(n)
        for i, c in enumerate(ks):
            for j in (1, 2, 3): s.rot(f"finger{i + 2}-{j}.{sd}", aa(ax, c * (.9 if j == 1 else 1.1 if j == 2 else .7)))
        for j in (2, 3): s.rot(f"finger1-{j}.{sd}", aa(ax * .3 + n.cross(ax) * 0 + f.cross(n) * .2 + n * (-1 if sd == "L" else 1) * .9, thumb))
    def palm(s, sd, fwd=.09, out=.03): f, n = s.hand(sd); return s.H("wrist." + sd) + f * fwd + n * out
    def leg(s, sd, tgt, pole=(0, -1, 0), toe=0, pitch=0, local=True):
        """tgt = point under the ankle; toe = foot yaw, pitch>0 = toes down"""
        T = s.at(tgt) if local else V(tgt); q0 = s.b["foot." + sd].matrix_local.to_quaternion()
        up = aa((0, 0, 1), s.yaw + toe) @ aa((1, 0, 0), pitch); s.ik("upperleg01." + sd, "lowerleg01." + sd, "foot." + sd, T + up @ V((0, 0, s.ank)), s.d(pole) if local else V(pole))
        s.rot("foot." + sd, (up @ q0) @ s.W("foot." + sd).to_quaternion().inverted())
    def stand(s, w=.1, dy=0):
        for sd, g in (("L", 1), ("R", -1)): s.leg(sd, (g * w, dy - .02, -s.pos.z), toe=g * .18)
    def walk(s, ph, stride=.34, lift=.1, w=.08):
        for sd, g, o in (("L", 1, 0), ("R", -1, .5)):
            u = (ph + o) % 1; y, z, p = (stride * (4 * u - 1), 0, 0) if u < .5 else (stride * (3 - 4 * u), lift * math.sin((u - .5) * 2 * math.pi), .5 * math.sin((u - .5) * 2 * math.pi))
            s.leg(sd, (g * w, y, z), toe=g * .08, pitch=p if u > .5 else 0)
        return .025 * math.cos(ph * 4 * math.pi)
    def face(s, jaw=0, lid=0, brow=0, frown=0, smile=0):
        s.sm = smile
        X, Y = s.W("head").to_quaternion() @ s.b["head"].matrix_local.to_quaternion().inverted() @ V((1, 0, 0)), s.W("head").to_quaternion() @ s.b["head"].matrix_local.to_quaternion().inverted() @ V((0, 1, 0))
        if jaw: s.rot("jaw", aa(X, jaw * .42))
        for sd, g in (("L", 1), ("R", -1)):
            if lid: s.rot("orbicularis03." + sd, aa(X, lid * .62)); s.rot("orbicularis04." + sd, aa(X, -lid * .15))
            if brow: s.rot("oculi01." + sd, aa(X, -brow * .16)); s.rot("oculi02." + sd, aa(X, -brow * .12))
            if frown: s.rot("oculi01." + sd, aa(X, frown * .14) @ aa(Y, 0))
    def key(s, f):
        r = s.r; r.matrix_world = s.root0; r.rotation_mode = "XYZ"; r.keyframe_insert("location", frame=f); r.rotation_euler = s.root0.to_euler("XYZ", getattr(s, "pe", None) or s.root0.to_euler()); s.pe = r.rotation_euler.copy(); r.keyframe_insert("rotation_euler", frame=f)
        for n in s.used:
            p = r.pose.bones[n]; q = s.q.get(n, Q()).copy(); 
            if q.dot(p.rotation_quaternion) < 0: q.negate()
            p.rotation_quaternion = q; p.keyframe_insert("rotation_quaternion", frame=f)
        for kb in s.kb: kb.value = max(0, min(1, s.sm)); kb.keyframe_insert("value", frame=f)
    def hide(s, part, h=True):
        for k, o in s.ob.items():
            if part in k: o.hide_render = h
