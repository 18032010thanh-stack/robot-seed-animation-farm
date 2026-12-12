"""Read two actual saved scenes at the measured R11 L outside-ROI defect.
No render, scene save or mutation of any input .blend is performed.
"""
from pathlib import Path
import json,hashlib,math
import bpy
R=Path(__file__).resolve().parents[2]
OUT=R/'outputs/compare-r11l-fx'
REGION=(826.,468.,840.,511.)
POINTS=((832.5,504.5),(833.5,504.5),(834.5,507.5),(828.5,473.5))
FILES={
 'K':R/'outputs/source-snapshots/wide-r11-integrated-a/outputs/native-b1947dd45b1cce46/F008093.blend',
 'L':R/'outputs/source-snapshots/wide-r11l-fx/outputs/native-bfbfc44046f0c1d8/F008093.blend'}
sha=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def num(v):
 if isinstance(v,(str,bool,int,float)):return v
 try:return [float(x) for x in v]
 except (TypeError,ValueError):return str(v)
def material(m):
 nodes=[]
 for n in sorted(m.node_tree.nodes,key=lambda n:n.name):
  d={'type':n.bl_idname,'name':n.name,'inputs':[(i.name,num(i.default_value)) for i in n.inputs if hasattr(i,'default_value')]}
  if hasattr(n,'operation'):d['operation']=n.operation
  if hasattr(n,'uv_map'):d['uv_map']=n.uv_map
  if hasattr(n,'color_ramp'):d['ramp']=[(e.position,list(e.color)) for e in n.color_ramp.elements]
  nodes.append(d)
 return {'nodes':nodes,'links':sorted((x.from_node.name,x.from_socket.name,x.to_node.name,x.to_socket.name) for x in m.node_tree.links)}
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def weights(p,tri):
 a,b,c=tri;den=cross(a,b,c)
 if abs(den)<1e-12:return None
 w=(cross(p,b,c)/den,cross(a,p,c)/den,cross(a,b,p)/den)
 return w if min(w)>1e-8 else None
def intersection(a,b):
 p=list(a);b=list(b)
 if cross(*b)<0:b.reverse()
 for u,v in zip(b,b[1:]+b[:1]):
  result=[]
  if not p:break
  for aa,bb in zip(p,p[1:]+p[:1]):
   da,db=cross(u,v,aa),cross(u,v,bb)
   ia,ib=da>=-1e-10,db>=-1e-10
   if ia:result.append(aa)
   if ia!=ib:
    t=da/(da-db);result.append((aa[0]+(bb[0]-aa[0])*t,aa[1]+(bb[1]-aa[1])*t))
  p=result
 if len(p)<3:return 0.
 return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))*.5
report={'status':'SAVED_BLEND_GEOMETRY_UV_MATERIAL_INSPECTION_ONLY','frame':8093,'region_original_pixels':REGION,'query_pixel_centres':POINTS,'scenes':{}}
for tag,path in FILES.items():
 bpy.ops.wm.open_mainfile(filepath=str(path))
 s=bpy.context.scene;cam=s.camera
 assert s.render.resolution_x==1920 and s.render.resolution_y==1080
 assert abs(cam.location.x-480)<1e-9 and abs(cam.location.y+270)<1e-9
 assert abs(cam.data.ortho_scale-960)<1e-9 and max(abs(x) for x in cam.rotation_euler)<1e-9
 objects=[];point_hits={str(p):[] for p in POINTS};island_summaries={};graphs={}
 for obj in s.objects:
  if obj.type!='MESH' or obj.hide_render:continue
  mesh=obj.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active
  world=[obj.matrix_world@v.co for v in mesh.vertices]
  px=[(v.x*2.,-v.y*2.) for v in world]
  if max(x for x,y in px)<REGION[0] or min(x for x,y in px)>REGION[2] or max(y for x,y in px)<REGION[1] or min(y for x,y in px)>REGION[3]:continue
  ids=obj.get('particle_parent_fragment_ids','').split(',') if obj.get('particle_parent_fragment_ids') else []
  near=[];touched=set()
  for t in mesh.loop_triangles:
   xy=[px[i] for i in t.vertices]
   if max(x for x,y in xy)<REGION[0] or min(x for x,y in xy)>REGION[2] or max(y for x,y in xy)<REGION[1] or min(y for x,y in xy)>REGION[3]:continue
   z=[world[i].z for i in t.vertices]
   uvv=[list(uv.data[i].uv) for i in t.loops] if uv else []
   ident=ids[t.polygon_index//6] if ids else None
   mat=mesh.materials[t.material_index];mg=material(mat);mh=sha(mg);graphs[mh]=mg
   item={'polygon':t.polygon_index,'island':ident,'xy_pixels':xy,'z_world':z,'uv':uvv,'material':mat.name,'material_graph_sha256':mh}
   near.append(item)
   if ident:touched.add(ident)
   for p in POINTS:
    ws=weights(p,xy)
    if ws:
     ph={k:item[k] for k in ('polygon','island','z_world','material_graph_sha256')}
     ph.update({'object':obj.name,'canvas_order':obj.get('canvas_order'),'weights':ws,'uv_at_pixel':list(sum(ws[j]*uvv[j][i] for j in range(3)) for i in range(2)) if uvv else None})
     point_hits[str(p)].append(ph)
  if not near:continue
  overlap=[]
  for i,a in enumerate(near):
   for b in near[i+1:]:
    if abs(a['z_world'][0]-b['z_world'][0])>1e-7:continue
    if a['island'] is not None and a['island']==b['island']:continue
    area=intersection(a['xy_pixels'],b['xy_pixels'])
    if area>1e-6:overlap.append({'polygons':[a['polygon'],b['polygon']],'islands':[a['island'],b['island']],'overlap_area_pixels2':area,'equal_Z':a['z_world'][0]})
  objects.append({'object':obj.name,'canvas_order':obj.get('canvas_order'),'world_z_location':obj.location.z,'polygon_count':len(mesh.polygons),'vertex_count':len(mesh.vertices),'particle_batch':bool(ids),'island_count':len(ids),'touched_particle_ids':sorted(touched),'near_triangles':near,'coplanar_positive_area_triangle_overlaps':overlap})
  for ident in touched:
   index=ids.index(ident);pieces=[]
   for t in mesh.loop_triangles:
    if t.polygon_index//6!=index:continue
    pieces.append({'xy_pixels':[px[i] for i in t.vertices],'uv':[list(uv.data[i].uv) for i in t.loops]})
   island_summaries[ident]={'object':obj.name,'canvas_order':obj.get('canvas_order'),'world_z':obj.location.z,'XY_topology_UV_sha256':sha(pieces),'material_graph_sha256':near[0]['material_graph_sha256'],'pieces':pieces}
 for hits in point_hits.values():hits.sort(key=lambda h:h['z_world'][0],reverse=True)
 report['scenes'][tag]={'blend':str(path.relative_to(R)),'blend_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'objects':objects,'point_hits':point_hits,'island_summaries':island_summaries,'material_graphs':graphs}
K,L=report['scenes']['K'],report['scenes']['L']
report['island_K_L_comparison']=[]
for ident in sorted(set(K['island_summaries'])|set(L['island_summaries'])):
 a=K['island_summaries'].get(ident);b=L['island_summaries'].get(ident)
 report['island_K_L_comparison'].append({'identity':ident,'present_both':a is not None and b is not None,'XY_topology_UV_equal':a and b and a['XY_topology_UV_sha256']==b['XY_topology_UV_sha256'],'material_graph_equal':a and b and a['material_graph_sha256']==b['material_graph_sha256'],'K_order_Z':[a['canvas_order'],a['world_z']] if a else None,'L_order_Z':[b['canvas_order'],b['world_z']] if b else None})
out=OUT/'PLUME_SAVED_BLEND_INSPECTION_F008093.json';out.write_text(json.dumps(report,indent=2)+'\n')
brief={'path':str(out.relative_to(R)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'comparison':report['island_K_L_comparison'],'scenes':{}}
for tag,v in report['scenes'].items():
 brief['scenes'][tag]={'objects':[{'name':o['object'],'order':o['canvas_order'],'z':o['world_z_location'],'particle':o['particle_batch'],'ids':o['touched_particle_ids'],'neartri':len(o['near_triangles']),'overlap':o['coplanar_positive_area_triangle_overlaps']} for o in v['objects']],'point_hits':v['point_hits']}
print('INSPECTION '+json.dumps(brief))
