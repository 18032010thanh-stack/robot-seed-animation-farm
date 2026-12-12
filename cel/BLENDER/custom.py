"""Keyframe adapter. Exposes new takes without editing the episode's Python."""
spec=json.loads(Path(args.config).read_text())
def custom():
 t=spec['takes'][args.shot];scene=t['set'];props=t.get('props',[])
 if scene in ('court','avenue'):cityset(scene,t.get('seed',19))
 elif scene=='lab':
  import lab
  part('Lab',art('Lab',lab.chamber,t.get('seed',3),blur=.65))
 elif scene=='terrace':
  import roof
  part('Skyline',art('Skyline',roof.skyline,t.get('seed',91),blur=1.6));part('Roof',art('Roof',roof.terrace,t.get('seed',91),blur=.36));setp('Skyline',0,0,-1)
 else:raise ValueError('set')
 def val(k,default):
  return tween(F,t[k]) if k in t else default
 def step(k,default):
  return next((v for i,v in reversed(t.get(k,[])) if F>=i),default)
 x,y,s,tilt,gaze,lean,h,shoulders=val('pose',[480,191,.66,0,0,0,1,1])
 a,b,c,d=val('hands',[-82,279,80,279]);u,v,w,z=val('feet',[-45,548,51,548])
 hero(x,y,s,tilt,gaze,step('face',['calm','open']),[(a,b),(c,d)],[(u,v),(w,z)],**t['actor'],opened=step('open',[True,True]),head=h,lean=lean,spread=shoulders)
 setcam(*val('camera',[480,270,960,0]))
 for entry in props:
  import roof
  builders={'drop':roof.drop,'ring':roof.hoop,'glow':roof.sparkle,'pot':roof.planter,'pole':city.pole,'shadow':roof.shadow}
  name=entry['id'];kind=entry['kind']
  part(name,art('Prop_'+kind,builders[kind]));setp(name,*tween(F,entry['keys']))
