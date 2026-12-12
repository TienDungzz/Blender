"""Read-only geometry inventory; creates a Blender text report, not QA certification."""
import bpy
import json
from pathlib import Path
scene=bpy.context.scene
report={'scene':scene.name,'unit_system':scene.unit_settings.system,'scale_length':scene.unit_settings.scale_length,'meshes':[],'armatures':[],'images':[],'limitations':'Raw mesh triangles only; no evaluated modifiers or full validation.'}
for obj in scene.objects:
    if obj.type=='MESH':
        mesh=obj.data
        mesh.calc_loop_triangles()
        keys=[k.name for k in mesh.shape_keys.key_blocks] if mesh.shape_keys else []
        report['meshes'].append({'name':obj.name,'vertices':len(mesh.vertices),'triangles_raw':len(mesh.loop_triangles),'shape_keys':keys,'material_slots':len(obj.material_slots),'dimensions_BU':list(obj.dimensions)})
    elif obj.type=='ARMATURE':
        report['armatures'].append({'name':obj.name,'bones':len(obj.data.bones),'deform_bones':sum(b.use_deform for b in obj.data.bones)})
for img in bpy.data.images:
    path=bpy.path.abspath(img.filepath) if img.filepath else ''
    packed=bool(img.packed_file)
    report['images'].append({'name':img.name,'source':img.source,'path':path,'packed':packed,'external_file_exists':Path(path).is_file() if path and img.source=='FILE' else None})
report['raw_triangle_total']=sum(m['triangles_raw'] for m in report['meshes'])
content=json.dumps(report,indent=2,ensure_ascii=False)
text=bpy.data.texts.get('V3_AUDIT_JSON') or bpy.data.texts.new('V3_AUDIT_JSON')
text.clear(); text.write(content)
print(content)
