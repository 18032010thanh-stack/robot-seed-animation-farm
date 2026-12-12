from pathlib import Path
import urllib.request as ur,json,hashlib,zipfile,io,concurrent.futures as cf,re
root=Path('supply')
root.mkdir(exist_ok=True)
def get(url):
 return ur.urlopen(ur.Request(url,headers={'User-Agent':'HouseFilm asset study +https://github.com/18032010thanh-stack/robot-seed-animation-farm'}),timeout=35).read()
def read(url):
 return json.loads(get(url))
def acquire(name):
 if name in ['car-kit','city-kit-suburban','city-kit-industrial','furniture-kit']:
  page=get('https://kenney.nl/assets/'+name).decode()
  print(name,[l.strip()[:240] for l in page.splitlines() if '.zip' in l or 'download' in l.lower() or 'CC0' in l][:12])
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
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(check,['car-kit','city-kit-suburban','city-kit-industrial','furniture-kit','trashbag','old_tyre','rusted_wheel_rim_01','metal_trash_can','can_rusted','metal_toolbox','rock_07','metal_office_desk','covered_car']))
