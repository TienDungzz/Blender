import bpy
import math
import os
import sys
import json
from mathutils import Vector

argv = sys.argv
args = argv[argv.index('--') + 1:] if '--' in argv else []
if len(args) < 4:
    raise SystemExit("Usage: blender -b --python inspect_rigged.py -- <rigged.glb> <walk.glb> <run.glb> <out_dir>")

rig_glb, walk_glb, run_glb, out_dir = [os.path.abspath(p) for p in args[:4]]
os.makedirs(out_dir, exist_ok=True)

def load_fresh(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    bpy.ops.import_scene.gltf(filepath=path)
    return scene

def measure_evaluated(scene):
    deps = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        eo = obj.evaluated_get(deps)
        me = eo.to_mesh()
        try:
            for v in me.vertices:
                w = eo.matrix_world @ v.co
                for i in range(3):
                    mins[i] = min(mins[i], w[i])
                    maxs[i] = max(maxs[i], w[i])
        finally:
            eo.to_mesh_clear()
    return mins, maxs

def setup_studio(scene, mins, maxs):
    engines = [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
    if "CYCLES" in engines:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 28
        scene.cycles.use_denoising = True
    else:
        scene.render.engine = engines[0]
    scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 512
    scene.render.resolution_y = 640

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    if hasattr(world, "use_nodes"):
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.34, 0.34, 0.36, 1.0)
        bg.inputs[1].default_value = 0.65

    center = (mins + maxs) * 0.5
    h = max((maxs - mins).z, 1.0)

    def add_light(name, loc, energy, size):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (center - lo.location).to_track_quat('-Z', 'Y').to_euler()

    add_light("Key", (center.x + 2.2 * h, center.y - 2.4 * h, center.z + 1.1 * h), 140 * h * h, 2.0 * h)
    add_light("Fill", (center.x - 2.4 * h, center.y - 1.6 * h, center.z + 0.5 * h), 75 * h * h, 2.4 * h)
    add_light("Rim", (center.x, center.y + 2.6 * h, center.z + 1.2 * h), 95 * h * h, 2.0 * h)

    cd = bpy.data.cameras.new("Cam")
    cd.lens = 55.0
    co = bpy.data.objects.new("Cam", cd)
    scene.collection.objects.link(co)
    scene.camera = co
    return co, cd, center, h

def render_angle(scene, cam_obj, center, h, deg, out_file, dist_mul=2.15):
    rad = math.radians(deg)
    dist = h * dist_mul
    cam_obj.location = Vector((center.x + math.sin(rad) * dist, center.y - math.cos(rad) * dist, center.z + 0.02 * h))
    cam_obj.rotation_euler = (center - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = out_file
    bpy.ops.render.render(write_still=True)

report = {"blender_version": bpy.app.version_string}

# 1. Inspect base rigged GLB
scene = load_fresh(rig_glb)
arms = [o for o in scene.objects if o.type == 'ARMATURE']
meshes = [o for o in scene.objects if o.type == 'MESH']
mins, maxs = measure_evaluated(scene)
dims = maxs - mins

arm = arms[0] if arms else None
bones = [b.name for b in arm.data.bones] if arm else []
finger_bones = [b for b in bones if any(k in b.lower() for k in ['thumb', 'index', 'middle', 'ring', 'pinky', 'finger'])]

unweighted = 0
max_infl = 0
max_weight_err = 0.0
total_verts = 0
for m in meshes:
    for v in m.data.vertices:
        total_verts += 1
        gs = [g.weight for g in v.groups if g.weight > 1e-6]
        if not gs:
            unweighted += 1
        else:
            max_infl = max(max_infl, len(gs))
            max_weight_err = max(max_weight_err, abs(sum(gs) - 1.0))

report["rigged_base"] = {
    "armature_count": len(arms),
    "bone_count": len(bones),
    "finger_bone_count": len(finger_bones),
    "sample_bones": bones[:15],
    "mesh_count": len(meshes),
    "vertices": total_verts,
    "unweighted_vertices": unweighted,
    "max_influences_per_vertex": max_infl,
    "max_weight_sum_error": round(max_weight_err, 5),
    "bounds_min": [round(v, 4) for v in mins],
    "bounds_max": [round(v, 4) for v in maxs],
    "height_m": round(dims.z, 4),
}

# 2. Inspect walking clip & render mid-stride front / 3/4 / side / back
for label, glb_file in [("walking", walk_glb), ("running", run_glb)]:
    scene = load_fresh(glb_file)
    actions = [(a.name, round(a.frame_range[0], 2), round(a.frame_range[1], 2)) for a in bpy.data.actions]
    f0, f1 = (int(actions[0][1]), int(actions[0][2])) if actions else (1, 30)
    mid_frame = max(f0, int((f0 + f1) * 0.35))
    scene.frame_set(mid_frame)
    mins, maxs = measure_evaluated(scene)
    cam_obj, cam_data, center, h = setup_studio(scene, mins, maxs)
    for tag, deg in [("front", 0), ("34", 40), ("side", 90), ("back", 180)]:
        render_angle(scene, cam_obj, center, h, deg, os.path.join(out_dir, f"{label}_{tag}.png"), dist_mul=2.0)
    report[label] = {
        "actions": actions,
        "sampled_frame": mid_frame,
        "bounds_min": [round(v, 4) for v in mins],
        "bounds_max": [round(v, 4) for v in maxs],
        "height_m": round((maxs - mins).z, 4),
    }

with open(os.path.join(out_dir, "rig-report.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("RIG_REPORT:", json.dumps(report, indent=2))
