"""Small modelling kit for Blender: shapes, materials, joints and rendering. Everything in the game's art is built from this.
Characters are built facing -Y (the camera) and standing on z = 0, then turned to face left or right."""
import bpy, math
from mathutils import Euler, Matrix, Vector

def rgb(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c]

_mats, _balls = {}, {}
HOLO = [False]  # when on, every material becomes a blue hologram
def mat(color, rough=.45, metal=0., glow=0., alpha=1.):
    if HOLO[0]:
        k = sum(rgb(color))/3; color = "%02x%02x%02x" % tuple(round(a+(b-a)*min(1, k**.5)) for a, b in ((10, 150), (70, 235), (190, 255))); rough, metal, glow = .3, 0., .55
    key = (color, rough, metal, glow, alpha)
    if key not in _mats:
        m = bpy.data.materials.new(str(key)); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*rgb(color), 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        b.inputs["Alpha"].default_value = alpha
        if glow: b.inputs["Emission Color"].default_value = (*rgb(color), 1); b.inputs["Emission Strength"].default_value = glow
        _mats[key] = m
    return _mats[key]

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear(); _balls.clear()

def _place(o, m, parent, at, rot, scale=(1, 1, 1)):
    if o.data and m: o.data.materials.append(m)
    o.parent = parent; o.location = at; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = scale
    return o

def _smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def joint(parent=None, at=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new("joint", None); bpy.context.collection.objects.link(o)
    return _place(o, None, parent, at, rot)

def ball(m, parent, at, r, rot=(0, 0, 0)):
    if m not in _balls:  # one mesh per material, shared by every ball that uses it
        N, R = 40, 24; vs = [(math.sin(math.pi*i/R)*math.cos(2*math.pi*k/N), math.sin(math.pi*i/R)*math.sin(2*math.pi*k/N), math.cos(math.pi*i/R)) for i in range(1, R) for k in range(N)]+[(0, 0, 1), (0, 0, -1)]
        fs = [(i*N+k, (i+1)*N+k, (i+1)*N+(k+1) % N, i*N+(k+1) % N) for i in range(R-2) for k in range(N)]+[(len(vs)-2, k, (k+1) % N) for k in range(N)]+[(len(vs)-1, (R-2)*N+(k+1) % N, (R-2)*N+k) for k in range(N)]
        me = bpy.data.meshes.new("ball"); me.from_pydata(vs, [], fs); me.materials.append(m); _balls[m] = me
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("ball", _balls[m]); bpy.context.collection.objects.link(o)
    return _place(o, None, parent, at, rot, (r, r, r) if isinstance(r, (int, float)) else r)

def box(m, parent, at, size, rot=(0, 0, 0), bevel=.03, segments=4):
    x, y, z = (v/2 for v in size); me = bpy.data.meshes.new("box")
    me.from_pydata([(a*x, b*y, c*z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = bpy.data.objects.new("box", me); bpy.context.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = min(bevel, min(size)*.49); b.segments = segments; _smooth(o)
        o.modifiers.new("n", "WEIGHTED_NORMAL")
    return _place(o, m, parent, at, rot)

def lathe(m, parent, at, profile, rot=(0, 0, 0), squash=1., n=48):
    """Spin (radius, z) points around Z. squash flattens it front to back."""
    vs = [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)*squash, z) for r, z in profile for i in range(n)]
    fs = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range((len(profile)-1)*n, len(profile)*n))]
    me = bpy.data.meshes.new("lathe"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("lathe", me); bpy.context.collection.objects.link(o)
    _smooth(o); e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = math.radians(50)
    return _place(o, m, parent, at, rot)

def tube(m, parent, points, radii, at=(0, 0, 0), rot=(0, 0, 0)):
    """A round tube through points. radii is one number or one per point, so it can taper."""
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 8; cu.use_fill_caps = True; cu.resolution_u = 10
    s = cu.splines.new("BEZIER"); s.bezier_points.add(len(points)-1)
    for i, p in enumerate(points):
        b = s.bezier_points[i]; b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
        b.radius = radii if isinstance(radii, (int, float)) else radii[i]
    o = bpy.data.objects.new("tube", cu); bpy.context.collection.objects.link(o)
    return _place(o, m, parent, at, rot)

def limb(m, parent, a, b, ra, rb):
    """A tapered arm or leg piece with round ends."""
    a, b = Vector(a), Vector(b)
    ball(m, parent, a, ra); ball(m, parent, b, rb)
    o = lathe(m, parent, a, [(ra, 0), (rb, (b-a).length)]); o.rotation_euler = (b-a).to_track_quat("Z", "Y").to_euler()
    return o

def prism(m, parent, pts, thick, at=(0, 0, 0), rot=(0, 0, 0), bevel=.012):
    """A flat outline in the XZ plane, given thickness along Y."""
    n = len(pts); vs = [(x, y, z) for y in (-thick/2, thick/2) for x, z in pts]
    fs = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    me = bpy.data.meshes.new("prism"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("prism", me); bpy.context.collection.objects.link(o)
    import bmesh
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if bevel:
        k = o.modifiers.new("b", "BEVEL"); k.width = bevel; k.segments = 3; _smooth(o); o.modifiers.new("n", "WEIGHTED_NORMAL")
    return _place(o, m, parent, at, rot)

class Shell:
    """A lathe body that clothes can be wrapped onto: angle 0 is the front, z the height."""
    def __init__(self, m, parent, profile, squash=.74):
        self.j, self.p, self.s = parent, profile, squash; lathe(m, parent, (0, 0, 0), profile, squash=squash)
    def at(self, az, z, lift=0.):
        p = self.p; r = p[-1][0]
        for (r0, z0), (r1, z1) in zip(p, p[1:]):
            if z0 <= z <= z1: r = r0+(r1-r0)*(z-z0)/(z1-z0); break
        else: r = p[0][0] if z < p[0][1] else r
        a = math.radians(az); return Vector(((r+lift)*math.sin(a), -(r+lift/self.s)*self.s*math.cos(a), z))
    def wrap(self, m, z0, z1, left, right, lift=.006, n=20, k=12):
        """Cloth between two angles that may change with height."""
        f = lambda v: v if callable(v) else (lambda z: v)
        left, right = f(left), f(right); vs = []
        for i in range(n+1):
            z = z0+(z1-z0)*i/n; vs += [self.at(left(z)+(right(z)-left(z))*j/k, z, lift) for j in range(k+1)]
        fs = [(i*(k+1)+j, i*(k+1)+j+1, (i+1)*(k+1)+j+1, (i+1)*(k+1)+j) for i in range(n) for j in range(k)]
        me = bpy.data.meshes.new("wrap"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("wrap", me); bpy.context.collection.objects.link(o)
        return _smooth(_place(o, m, self.j, (0, 0, 0), (0, 0, 0)))

def ground(root, soles):
    """Move the figure so its lowest sole touches the floor. This gives the walk its natural bob."""
    bpy.context.view_layer.update()
    root.location.z -= min((o.matrix_world @ v.co).z for o in soles for v in o.data.vertices)

class Head:
    """An ellipsoid that knows its own surface, so faces can be drawn on it with angles in degrees."""
    def __init__(self, m, parent, at, radii):
        self.j = joint(parent, at); self.r = radii; self.o = ball(m, self.j, (0, 0, 0), radii)
    def at(self, az, el, lift=0.):
        a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
        return Vector([d[i]*(self.r[i]+lift) for i in range(3)])
    def patch(self, m, az0, az1, top, bottom, lift=.006, n=28, k=8):
        """A decal between two curves top(az) and bottom(az)."""
        vs = []
        for i in range(n+1):
            az = az0+(az1-az0)*i/n; t, b = top(az), bottom(az)
            vs += [self.at(az, b+(t-b)*j/k, lift) for j in range(k+1)]
        fs = [(i*(k+1)+j, (i+1)*(k+1)+j, (i+1)*(k+1)+j+1, i*(k+1)+j+1) for i in range(n) for j in range(k)]
        me = bpy.data.meshes.new("patch"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("patch", me); bpy.context.collection.objects.link(o)
        return _smooth(_place(o, m, self.j, (0, 0, 0), (0, 0, 0)))
    def line(self, m, pts, r, lift=.0):
        return tube(m, self.j, [self.at(a, e, lift) for a, e in pts], r)
    def eye(self, az, el, r, look=(0, 0), lid=0., skin=None, white="ffffff", iris="4a2f1c", closed=False):
        p = self.at(az, el, -r*.35); j = joint(self.j, p, (el*.6, 0, az*.8))
        if closed:
            ball(skin, j, (0, 0, 0), (r, r*.75, r*1.1)); tube(mat("2a1a14"), j, [(-r*.8, -r*.62, -.1*r), (0, -r*.82, -r*.4), (r*.8, -r*.62, -.1*r)], r*.09); return
        ball(mat(white, .15), j, (0, 0, 0), (r, r*.75, r*1.1))
        x, z = look[0]*r, look[1]*r
        ball(mat(iris, .2), j, (x, -r*.52, z), (r*.52, r*.3, r*.56)); ball(mat("080808", .1), j, (x*1.05, -r*.64, z), (r*.32, r*.22, r*.36))
        ball(mat("ffffff", .1, glow=1), j, (x-r*.14, -r*.82, z+r*.2), r*.1)
        if lid and skin:
            o = lathe(skin, j, (0, 0, 0), [(math.cos(math.radians(a))*1.07, math.sin(math.radians(a))*1.07) for a in range(int(90-lid*180), 91, 6)], rot=(12, 0, 0)); o.scale = (r, r*.78, r*1.1)

class Plate(Head):
    """A flat face: same drawing calls, but coordinates are hundredths of a unit on the front of a box."""
    def __init__(self, parent, at): self.j = joint(parent, at); self.r = (1, 1, 1)
    def at(self, x, z, lift=0.): return Vector((x/100, -lift, z/100))

def studio(width, height, res, tilt=12, low=.12):
    """Orthographic camera from slightly above, warm key light, cool fill and rim. Transparent background. width/height are world units."""
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = round(res*width/height), res
    sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.75, .85, 1, 1); bg.inputs[1].default_value = .55
    def sun(rot, power, color, angle=12):
        l = bpy.data.lights.new("sun", "SUN"); l.energy = power; l.color = color; l.angle = math.radians(angle)
        o = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sun((48, 0, -28), 2.6, (1, .95, .86)); sun((65, 0, 50), .7, (.75, .85, 1), 40); sun((-60, 0, 25), 2.2, (.9, .95, 1))
    c = bpy.data.cameras.new("cam"); c.type = "ORTHO"; c.ortho_scale = max(width, height); o = bpy.data.objects.new("cam", c); bpy.context.collection.objects.link(o)
    tilt = math.radians(tilt); mid = height/2-low
    o.location = (0, -10*math.cos(tilt), mid+10*math.sin(tilt)); o.rotation_euler = (math.radians(90)-tilt, 0, 0); sc.camera = o

def render(path):
    bpy.context.scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)
