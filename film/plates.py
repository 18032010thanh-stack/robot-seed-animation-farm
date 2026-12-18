from pathlib import Path
src=Path('tools/money_board.py').read_text()
exec(src[:src.index('if shot in (1,2,5)')])
s.render.resolution_percentage=100
s.cycles.samples=14;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
s.render.resolution_x=864;s.render.resolution_y=1536
def render(name):
 s.render.filepath=path+name+'.png';B.ops.render.render(write_still=True)
render('tower')
for obj in list(s.objects):
 if obj.type not in ['CAMERA','LIGHT']:obj.hide_render=True
s.render.resolution_x=1080;s.render.resolution_y=1920
s.cycles.samples=30
for i in [-1,1]:dock(i,1.57,True);dock(i,-3.41,False)
exec(src[src.index('def limb'):src.index('if shot==1:')])
suitcase(-1,3.2)
exec(src[src.index(' x=.48\n'):src.index(' cash(x,4.157)')].replace('\n ','\n').strip())
exec(src[src.index(' for i in range(-2,3):\n  X='):src.index(' stick((.293')].replace('range(-2,3)','range(1)').replace('X=i*1.25-.016;Z=-3.35-.18*abs(i)','X=0;Z=-3.35').split('  box(X,-.74')[0].replace('\n ','\n').strip())
ball(1,0,-1,.202,white)
x=1.6;z=4.6
exec(src[src.index(' cut(x-.29,.05'):src.index('  for k,a in enumerate')].replace('\n ','\n').strip())
exec(src[src.index("s.use_nodes=True;"):src.index('title=[')])
render('atlas')
