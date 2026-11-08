"""AeroGrove — pembangun scene Blender (CLI).

Pemakaian:
  blender -b --factory-startup -P build.py -- <lokasi>
  lokasi: halte | taman | sekolah | studio
Hasil: scenes/<lokasi>.blend berisi kamera untuk setiap shot (lihat SHOTS di bawah).
Aset lingkungan dari Sketchfab (CC-BY), lihat assets/CREDITS.txt. Shelter AeroGrove dimodelkan prosedural.
"""
import bpy, bmesh, math, os, random, sys, re
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'assets')
LOC = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'halte'
PRE, LEN = 40, 120          # preroll (partikel) + panjang shot (frame)
FS, FE = 1, PRE + LEN
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = FS, FE
sc.render.fps = 24

# ---------------------------------------------------------------- render
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.eevee.taa_render_samples = 32
for k, v in (('use_raytracing', True), ('use_shadows', True)):
    try: setattr(sc.eevee, k, v)
    except Exception: pass
try:
    sc.eevee.ray_tracing_options.resolution_scale = '2'
    sc.eevee.use_fast_gi = True
except Exception: pass
sc.render.use_motion_blur = True
try: sc.render.motion_blur_shutter = 0.35
except Exception: pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    try: sc.view_settings.look = 'Medium High Contrast'
    except Exception: pass
sc.view_settings.exposure = 0.0

# ---------------------------------------------------------------- helpers
def col(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or sc.collection).children.link(c)
    return c

MAIN = col('AeroGrove')
ENV = col('Environment')

def link(o, c=None):
    for uc in list(o.users_collection): uc.objects.unlink(o)
    (c or ENV).objects.link(o)
    return o

def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, estr=0.0, alpha=1.0, trans=0.0, sss=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if sss: b.inputs['Subsurface Weight'].default_value = sss
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    return m

def nodes(m):
    return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes.get('Principled BSDF')

def box(name, size, loc, m=None, c=None, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bm = o.modifiers.new('bev', 'BEVEL'); bm.width = bevel; bm.segments = 2
    if m: o.data.materials.append(m)
    return link(o, c)

def cyl(name, r, d, loc, m=None, c=None, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object; o.name = name
    if m: o.data.materials.append(m)
    return link(o, c)

def plane(name, size, loc, m=None, c=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    if m: o.data.materials.append(m)
    return link(o, c)

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def drv(obj_or_socket, path, idx, expr):
    d = obj_or_socket.driver_add(path, idx) if idx is not None else obj_or_socket.driver_add(path)
    d.driver.type = 'SCRIPTED'
    d.driver.expression = expr
    return d

# ---------------------------------------------------------------- material library
M = {}
def build_materials():
    # marmer putih dengan urat abu-abu
    m = mat('Marble', (0.92, 0.92, 0.91), 0.25); n, l, b = nodes(m)
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 8; wv = n.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 1.2
    wv.inputs['Distortion'].default_value = 14; wv.inputs['Detail'].default_value = 6
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.55, 0.56, 0.57, 1); ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (0.94, 0.94, 0.93, 1)
    l.new(tc.outputs['Object'], wv.inputs['Vector']); l.new(wv.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], b.inputs['Base Color']); M['marble'] = m
    # terakota + serabut kelapa berpori
    m = mat('Terracotta', (0.62, 0.25, 0.10), 0.85); n, l, b = nodes(m)
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 60
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 18
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (0.50, 0.16, 0.05, 1); mix.inputs[7].default_value = (0.36, 0.10, 0.03, 1)
    l.new(nz.outputs['Fac'], mix.inputs[0]); l.new(mix.outputs[2], b.inputs['Base Color'])
    l.new(vo.outputs['Distance'], bump.inputs['Height']); l.new(bump.outputs['Normal'], b.inputs['Normal'])
    M['terra'] = m
    M['terra_wet'] = mat('TerracottaWet', (0.42, 0.15, 0.06), 0.25)
    M['wood'] = mat('Wood', (0.33, 0.15, 0.07), 0.55)
    M['roof'] = mat('RoofTerracotta', (0.45, 0.13, 0.06), 0.6)
    # panel surya: grid sel biru
    m = mat('Solar', (0.02, 0.05, 0.18), 0.12, 0.3); n, l, b = nodes(m)
    br = n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 9
    br.inputs['Mortar Size'].default_value = 0.012; br.offset = 0
    br.inputs['Color1'].default_value = (0.02, 0.06, 0.22, 1); br.inputs['Color2'].default_value = (0.03, 0.08, 0.26, 1)
    br.inputs['Mortar'].default_value = (0.75, 0.78, 0.82, 1)
    l.new(br.outputs['Color'], b.inputs['Base Color']); M['solar'] = m
    M['metal'] = mat('MetalDark', (0.04, 0.045, 0.05), 0.3, 1.0)
    M['alu'] = mat('Aluminium', (0.75, 0.77, 0.78), 0.3, 1.0)
    M['bamboo'] = mat('Bamboo', (0.72, 0.56, 0.26), 0.45)
    M['led'] = mat('LEDWarm', (1, 0.9, 0.7), 0.3, emit=(1.0, 0.72, 0.42), estr=18)
    M['fanblade'] = mat('FanBlade', (0.85, 0.87, 0.86), 0.35)
    M['leaf'] = leaf_mat()
    # air mengalir (tirai hujan)
    m = mat('Water', (0.8, 0.93, 1.0), 0.02, trans=1.0); n, l, b = nodes(m)
    b.inputs['IOR'].default_value = 1.33
    b.inputs['Alpha'].default_value = 0.22
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.name = 'Mapping'
    mp.inputs['Scale'].default_value = (40, 1, 3)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 4
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    l.new(nz.outputs['Fac'], bump.inputs['Height']); l.new(bump.outputs['Normal'], b.inputs['Normal'])
    drv(mp.inputs['Location'], 'default_value', 2, 'frame*0.09')
    m.surface_render_method = 'BLENDED'; M['water'] = m
    # aliran udara sejuk (streamline)
    m = bpy.data.materials.new('Airflow'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    out = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission'); tr = n.new('ShaderNodeBsdfTransparent')
    mx = n.new('ShaderNodeMixShader'); tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    sep = n.new('ShaderNodeSeparateXYZ'); mth = n.new('ShaderNodeMath'); mth.operation = 'SINE'
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 7.0
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 4.0
    ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
    sc2 = n.new('ShaderNodeMath'); sc2.operation = 'MULTIPLY'; sc2.inputs[1].default_value = 0.85
    em.inputs['Color'].default_value = (0.45, 0.92, 1.0, 1); em.inputs['Strength'].default_value = 2.5
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], sep.inputs['Vector'])
    l.new(sep.outputs['Y'], mul.inputs[0]); l.new(mul.outputs[0], mth.inputs[0]); l.new(mth.outputs[0], ab.inputs[0])
    l.new(ab.outputs[0], pw.inputs[0]); l.new(pw.outputs[0], sc2.inputs[0])
    l.new(sc2.outputs[0], mx.inputs['Fac']); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs['Surface'])
    drv(mp.inputs['Location'], 'default_value', 1, 'frame*0.035')
    m.surface_render_method = 'BLENDED'; M['air'] = m
    # embun / kabut sejuk
    M['mist'] = mat('Mist', (0.85, 0.97, 1.0), 0.2, emit=(0.75, 0.95, 1.0), estr=2.5, alpha=0.5)
    M['mist'].surface_render_method = 'BLENDED'
    M['poster'] = poster_mat()

def leaf_mat():
    m = mat('Leaf', (0.1, 0.4, 0.12), 0.45, sss=0.0); n, l, b = nodes(m)
    ca = n.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
    l.new(ca.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Transmission Weight'].default_value = 0.0
    try: b.inputs['Coat Weight'].default_value = 0.15
    except Exception: pass
    return m

def poster_mat():
    p = os.path.join(HERE, 'tex', 'poster.png')
    m = mat('Poster', (1, 1, 1), 0.3)
    if os.path.exists(p):
        n, l, b = nodes(m)
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
        l.new(t.outputs['Color'], b.inputs['Base Color']); l.new(t.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 0.6
    return m

# ---------------------------------------------------------------- aset Sketchfab
LIB = {}
def lib_import(key, target_h=None, target_len=None, drop=(), split=False):
    """Impor glTF ke koleksi tersembunyi; kembalikan dict nama→(koleksi, skala)."""
    p = os.path.join(ASSETS, key, 'scene.gltf')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in new if any(d in o.name for d in drop)]:
        new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    groups = {}
    if split:
        for o in new:
            if o.type != 'MESH': continue
            k = o.name.split('_MI_')[0]
            groups.setdefault(k, []).append(o)
    else:
        groups[key] = new
    out = {}
    for k, objs in groups.items():
        c = bpy.data.collections.new('LIB_' + k[:40])
        for o in objs:
            mw = o.matrix_world.copy()
            for uc in list(o.users_collection): uc.objects.unlink(o)
            c.objects.link(o)
            if split and o.type == 'MESH':
                o.parent = None; o.matrix_world = mw
        meshes = [o for o in objs if o.type == 'MESH']
        lo = Vector((1e9,) * 3); hi = -lo
        for o in meshes:
            for cr in o.bound_box:
                w = o.matrix_world @ Vector(cr); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        size = hi - lo
        c.instance_offset = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
        s = 1.0
        if target_h: s = target_h / max(size.z, 1e-6)
        if target_len: s = target_len / max(size.x, size.y)
        out[k] = (c, s, size * s)
    # objek non-mesh induk yang tak tertaut ke koleksi apa pun (split=True) dibiarkan di LIB pertama
    if split:
        first = next(iter(out.values()))[0]
        for o in new:
            if not o.users_collection: first.objects.link(o)
    LIB[key] = out
    return out

def inst(libkey, loc, rot_z=0.0, scale=1.0, sub=None, c=None, rot=None):
    d = LIB[libkey]
    k = sub if sub else next(iter(d))
    coll, s, _ = d[k]
    e = bpy.data.objects.new(f'I_{libkey}', None)
    e.instance_type = 'COLLECTION'; e.instance_collection = coll
    e.location = loc; e.rotation_euler = rot if rot else (0, 0, rot_z); e.scale = (s * scale,) * 3
    (c or ENV).objects.link(e)
    return e

# ---------------------------------------------------------------- shelter AeroGrove
def tri_frame(name, cx, cz, w, h, up, depth, y0, m, c):
    """Bingkai segitiga berlubang (modul terakota)."""
    t = 0.07  # tebal bingkai
    if up: P = [(cx - w / 2, cz - h / 2), (cx + w / 2, cz - h / 2), (cx, cz + h / 2)]
    else:  P = [(cx - w / 2, cz + h / 2), (cx + w / 2, cz + h / 2), (cx, cz - h / 2)]
    g = Vector(((P[0][0] + P[1][0] + P[2][0]) / 3, (P[0][1] + P[1][1] + P[2][1]) / 3))
    inner = [(g + (Vector(p) - g) * (1 - t * 2.6 / h)) for p in P]
    bm = bmesh.new()
    vo = [bm.verts.new((p[0], y0, p[1])) for p in P]
    vi = [bm.verts.new((p.x, y0, p.y)) for p in inner]
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((vo[i], vo[j], vi[j], vi[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    so = o.modifiers.new('solid', 'SOLIDIFY'); so.thickness = depth; so.offset = 1
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.012; bv.segments = 2; bv.limit_method = 'ANGLE'
    o.data.materials.append(m)
    return o, g

def vines(name, anchors, c, length=(0.35, 1.0), density=1.0):
    """Daun merambat menjuntai (pothos) sebagai satu mesh; warna per daun via color attribute."""
    bm = bmesh.new()
    cl = bm.loops.layers.color.new('Col')
    shades = [(0.05, 0.30, 0.07), (0.10, 0.42, 0.10), (0.16, 0.50, 0.14), (0.07, 0.36, 0.10), (0.22, 0.55, 0.18)]
    leaf2d = [(0, 0), (0.018, 0.008), (0.03, 0.03), (0.032, 0.05), (0.022, 0.07), (0, 0.085), (-0.022, 0.07), (-0.032, 0.05), (-0.03, 0.03), (-0.018, 0.008)]
    for (ax, ay, az) in anchors:
        for _ in range(int(random.randint(6, 10) * density)):
            L = random.uniform(*length); x, y, z = ax + random.uniform(-0.12, 0.12), ay, az
            dx = random.uniform(-0.15, 0.15)
            steps = int(L / 0.03)
            for i in range(steps):
                t = i / max(steps - 1, 1)
                px = x + dx * t * t + 0.02 * math.sin(i * 1.3)
                pz = z - L * t
                py = y - 0.05 - 0.06 * math.sin(t * math.pi) - random.uniform(0, 0.04)
                s = random.uniform(0.75, 1.25) * (1.0 - 0.35 * t)
                rot = Matrix.Rotation(random.uniform(-0.9, 0.9), 3, 'Y') @ Matrix.Rotation(random.uniform(0.5, 1.4), 3, 'X') @ Matrix.Rotation(math.pi + random.uniform(-0.8, 0.8), 3, 'Z')
                side = 1 if i % 2 else -1
                base = Vector((px + side * 0.02, py, pz))
                vs = [bm.verts.new(base + rot @ Vector((p[0] * s, 0, -p[1] * s))) for p in leaf2d]
                f = bm.faces.new(vs)
                shade = random.choice(shades)
                for lp in f.loops: lp[cl] = (*shade, 1)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    o.data.materials.append(M['leaf'])
    so = o.modifiers.new('solid', 'SOLIDIFY'); so.thickness = 0.002
    smooth(o)
    return o

def rosettes(name, centers, c, r=0.13):
    """Tanaman roset (seperti succulent/sirih) di sel bawah."""
    bm = bmesh.new(); cl = bm.loops.layers.color.new('Col')
    for (cx, cy, cz) in centers:
        for ring in range(3):
            n = 7 + ring * 2
            for k in range(n):
                a = k / n * 2 * math.pi + ring * 0.4
                L = r * (0.55 + ring * 0.25); W = L * 0.45
                tilt = 0.35 + ring * 0.35
                d = Vector((math.cos(a), -abs(math.sin(a)) * 0.6 - 0.4, math.sin(a) * 0.6)).normalized()
                up = Vector((0, 0, 1))
                side = d.cross(up).normalized() if abs(d.z) < 0.95 else Vector((1, 0, 0))
                p0 = Vector((cx, cy, cz)); tip = p0 + d * L + up * L * (0.6 - tilt * 0.5)
                mid = p0 + d * L * 0.5 + up * L * 0.35
                vs = [bm.verts.new(p0), bm.verts.new(mid + side * W), bm.verts.new(tip), bm.verts.new(mid - side * W)]
                f = bm.faces.new(vs)
                sh = (0.05 + 0.04 * ring, 0.30 + 0.07 * ring, 0.10 + 0.02 * ring)
                for lp in f.loops: lp[cl] = (*sh, 1)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    o.data.materials.append(M['leaf'])
    so = o.modifiers.new('solid', 'SOLIDIFY'); so.thickness = 0.004
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    return o

def fan(name, loc, r, c, speed=0.55):
    hous = cyl(name + '_housing', r + 0.04, 0.16, loc, M['metal'], c, rot=(math.pi / 2, 0, 0), verts=40)
    sol = hous.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.02
    # hapus tutup agar terlihat bilah
    bm = bmesh.new(); bm.from_mesh(hous.data)
    caps = [f for f in bm.faces if len(f.verts) > 4]; bmesh.ops.delete(bm, geom=caps, context='FACES')
    bm.to_mesh(hous.data); bm.free()
    hub = cyl(name + '_hub', 0.07, 0.12, loc, M['metal'], c, rot=(math.pi / 2, 0, 0))
    rot = bpy.data.objects.new(name + '_rotor', None); rot.location = loc; c.objects.link(rot)
    rot.rotation_mode = 'XYZ'
    for i in range(5):
        a = i / 5 * 2 * math.pi
        b = box(f'{name}_blade{i}', (r * 0.82, 0.012, 0.13), (0, 0, 0), M['fanblade'], c, bevel=0.01)
        b.parent = rot
        b.location = (math.cos(a) * r * 0.46, 0, math.sin(a) * r * 0.46)
        b.rotation_euler = (0.45, -a, 0)
    # bilah berputar terhadap sumbu Y (menghadap depan)
    drv(rot, 'rotation_euler', 1, f'frame*{speed}')
    # kisi pelindung
    grill = cyl(name + '_grill', r + 0.02, 0.01, (loc[0], loc[1] + 0.09, loc[2]), M['metal'], c, rot=(math.pi / 2, 0, 0), verts=40)
    wf = grill.modifiers.new('w', 'WIREFRAME'); wf.thickness = 0.008
    return [hous, hub, rot, grill]

def build_shelter(origin=(0, 0, 0), c=None, roof=True, ad=True, bench=True, length=6.0, rot_z=0.0, name='AG'):
    c = c or col(name, MAIN)
    root = bpy.data.objects.new(name + '_root', None); c.objects.link(root)
    parts = []
    def P(o): parts.append(o); return o
    hw = length / 2
    z0 = 0.46 if bench else 0.25
    if bench:
        # dudukan ±55 cm di depan dinding + alas dinding di belakang
        P(box('bench_base', (length + 0.8, 1.0, 0.46), (0, 0.17, 0.23), M['marble'], c, bevel=0.02))
        P(box('bench_armL', (0.32, 1.0, 0.32), (-hw - 0.24, 0.17, 0.62), M['marble'], c, bevel=0.02))
        P(box('bench_armR', (0.32, 1.0, 0.32), (hw + 0.24, 0.17, 0.62), M['marble'], c, bevel=0.02))
    else:
        P(box('plinth', (length + 0.3, 1.0, 0.25), (0, 0.4, 0.125), M['marble'], c, bevel=0.02))
    # ===== DINDING MODULAR 1×1 m =====
    # Setiap modul (kaset) 1×1×0,45 m = bingkai bambu + 3×3 tabung terakota–serabut kelapa + pipa tetes + kipas DC.
    # Pola tanam identik di setiap modul → tanaman merata di seluruh dinding; modul cukup ditambah/dilepas.
    MOD = 1.0
    nmx = max(1, int(round(length)))          # jumlah modul horizontal
    nmz = 2                                   # 2 modul vertikal (tinggi dinding 2 m)
    rows, h = nmz, MOD                        # dipakai bagian lain (tinggi dinding = rows*h)
    hw = nmx * MOD / 2
    y_front = 0.32
    R, TH, LT = 0.145, 0.028, 0.30
    bpy.ops.mesh.primitive_cylinder_add(radius=R, depth=LT, vertices=40, rotation=(math.pi / 2, 0, 0))
    proto = bpy.context.active_object
    bpy.ops.object.transform_apply(rotation=True)
    bm = bmesh.new(); bm.from_mesh(proto.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES')
    bm.to_mesh(proto.data); bm.free()
    so = proto.modifiers.new('s', 'SOLIDIFY'); so.thickness = TH; so.offset = -1
    bv = proto.modifiers.new('b', 'BEVEL'); bv.width = 0.006; bv.segments = 2
    bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.modifier_apply(modifier='b')
    for p_ in proto.data.polygons: p_.use_smooth = True
    proto.data.materials.append(M['terra'])
    tube_mesh = proto.data; bpy.data.objects.remove(proto, do_unlink=True)
    M_joint = mat('Joint', (0.12, 0.13, 0.12), 0.4, 0.6)
    centers = []          # (x, z, r_in_module, c_in_module, module_index)
    pitch = MOD / 3
    for mz in range(nmz):
        for mx in range(nmx):
            mi = mz * nmx + mx
            mcx = -hw + MOD / 2 + mx * MOD; mcz = z0 + MOD / 2 + mz * MOD
            # bingkai bambu kaset (4 sisi), celah 1 cm antar-modul
            fw, gap = 0.045, 0.005
            for (sx_, sz_, lx, lz) in ((0, MOD / 2 - fw / 2 - gap, MOD - 2 * gap, fw), (0, -MOD / 2 + fw / 2 + gap, MOD - 2 * gap, fw),
                                      (MOD / 2 - fw / 2 - gap, 0, fw, MOD - 2 * gap), (-MOD / 2 + fw / 2 + gap, 0, fw, MOD - 2 * gap)):
                P(box(f'mod_frame_{mi}', (lx, LT + 0.06, lz), (mcx + sx_, y_front + LT / 2, mcz + sz_), M['bamboo'], c, bevel=0.01))
            # baut penghubung di sudut (quick-lock)
            for (dx, dz) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                P(cyl(f'mod_bolt_{mi}', 0.018, 0.02, (mcx + dx * (MOD / 2 - 0.03), y_front - 0.035, mcz + dz * (MOD / 2 - 0.03)), M_joint, c, rot=(math.pi / 2, 0, 0), verts=12))
            # matriks 3×3 tabung
            for r in range(3):
                for k in range(3):
                    cx = mcx - pitch + k * pitch; cz = mcz - pitch + r * pitch
                    o = bpy.data.objects.new(f'mod_{mi}_{r}_{k}', tube_mesh); c.objects.link(o)
                    o.location = (cx, y_front + LT / 2, cz); P(o)
                    centers.append((cx, cz, r, k, mi))
    # tirai air (per modul, dari pipa tetes di atas)
    water = P(plane('water_curtain', (nmx * MOD - 0.1, rows * h - 0.05), (0, y_front + LT + 0.03, z0 + rows * h / 2), M['water'], c, rot=(math.pi / 2, 0, 0)))
    P(box('gutter_top', (nmx * MOD + 0.1, LT + 0.2, 0.07), (0, y_front + LT / 2 + 0.05, z0 + rows * h + 0.035), M['alu'], c))
    P(box('gutter_bot', (nmx * MOD + 0.1, LT + 0.2, 0.06), (0, y_front + LT / 2 + 0.05, z0 - 0.0), M['alu'], c))
    # lapisan bambu (kisi vertikal) di belakang tirai air
    nb = int(nmx * MOD / 0.075)
    bm_obj = cyl('bamboo_0', 0.03, rows * h, (-hw + 0.04, y_front + LT + 0.12, z0 + rows * h / 2), M['bamboo'], c, verts=10)
    arr = bm_obj.modifiers.new('arr', 'ARRAY'); arr.count = nb; arr.relative_offset_displace = (1.25, 0, 0)
    P(bm_obj)
    # kipas DC: satu per modul
    fans = []
    for mz in range(nmz):
        for mx in range(nmx):
            fx = -hw + MOD / 2 + mx * MOD; fz = z0 + MOD / 2 + mz * MOD
            for o in fan(f'fan{mz}_{mx}', (fx, y_front + 0.62, fz), 0.3, c, speed=0.5 + 0.05 * ((mx + mz) % 3)):
                P(o); fans.append(o)
    # rangka tabung melengkung di atas dinding
    cu = bpy.data.curves.new('frame_tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.035; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); pts = [(-hw - 0.12, y_front + 0.1, z0), (-hw - 0.12, y_front + 0.1, z0 + rows * h + 0.1),
                                          (hw + 0.12, y_front + 0.1, z0 + rows * h + 0.1), (hw + 0.12, y_front + 0.1, z0)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    tube = bpy.data.objects.new('frame_tube', cu); c.objects.link(tube); tube.data.materials.append(M['metal']); P(tube)
    # pola tanam IDENTIK per modul (5 dari 9 tabung, pola papan catur) → merata
    #   sudut: sirih gading/pothos menjuntai pendek; tengah: bergantian lavender / peppermint (pakis) per modul
    from collections import defaultdict
    hang, ros = defaultdict(list), defaultdict(list)
    fern_pos, lav_pos = [], []
    for (cx, cz, r, k, mi) in centers:
        if (r + k) % 2: continue                       # 4 tabung terbuka untuk aliran udara
        if r == 1 and k == 1:
            (lav_pos if mi % 2 == 0 else fern_pos).append((cx, cz, mi))
            ros[mi].append((cx, y_front + 0.02, cz - R * 0.5))
        else:
            hang[mi].append((cx, y_front - 0.03, cz - R * 0.55))
            ros[mi].append((cx, y_front + 0.02, cz - R * 0.45))
    for mi in sorted(hang):
        random.seed(100 + mi % 2)                       # pola daun sama untuk setiap modul
        P(vines(f'mod_vine_{mi}', hang[mi], c, length=(0.12, 0.26), density=0.7))
        P(rosettes(f'mod_ros_{mi}', ros[mi], c, r=0.09))
    if 'tropical' in LIB:
        ferns = [k for k in LIB['tropical'] if 'Fern' in k]
        for (cx, cz, mi) in fern_pos:
            e = inst('tropical', (cx, y_front + 0.08, cz - R * 0.6), 0.6, 0.11, sub=ferns[0], c=c); e.name = f'mod_herb_{mi}'; P(e)
    if 'lavender' in LIB:
        for (cx, cz, mi) in lav_pos:
            e = inst('lavender', (cx, y_front + 0.06, cz - R * 0.6), 0.0, 0.42, c=c); e.name = f'mod_herb_{mi}'; P(e)
    # tiang & atap
    if roof:
        for sx in (-1, 1):
            P(box('post', (0.2, 0.2, 3.1), (sx * (hw + 0.25), -0.55, 1.55), M['wood'], c, bevel=0.01))
            P(box('post_b', (0.2, 0.2, 3.1), (sx * (hw + 0.25), y_front + 0.85, 1.55), M['wood'], c, bevel=0.01))
        tilt = math.radians(4)
        rz = 3.15
        roof_root = bpy.data.objects.new('roof_root', None); roof_root.location = (0, 0.1, rz); roof_root.rotation_euler = (tilt, 0, 0)
        c.objects.link(roof_root); P(roof_root)
        rl = length + 1.8
        def RP(o): o.parent = roof_root; P(o); return o
        RP(box('roof_slab', (rl, 3.2, 0.06), (0, 0, 0), M['roof'], c, bevel=0.01))
        RP(box('solar_under', (rl - 0.3, 3.0, 0.01), (0, 0, -0.035), M['solar'], c))
        RP(box('solar_top', (rl - 0.3, 3.0, 0.01), (0, 0, 0.035), M['solar'], c))
        rib = RP(box('rib', (0.07, 3.3, 0.16), (-rl / 2 + 0.1, 0, 0.1), M['roof'], c, bevel=0.01))
        arr = rib.modifiers.new('arr', 'ARRAY'); arr.count = int(rl / 0.32); arr.use_relative_offset = False
        arr.use_constant_offset = True; arr.constant_offset_displace = (0.32, 0, 0)
        for i in range(4):
            lx = -rl / 2 + (i + 0.75) * rl / 4.4
            RP(box(f'led{i}', (0.9, 0.06, 0.025), (lx, -0.6, -0.06), M['led'], c))
        RP(box('beam_f', (rl, 0.16, 0.16), (0, -0.65, -0.11), M['wood'], c))
        RP(box('beam_b', (rl, 0.16, 0.16), (0, 1.0, -0.11), M['wood'], c))
        # lampu area hangat (aktif kuat saat senja)
        L = bpy.data.lights.new('warm', 'AREA'); L.shape = 'RECTANGLE'; L.size = rl * 0.9; L.size_y = 0.4
        L.color = (1.0, 0.72, 0.45); L.energy = 250
        lo = bpy.data.objects.new('warm_light', L); lo.location = (0, -0.5, rz - 0.15); c.objects.link(lo); P(lo)
    if ad:
        P(box('ad_frame', (0.72, 0.1, 1.15), (-hw - 0.25, -0.75, 1.55), M['alu'], c, bevel=0.02))
        P(plane('ad_poster', (0.62, 1.04), (-hw - 0.25, -0.81, 1.55), M['poster'], c, rot=(math.pi / 2, 0, 0)))
        P(box('ad_leg', (0.08, 0.08, 1.0), (-hw - 0.25, -0.75, 0.5), M['alu'], c))
    for o in parts:
        if o.parent is None: o.parent = root
    root.location = origin; root.rotation_euler = (0, 0, rot_z)
    return root, fans

# ---------------------------------------------------------------- aliran udara & kabut
def airflow(name, origin, n=14, length=4.0, spread=(5.0, 1.6), z0=0.6, c=None, rot_z=0.0):
    c = c or MAIN
    objs = []
    root = bpy.data.objects.new(name, None); root.location = origin; root.rotation_euler = (0, 0, rot_z); c.objects.link(root)
    for i in range(n):
        cu = bpy.data.curves.new(f'{name}_{i}', 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = random.uniform(0.003, 0.007); cu.bevel_resolution = 2; cu.use_fill_caps = False
        try: cu.use_uv_as_generated = False
        except Exception: pass
        sp = cu.splines.new('NURBS')
        x = random.uniform(-spread[0] / 2, spread[0] / 2); z = z0 + random.uniform(0, spread[1])
        pts = []
        for k in range(7):
            t = k / 6
            pts.append((x + 0.35 * math.sin(t * 3 + i), 0.9 - t * length, z + 0.25 * math.sin(t * 4 + i * 0.7) - 0.25 * t))
        sp.points.add(len(pts) - 1)
        for p, co in zip(sp.points, pts): p.co = (*co, 1)
        sp.use_endpoint_u = True; sp.order_u = 4
        o = bpy.data.objects.new(f'{name}_{i}', cu); c.objects.link(o); o.parent = root
        o.data.materials.append(M['air'])
        objs.append(o)
    return root

def mist(name, origin, size=(5.5, 1.6), c=None, rate=900, rot_z=0.0):
    c = c or MAIN
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1)
    drop = bpy.context.active_object; drop.name = name + '_drop'; drop.data.materials.append(M['mist']); link(drop, c)
    drop.hide_render = True; drop.hide_viewport = True
    em = plane(name, size, origin, None, c, rot=(math.pi / 2, 0, rot_z))
    em.rotation_euler = (math.pi / 2, 0, rot_z)   # normal menghadap -Y (depan)
    em.hide_render = True
    ps = em.modifiers.new('mist', 'PARTICLE_SYSTEM').particle_system.settings
    ps.count = rate * (FE // 24 + 1); ps.frame_start = 1; ps.frame_end = FE; ps.lifetime = 70; ps.lifetime_random = 0.4
    ps.normal_factor = 0.9; ps.factor_random = 0.25; ps.brownian_factor = 0.15
    ps.effector_weights.gravity = -0.02
    ps.render_type = 'OBJECT'; ps.instance_object = drop
    ps.particle_size = 0.006; ps.size_random = 0.7
    em.show_instancer_for_render = False
    return em

# ---------------------------------------------------------------- dunia & cahaya
def sky(sun_elev=55, sun_rot=200, strength=1.0, sun_strength=3.5):
    w = bpy.data.worlds.new('Sky'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n.get('Background')
    s = n.new('ShaderNodeTexSky')
    try: s.sky_type = 'MULTIPLE_SCATTERING'
    except Exception: pass
    for k, v in (('sun_elevation', math.radians(sun_elev)), ('sun_rotation', math.radians(sun_rot)), ('altitude', 200),
                 ('air_density', 1.0), ('dust_density', 1.2), ('sun_disc', False)):
        try: setattr(s, k, v)
        except Exception: pass
    l.new(s.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength * 0.22
    L = bpy.data.lights.new('Sun', 'SUN'); L.energy = sun_strength; L.angle = math.radians(1.2)
    L.color = (1.0, 0.97, 0.92)
    o = bpy.data.objects.new('Sun', L); sc.collection.objects.link(o)
    o.rotation_euler = Euler((math.radians(90 - sun_elev), 0, math.radians(sun_rot + 180)))
    return o

def studio_world():
    w = bpy.data.worlds.new('Studio'); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.92, 0.97, 0.94, 1); bg.inputs['Strength'].default_value = 0.9
    for nm, loc, rot, en, size in (('key', (-5, -6, 7), (0.9, 0, -0.7), 2200, 6), ('fill', (6, -4, 4), (1.1, 0, 0.9), 900, 6),
                                   ('rim', (0, 6, 6), (-0.9, 0, 3.14), 1200, 5)):
        L = bpy.data.lights.new(nm, 'AREA'); L.energy = en; L.size = size
        o = bpy.data.objects.new(nm, L); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    floor = bpy.context.active_object; floor.name = 'cyc_floor'
    floor.data.materials.append(mat('Cyc', (0.93, 0.96, 0.94), 0.55)); link(floor)

# ---------------------------------------------------------------- lingkungan
def ground_mat(name, c1, c2, scale=4, rough=0.8, brick=False, bscale=6):
    m = mat(name, c1, rough); n, l, b = nodes(m)
    tc = n.new('ShaderNodeTexCoord')
    if brick:
        br = n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = bscale; br.inputs['Mortar Size'].default_value = 0.01
        br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1)
        br.inputs['Mortar'].default_value = tuple(x * 0.7 for x in c1) + (1,)
        br.offset = 0.5; br.squash = 1.0
        l.new(tc.outputs['Object'], br.inputs['Vector']); l.new(br.outputs['Color'], b.inputs['Base Color'])
    else:
        nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 10
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1)
        l.new(tc.outputs['Object'], nz.inputs['Vector']); l.new(nz.outputs['Fac'], mx.inputs[0]); l.new(mx.outputs[2], b.inputs['Base Color'])
    return m

def shophouses(x0, x1, y, facing=1, seed=3):
    rnd = random.Random(seed)
    cols = [(0.93, 0.92, 0.86), (0.85, 0.92, 0.86), (0.95, 0.88, 0.78), (0.90, 0.90, 0.92), (0.80, 0.88, 0.80), (0.96, 0.95, 0.93)]
    glass = mat('Glass', (0.08, 0.12, 0.14), 0.08, 0.2)
    x = x0
    while x < x1:
        w = rnd.uniform(5, 8.5); hgt = rnd.uniform(7, 13); d = 9
        cy = y + facing * d / 2
        box('bld', (w - 0.2, d, hgt), (x + w / 2, cy, hgt / 2), mat(f'Bld{rnd.randint(0, 5)}', rnd.choice(cols), 0.8))
        fy = y - facing * 0.02
        floors = int((hgt - 4) / 3)
        win = box('win', (1.1, 0.12, 1.4), (x + 1.2, fy, 4.6), glass)
        a1 = win.modifiers.new('ax', 'ARRAY'); a1.count = max(1, int((w - 1.5) / 1.8)); a1.use_relative_offset = False
        a1.use_constant_offset = True; a1.constant_offset_displace = (1.8, 0, 0)
        a2 = win.modifiers.new('az', 'ARRAY'); a2.count = max(1, floors); a2.use_relative_offset = False
        a2.use_constant_offset = True; a2.constant_offset_displace = (0, 0, 3.0)
        box('shopfront', (w - 0.8, 0.1, 2.6), (x + w / 2, fy, 1.4), glass)
        aw = mat(f'Awn{rnd.randint(0, 2)}', rnd.choice([(0.12, 0.45, 0.25), (0.75, 0.30, 0.15), (0.9, 0.9, 0.85)]), 0.6)
        box('awning', (w - 0.3, 1.4, 0.08), (x + w / 2, fy - facing * 0.7, 3.0), aw, rot=(facing * -0.2, 0, 0))
        box('sign', (w * 0.6, 0.08, 0.6), (x + w / 2, fy - facing * 0.05, 3.5), mat('Sign', (0.98, 0.98, 0.96), 0.4, emit=(1, 1, 0.95), estr=0.4))
        x += w

def street_env():
    sw = ground_mat('Sidewalk', (0.72, 0.70, 0.66), (0.62, 0.60, 0.56), brick=True, bscale=1.2)
    plane('sidewalk', (140, 9), (0, -0.5, 0.0), sw)
    plane('sidewalk_back', (140, 30), (0, 19, 0.0), ground_mat('Grass', (0.18, 0.36, 0.10), (0.26, 0.46, 0.14), scale=3))
    box('curb', (140, 0.25, 0.18), (0, -5.05, 0.04), mat('Curb', (0.82, 0.82, 0.8), 0.7))
    asp = ground_mat('Asphalt', (0.11, 0.11, 0.115), (0.16, 0.16, 0.165), scale=30, rough=0.85)
    plane('road', (140, 10), (0, -10.1, -0.05), asp)
    lm = mat('LaneWhite', (0.95, 0.95, 0.92), 0.6)
    d = box('lane', (3, 0.15, 0.01), (-68, -10.1, -0.04), lm)
    a = d.modifiers.new('a', 'ARRAY'); a.count = 23; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (6, 0, 0)
    box('lane_edge', (140, 0.12, 0.01), (0, -5.6, -0.04), lm); box('lane_edge2', (140, 0.12, 0.01), (0, -14.6, -0.04), lm)
    plane('sidewalk_far', (140, 6), (0, -18.1, 0.12), sw)
    box('curb2', (140, 0.25, 0.18), (0, -15.15, 0.04), bpy.data.materials['Curb'])
    shophouses(-60, 60, -21.0, facing=-1, seed=5)
    # bangunan latar belakang di belakang halte
    shophouses(-60, 60, 26.0, facing=1, seed=9)

def _unused(): pass
def sit_pose(seat_top=0.46, wall_y=0.12):
    """Hitung tinggi pantat & jarak punggung model duduk agar pas di bangku dan tidak menembus dinding."""
    coll, sc_, _ = LIB['man_sit'][next(iter(LIB['man_sit']))]
    V = []
    for o in coll.all_objects:
        if o.type == 'MESH':
            V += [o.matrix_world @ v.co for v in o.data.vertices]
    cx = (min(v.x for v in V) + max(v.x for v in V)) / 2; cy = (min(v.y for v in V) + max(v.y for v in V)) / 2
    zmin = min(v.z for v in V); depth = max(v.y for v in V) - min(v.y for v in V)
    low = sorted(V, key=lambda v: v.z)[: max(5, len(V) // 40)]
    f = 1 if sum(v.y - cy for v in low) > 0 else -1          # arah kaki di ruang aset
    back = [v for v in V if (v.y - cy) * f < -0.15 * depth]
    seat = (min(v.z for v in back) - zmin) * sc_
    back_ext = max(-(v.y - cy) * f for v in V) * sc_
    rot = math.radians(180) if f > 0 else 0.0                 # kaki menghadap -Y (depan)
    return seat_top - seat, wall_y - back_ext, rot

def people_on_bench(root_loc=(0, 0, 0)):
    if 'man_sit' in LIB:
        z, y, rot = sit_pose()
        print('SIT', round(z, 3), round(y, 3), rot)
        inst('man_sit', (-1.2, y, z), rot, 1.0, c=ENV)
        inst('man_sit', (0.9, y, z), rot, 1.0, c=ENV)

def vehicles():
    objs = {}
    if 'bus' in LIB:
        b = inst('bus', (0, -11.8, 0), math.radians(180))
        # bus melaju dari kanan ke kiri, melambat
        drv(b, 'location', 0, '70 - (frame-1)*0.55')
        objs['bus'] = b
    if 'scooter' in LIB:
        for i, (lane, sp, off) in enumerate(((-7.2, 0.42, -50), (-8.4, 0.5, -20), (-12.8, -0.48, 40), (-7.0, 0.38, -80))):
            s = inst('scooter', (0, lane, 0), math.radians(-90 if sp > 0 else 90))
            drv(s, 'location', 0, f'{off} + (frame-1)*{sp}')
    return objs

def trees_street():
    if 'palm' in LIB:
        for x in (-14, -8, 9, 15, 24, -22):
            inst('palm', (x, -3.8, 0), random.uniform(0, 6.28), random.uniform(0.95, 1.2))
    if 'tree' in LIB:
        for x, y in ((-9, 4.5), (8, 6), (-20, 8), (20, 4), (0, 12)):
            inst('tree', (x, y, 0), random.uniform(0, 6.28), random.uniform(0.8, 1.1))
    if 'lamp' in LIB:
        for x in (-18, -6, 12, 28):
            inst('lamp', (x, -4.6, 0), math.radians(-90))

def park_env():
    plane('grass', (160, 160), (0, 0, 0), ground_mat('Grass', (0.20, 0.40, 0.11), (0.30, 0.52, 0.16), scale=2.5))
    path = ground_mat('Path', (0.78, 0.74, 0.66), (0.70, 0.66, 0.58), brick=True, bscale=1.5)
    plane('plaza', (14, 8), (0, -2.5, 0.01), path)
    plane('path1', (3, 60), (0, -36, 0.01), path)
    plane('path2', (60, 3), (-37, -3, 0.012), path)
    if 'tree' in LIB:
        for x, y in ((-12, 6), (11, 8), (-18, -10), (16, -12), (-6, 16), (6, 18), (25, 4), (-28, 2)):
            inst('tree', (x, y, 0), random.uniform(0, 6.28), random.uniform(0.85, 1.15))
    if 'palm' in LIB:
        for x, y in ((-7, -9), (8, -8), (-17, -4), (17, -3)):
            inst('palm', (x, y, 0), random.uniform(0, 6.28), 1.1)
    if 'bench' in LIB:
        for x, y, r in ((-5.5, -6.5, 0), (5.5, -6.5, 0), (-3, -11, 0.4)):
            inst('bench', (x, y, 0), r, 1.0)
    if 'fern' in LIB:
        for _ in range(140):
            inst('fern', (random.uniform(-25, 25), random.uniform(-25, 20), 0), random.uniform(0, 6.28), random.uniform(5, 9))
    if 'tropical' in LIB:
        keys = [k for k in LIB['tropical'] if 'Banana' in k or 'Monstera' in k or 'Palm' in k]
        for i, (x, y) in enumerate(((-6, 3), (6.5, 3.2), (-9, -3), (9, -2.5), (-4, 6), (4, 6.5))):
            inst('tropical', (x, y, 0), random.uniform(0, 6.28), 0.6, sub=keys[i % len(keys)])
    # kolam kecil
    plane('pond', (6, 4), (-10, -14, 0.03), mat('Pond', (0.05, 0.2, 0.22), 0.03, 0.0))

def school_env():
    plane('ground', (160, 160), (0, 0, -0.01), ground_mat('Grass', (0.20, 0.40, 0.11), (0.30, 0.52, 0.16), scale=2.5))
    pav = ground_mat('Paving', (0.74, 0.72, 0.68), (0.60, 0.62, 0.58), brick=True, bscale=2)
    plane('court', (40, 26), (0, -2, 0.0), pav)
    wall = mat('SchoolWall', (0.95, 0.95, 0.92), 0.8); roofm = mat('SchoolRoof', (0.15, 0.40, 0.25), 0.5)
    glass = mat('Glass', (0.08, 0.12, 0.14), 0.08, 0.2)
    for (cx, cy, w, d, rz) in ((0, 13, 38, 8, 0), (-21, 0, 8, 26, 0), (21, 0, 8, 26, 0)):
        box('school', (w, d, 7.2), (cx, cy, 3.6), wall)
        box('school_roof', (w + 1.2, d + 1.6, 0.4), (cx, cy, 7.4), roofm)
    # jendela & kolom depan gedung utama
    win = box('win', (1.4, 0.1, 1.5), (-17, 8.95, 1.8), glass)
    for (k, cnt, off) in (('x', 13, (2.8, 0, 0)), ('z', 2, (0, 0, 3.5))):
        a = win.modifiers.new(k, 'ARRAY'); a.count = cnt; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = off
    colm = box('column', (0.4, 0.4, 7.0), (-18.5, 7.8, 3.5), wall)
    a = colm.modifiers.new('a', 'ARRAY'); a.count = 14; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (2.85, 0, 0)
    box('corridor', (38, 2.4, 0.2), (0, 7.8, 3.5), wall)
    cyl('flagpole', 0.05, 9, (0, -10, 4.5), bpy.data.materials['Aluminium'])
    box('flag_r', (1.5, 0.02, 0.5), (0.78, -10, 8.6), mat('FlagRed', (0.8, 0.05, 0.05), 0.6))
    box('flag_w', (1.5, 0.02, 0.5), (0.78, -10, 8.1), mat('FlagWhite', (0.95, 0.95, 0.95), 0.6))
    if 'tree' in LIB:
        for x, y in ((-14, -12), (14, -12), (-30, 18), (30, 18)):
            inst('tree', (x, y, 0), random.uniform(0, 6.28), 0.8)
    if 'man' in LIB:
        for x, y, r in ((-4, -3.5, 0.2), (-2.5, -4.2, -0.4), (3.5, -3.8, 0.5), (5, -2.2, 3.0), (1.2, -5.5, 0.1), (-6.2, -1.5, 2.6), (8, -4.5, -0.3)):
            inst('man', (x, y, 0), r, random.uniform(0.92, 1.05))

# ---------------------------------------------------------------- kamera
CAMS = []
def cam(name, keys, lens=35, dof=None, fstop=2.8, off=0):
    """keys: list (frame_rel, loc, look_at). Frame relatif 0..LEN dipetakan ke PRE+…"""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o)
    tgt = bpy.data.objects.new(name + '_tgt', None); sc.collection.objects.link(tgt)
    tc = o.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    for fr, loc, look in keys:
        f = PRE + 1 + fr + off
        o.location = loc; o.keyframe_insert('location', frame=f)
        tgt.location = look; tgt.keyframe_insert('location', frame=f)
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = fstop
    o['off'] = off
    CAMS.append(name)
    return o

# ---------------------------------------------------------------- bangun lokasi
build_materials()
if LOC in ('halte', 'taman', 'studio', 'sekolah'):
    lib_import('tropical', split=True, drop=('Circle_BG', 'Cube'))
    for k in list(LIB['tropical']):
        c_, s_, sz = LIB['tropical'][k]
        LIB['tropical'][k] = (c_, 1.0, sz)
    lib_import('lavender', target_h=0.45)
if LOC == 'halte':
    for k, kw in (('bus', dict(target_len=12)), ('palm', dict(target_h=9)), ('tree', dict(target_h=11)), ('man_sit', dict(target_h=1.32)),
                  ('man', dict(target_h=1.72)), ('scooter', dict(target_len=1.9)), ('lamp', dict(target_h=7.5))):
        lib_import(k, **kw)
elif LOC == 'taman':
    for k, kw in (('palm', dict(target_h=8)), ('tree', dict(target_h=11)), ('man_sit', dict(target_h=1.32)), ('man', dict(target_h=1.72)),
                  ('bench', dict(target_len=1.8)), ('fern', dict(target_h=0.05))):
        lib_import(k, **kw)
elif LOC == 'sekolah':
    for k, kw in (('tree', dict(target_h=9)), ('man', dict(target_h=1.65))):
        lib_import(k, **kw)

if LOC == 'halte':
    sky(sun_elev=58, sun_rot=205, strength=1.0, sun_strength=4.0)
    street_env(); trees_street()
    root, fans = build_shelter((0, 0, 0))
    people_on_bench()
    if 'man' in LIB:
        inst('man', (3.9, -1.6, 0), math.radians(160)); inst('man', (-4.6, -2.0, 0), math.radians(200), 0.95)
    vehicles()
    airflow('Air', (0, -0.1, 0), n=11, length=3.6, spread=(5.6, 1.5), z0=0.55)
    mist('Mist', (0, 0.0, 1.4), (5.6, 1.7), rate=500)
    # --- shot
    cam('A01_establish', [(0, (-15, -17.5, 9), (0, 0, 1.6)), (LEN, (-9, -13.5, 5), (0, 0, 1.6))], lens=30)
    cam('A02_orbit', [(0, (9, -8.5, 2.6), (0, 0.2, 1.5)), (LEN * 0.5, (0, -10.5, 3.0), (0, 0.2, 1.5)), (LEN, (-9, -8.5, 2.6), (0, 0.2, 1.5))], lens=30)
    cam('A03_modules', [(0, (-2.6, -1.25, 1.65), (-1.6, 0.3, 1.45)), (LEN, (1.2, -1.15, 1.35), (2.2, 0.3, 1.25))], lens=40, dof=True, fstop=2.2)
    cam('A04_backfan', [(0, (-4.5, 5.2, 2.3), (-0.3, 0.9, 1.4)), (LEN, (3.5, 4.6, 1.9), (0.3, 0.9, 1.4))], lens=26)
    cam('A05_airflow', [(0, (4.5, -5.5, 1.3), (0, -1.0, 1.1)), (LEN, (2.2, -4.3, 1.0), (-0.5, -1.0, 1.0))], lens=28)
    cam('A06_roof', [(0, (-6, -6, 9), (0, 0.1, 3)), (LEN, (5, -5, 10), (0, 0.1, 3))], lens=30)
    cam('A07_wide_bus', [(0, (-12, -9, 1.7), (2, -2, 1.8)), (LEN, (-11, -8, 1.9), (0, -1, 1.8))], lens=24)
    cam('A08_people', [(0, (-2.6, -3.2, 1.0), (-0.6, -0.1, 0.95)), (LEN, (-1.6, -2.8, 1.0), (0.3, -0.1, 1.0))], lens=50, dof=True, fstop=2.0)
elif LOC == 'taman':
    sky(sun_elev=48, sun_rot=225, strength=1.0, sun_strength=3.8)
    park_env()
    root, fans = build_shelter((0, 0, 0), ad=False)
    people_on_bench()
    if 'man' in LIB:
        inst('man', (3.8, -2.5, 0), math.radians(150)); inst('man', (-3.5, -3.4, 0), math.radians(210))
    airflow('Air', (0, -0.1, 0), n=11, length=3.6, spread=(5.6, 1.5), z0=0.55)
    mist('Mist', (0, 0.0, 1.4), (5.6, 1.7), rate=500)
    cam('B01_establish', [(0, (-20, -26, 12), (0, 0, 1.5)), (LEN, (-12, -18, 6), (0, 0, 1.5))], lens=30)
    cam('B02_walk', [(0, (0, -14, 1.6), (0, 0, 1.6)), (LEN, (0, -6.5, 1.6), (0, 0, 1.5))], lens=30, dof=True, fstop=5.6)
    cam('B03_orbit', [(0, (-8, 5, 3), (0, 0.5, 1.4)), (LEN, (8, 5.5, 3.4), (0, 0.5, 1.4))], lens=28)
    cam('B04_detail', [(0, (1.0, -1.0, 2.0), (1.6, 0.3, 1.8)), (LEN, (-0.6, -0.9, 1.0), (-0.2, 0.3, 0.9))], lens=45, dof=True, fstop=2.0)
elif LOC == 'sekolah':
    sky(sun_elev=62, sun_rot=190, strength=1.0, sun_strength=4.0)
    school_env()
    for i, x in enumerate((-7.5, 0, 7.5)):
        build_shelter((x, 1.0, 0), roof=(i == 1), ad=False, bench=True, length=5.0, name=f'AG{i}')
    airflow('Air', (0, 0.9, 0), n=30, length=4.5, spread=(20, 1.6), z0=0.55)
    mist('Mist', (0, 1.0, 1.4), (20, 1.7), rate=1200)
    cam('C01_establish', [(0, (-22, -24, 14), (0, 2, 1.5)), (LEN, (14, -26, 12), (0, 2, 1.5))], lens=30)
    cam('C02_corridor', [(0, (-14, -2.5, 1.7), (-4, 1.2, 1.4)), (LEN, (10, -2.2, 1.7), (16, 1.2, 1.4))], lens=28, dof=True, fstop=5.6)
    cam('C03_students', [(0, (6, -9, 1.6), (0, 0, 1.4)), (LEN, (2, -8, 1.5), (-2, 0, 1.4))], lens=40, dof=True, fstop=4)
elif LOC == 'studio':
    studio_world()
    root, fans = build_shelter((0, 0, 0))
    # versi modul terurai (urutan lapisan): diletakkan terpisah di sebelah kanan
    cam('S01_turntable', [(0, (10, -10, 4.5), (0, 0.2, 1.6)), (LEN * 0.5, (0, -14, 5), (0, 0.2, 1.6)), (LEN, (-10, -10, 4.5), (0, 0.2, 1.6))], lens=40)
    cam('S02_front', [(0, (0, -11, 1.8), (0, 0, 1.6)), (LEN, (0, -8.5, 1.7), (0, 0, 1.6))], lens=45)
    # animasi urai (hanya untuk shot S03 yang memakai offset frame 200)
    OFF = 200
    sc.frame_end = PRE + LEN + OFF
    groups = {'front': ['mod_', 'vines', 'rosettes', 'I_tropical', 'I_lavender', 'frame_tube', 'wall_end'],
              'bamboo': ['bamboo'], 'terra': ['water_curtain', 'gutter'], 'fan': ['fan']}
    offs = {'front': -1.8, 'bamboo': -0.6, 'terra': 0.6, 'fan': 1.9}
    for o in bpy.data.objects:
        if not (o.parent and o.parent.name == 'AG_root'): continue
        for g, keys in groups.items():
            if any(o.name.startswith(k) for k in keys):
                y = o.location.y
                o.keyframe_insert('location', index=1, frame=PRE + 1 + OFF + 15)
                o.location.y = y + offs[g]; o.keyframe_insert('location', index=1, frame=PRE + 1 + OFF + 75)
                o.location.y = y
        if o.name in ('roof_root', 'warm_light'):
            z = o.location.z
            o.keyframe_insert('location', index=2, frame=PRE + 1 + OFF + 5)
            o.location.z = z + 2.0; o.keyframe_insert('location', index=2, frame=PRE + 1 + OFF + 55)
            o.location.z = z
    cam('S03_explode', [(0, (12, -11, 6.0), (0, 0.3, 2.2)), (LEN, (10, -9.5, 5.0), (0, 0.3, 2.2))], lens=35, off=OFF)
    # --- S04: modul 1×1 m dipasang satu per satu
    OFF2 = 400
    sc.frame_end = PRE + LEN + OFF2
    import re as _re
    nmx = 6
    for o in list(bpy.data.objects):
        if not (o.parent and o.parent.name == 'AG_root'): continue
        m_ = _re.match(r'^mod_(?:frame_|bolt_|vine_|ros_|herb_)?(\d+)', o.name)
        mf = _re.match(r'^fan(\d+)_(\d+)_', o.name)
        if m_: mi = int(m_.group(1))
        elif mf: mi = int(mf.group(1)) * nmx + int(mf.group(2))
        elif o.name.startswith(('roof_root', 'warm_light', 'post', 'ad_', 'frame_tube', 'gutter', 'water', 'bamboo')):
            mi = None
        else: continue
        loc0 = o.location.copy(); sc0 = o.scale.copy()
        # tahan keadaan shot sebelumnya: nilai akhir S03 di frame 361, posisi awal S04 di frame 400
        sc.frame_set(PRE + 1 + OFF + LEN); held = o.location.copy(); sc.frame_set(1)
        o.location = held; o.scale = sc0
        o.keyframe_insert('location', frame=PRE + 1 + OFF + LEN); o.keyframe_insert('scale', frame=PRE + 1 + OFF + LEN)
        o.location = loc0
        if mi is None:   # elemen non-modul muncul di akhir
            f0 = PRE + 1 + OFF2 + 12 * 7 + 10
            o.location = loc0 + Vector((0, 0, 2.5)); o.keyframe_insert('location', frame=PRE + OFF2); o.keyframe_insert('location', frame=f0)
            o.location = loc0; o.keyframe_insert('location', frame=f0 + 18)
            continue
        f0 = PRE + 1 + OFF2 + mi * 7
        o.location = loc0 + Vector((0, -2.8, 1.0)); o.scale = sc0 * 0.001
        o.keyframe_insert('location', frame=PRE + OFF2); o.keyframe_insert('scale', frame=PRE + OFF2)
        o.keyframe_insert('location', frame=f0); o.keyframe_insert('scale', frame=f0)
        o.location = loc0; o.scale = sc0
        o.keyframe_insert('location', frame=f0 + 20); o.keyframe_insert('scale', frame=f0 + 12)
    cam('S04_modular', [(0, (0.0, -9.6, 1.9), (0, 0.3, 1.5)), (LEN, (2.2, -8.4, 2.1), (0, 0.3, 1.5))], lens=40, off=OFF2)
    airflow('Air', (0, -0.1, 0), n=16, length=3.4, spread=(5.6, 1.5), z0=0.55)

sc.camera = bpy.data.objects[CAMS[0]]
sc['cams'] = ','.join(CAMS)
os.makedirs(os.path.join(HERE, 'scenes'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'scenes', f'{LOC}.blend'))
print('BUILT', LOC, CAMS)
