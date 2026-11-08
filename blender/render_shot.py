"""blender -b scenes/<lok>.blend -P render_shot.py -- <kamera> <still|anim> [persen] [sampel]"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
camname, mode = a[0], a[1]
pct = int(a[2]) if len(a) > 2 else 100
smp = int(a[3]) if len(a) > 3 else None
sc = bpy.context.scene
cam = bpy.data.objects[camname]; sc.camera = cam
off = int(cam.get('off', 0)); PRE, LEN = 40, 120
sc.render.resolution_percentage = pct
if camname in ('A01_establish',):  # HIDE_BUS: bus menutupi kamera di shot ini
    for o in bpy.data.objects:
        if o.name.startswith('I_bus'): o.hide_render = True
if smp: sc.eevee.taa_render_samples = smp
here = os.path.dirname(os.path.dirname(bpy.data.filepath))
if mode == 'still':
    sc.frame_set(PRE + 1 + off + LEN // 2)
    sc.render.filepath = os.path.join(here, 'stills', camname + '.png')
    bpy.ops.render.render(write_still=True)
else:
    sc.frame_start, sc.frame_end = PRE + 1 + off, PRE + LEN + off
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = os.path.join(here, 'frames', camname, 'f_')
    bpy.ops.render.render(animation=True)
print('DONE', camname)
