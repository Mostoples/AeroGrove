"""Intro logo AeroGrove 3D (Blender CLI).
  blender -b --factory-startup -P logo_intro.py -- [still]
Geometri diambil dari brand/mark.svg (koordinat 512 px → meter, sumbu Y dibalik).
Urutan: hembusan angin masuk → segitiga terakota tergambar → daun tumbuh → arus angin mengalir → wordmark muncul.
"""
import bpy, math, os, sys, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
STILL = 'still' in sys.argv
N = 156  # 6,5 dtk @24
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = 24
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.eevee.taa_render_samples = 32
sc.render.use_motion_blur = True
sc.render.film_transparent = False
try:
    sc.view_settings.view_transform = 'Standard'
except Exception: pass

S = 4.0 / 512  # skala px → m
def K(p):
    return (256 + (p[0] - 256) * 0.78, 256 + (p[1] - 256) * 0.78)


def P(x, y, z=0.0):
    return Vector(((x - 256) * S, (256 - y) * S, z))

def emat(name, rgb, emit=0.55, rough=0.35, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = 0.7
    b.inputs['Metallic'].default_value = metal
    b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def grad_mat(name, c0, c1, axis_vec=(1, 1, 0), emit=0.6, rng=(-1.6, 1.6)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); dp = n.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    dp.inputs[1].default_value = axis_vec
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = rng[0]; mr.inputs['From Max'].default_value = rng[1]
    rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*c0, 1); rp.color_ramp.elements[1].color = (*c1, 1)
    b.inputs['Roughness'].default_value = 0.6
    l.new(tc.outputs['Object'], dp.inputs[0]); l.new(dp.outputs['Value'], mr.inputs['Value']); l.new(mr.outputs['Result'], rp.inputs['Fac'])
    l.new(rp.outputs['Color'], b.inputs['Base Color']); l.new(rp.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit
    try: b.inputs['Coat Weight'].default_value = 0.4
    except Exception: pass
    return m

def bez_curve(name, segs, bevel=0.0, extrude=0.0, closed=False, mat=None, fill_caps=True, poly=False):
    """segs: list titik (x,y) svg; bila bezier: [(p0,c1,c2,p1), ...]"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D' if closed else '3D'
    cu.resolution_u = 32; cu.bevel_resolution = 6
    cu.bevel_depth = bevel; cu.extrude = extrude; cu.use_fill_caps = fill_caps
    if closed: cu.fill_mode = 'BOTH'
    sp = cu.splines.new('BEZIER')
    if poly:
        sp.bezier_points.add(len(segs) - 1)
        for bp, p in zip(sp.bezier_points, segs):
            bp.co = P(*p); bp.handle_left_type = bp.handle_right_type = 'VECTOR'
    else:
        pts = [segs[0][0]] + [s[3] for s in segs]
        sp.bezier_points.add(len(pts) - 1)
        bps = sp.bezier_points
        for i, s in enumerate(segs):
            bps[i].handle_right_type = 'FREE'; bps[i + 1].handle_left_type = 'FREE'
            bps[i].co = P(*s[0]); bps[i].handle_right = P(*s[1])
            bps[i + 1].co = P(*s[3]); bps[i + 1].handle_left = P(*s[2])
        bps[0].handle_left_type = 'VECTOR'; bps[-1].handle_right_type = 'VECTOR'
        if closed:
            # titik akhir = titik awal → gabungkan handle
            bps[0].handle_left = bps[-1].handle_left
            sp.bezier_points[-1].co = bps[-1].co
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    if mat: cu.materials.append(mat)
    return o

def key(obj, path, frame, value, index=-1, interp='BEZIER'):
    if index >= 0:
        getattr(obj, path)[index] = value
    else:
        setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame, index=index)

# ---------------- dunia: putih → hijau sangat muda
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (*srgb('#f4fbf7'), 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.0
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.6))
bg = bpy.context.active_object; bg.name = 'backdrop'
m = bpy.data.materials.new('bg'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
o = n.new('ShaderNodeOutputMaterial'); e = n.new('ShaderNodeEmission'); tc = n.new('ShaderNodeTexCoord')
gr = n.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.09, 0.14, 1)
rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*srgb('#d6efe1'), 1); rp.color_ramp.elements[1].color = (*srgb('#ffffff'), 1)
rp.color_ramp.elements[1].position = 0.75
l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], gr.inputs['Vector']); l.new(gr.outputs['Fac'], rp.inputs['Fac'])
l.new(rp.outputs['Color'], e.inputs['Color']); l.new(e.outputs[0], o.inputs['Surface']); bg.data.materials.append(m)

for nm, loc, en in (('key', (-4, -5, 7), 60), ('fill', (5, -3, 5), 25)):
    L = bpy.data.lights.new(nm, 'AREA'); L.energy = en; L.size = 6
    ob = bpy.data.objects.new(nm, L); ob.location = loc; sc.collection.objects.link(ob)
    c = ob.constraints.new('TRACK_TO'); c.target = bg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

# ---------------- grup logo (seluruh logo digeser ke kiri, wordmark di kanan)
root = bpy.data.objects.new('logo_root', None); sc.collection.objects.link(root)
def R(o): o.parent = root; return o

M_terra = grad_mat('terra', srgb('#df8d57'), srgb('#a64b20'), (0.707, -0.707, 0), 0.8, rng=(-2.2, 2.2))
M_leaf = grad_mat('leaf', srgb('#0b4a31'), srgb('#3dbb80'), (0.707, 0.707, 0), 0.75, rng=(0.2, 2.9))
M_white = emat('white', (1, 1, 1), 0.9)
M_wind = grad_mat('wind', srgb('#2fa873'), srgb('#7fd6ff'), (1, 0, 0), 0.9, rng=(1.0, 2.0))
M_dark = emat('dark', srgb('#0b3d2a'), 0.8); M_green = emat('green', srgb('#1f8a5e'), 0.8); M_gray = emat('gray', srgb('#5b7a6c'), 0.8)

# segitiga terakota (polyline dengan sudut membulat → bevel tabung pipih)
import math as _m
_ring = [(256 + 190 * _m.cos(_m.radians(a)), 256 + 190 * _m.sin(_m.radians(a))) for a in range(20, 336, 5)]
tri = R(bez_curve('tri', _ring, bevel=0.12, mat=M_terra, poly=True))
tri.data.bevel_resolution = 4
tri.scale = (1, 1, 0.45)
key(tri.data, 'bevel_factor_end', 6, 0.0); key(tri.data, 'bevel_factor_end', 46, 1.0)

# daun (bezier tertutup, diekstrusi)
leaf = R(bez_curve('leaf', [tuple(K(q) for q in ((138, 418), (118, 282), (214, 150), (392, 120))), tuple(K(q) for q in ((392, 120), (410, 292), (300, 412), (138, 418)))],
                   extrude=0.05, closed=True, mat=M_leaf))
leaf.data.bevel_depth = 0.02
piv = P(*K((150, 410)))
leaf.data.transform(__import__('mathutils').Matrix.Translation(-piv)); leaf.location = piv
key(leaf, 'scale', 30, (0.001, 0.001, 0.001)); key(leaf, 'scale', 50, (1.08, 1.08, 1.08)); key(leaf, 'scale', 58, (1, 1, 1))
key(leaf, 'rotation_euler', 30, -0.5, index=2); key(leaf, 'rotation_euler', 56, 0.0, index=2)

# arus angin: bagian putih di dalam daun + kelanjutan biru-hijau di luar
def wind(name, segs, w, mat, f0, f1, z=0.09):
    o = R(bez_curve(name, segs, bevel=w * S / 2, mat=mat))
    o.location.z = z
    key(o.data, 'bevel_factor_end', f0, 0.0); key(o.data, 'bevel_factor_end', f1, 1.0)
    return o
wind('w1_in', [tuple(K(q) for q in ((150, 352), (240, 330), (300, 290), (380, 268)))], 12, M_white, 52, 72)
wind('w1_out', [((352.7, 265.4), (400, 255), (445, 242), (470, 238)), ((470, 238), (492, 234), (494, 206), (470, 204)), ((470, 204), (452, 203), (450, 222), (462, 226))], 13, M_wind, 70, 92)
wind('w2_in', [tuple(K(q) for q in ((190, 398), (270, 376), (330, 336), (400, 318)))], 9, M_white, 58, 78)
wind('w2_out', [((368.3, 304), (410, 298), (450, 294), (496, 288))], 10, M_wind, 76, 92)
wind('w3_in', [tuple(K(q) for q in ((150, 300), (220, 284), (280, 236), (330, 190)))], 7, M_white, 62, 80)

# wordmark (Georgia Bold) + tagline (Segoe UI Semibold)
fb = bpy.data.fonts.load('C:/Windows/Fonts/georgiab.ttf'); fs = bpy.data.fonts.load('C:/Windows/Fonts/seguisb.ttf')
def text(name, body, font, size, loc, mats, extrude=0.03):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = font; cu.size = size
    cu.extrude = extrude; cu.bevel_depth = 0.006; cu.align_y = 'BOTTOM_BASELINE'
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.location = loc
    for mm in mats: cu.materials.append(mm)
    return R(o)
word = text('word', 'AeroGrove', fb, 1.45, P(540, 298), [M_dark, M_green])
for i in range(4, 9): word.data.body_format[i].material_index = 1
word.data.space_character = 0.97
tag = text('tag', 'E C O - M O D U L A R   C O O L I N G   W A L L', fs, 0.30, P(548, 378), [M_gray], extrude=0.0)

# munculnya teks: geser naik + skala, per huruf tidak perlu
for o, f0 in ((word, 84), (tag, 100)):
    base = o.location.copy()
    key(o, 'location', f0, base + Vector((0, -0.35, 0))); key(o, 'location', f0 + 18, base)
    key(o, 'scale', f0, (0.92, 0.92, 0.92)); key(o, 'scale', f0 + 18, (1, 1, 1))
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_render', frame=f0 - 1)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=f0)

# tengahkan seluruh logo (lebar total ±1640 px)
root.location = (-(820 - 256) * S + 1.1, 0, 0)

# garis hembusan angin yang melintas di awal (aksen)
M_streak = emat('streak', srgb('#94dcb7'), 2.0)
for i in range(9):
    y0 = random.uniform(-2.2, 2.2); z0 = random.uniform(0.1, 0.5)
    cu = bpy.data.curves.new(f'streak{i}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = random.uniform(0.006, 0.016)
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3)
    for k, bp in enumerate(sp.bezier_points):
        x = -9 + k * 6
        bp.co = (x, y0 + 0.4 * math.sin(k * 1.7 + i), z0); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(f'streak{i}', cu); sc.collection.objects.link(o); cu.materials.append(M_streak)
    d = random.randint(0, 14)
    key(cu, 'bevel_factor_start', 1 + d, 0.0); key(cu, 'bevel_factor_end', 1 + d, 0.0)
    key(cu, 'bevel_factor_end', 22 + d, 1.0); key(cu, 'bevel_factor_start', 40 + d, 1.0)

# kamera: dorongan pelan + sedikit rotasi
cd = bpy.data.cameras.new('cam'); cd.lens = 50
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
key(cam, 'location', 1, (0.35, -0.15, 26.0)); key(cam, 'location', N, (0.0, 0.0, 21.5))
key(cam, 'rotation_euler', 1, (0.05, -0.03, 0.025)); key(cam, 'rotation_euler', N, (0.0, 0.0, 0.0))

out = os.path.join(HERE, 'frames', 'LOGO_intro'); os.makedirs(out, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'scenes', 'logo_intro.blend'))
if STILL:
    for f in (40, 70, 130):
        sc.frame_set(f); sc.render.resolution_percentage = 50
        sc.render.filepath = os.path.join(HERE, 'stills', f'logo_{f}.png'); bpy.ops.render.render(write_still=True)
else:
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = os.path.join(out, 'f_'); bpy.ops.render.render(animation=True)
print('LOGO DONE')
