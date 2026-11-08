import bpy, os, glob, mathutils
A=os.path.join(os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.getcwd(),'assets')
for d in sorted(os.listdir(A)):
    p=os.path.join(A,d,'scene.gltf')
    if not os.path.exists(p): continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=p)
    ms=[o for o in bpy.data.objects if o.type=='MESH']
    lo=mathutils.Vector((1e9,)*3); hi=-lo
    for o in ms:
        for c in o.bound_box:
            w=o.matrix_world@mathutils.Vector(c); lo=mathutils.Vector(map(min,lo,w)); hi=mathutils.Vector(map(max,hi,w))
    names=sorted({o.name.split('.')[0] for o in ms})[:8]
    print(f"ASSET {d}: meshes={len(ms)} size={tuple(round(x,2) for x in hi-lo)} min={tuple(round(x,2) for x in lo)} names={names}")
