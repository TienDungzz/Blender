import bpy
import math
import os
import sys
import json
from mathutils import Vector

argv = sys.argv
args = argv[argv.index('--') + 1:] if '--' in argv else []
if len(args) < 2:
    raise SystemExit("Usage: blender -b --python render_review_360.py -- <input.glb> <out_dir>")

glb_path = os.path.abspath(args[0])
out_dir = os.path.abspath(args[1])
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

bpy.ops.import_scene.gltf(filepath=glb_path)

mesh_objs = [o for o in scene.objects if o.type == 'MESH']
if not mesh_objs:
    raise RuntimeError("No mesh objects imported from GLB")

# Measure world bounds
mins = Vector((1e9, 1e9, 1e9))
maxs = Vector((-1e9, -1e9, -1e9))
total_verts = 0
total_faces = 0
total_tris = 0
materials = []
for obj in mesh_objs:
    mesh = obj.data
    total_verts += len(mesh.vertices)
    total_faces += len(mesh.polygons)
    mesh.calc_loop_triangles()
    total_tris += len(mesh.loop_triangles)
    for m in mesh.materials:
        if m and m.name not in materials:
            materials.append(m.name)
    for corner in obj.bound_box:
        w = obj.matrix_world @ Vector(corner)
        for i in range(3):
            mins[i] = min(mins[i], w[i])
            maxs[i] = max(maxs[i], w[i])

dims = maxs - mins
center = (mins + maxs) * 0.5

stats = {
    "source": glb_path,
    "blender_version": bpy.app.version_string,
    "mesh_count": len(mesh_objs),
    "mesh_names": [o.name for o in mesh_objs],
    "vertices": total_verts,
    "polygons": total_faces,
    "triangles": total_tris,
    "materials": materials,
    "bounds_min": [round(v, 4) for v in mins],
    "bounds_max": [round(v, 4) for v in maxs],
    "dimensions_m": [round(v, 4) for v in dims],
}
with open(os.path.join(out_dir, "mesh-stats.json"), "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=2)
print("STATS:", json.dumps(stats))

# Choose render engine dynamically (Cycles CPU for clean studio shading)
engines = [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
if "CYCLES" in engines:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
else:
    scene.render.engine = engines[0]

scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 512
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100

# Studio neutral grey world
world = bpy.data.worlds.new("ReviewWorld")
scene.world = world
if hasattr(world, "use_nodes"):
    world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.36, 0.36, 0.38, 1.0)
    bg.inputs[1].default_value = 0.85

# Three-point studio lighting
def add_light(name, ltype, loc, rot_target, energy, size=2.0):
    ldata = bpy.data.lights.new(name, type=ltype)
    ldata.energy = energy
    if ltype == 'AREA':
        ldata.size = size
    lobj = bpy.data.objects.new(name, ldata)
    scene.collection.objects.link(lobj)
    lobj.location = Vector(loc)
    lobj.rotation_euler = (Vector(rot_target) - lobj.location).to_track_quat('-Z', 'Y').to_euler()
    return lobj

h = max(dims.z, 0.5)
add_light("Key", 'AREA', (center.x + 2.2 * h, center.y - 2.4 * h, center.z + 1.1 * h), center, energy=140 * h * h, size=2.0 * h)
add_light("Fill", 'AREA', (center.x - 2.4 * h, center.y - 1.6 * h, center.z + 0.5 * h), center, energy=70 * h * h, size=2.4 * h)
add_light("Rim", 'AREA', (center.x, center.y + 2.6 * h, center.z + 1.2 * h), center, energy=95 * h * h, size=2.0 * h)

cam_data = bpy.data.cameras.new("ReviewCam")
cam_data.lens = 55.0
cam_obj = bpy.data.objects.new("ReviewCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

def render_shot(filename, cam_loc, target, lens=55.0):
    cam_data.lens = lens
    cam_obj.location = Vector(cam_loc)
    cam_obj.rotation_euler = (Vector(target) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(out_dir, filename)
    bpy.ops.render.render(write_still=True)

dist = h * 2.15
angles = [
    ("000_front.png", 0),
    ("045_front_left.png", 45),
    ("090_left.png", 90),
    ("180_back.png", 180),
    ("270_right.png", 270),
    ("315_front_right.png", 315),
]
for fname, deg in angles:
    rad = math.radians(deg)
    # 0 deg = front (-Y), 90 deg = character left (+X)
    cx = center.x + math.sin(rad) * dist
    cy = center.y - math.cos(rad) * dist
    render_shot(fname, (cx, cy, center.z + 0.02 * h), center, lens=55.0)

# Close-up face front & 3/4
head_target = Vector((center.x, center.y, mins.z + h * 0.875))
render_shot("closeup_face_front.png", (head_target.x, head_target.y - h * 0.52, head_target.z + 0.01 * h), head_target, lens=75.0)
render_shot("closeup_face_34.png", (head_target.x + h * 0.32, head_target.y - h * 0.42, head_target.z + 0.01 * h), head_target, lens=75.0)
print("RENDER_DONE")
