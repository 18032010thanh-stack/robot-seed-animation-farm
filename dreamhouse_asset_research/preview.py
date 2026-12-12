import bpy, json, pathlib, urllib.request, hashlib, math, traceback, sys
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
out=R/'out'; out.mkdir(exist_ok=True)
root=out/'assets'; root.mkdir(exist_ok=True)
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'DreamHouseAssetResearch/1.0 (+https://github.com/18032010thanh-stack/robot-seed-animation-farm)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def acquire(a):
    d=root/a['id'];d.mkdir(exist_ok=True)
    spec=a['acquire']
    if spec['type']=='glb':
        p=d/(a['id']+'.glb');p.write_bytes(get(spec['url']))
        assert p.read_bytes()[:4]==b'glTF','not GLB'
        return p
    name=spec['id']
    record=json.loads(get('https://api.polyhaven.com/files/'+name))['gltf']['1k']['gltf']
    for fn,x in [(name+'.gltf',record),*record.get('include',{}).items()]:
        p=d/fn;assert d.resolve() in p.resolve().parents
        assert x['url'].startswith('https://dl.polyhaven.org/')
        raw=get(x['url']);assert hashlib.md5(raw).hexdigest()==x['md5']
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    return d/(name+'.gltf')
def render(a,p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p),import_pack_images=True)
    bpy.context.view_layer.update()
    scene=bpy.context.scene; objs=list(scene.objects); meshes=[o for o in objs if o.type=='MESH'];assert meshes
    pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
    lo=Vector(tuple(min(v[i] for v in pts) for i in range(3))); hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
    dim=hi-lo; size=max(dim); assert size>0
    center=(lo+hi)*.5
    triangles=0
    for o in meshes:
        o.data.calc_loop_triangles();triangles+=len(o.data.loop_triangles)
    imgs=[{'name':i.name,'size':list(i.size)} for i in bpy.data.images if i.type=='IMAGE']
    # preserve original scale in packed source. Preview uses world-space camera fit, no geometry edit.
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(p.parent/(a['id']+'.blend')),compress=True)
    scene.world=bpy.data.worlds.new('Neutral studio');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.22,.22,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.5
    def aim(o,target): o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=center+Vector((1.6,-2.2,1.3))*size)
    cam=bpy.context.object;aim(cam,center);cam.data.type='ORTHO';cam.data.ortho_scale=size*1.60;cam.data.clip_end=max(100,size*20);scene.camera=cam
    for direction,power,extent in [((2,-3,4),1700,3),((-3,-1,2),1000,3),((1,3,4),1300,3)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(direction)*size)
        l=bpy.context.object;aim(l,center);l.data.energy=power*size*size;l.data.shape='DISK';l.data.size=extent*size
    scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True
    scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/(a['id']+'.png'));scene.render.film_transparent=False
    bpy.ops.render.render(write_still=True)
    return {'dimensions_m':list(dim),'triangles':triangles,'mesh_count':len(meshes),'textures':imgs,'preview':a['id']+'.png','preview_sha256':sha(out/(a['id']+'.png')),'packed_blend':str((p.parent/(a['id']+'.blend')).relative_to(out))}
manifest=json.loads((R/'ASSET_MANIFEST.json').read_text())
ids=set(sys.argv[1:]);receipt=[]
for a in manifest['assets']:
    if not a['acquire'] or a['id'] not in ids:continue
    row={'id':a['id'],'source':a['source'],'author':a['author'],'license':a['license'],'visual_gate':'NOT_PASSED'}
    try:
        p=acquire(a);row.update(status='DOWNLOADED',file=str(p.relative_to(out)),sha256=sha(p),file_bytes=p.stat().st_size)
        row.update(render(a,p));row['status']='RENDERED_PENDING_VISUAL_QA'
    except Exception as e:
        row['error']=str(e);row['status']=row.get('status','DOWNLOAD_FAILED');traceback.print_exc()
    receipt.append(row);(out/'RECEIPT.json').write_text(json.dumps(receipt,indent=2))
assert any(r['status']=='RENDERED_PENDING_VISUAL_QA' for r in receipt),'No successful renders'
