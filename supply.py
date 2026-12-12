from pathlib import Path
import urllib.request as ur,json,hashlib,zipfile,io,concurrent.futures as cf,re
root=Path('supply')
root.mkdir(exist_ok=True)
def get(url):
 return ur.urlopen(ur.Request(url,headers={'User-Agent':'HouseFilm asset study +https://github.com/18032010thanh-stack/robot-seed-animation-farm'}),timeout=35).read()
def read(url):
 return json.loads(get(url))
def check(q):
 try:
  if q=='poly':
   cat=read('https://api.polyhaven.com/assets?t=models')
   print('MODELS',sorted(k for k in cat if re.search('rock|rubble|debris|rust|garbage|cardboard|trash|barrel|bag|brick|tyre|tire|metal|scrap|pallet|chair|wheel|house|roof|building|car_|_car|garage|monitor|table|desk|concrete|cabinet',k)))
   print('FORMAT',str(read('https://api.polyhaven.com/files/metal_trash_can').get('gltf',{}).get('1k',{}))[:540])
  else:
   page=get('https://kenney.nl/assets/'+q).decode()
   urls=re.findall(r'href="(https?://[^"]+?\.zip)"',page)
   print(q,'DOWNLOAD',urls[:1])
   if urls:
    payload=get(urls[0]);z=zipfile.ZipFile(io.BytesIO(payload))
    ns=[m for m in z.namelist() if m.endswith('.glb')]
    print(q,'MESHES',len(ns),[m.split('/')[-1] for m in ns[:70]])
    print(q,'LICENSE',[m for m in z.namelist() if 'license' in m.lower()][:3])
    (root/(q+'.zip')).write_bytes(payload)
 except Exception as e:print('LOOKUP',q,str(e))
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(check,['poly','car-kit','city-kit-suburban','city-kit-industrial','furniture-kit']))
