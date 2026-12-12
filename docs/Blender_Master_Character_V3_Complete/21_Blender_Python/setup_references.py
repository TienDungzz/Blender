"""Optional Blender reference setup. Run in a copy of your scene."""
from pathlib import Path
import math
import bpy
from mathutils import Vector
PROJECT_ROOT = None  # e.g. r"D:\Blender_Master_Character_V3_Complete"
def root_path():
    if PROJECT_ROOT:
        return Path(PROJECT_ROOT)
    candidates = []
    if '__file__' in globals():
        candidates.append(Path(__file__).resolve())
    candidates.extend(Path(bpy.path.abspath(t.filepath)) for t in bpy.data.texts if t.filepath and Path(t.filepath).name == 'setup_references.py')
    for p in candidates:
        if (p.parent.parent/'02_Reference_Images').is_dir():
            return p.parent.parent
    raise RuntimeError('Set PROJECT_ROOT to the extracted project folder.')
root = root_path()
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
coll = bpy.data.collections.get('V3_REFERENCES')
if coll is None:
    coll = bpy.data.collections.new('V3_REFERENCES')
if coll.name not in scene.collection.children:
    scene.collection.children.link(coll)
coll.hide_render = True
for role, folder, height, x in [('Male','02_Male',1.75,-1.5),('Female','02_Female',1.67,1.5)]:
    for view, filename, offset, normal in [
        ('Front','000_Front.png',(0,0.35,0),(0,-1,0)),
        ('Left','090_Left.png',(-0.35,0,0),(1,0,0)),
        ('Back','180_Back.png',(0,-0.35,0),(0,1,0))]:
        name = f'V3_{role}_{view}'
        if bpy.data.objects.get(name):
            continue
        path = root/'02_Reference_Images'/folder/'Body_9'/filename
        if not path.is_file():
            raise FileNotFoundError(path)
        img = bpy.data.images.load(str(path),check_existing=True)
        obj = bpy.data.objects.new(name,None)
        coll.objects.link(obj)
        obj.empty_display_type = 'IMAGE'
        obj.data = img
        obj.empty_display_size = height * 1.12  # viewing estimate, NOT calibration
        obj.location = (x+offset[0],offset[1],height/2)
        # Keep image vertical, local +Y up, local +Z toward the viewer.
        obj.rotation_euler = Vector(normal).to_track_quat('Z','Y').to_euler()
        obj.color[3] = 0.65
        obj.use_empty_image_alpha = True
        obj['reference_status'] = 'AI qualitative; manually calibrate visible landmarks'
    for label,z in [('Floor',0.0),('Barefoot_Crown',height)]:
        name=f'V3_{role}_{label}'
        if not bpy.data.objects.get(name):
            marker=bpy.data.objects.new(name,None)
            coll.objects.link(marker)
            marker.empty_display_type='PLAIN_AXES'
            marker.empty_display_size=0.1
            marker.location=(x,0,z)
print('V3 references configured. Manually align images; no model was generated.')
