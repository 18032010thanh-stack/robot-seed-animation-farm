"""Build a trace-derived, editable native colour-region face asset."""
import json
from pathlib import Path
import bpy

def replace_face(art,head,mouth):
    asset=json.loads((Path(__file__).with_name('face_72.json')).read_text())
    descendants=[]
    def visit(obj):
        for child in list(obj.children):descendants.append(child);visit(child)
    visit(head)
    for obj in reversed(descendants):bpy.data.objects.remove(obj,do_unlink=True)
    mouth=art.empty('Native talking mouth');mouth.parent=head
    # Mask backing fills any narrow simplify/antialias gaps and the mouth hole
    # under the moving teeth/outline group. It is native polygon geometry.
    art.path('Traced face backing',[(x+9,y) for x,y in asset['outer']],4.98,'#ae745f',smooth=False,parent=head)
    art.path('Traced mouth beard backing',[(x+9,y) for x,y in asset['mouth_mask']],5.01,'#692b26',smooth=False,parent=head)
    for i,r in enumerate(asset['groups']):
        cu=bpy.data.meshes.new(f'Traced colour region {i:04}')
        cu.from_pydata([(x+9,540-y,0) for x,y in r['vertices']],[],r['triangles']);cu.update()
        obj=bpy.data.objects.new(cu.name,cu);bpy.context.collection.objects.link(obj)
        obj.parent=mouth if r['part']=='mouth' else head;obj.location.z=52.5 if r['part']=='mouth' else 52
        cu.materials.append(art.material(r['colour']))
        obj['asset_method']='Vector contour traced from permitted source72';obj['source_region_count']=r['region_count']
    head['asset_method']=asset['method'];head['native_vector_regions']=asset['native_region_count']
    return mouth
