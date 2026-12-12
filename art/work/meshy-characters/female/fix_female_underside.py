import bpy
import bmesh
import math
import os
import json
from collections import deque
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

RAW_GLB = r'c:\Users\trant\Desktop\Source\Blender\art\work\meshy-characters\female\raw\meshy-3cd55583.glb'
OUT_DIR = r'c:\Users\trant\Desktop\Source\Blender\art\work\meshy-characters\female'
REVIEW_DIR = os.path.join(OUT_DIR, 'review-fixed')
OUT_BLEND = os.path.join(OUT_DIR, 'female-fixed.blend')
OUT_GLB = os.path.join(OUT_DIR, 'female-fixed.glb')
TARGET_HEIGHT = 1.7000  # 5 cm shorter than Male 1.750 m

os.makedirs(REVIEW_DIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

bpy.ops.import_scene.gltf(filepath=RAW_GLB)
gown_obj = [o for o in scene.objects if o.type == 'MESH'][0]
gown_obj.name = 'Female_Gown_Main'

# 1. Bake world transform and normalize to exact height 1.700 m with floor at Z = 0.000 m
bm = bmesh.new()
bm.from_mesh(gown_obj.data)
bm.transform(gown_obj.matrix_world)
gown_obj.matrix_world = Matrix.Identity(4)

zs = [v.co.z for v in bm.verts]
zmin, zmax = min(zs), max(zs)
raw_h = zmax - zmin
scale = TARGET_HEIGHT / raw_h

upper_xs = [v.co.x for v in bm.verts if (v.co.z - zmin) / raw_h > 0.65 and abs(v.co.x) < 0.25]
cx = sum(upper_xs) / len(upper_xs) if upper_xs else 0.0
upper_ys = [v.co.y for v in bm.verts if (v.co.z - zmin) / raw_h > 0.65 and abs(v.co.x) < 0.25]
cy = sum(upper_ys) / len(upper_ys) if upper_ys else 0.0

for v in bm.verts:
    v.co.x = (v.co.x - cx) * scale
    v.co.y = (v.co.y - cy) * scale
    v.co.z = (v.co.z - zmin) * scale

bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
bm.normal_update()

# 2. Hollow out ONLY the flat bottom sealing cap strictly near Z = 0 (never touch upper mesh!)
cap_seeds = [
    f for f in bm.faces
    if f.calc_center_median().z < 0.024
    and f.normal.z < -0.60
    and math.hypot(f.calc_center_median().x, f.calc_center_median().y) < 0.28
]
cap_set = set(cap_seeds)
queue = deque(cap_seeds)
while queue:
    f = queue.popleft()
    for e in f.edges:
        for nf in e.link_faces:
            if nf in cap_set:
                continue
            nc = nf.calc_center_median()
            r = math.hypot(nc.x, nc.y)
            # Only expand on genuinely flat bottom slab (tighter Z near outer rim so vertical pleats stay 100% intact)
            max_z = 0.032 if r < 0.24 else 0.018
            min_nz = -0.45 if r < 0.24 else -0.62
            if nc.z < max_z and nf.normal.z < min_nz:
                cap_set.add(nf)
                queue.append(nf)

deleted_cap_faces = len(cap_set)
bmesh.ops.delete(bm, geom=list(cap_set), context='FACES')

# Clean ONLY disconnected tiny ribbons/islands strictly below z < 0.08 m (never touch upper body/neck/head!)
bm.faces.ensure_lookup_table()
visited = set()
bottom_debris = []
for f in bm.faces:
    if f in visited:
        continue
    comp = []
    q = deque([f])
    visited.add(f)
    while q:
        cur = q.popleft()
        comp.append(cur)
        for e in cur.edges:
            for nf in e.link_faces:
                if nf not in visited:
                    visited.add(nf)
                    q.append(nf)
    max_cz = max(cf.calc_center_median().z for cf in comp)
    if len(comp) < 300 and max_cz < 0.08:
        bottom_debris.extend(comp)

if bottom_debris:
    bmesh.ops.delete(bm, geom=bottom_debris, context='FACES')

# Trim thin 1-face dangling hem teeth strictly at z < 0.04 m (2 passes)
for _ in range(3):
    bm.faces.ensure_lookup_table()
    teeth = [
        f for f in bm.faces
        if f.calc_center_median().z < 0.040
        and sum(1 for e in f.edges if e.is_boundary) >= 2
    ]
    if not teeth:
        break
    bmesh.ops.delete(bm, geom=teeth, context='FACES')

loose_verts = [v for v in bm.verts if not v.link_faces]
if loose_verts:
    bmesh.ops.delete(bm, geom=loose_verts, context='VERTS')

bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
bm.normal_update()

# Build BVH of outer gown so inner lining is guaranteed strictly inside (>= 2.2 cm clearance)
gown_bvh = BVHTree.FromBMesh(bm)

# Sample conservative inner envelope of skirt (z=0.055..0.96 m, strictly below waist)
N_AZ = 48
LINING_ZS = [0.055, 0.14, 0.26, 0.40, 0.56, 0.72, 0.85, 0.96]
lining_rings = []
for z_val in LINING_ZS:
    band = [v.co for v in bm.verts if abs(v.co.z - z_val) < 0.040]
    sector_min = [None] * N_AZ
    for p in band:
        ang = (math.atan2(p.y, p.x) + 2.0 * math.pi) % (2.0 * math.pi)
        si = int(ang / (2.0 * math.pi) * N_AZ) % N_AZ
        r = math.hypot(p.x, p.y)
        if sector_min[si] is None or r < sector_min[si]:
            sector_min[si] = r
    valid = [r for r in sector_min if r is not None]
    fallback = min(valid) if valid else 0.18
    raw_rs = [r if r is not None else fallback for r in sector_min]
    smooth_rs = []
    for i in range(N_AZ):
        ang = 2.0 * math.pi * i / N_AZ
        local_min = min(raw_rs[(i + k) % N_AZ] for k in (-2, -1, 0, 1, 2))
        r_in = max(0.068, local_min - 0.028)
        # BVH clearance push-in check: ensure point is at least 2.2 cm clear of outer gown mesh
        for _ in range(10):
            pt = Vector((math.cos(ang) * r_in, math.sin(ang) * r_in, z_val))
            loc, _, _, dist = gown_bvh.find_nearest(pt)
            if dist is None or dist >= 0.022 or r_in <= 0.068:
                break
            r_in = max(0.068, r_in - 0.008)
        smooth_rs.append(r_in)
    lining_rings.append((z_val, smooth_rs))

# 3. Clean faint purple smudge on right palm in basecolor texture (Image_0)
mat = gown_obj.data.materials[0]
mat.use_backface_culling = False

base_img = None
for n in mat.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED' and n.inputs['Base Color'].is_linked:
        src = n.inputs['Base Color'].links[0].from_node
        if src.type == 'TEX_IMAGE':
            base_img = src.image

uv_layer = bm.loops.layers.uv.active
w_img, h_img = base_img.size
pixels = list(base_img.pixels)

def get_px(ix, iy):
    idx = (iy * w_img + ix) * 4
    return pixels[idx], pixels[idx + 1], pixels[idx + 2]

skin_samples = []
for f in bm.faces:
    c = f.calc_center_median()
    if c.x > 0.54 and c.z > 1.20 and f.normal.z < -0.25:
        for l in f.loops:
            u, v = l[uv_layer].uv
            r, g, b = get_px(max(0, min(w_img - 1, int(u * w_img))), max(0, min(h_img - 1, int(v * h_img))))
            if r > 0.55 and r > b + 0.05 and g > 0.45:
                skin_samples.append((r, g, b))

if skin_samples:
    skin_samples.sort(key=lambda c: c[0])
    skin_r, skin_g, skin_b = skin_samples[len(skin_samples) // 2]
else:
    skin_r, skin_g, skin_b = 0.84, 0.72, 0.65

def point_in_tri(px_u, py_v, a, b, c):
    v0x, v0y = c[0] - a[0], c[1] - a[1]
    v1x, v1y = b[0] - a[0], b[1] - a[1]
    v2x, v2y = px_u - a[0], py_v - a[1]
    dot00 = v0x * v0x + v0y * v0y
    dot01 = v0x * v1x + v0y * v1y
    dot02 = v0x * v2x + v0y * v2y
    dot11 = v1x * v1x + v1y * v1y
    dot12 = v1x * v2x + v1y * v2y
    denom = dot00 * dot11 - dot01 * dot01
    if abs(denom) < 1e-12:
        return False
    inv = 1.0 / denom
    u = (dot11 * dot02 - dot01 * dot12) * inv
    v = (dot00 * dot12 - dot01 * dot02) * inv
    return u >= -0.05 and v >= -0.05 and (u + v) <= 1.05

palm_px_fixed = 0
for f in bm.faces:
    c = f.calc_center_median()
    if not (c.x < -0.50 and c.z > 1.18 and f.normal.z < -0.15):
        continue
    uvs = [(l[uv_layer].uv.x * w_img, l[uv_layer].uv.y * h_img) for l in f.loops]
    if len(uvs) != 3:
        continue
    min_x = max(0, int(math.floor(min(p[0] for p in uvs))) - 1)
    max_x = min(w_img - 1, int(math.ceil(max(p[0] for p in uvs))) + 1)
    min_y = max(0, int(math.floor(min(p[1] for p in uvs))) - 1)
    max_y = min(h_img - 1, int(math.ceil(max(p[1] for p in uvs))) + 1)
    for iy in range(min_y, max_y + 1):
        for ix in range(min_x, max_x + 1):
            if not point_in_tri(ix + 0.5, iy + 0.5, uvs[0], uvs[1], uvs[2]):
                continue
            idx = (iy * w_img + ix) * 4
            r, g, b = pixels[idx], pixels[idx + 1], pixels[idx + 2]
            purp_excess = max(0.0, (b - g * 0.90) * 2.5) + max(0.0, (0.09 - (r - b)) * 3.0)
            if purp_excess > 0.02:
                blend = min(1.0, purp_excess * 2.2)
                lum_ratio = max(0.86, min(1.04, (0.5 * r + 0.5 * g) / max(0.01, 0.5 * skin_r + 0.5 * skin_g)))
                pixels[idx] = r * (1.0 - blend) + min(1.0, skin_r * lum_ratio) * blend
                pixels[idx + 1] = g * (1.0 - blend) + min(1.0, skin_g * lum_ratio) * blend
                pixels[idx + 2] = b * (1.0 - blend) + min(1.0, skin_b * lum_ratio) * blend
                palm_px_fixed += 1

if palm_px_fixed > 0:
    base_img.pixels = pixels
    base_img.pack()

bm.to_mesh(gown_obj.data)
bm.free()
gown_obj.data.update()

def make_pbr_mat(name, color, roughness=0.5, metallic=0.0, double_sided=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = not double_sided
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m

# 4. Inner lavender satin petticoat lining strictly inside outer skirt
def build_lining():
    bm_l = bmesh.new()
    rings = []
    for ri, (z_val, rs) in enumerate(lining_rings):
        ring_verts = []
        for i in range(N_AZ):
            ang = 2.0 * math.pi * i / N_AZ
            r = rs[i]
            ring_verts.append(bm_l.verts.new((math.cos(ang) * r, math.sin(ang) * r, z_val)))
        rings.append(ring_verts)

    for ri in range(len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for i in range(N_AZ):
            ni = (i + 1) % N_AZ
            bm_l.faces.new((r0[i], r1[i], r1[ni], r0[ni]))

    top_center = bm_l.verts.new((0.0, 0.0, lining_rings[-1][0] + 0.015))
    top_ring = rings[-1]
    for i in range(N_AZ):
        ni = (i + 1) % N_AZ
        bm_l.faces.new((top_ring[i], top_center, top_ring[ni]))

    uv = bm_l.loops.layers.uv.new("UVMap")
    for f in bm_l.faces:
        for l in f.loops:
            p = l.vert.co
            l[uv].uv = ((math.atan2(p.y, p.x) + math.pi) / (2.0 * math.pi), p.z)
        f.smooth = True

    bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
    for f in bm_l.faces:
        c = f.calc_center_median()
        if c.z < 0.96 and (f.normal.x * c.x + f.normal.y * c.y) > 0:
            f.normal_flip()
        elif c.z >= 0.96 and f.normal.z > 0:
            f.normal_flip()

    me = bpy.data.meshes.new("Female_Skirt_Lining")
    bm_l.to_mesh(me)
    bm_l.free()
    obj = bpy.data.objects.new("Female_Skirt_Lining", me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(make_pbr_mat("Mat_Skirt_Lining", (0.48, 0.41, 0.62), roughness=0.52, metallic=0.04, double_sided=True))
    return obj

# 5. Anatomical female legs + arched feet
def build_legs():
    bm_leg = bmesh.new()
    stations = [
        (0.068, 0.000, -0.025, 0.027, 0.046),
        (0.115, 0.000,  0.008, 0.029, 0.035),
        (0.155, 0.000,  0.012, 0.028, 0.032),
        (0.240, 0.001,  0.015, 0.037, 0.041),
        (0.350, 0.003,  0.018, 0.049, 0.053),
        (0.455, 0.002,  0.008, 0.047, 0.049),
        (0.510, 0.001,  0.002, 0.050, 0.052),
        (0.610, 0.004,  0.004, 0.062, 0.064),
        (0.740, 0.007,  0.006, 0.072, 0.075),
        (0.860, 0.004,  0.008, 0.076, 0.078),
        (0.935, 0.000,  0.006, 0.070, 0.072),
    ]
    n_seg = 24
    for side in (-1.0, 1.0):
        base_x = side * 0.080
        rings = []
        for z, dx, dy, rx, ry in stations:
            rv = []
            for i in range(n_seg):
                a = 2.0 * math.pi * i / n_seg
                lx = math.cos(a) * rx
                ly = math.sin(a) * ry
                if 0.22 <= z <= 0.44 and math.sin(a) > 0:
                    ly *= 1.12
                rv.append(bm_leg.verts.new((base_x + side * dx + lx, dy + ly, z)))
            rings.append(rv)
        for ri in range(len(rings) - 1):
            r0, r1 = rings[ri], rings[ri + 1]
            for i in range(n_seg):
                ni = (i + 1) % n_seg
                bm_leg.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
        bot_c = bm_leg.verts.new((base_x, -0.025, 0.055))
        top_c = bm_leg.verts.new((base_x, 0.006, 0.945))
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            bm_leg.faces.new((rings[0][ni], rings[0][i], bot_c))
            bm_leg.faces.new((rings[-1][i], rings[-1][ni], top_c))

    uv = bm_leg.loops.layers.uv.new("UVMap")
    for f in bm_leg.faces:
        for l in f.loops:
            p = l.vert.co
            l[uv].uv = ((math.atan2(p.y, p.x) + math.pi) / (2.0 * math.pi), p.z)
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm_leg, faces=bm_leg.faces)

    me = bpy.data.meshes.new("Female_Legs")
    bm_leg.to_mesh(me)
    bm_leg.free()
    obj = bpy.data.objects.new("Female_Legs", me)
    scene.collection.objects.link(obj)
    # Slightly warmer/deeper linear value matching AgX skin render
    obj.data.materials.append(make_pbr_mat("Mat_Female_Leg_Skin", (skin_r * 0.85, skin_g * 0.82, skin_b * 0.80), roughness=0.52, metallic=0.0))
    return obj

# 6. Bảng 5 silver-lilac pointed-toe stiletto pumps + crystal toe brooches (Z = 0.000 m)
def build_shoes():
    mat_pump = make_pbr_mat("Mat_SilverLilac_Pump", (0.62, 0.58, 0.72), roughness=0.28, metallic=0.42, double_sided=True)
    mat_sole = make_pbr_mat("Mat_Pump_Outsole", (0.52, 0.44, 0.39), roughness=0.62, metallic=0.0)
    mat_gem = make_pbr_mat("Mat_Pump_Crystal", (0.90, 0.93, 0.98), roughness=0.10, metallic=0.88)

    bm_s = bmesh.new()
    shoe_slices = [
        ( 0.068, 0.068, 0.120, 0.022),
        ( 0.045, 0.064, 0.124, 0.029),
        ( 0.015, 0.052, 0.095, 0.027),
        (-0.025, 0.028, 0.062, 0.026),
        (-0.070, 0.008, 0.056, 0.037),
        (-0.115, 0.006, 0.046, 0.035),
        (-0.150, 0.007, 0.030, 0.021),
        (-0.175, 0.010, 0.019, 0.006),
    ]

    for side in (-1.0, 1.0):
        base_x = side * 0.080
        n_ring = 16
        rings = []
        for y, zb, zt, hw in shoe_slices:
            rv = []
            zc = 0.5 * (zb + zt)
            hz = 0.5 * (zt - zb)
            for i in range(n_ring):
                a = 2.0 * math.pi * i / n_ring
                lx = math.cos(a) * hw
                lz = math.sin(a) * hz * (0.85 if math.sin(a) < 0 else 1.0)
                rv.append(bm_s.verts.new((base_x + lx, y, zc + lz)))
            rings.append(rv)

        for ri in range(len(rings) - 1):
            r0, r1 = rings[ri], rings[ri + 1]
            for i in range(n_ring):
                ni = (i + 1) % n_ring
                f = bm_s.faces.new((r0[i], r1[i], r1[ni], r0[ni]))
                f.material_index = 1 if (i >= n_ring // 2 + 2 and i <= n_ring - 3) else 0

        tip_v = bm_s.verts.new((base_x, -0.180, 0.014))
        back_v = bm_s.verts.new((base_x, 0.072, 0.094))
        for i in range(n_ring):
            ni = (i + 1) % n_ring
            f1 = bm_s.faces.new((rings[-1][i], tip_v, rings[-1][ni]))
            f1.material_index = 0
            f2 = bm_s.faces.new((rings[0][ni], back_v, rings[0][i]))
            f2.material_index = 0

        heel_rings = []
        for z, r_h in [(0.000, 0.0065), (0.012, 0.0072), (0.045, 0.0095), (0.072, 0.0145)]:
            rv = []
            for i in range(12):
                a = 2.0 * math.pi * i / 12
                rv.append(bm_s.verts.new((base_x + math.cos(a) * r_h, 0.050 + math.sin(a) * r_h, z)))
            heel_rings.append(rv)
        for ri in range(len(heel_rings) - 1):
            r0, r1 = heel_rings[ri], heel_rings[ri + 1]
            for i in range(12):
                ni = (i + 1) % 12
                f = bm_s.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
                f.material_index = 1 if ri == 0 else 0
        heel_bot = bm_s.verts.new((base_x, 0.050, 0.000))
        for i in range(12):
            ni = (i + 1) % 12
            f = bm_s.faces.new((heel_rings[0][ni], heel_rings[0][i], heel_bot))
            f.material_index = 1

        for dx, dy, dz, rad in [
            (0.0, -0.105, 0.051, 0.0085),
            (-0.012, -0.102, 0.049, 0.0055),
            ( 0.012, -0.102, 0.049, 0.0055),
            (0.0, -0.118, 0.044, 0.0055),
            (-0.008, -0.114, 0.046, 0.0045),
            ( 0.008, -0.114, 0.046, 0.0045),
        ]:
            ret = bmesh.ops.create_icosphere(bm_s, subdivisions=1, radius=rad)
            for v in ret['verts']:
                v.co.z *= 0.55
                v.co += Vector((base_x + dx, dy, dz))
            for v in ret['verts']:
                for f in v.link_faces:
                    f.material_index = 2

    uv = bm_s.loops.layers.uv.new("UVMap")
    for f in bm_s.faces:
        for l in f.loops:
            p = l.vert.co
            l[uv].uv = (p.x * 4.0 + 0.5, p.y * 4.0 + 0.5)
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)

    me = bpy.data.meshes.new("Female_Shoes")
    bm_s.to_mesh(me)
    bm_s.free()
    obj = bpy.data.objects.new("Female_Shoes", me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat_pump)
    obj.data.materials.append(mat_sole)
    obj.data.materials.append(mat_gem)
    return obj

lining_obj = build_lining()
legs_obj = build_legs()
shoes_obj = build_shoes()

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

for o in scene.objects:
    o.select_set(o.type == 'MESH')
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format='GLB',
    use_selection=True,
    export_apply=True,
    export_tangents=True,
    export_materials='EXPORT',
    export_animations=False,
)

# 7. Render balanced verification views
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
scene.render.resolution_x = 640
scene.render.resolution_y = 640

world = bpy.data.worlds.new("ReviewWorld")
scene.world = world
if hasattr(world, "use_nodes"):
    world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.36, 0.36, 0.38, 1.0)
    bg.inputs[1].default_value = 0.65

def add_light(name, loc, target, energy, size=2.2):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - lo.location).to_track_quat('-Z', 'Y').to_euler()

add_light("Key", (2.5, -3.0, 2.2), (0, 0, 0.85), 130, 2.4)
add_light("Fill", (-2.6, -2.0, 1.2), (0, 0, 0.85), 65, 2.6)
add_light("UnderFill", (0.0, -0.4, -1.6), (0, 0, 0.30), 65, 2.2)
add_light("Rim", (0.0, 3.0, 2.0), (0, 0, 0.85), 85, 2.2)

cd = bpy.data.cameras.new("Cam")
co = bpy.data.objects.new("Cam", cd)
scene.collection.objects.link(co)
scene.camera = co

def snap(fname, loc, target, lens=50.0):
    cd.lens = lens
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - co.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(REVIEW_DIR, fname)
    bpy.ops.render.render(write_still=True)

snap("bottom_up.png", (0.0, -0.18, -1.35), (0.0, 0.0, 0.25), lens=42.0)
snap("low_front.png", (0.35, -1.15, 0.14), (0.0, 0.0, 0.18), lens=50.0)
snap("low_back.png", (-0.32, 1.15, 0.14), (0.0, 0.0, 0.18), lens=50.0)
snap("palm_closeup.png", (-0.64, -0.02, 1.00), (-0.64, 0.0, 1.32), lens=65.0)
snap("front_full.png", (0.0, -3.45, 0.88), (0.0, 0.0, 0.85), lens=55.0)
snap("back_full.png", (0.0, 3.45, 0.88), (0.0, 0.0, 0.85), lens=55.0)

summary = {
    "target_height_m": TARGET_HEIGHT,
    "deleted_cap_faces": deleted_cap_faces,
    "bottom_debris_deleted": len(bottom_debris),
    "palm_pixels_cleaned": palm_px_fixed,
    "sampled_skin_rgb": [round(skin_r, 3), round(skin_g, 3), round(skin_b, 3)],
    "objects": [o.name for o in scene.objects if o.type == 'MESH'],
    "output_glb": OUT_GLB,
    "output_glb_bytes": os.path.getsize(OUT_GLB),
}
with open(os.path.join(REVIEW_DIR, "fix-summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)
print("FIX_SUMMARY:", json.dumps(summary, indent=2))
