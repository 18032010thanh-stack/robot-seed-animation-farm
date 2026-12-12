"""Read-only native K cap material attribution at actual insert frames; no render."""
import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAP = ROOT / 'outputs/source-snapshots/insert-r06k'
sys.path.insert(0, str(SNAP))
import bpy
import numpy as np
import build_closeup
from native_canvas import Canvas, Gradient

original_emit = Canvas._emit


def tagged_emit(self, triangles, color, matrix, clips, name):
    stack = [
        {'function': f.function, 'line': f.lineno}
        for f in inspect.stack()
        if f.filename.endswith('closeup_native.py')
    ]
    obj = original_emit(self, triangles, color, matrix, clips, name)
    if obj:
        obj['audit_stack'] = json.dumps(stack)
        obj['audit_color'] = repr(color)
        obj['audit_kind'] = name
    return obj


Canvas._emit = tagged_emit
cfg = json.loads((SNAP / 'render_config.json').read_text())
out = ROOT / 'private_reference/qa/insert_l_source_fit'
out.mkdir(parents=True, exist_ok=True)
points = [(690,110),(700,110),(710,110),(720,110),(730,110),
          (740,110),(750,110),(760,110),(770,110),(720,100),(720,120),
          (740,120),(750,130),(760,140),(780,145),(750,180)]
reports=[]
for frame in (8126,8137):
    scene,stats=build_closeup.build(frame,cfg)
    objs=[]
    for obj in scene.objects:
        if obj.type!='MESH':continue
        vertices=np.array([(v.co.x,-v.co.y) for v in obj.data.vertices])
        bb=[float(vertices[:,0].min()),float(vertices[:,1].min()),
            float(vertices[:,0].max()),float(vertices[:,1].max())]
        if bb[2]<680 or bb[0]>850 or bb[3]<90 or bb[1]>250:continue
        triangles=np.array([[vertices[i] for i in p.vertices] for p in obj.data.polygons])
        record={'name':obj.name,'order':obj.get('canvas_order'),
                'color':obj.get('audit_color'),'kind':obj.get('audit_kind'),
                'stack':json.loads(obj.get('audit_stack','[]')),'bounds':bb}
        objs.append((obj,triangles,record))
    samples=[]
    for x,y in points:
        hits=[]
        for obj,triangles,record in objs:
            if not(record['bounds'][0]<=x<=record['bounds'][2] and record['bounds'][1]<=y<=record['bounds'][3]):continue
            a=triangles[:,0];b=triangles[:,1];c=triangles[:,2];q=np.array([x,y])
            cross=lambda u,v:u[:,0]*v[:,1]-u[:,1]*v[:,0]
            ab=cross(b-a,q-a);bc=cross(c-b,q-b);ca=cross(a-c,q-c)
            inside=((ab>=-1e-5)&(bc>=-1e-5)&(ca>=-1e-5))|((ab<=1e-5)&(bc<=1e-5)&(ca<=1e-5))
            if inside.any():hits.append(record)
        hits.sort(key=lambda v:v['order'] or 0,reverse=True)
        samples.append({'design_point':[x,y],'front_to_back_geometry_hits':hits})
    reports.append({'frame':frame,'stats':stats,'samples':samples,
                    'region_objects':[r for _,_,r in objs]})
path=out/'K_CAP_MATERIAL_ATTRIBUTION.json'
path.write_text(json.dumps({'status':'geometry_attribution_not_render','reports':reports},indent=2)+'\n')
print('H_AUDIT',path)
