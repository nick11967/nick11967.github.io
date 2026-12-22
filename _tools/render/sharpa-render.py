# Studio render of the posed SharpaWave hand. Needs the bpy package (Blender as a module).
# usage: python sharpa-render.py <hand.npz> <out.png> <width> <height> <samples> [azimuth] [elevation] [fill]
import math, os, sys
import bpy, numpy as np
from mathutils import Vector
src, out, W, H, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
az, el, fill = (list(map(float, sys.argv[6:])) + [62, 6, .8][len(sys.argv) - 6:])[:3]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

def material(name, color, metal, rough, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
    return m
shell = material('shell', (.60, .62, .64), .85, .33)
joint = material('joint', (.13, .14, .155), .9, .36)
pad = material('pad', (.045, .048, .055), 0, .55, .15)
wall = material('wall', (.205, .245, .285), 0, .9)

z = np.load(src); pts = []; S = 10
for k, n in enumerate(z['names']):
    v, f = z[f'v{k}'] * S, z[f'f{k}']; pts.append(v)
    me = bpy.data.meshes.new(str(n)); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    o = bpy.data.objects.new(str(n), me); sc.collection.objects.link(o)
    me.materials.append(pad if n.endswith('green') else joint if '_VL' in n else shell)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-4); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32)); o.select_set(False)
    b = o.modifiers.new('edge', 'BEVEL'); b.width = .006; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)
P = np.vstack(pts); c = Vector((P.min(0) + P.max(0)) / 2)

a, e = math.radians(az), math.radians(el)
view = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
right = Vector((-math.sin(a), math.cos(a), 0)); up = view.cross(right)
q = P - np.array(c); w = np.ptp(q @ np.array(right)); h = np.ptp(q @ np.array(up))
c += right * float((q @ np.array(right)).max() + (q @ np.array(right)).min()) / 2 + up * float((q @ np.array(up)).max() + (q @ np.array(up)).min()) / 2

cam = bpy.data.cameras.new('cam'); cam.lens = 105; cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'
need = max(w / fill, h / fill * W / H); dist = need * cam.lens / cam.sensor_width
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); co.location = c + view * dist
co.rotation_euler = (-view).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
cam.dof.use_dof = True; cam.dof.focus_distance = dist - .25; cam.dof.aperture_fstop = 5.6

def light(pos, size, power, color=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = color
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = c + right * pos[0] + up * pos[1] + view * pos[2]
    o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
light((-3.4, 2.6, 3.0), (2.6, 3.4), 190)                    # key, a tall softbox
light((3.6, .6, 1.2), (.7, 4.2), 105, (.86, .93, 1))        # cool strip along the thumb side
light((-2.4, 1.2, -2.6), (.8, 3.6), 120)                    # rim from behind
light((0, 4.2, .4), (3.2, 1.4), 70)                         # top
bpy.ops.mesh.primitive_plane_add(size=60); p = bpy.context.object; p.data.materials.append(wall)
p.location = c - view * 5; p.rotation_euler = view.to_track_quat('Z', 'Y').to_euler()
wo = bpy.data.worlds.new('w'); sc.world = wo; wo.use_nodes = True; wo.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .6, 1); wo.node_tree.nodes['Background'].inputs[1].default_value = .22

sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = spp; cy.use_denoising = True
pr = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = kind; pr.get_devices(); [setattr(x, 'use', x.type == kind) for x in pr.devices]; cy.device = 'GPU'; break
    except Exception: pass
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = os.path.abspath(out); sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True); print('saved', out, cy.device)
