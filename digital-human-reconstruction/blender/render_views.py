"""Stage 5: render the seven fixed QA views with Blender (bpy, Cycles CPU).
Usage: python blender/render_views.py MODEL.glb OUT_DIR [--clay] [--res 768] [--samples 24]
"""
import argparse, math
from pathlib import Path
import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("glb"); ap.add_argument("out"); ap.add_argument("--clay", action="store_true")
ap.add_argument("--res", type=int, default=768); ap.add_argument("--samples", type=int, default=24)
a = ap.parse_args(); out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(a.glb).resolve()))
sc = bpy.context.scene
meshes = [o for o in sc.objects if o.type == "MESH" and len(o.data.polygons) > 1000]
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
H = hi.z-lo.z; mid = (lo+hi)/2
if a.clay:
    m = bpy.data.materials.new("clay"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.6, .6, .62, 1); b.inputs["Roughness"].default_value = .7
    for o in meshes: o.data.materials.clear(); o.data.materials.append(m)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45 if a.clay else .9
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.clip_end = 100
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 2.2 if a.clay else .6; sun.data.angle = .3
sc.render.engine = "CYCLES"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = False; sc.cycles.device = "CPU"
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.render.resolution_x = sc.render.resolution_y = a.res
# glTF +Z (front) becomes Blender -Y. Azimuth + = towards the character's left (+X in both frames).
views = dict(front=0, front_left_45=45, front_right_45=-45, left_profile=90, right_profile=-90, back=180, face_closeup=0)
for name, az in views.items():
    t = math.radians(az); d = Vector((math.sin(t), -math.cos(t), 0))
    face = name == "face_closeup"
    tgt = Vector((mid.x, mid.y, hi.z-.075*H if face else mid.z))
    cam.data.ortho_scale = (.19 if face else 1/.9)*H
    cam.location = tgt + d*5*H; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    ld = (d + Vector((math.cos(t)*-.5, math.sin(t)*-.5, .7))).normalized()
    sun.rotation_euler = (-ld).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(out/f"{name}.png"); bpy.ops.render.render(write_still=True)
