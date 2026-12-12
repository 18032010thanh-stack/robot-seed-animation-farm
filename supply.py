from pathlib import Path
import urllib.request as ur,json,hashlib,zipfile,io,concurrent.futures as cf,re
root=Path('supply')
root.mkdir(exist_ok=True)
def get(url):
 return ur.urlopen(ur.Request(url,headers={'User-Agent':'HouseFilm asset study +https://github.com/18032010thanh-stack/robot-seed-animation-farm'}),timeout=35).read()
def read(url):
 return json.loads(get(url))
ken={"debris-door":["packs/car-kit/debris-door.glb",19444],"race":["packs/car-kit/race.glb",179560],"sedan-sports":["packs/car-kit/sedan-sports.glb",189920],"wheel-racing":["packs/car-kit/wheel-racing.glb",41520],"building-b":["packs/city-kit-commercial/building-b.glb",117452],"building-c":["packs/city-kit-commercial/building-c.glb",113828],"building-type-b":["packs/city-kit-suburban/building-type-b.glb",158540],"building-type-e":["packs/city-kit-suburban/building-type-e.glb",157316],"beddouble":["packs/furniture-kit/beddouble.glb",23368],"chairdesk":["packs/furniture-kit/chairdesk.glb",39016],"computerkeyboard":["packs/furniture-kit/computerkeyboard.glb",3476],"computerscreen":["packs/furniture-kit/computerscreen.glb",6404],"desk":["packs/furniture-kit/desk.glb",15048]}
def acquire(name):
 if name=='car':
  raw=get("https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/e124e8d8d7330a5372bc2b4d00d39a4a9d7997ea/Models/CarConcept/GLB/CarConcept.glb")
  assert raw[:4]==b'glTF'
  # Keep only geometry. Basis Universal textures are replaced with shot-specific steel/glass radiance.
  import struct
  assert hashlib.sha256(raw).hexdigest()=='659c592e20aba7afa920db7d14ad767874741384c215ee1df23a5e1c5e1c411c'
  size=struct.unpack_from('<I',raw,12)[0]
  doc=json.loads(raw[20:20+size]);body=raw[20+size:]
  for k in ['images','textures','samplers','materials','extensions']:doc.pop(k,None)
  for k in ['extensionsRequired','extensionsUsed']:
   doc[k]=[x for x in doc.get(k,[]) if x.startswith('KHR_draco') or x=='KHR_mesh_quantization']
   if not doc[k]:doc.pop(k,None)
  for m in doc['meshes']:
   for p in m['primitives']:
    p.pop('material',None)
    p.get('extensions',{}).pop('KHR_materials_variants',None)
  hdr=json.dumps(doc).encode()
  hdr+=b' '*((-len(hdr))%4)
  (root/'car.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(hdr)+len(body),len(hdr),b'JSON')+hdr+body)
  print('SPORT',len(raw),hashlib.sha256(raw).hexdigest())
  return
 if name in ken:
  fn,size=ken[name]
  target=root/(name+'.glb')
  raw=get('https://raw.githubusercontent.com/Hidencod/tge-assets/910146fb1a9e598f9eafd3bf0fa6ef8294d5f693/'+fn)
  assert raw[:4]==b'glTF' and len(raw)==int(size)
  target.write_bytes(raw)
  print('KCC0',name,len(raw),hashlib.sha256(raw).hexdigest())
  return
 dest=root/name;dest.mkdir(exist_ok=True)
 data=read("https://api.polyhaven.com/files/"+name)['gltf']['1k']['gltf']
 for fn,item in [(name+'.gltf',data),*data.get('include',{}).items()]:
  target=dest/fn
  assert dest.resolve() in target.resolve().parents and item['url'].startswith('https://dl.polyhaven.org/')
  target.parent.mkdir(exist_ok=True,parents=True)
  raw=get(item['url'])
  assert hashlib.md5(raw).hexdigest()==item['md5']
  target.write_bytes(raw)
 print('VERIFIED',name,sum(i.stat().st_size for i in dest.rglob('*') if i.is_file()))
def check(q):
 try:acquire(q)
 except Exception as e:print('LOOKUP',q,repr(e))
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(check,['car','building-type-b','building-c','computerscreen','computerkeyboard','chairdesk','beddouble','trashbag','old_tyre','rusted_wheel_rim_01','metal_trash_can','can_rusted','metal_toolbox','rock_07','metal_office_desk','covered_car']))
