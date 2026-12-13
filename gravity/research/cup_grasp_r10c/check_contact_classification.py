"""Read-only classification of flagged native contact vertices; no fitting."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from research.cup_bowl_r10.check_candidate import _geometry,_signed_distance
from research.cup_grasp_r10c.native_proof import _selected,_part,crossings
from research.cup_grasp_r10c.grasp_family import _ray_intervals
from volumetric.camera import projected_pixel
p=argparse.ArgumentParser();p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);s=bpy.context.scene;rows=[]
directions=[Vector(q).normalized() for q in ((1,.173,.231),(-1,.237,.119),(.129,1,.317),(.329,-1,.113),(.119,.271,1),(.211,.177,-1))]
for frame,side,kind in ((7962,'l','hand'),(7969,'l','hand'),(7975,'r','bowl')):
 s.frame_set(frame);bpy.context.view_layer.update()
 obj=bpy.data.objects['GravityArmHand.'+side.upper()];geo=_geometry(obj);ids=_selected(obj,geo,('hand.','finger','thumb.'))
 other_obj=(bpy.data.objects['GravityArmHand.'+('R' if side=='l' else 'L')] if kind=='hand' else bpy.data.objects['GravityGoldBowlClosedShell'])
 other=_geometry(other_obj);values=sorted((_signed_distance(other['tree'],geo['vertices'][i]),i) for i in ids)
 flagged=[]
 for distance,i in values:
  if distance>=-.001:break
  point=geo['vertices'][i]
  parities=[len(_ray_intervals(other['tree'],point+direction*1.e-6,direction,maximum=10.))%2 for direction in directions]
  flagged.append({'vertex':i,'nearest_face_signed_distance_m':distance,'inside_votes_out_of_six':sum(parities),
                  'parities':parities,'production_pixel':projected_pixel(s,s.camera,point)[:2]})
 rows.append({'frame':frame,'hand':side,'other':kind,'flagged_vertices':flagged,
              'proper_surface_crossings':crossings(_part(geo,ids),other)})
result={'status':'READ_ONLY_CLASSIFICATION_OF_EXISTING_FAILURES','rows':rows,
        'meaning':'Nearest-face normal sign is only a local proxy near concave edges. Six deterministic parity rays qualify flagged points; proper crossings remain independent surface evidence. No mesh or pose changed.','local_render_calls':0}
Path(a.output).write_text(json.dumps(result,indent=2)+'\n')
for row in rows:print('CONTACT_CLASSIFICATION',json.dumps(row),flush=True)
