"""AeroGrove AIoT — aset 3D untuk web app (Blender CLI → glTF .glb + ikon PNG).

  blender -b --factory-startup -P assets_aiot.py
Hasil (ke ../assets/3d/):
  cassette.glb   satu kaset 1×1 m, node per lapisan: Tubes, Bamboo, Plants, DripLine, Fan (+animasi FanSpin)
  shelter.glb    halte 6×2 modul + atap surya + bangku + 2 sensor node
  node.glb       kotak sensor ESP32 (enclosure, antena, panel surya mini, probe SHT3x, LED)
  icon_*.png     ikon isometrik transparan 512 px
Model dibuat low-poly agar ringan di browser (model-viewer)."""
import bpy, bmesh, math, os, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'assets', '3d'); os.makedirs(OUT, exist_ok=True)
random.seed(4)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    return sc


MATS = {}
def mat(name, col, rough=0.6, metal=0.0, emit=None, estr=0.0, alpha=1.0):
    key = name
    if key in MATS and MATS[key].name in bpy.data.materials: return MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    MATS[key] = m
    return m


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def M():
    return dict(
        terra=mat('Terracotta', srgb('#c4693a'), 0.85), terra_in=mat('TerracottaInner', srgb('#7a3415'), 0.95),
        bamboo=mat('Bamboo', srgb('#d9b469'), 0.45), bamboo_node=mat('BambooNode', srgb('#a67a35'), 0.5),
        leaf=mat('Leaf', srgb('#3f8a4a'), 0.5), leaf2=mat('LeafLight', srgb('#6cbf6a'), 0.5), lav=mat('Lavender', srgb('#8a63c0'), 0.6),
        water=mat('Water', srgb('#5fb7d6'), 0.05, alpha=0.6), metal=mat('MetalDark', srgb('#2b2f2e'), 0.35, 0.8),
        alu=mat('Aluminium', srgb('#c9cfcc'), 0.3, 1.0), fan=mat('FanBlade', srgb('#e6ece9'), 0.4),
        marble=mat('Marble', srgb('#eeeeec'), 0.25), wood=mat('Wood', srgb('#7b4a2a'), 0.55),
        solar=mat('Solar', srgb('#1a2f6b'), 0.15, 0.4), roof=mat('RoofTerracotta', srgb('#b4552c'), 0.6),
        shell=mat('NodeShell', srgb('#f4f7f5'), 0.35), shell2=mat('NodeAccent', srgb('#1f8a5e'), 0.4),
        led=mat('LED', srgb('#5cffb0'), 0.3, emit=srgb('#5cffb0'), estr=6.0), pcb=mat('PCB', srgb('#0f5a3a'), 0.5),
        warm=mat('WarmLED', srgb('#ffd59a'), 0.3, emit=srgb('#ffb15c'), estr=5.0))


def add(o, coll):
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o); return o


def cube(name, size, loc, m, coll, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new('b', 'BEVEL'); mod.width = bevel; mod.segments = 2
        bpy.ops.object.modifier_apply(modifier='b')
    o.data.materials.append(m)
    if parent: o.parent = parent
    return add(o, coll)


def cyl(name, r, d, loc, m, coll, rot=(0, 0, 0), verts=20, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(m)
    if parent: o.parent = parent
    return add(o, coll)


def empty(name, coll, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; coll.objects.link(e)
    if parent: e.parent = parent
    return e


def tube_mesh(R=0.145, TH=0.028, L=0.30, mats=None):
    """Tabung terakota berlubang (sumbu Y), dua material: luar & dalam."""
    bm = bmesh.new()
    n = 28
    rings = []
    for y in (-L / 2, L / 2):
        outer = [bm.verts.new((R * math.cos(a), y, R * math.sin(a))) for a in [i / n * 2 * math.pi for i in range(n)]]
        inner = [bm.verts.new(((R - TH) * math.cos(a), y, (R - TH) * math.sin(a))) for a in [i / n * 2 * math.pi for i in range(n)]]
        rings.append((outer, inner))
    (o0, i0), (o1, i1) = rings
    for k in range(n):
        j = (k + 1) % n
        f = bm.faces.new((o0[k], o0[j], o1[j], o1[k])); f.material_index = 0
        f = bm.faces.new((i0[j], i0[k], i1[k], i1[j])); f.material_index = 1
        f = bm.faces.new((o0[j], o0[k], i0[k], i0[j])); f.material_index = 0
        f = bm.faces.new((o1[k], o1[j], i1[j], i1[k])); f.material_index = 0
    me = bpy.data.meshes.new('TubeMesh'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mats['terra']); me.materials.append(mats['terra_in'])
    return me


def leaf_cluster(name, center, coll, mats, n=7, size=0.07, hang=0.0, parent=None):
    """Rumpun daun low-poly (sirih/pakis) + juntaian opsional."""
    bm = bmesh.new()
    cx, cy, cz = center
    shapes = [(0, 0), (0.35, 0.3), (0.42, 0.65), (0.25, 0.92), (0, 1.0), (-0.25, 0.92), (-0.42, 0.65), (-0.35, 0.3)]
    for k in range(n):
        a = k / n * 2 * math.pi + random.uniform(-0.3, 0.3)
        tilt = random.uniform(0.3, 1.0)
        s = size * random.uniform(0.8, 1.2)
        d = Vector((math.cos(a) * 0.9, -abs(math.sin(a)) * 0.5 - 0.5, math.sin(a) * 0.9)).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < 0.95 else Vector((1, 0, 0))
        up = side.cross(d).normalized()
        base = Vector((cx, cy, cz))
        vs = [bm.verts.new(base + d * (py * s * 1.6) + side * (px * s) + up * (py * s * tilt * 0.3)) for px, py in shapes]
        bm.faces.new(vs)
    # juntaian
    steps = int(hang / 0.035)
    for i in range(steps):
        z = cz - 0.03 - i * 0.035; x = cx + 0.02 * math.sin(i * 1.4)
        s = size * 0.55 * (1 - i / (steps + 2))
        base = Vector((x, cy - 0.05, z))
        rot = random.uniform(-0.8, 0.8)
        side = Vector((math.cos(rot), 0, math.sin(rot)))
        vs = [bm.verts.new(base + side * (px * s * 1.5) + Vector((0, -0.01, -py * s * 1.4))) for px, py in shapes]
        bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    me.materials.append(mats['leaf']); me.materials.append(mats['leaf2'])
    for i, p in enumerate(me.polygons): p.material_index = i % 2; p.use_smooth = True
    if parent: o.parent = parent
    return o


def lavender(name, center, coll, mats, parent=None):
    cx, cy, cz = center
    g = empty(name, coll, parent=parent)
    for k in range(3):
        x = cx + (k - 1) * 0.03; y = cy - 0.04
        st = cyl(f'{name}_stem{k}', 0.004, 0.16, (x, y, cz + 0.08), mats['leaf'], coll, verts=6, parent=g)
        for j in range(5):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, segments=8, ring_count=6, location=(x, y, cz + 0.12 + j * 0.016))
            b = bpy.context.active_object; b.name = f'{name}_bud{k}_{j}'; b.scale = (1, 1, 1.4); b.data.materials.append(mats['lav'])
            add(b, coll); b.parent = g
    return g


def fan_unit(name, loc, r, coll, mats, parent=None, animate=True):
    root = empty(name, coll, loc=loc, parent=parent)
    bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.02, minor_radius=0.02, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0), major_segments=32, minor_segments=8)
    ring = bpy.context.active_object; ring.name = f'{name}_ring'; ring.data.materials.append(mats['metal']); add(ring, coll); ring.parent = root
    hub = cyl(f'{name}_hub', 0.05, 0.07, (0, 0, 0), mats['metal'], coll, rot=(math.pi / 2, 0, 0), parent=root)
    rotor = empty(f'{name}_rotor', coll, parent=root)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        bpy.ops.mesh.primitive_cube_add(size=1)
        bl = bpy.context.active_object; bl.name = f'{name}_blade{i}'
        bl.scale = (r * 0.8, 0.01, 0.1); bpy.ops.object.transform_apply(scale=True)
        bl.data.materials.append(mats['fan']); add(bl, coll)
        bl.parent = rotor
        bl.location = (math.cos(a) * r * 0.45, 0, math.sin(a) * r * 0.45)
        bl.rotation_euler = (0.45, -a, 0)
    if animate:
        rotor.rotation_mode = 'XYZ'
        rotor.rotation_euler = (0, 0, 0); rotor.keyframe_insert('rotation_euler', index=1, frame=1)
        rotor.rotation_euler = (0, 2 * math.pi, 0); rotor.keyframe_insert('rotation_euler', index=1, frame=25)
        # interpolasi linear agar putaran mulus saat diulang
        act = rotor.animation_data.action
        try:
            for fc in act.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except Exception:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        act.name = 'FanSpin'
    return root


def build_cassette(coll, mats, origin=(0, 0, 0), name='Cassette', fan=True, animate=True, plants=True):
    """Kaset 1×1 m: depan = tanaman/tabung (−Y), belakang = kipas (+Y). Origin di tengah bawah."""
    ox, oy, oz = origin
    root = empty(name, coll, loc=origin)
    L, R, MOD = 0.30, 0.145, 1.0
    g_tube = empty('Tubes', coll, parent=root); g_bam = empty('Bamboo', coll, parent=root)
    g_pl = empty('Plants', coll, parent=root); g_drip = empty('DripLine', coll, parent=root)
    tm = tube_mesh(R, 0.028, L, mats)
    p = MOD / 3
    for r in range(3):
        for k in range(3):
            o = bpy.data.objects.new(f'Tube_{r}{k}', tm); coll.objects.link(o)
            o.location = (-p + k * p, 0, MOD / 2 - p + r * p); o.parent = g_tube
    fw = 0.045
    for (x, z, sx, sz) in ((0, MOD - fw / 2, MOD, fw), (0, fw / 2, MOD, fw), (MOD / 2 - fw / 2, MOD / 2, fw, MOD), (-MOD / 2 + fw / 2, MOD / 2, fw, MOD)):
        cube(f'Frame', (sx, L + 0.06, sz), (x, 0, z), mats['bamboo'], coll, bevel=0.008, parent=g_bam)
    for (x, z) in ((-0.47, 0.03), (0.47, 0.03), (-0.47, 0.97), (0.47, 0.97)):
        cyl('Bolt', 0.016, 0.02, (x, -L / 2 - 0.04, z), mats['metal'], coll, rot=(math.pi / 2, 0, 0), verts=10, parent=g_bam)
    for x in (-0.25, 0.0, 0.25):  # ruas bambu
        cube('BambooNode', (0.012, L + 0.07, 0.05), (x, 0, MOD - 0.0225), mats['bamboo_node'], coll, parent=g_bam)
    cyl('DripPipe', 0.018, MOD - 0.05, (0, L / 2 + 0.03, MOD + 0.02), mats['alu'], coll, rot=(0, math.pi / 2, 0), verts=12, parent=g_drip)
    water = cube('WaterCurtain', (MOD - 0.1, 0.006, MOD - 0.06), (0, L / 2 + 0.035, MOD / 2), mats['water'], coll, parent=g_drip)
    if plants:
        for r in range(3):
            for k in range(3):
                if (r + k) % 2: continue
                cx, cz = -p + k * p, MOD / 2 - p + r * p
                if r == 1 and k == 1:
                    lavender('Lavender', (cx, -L / 2, cz - R * 0.6), coll, mats, parent=g_pl)
                    leaf_cluster('LeafCore', (cx, -L / 2 - 0.01, cz - R * 0.5), coll, mats, n=6, size=0.05, parent=g_pl)
                else:
                    leaf_cluster(f'Pothos_{r}{k}', (cx, -L / 2 - 0.02, cz - R * 0.45), coll, mats, n=7, size=0.06, hang=0.18, parent=g_pl)
    if fan:
        g_fan = empty('Fan', coll, parent=root)
        cube('FanHousing', (0.74, 0.08, 0.74), (0, L / 2 + 0.17, MOD / 2), mats['metal'], coll, bevel=0.02, parent=g_fan).display_type = 'TEXTURED'
        fan_unit('FanUnit', (0, L / 2 + 0.12, MOD / 2), 0.3, coll, mats, parent=g_fan, animate=animate)
    return root


def sensor_node(coll, mats, loc=(0, 0, 0), name='SensorNode', scale=1.0, parent=None):
    """Enclosure ESP32 IP65: badan putih, tutup hijau, antena, panel surya mini, probe SHT3x, LED status."""
    root = empty(name, coll, loc=loc, parent=parent); root.scale = (scale,) * 3
    cube('NodeBody', (0.16, 0.08, 0.12), (0, 0, 0.06), mats['shell'], coll, bevel=0.012, parent=root)
    cube('NodeLid', (0.165, 0.085, 0.02), (0, 0, 0.125), mats['shell2'], coll, bevel=0.006, parent=root)
    cube('NodeSolar', (0.13, 0.07, 0.006), (0, 0, 0.139), mats['solar'], coll, parent=root)
    cyl('NodeAntenna', 0.006, 0.14, (0.065, 0.0, 0.2), mats['metal'], coll, verts=8, parent=root)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009, location=(0.065, 0, 0.27), segments=8, ring_count=6)
    tip = bpy.context.active_object; tip.name = 'NodeAntennaTip'; tip.data.materials.append(mats['metal']); add(tip, coll); tip.parent = root
    cyl('NodeProbe', 0.012, 0.08, (-0.05, -0.0, -0.03), mats['alu'], coll, verts=10, parent=root)
    cube('NodeProbeVent', (0.03, 0.03, 0.03), (-0.05, 0, -0.08), mats['shell'], coll, bevel=0.005, parent=root)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(0.05, -0.041, 0.09), segments=8, ring_count=6)
    led = bpy.context.active_object; led.name = 'NodeLED'; led.data.materials.append(mats['led']); add(led, coll); led.parent = root
    cube('NodeGland', (0.03, 0.02, 0.02), (0, 0.045, 0.02), mats['metal'], coll, parent=root)
    return root


def export(path, coll, animations=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in coll.all_objects: o.select_set(True)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
              export_animations=animations, export_materials='EXPORT', export_cameras=False, export_lights=False)
    try:
        bpy.ops.export_scene.gltf(**kw, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    print('EXPORT', os.path.basename(path), round(os.path.getsize(path) / 1024), 'KB')


def icon(path, focus, dist, height):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32
    sc.render.resolution_x = sc.render.resolution_y = 512; sc.render.film_transparent = True
    try: sc.view_settings.view_transform = 'AgX'
    except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.9, 0.97, 0.93, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
    for nm, loc, en in (('k', (-3, -4, 5), 900), ('f', (4, -2, 3), 350), ('r', (0, 4, 4), 400)):
        L = bpy.data.lights.new(nm, 'AREA'); L.energy = en; L.size = 4
        o = bpy.data.objects.new(nm, L); o.location = loc; sc.collection.objects.link(o)
        c = o.constraints.new('TRACK_TO'); t = bpy.data.objects.new(nm + 't', None); t.location = focus; sc.collection.objects.link(t); c.target = t
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = dist
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (focus[0] + 3.2, focus[1] - 3.2, focus[2] + height)
    tgt = bpy.data.objects.new('ct', None); tgt.location = focus; sc.collection.objects.link(tgt)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt
    sc.frame_set(1)
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    print('ICON', os.path.basename(path))


# ---------------------------------------------------------------- 1. kaset
sc = reset(); mats = M(); MATS.clear(); mats = M()
coll = bpy.data.collections.new('Cassette'); sc.collection.children.link(coll)
build_cassette(coll, mats)
sc.frame_start, sc.frame_end = 1, 24
export(os.path.join(OUT, 'cassette.glb'), coll, animations=True)
icon(os.path.join(OUT, 'icon_cassette.png'), (0, 0, 0.5), 1.9, 2.2)

# ---------------------------------------------------------------- 2. sensor node
sc = reset(); MATS.clear(); mats = M()
coll = bpy.data.collections.new('Node'); sc.collection.children.link(coll)
sensor_node(coll, mats)
export(os.path.join(OUT, 'node.glb'), coll)
icon(os.path.join(OUT, 'icon_node.png'), (0, 0, 0.1), 0.48, 2.4)

# ---------------------------------------------------------------- 3. halte (6×2 kaset)
sc = reset(); MATS.clear(); mats = M()
coll = bpy.data.collections.new('Shelter'); sc.collection.children.link(coll)
root = empty('Shelter', coll)
cube('Bench', (6.8, 1.0, 0.46), (0, 0.17, 0.23), mats['marble'], coll, bevel=0.02, parent=root)
z0 = 0.46
for mz in range(2):
    for mx in range(6):
        c = build_cassette(coll, mats, origin=(-2.5 + mx, 0.32 + 0.15, z0 + mz), name=f'Module_{mz}_{mx}', fan=True, animate=(mx == 0 and mz == 0), plants=True)
        c.parent = root
for sx in (-1, 1):
    cube('Post', (0.18, 0.18, 3.1), (sx * 3.25, -0.55, 1.55), mats['wood'], coll, bevel=0.01, parent=root)
    cube('PostBack', (0.18, 0.18, 3.1), (sx * 3.25, 1.15, 1.55), mats['wood'], coll, bevel=0.01, parent=root)
roof = empty('Roof', coll, loc=(0, 0.3, 3.15), parent=root); roof.rotation_euler = (math.radians(4), 0, 0)
cube('RoofSlab', (7.6, 3.0, 0.06), (0, 0, 0), mats['roof'], coll, parent=roof)
cube('SolarPanel', (7.2, 2.8, 0.02), (0, 0, 0.04), mats['solar'], coll, parent=roof)
for i in range(4):
    cube(f'WarmLED_{i}', (0.9, 0.05, 0.02), (-2.6 + i * 1.75, -0.6, -0.05), mats['warm'], coll, parent=roof)
sensor_node(coll, mats, loc=(-3.05, -0.75, 1.6), name='NodeIntake', scale=1.6, parent=root)
sensor_node(coll, mats, loc=(3.05, -0.75, 1.6), name='NodeOutlet', scale=1.6, parent=root)
sc.frame_start, sc.frame_end = 1, 24
export(os.path.join(OUT, 'shelter.glb'), coll, animations=True)
icon(os.path.join(OUT, 'icon_shelter.png'), (0, 0.3, 1.5), 8.5, 2.6)
print('ASSETS DONE')
