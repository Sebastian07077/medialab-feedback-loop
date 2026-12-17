"""Engine comparison: the ferry benchmark's key frame rebuilt in Blender (bpy 5.0.1, CPU only) so render cost and
look can be compared with our three.js engine on identical hardware. Same block proportions, same lights.
usage: /opt/bpyenv/bin/python blender_bench.py ENGINE SAMPLES OUT.png   (ENGINE: CYCLES | BLENDER_EEVEE | BLENDER_WORKBENCH)"""
import bpy, sys, time, math
eng, samples, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def mat(name, rgb, rough=.8, metal=0, emit=None, k=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = k
    return m
def cube(size, loc, m, bevel=.035, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True); md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2
    o.data.materials.append(m); 
    if parent: o.parent = parent
    return o
srgb = lambda h: tuple(((h >> s) & 255) / 255 for s in (16, 8, 0))
lin = lambda c: tuple((x / 12.92) if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
C = lambda h: lin(srgb(h))
deck = mat('deck', C(0x5a5e66), .6, .2); cube((10, 30, .3), (0, 0, -.15), deck, .02)
for y in range(-14, 15, 1): cube((.05, .05, .6), (4.9, y * 1.0, .3), mat('rail', C(0xdddddd), .5))
def person(x, y, yaw, shirt, pants, skin, hair):
    import mathutils
    e = bpy.data.objects.new('p', None); bpy.context.collection.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, yaw)
    S, P, K, H = mat('s', C(shirt)), mat('pa', C(pants)), mat('k', C(skin), .6), mat('h', C(hair))
    for sx in (-.16, .16): cube((.26, .3, .72), (sx, 0, .36), P, parent=e); cube((.28, .38, .14), (sx, .04, .07), mat('shoe', C(0x222222)), parent=e)
    cube((.78, .46, .86), (0, 0, 1.15), S, parent=e)
    for sx in (-.5, .5): cube((.22, .28, .74), (sx, 0, 1.17), S, parent=e); cube((.2, .22, .18), (sx, 0, .74), K, parent=e)
    cube((.7, .62, .66), (0, 0, 1.95), K, parent=e); cube((.74, .66, .2), (0, -.01, 2.32), H, parent=e)
    for sx in (-.15, .15): cube((.17, .02, .17), (sx, .312, 2.02), mat('ew', (1, 1, 1), .4), 0, parent=e); cube((.09, .02, .11), (sx + .01, .322, 2.01), mat('ep', (.01, .01, .01)), 0, parent=e)
    return e
person(-.25, 1.2, math.pi * .75, 0xc8343a, 0x2a2a3a, 0xc98d5e, 0x3a2a20)
person(.95, 0, -math.pi * .25, 0x5a5e66, 0x4a4e56, 0xe6d2c0, 0xd8d8d8)
for (x, y) in ((-3.5, 1.3), (-3.0, .6)): bpy.ops.mesh.primitive_cylinder_add(radius=.3, depth=.9, location=(x, y, .45)); bpy.context.object.data.materials.append(mat('drum', C(0x2f4a6a), .5, .6))
# lights: cool moon key, warm deck lamp, blue lantern
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(120))); bpy.context.object.data.energy = 1.2; bpy.context.object.data.color = (.62, .72, 1)
bpy.ops.object.light_add(type='POINT', location=(-1.5, 1, 3.7)); bpy.context.object.data.energy = 400; bpy.context.object.data.color = (1, .85, .62); bpy.context.object.data.shadow_soft_size = .2
bpy.ops.object.light_add(type='POINT', location=(.75, .35, 1.45)); bpy.context.object.data.energy = 60; bpy.context.object.data.color = (.48, .72, 1)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.01, .018, .035, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera = cam
cam.location = (3.3, 3.2, 1.55); cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(48)
import mathutils; d = mathutils.Vector((.35, .6, 1.3)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = int(sys.argv[4]) if len(sys.argv) > 4 else 100; sc.render.engine = eng; sc.render.filepath = outp
if eng == 'CYCLES':
    sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.threads_mode = 'AUTO'
elif eng == 'BLENDER_EEVEE':
    sc.eevee.taa_render_samples = samples
sc.view_settings.view_transform = 'AgX'
t0 = time.time(); bpy.ops.render.render(write_still=True); print('RENDER_SECONDS', eng, samples, round(time.time() - t0, 2))
