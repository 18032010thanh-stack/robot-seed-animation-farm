"""Native Blender atlas + exact recovered EP04 park/UI compositor.
The R02 previews used the park; unique Boxing/Squats environments remain
a subsequent creative task, not silently substituted in this recovery.
Requires original pinned Skia/font dependencies.
"""
import argparse,hashlib,json,subprocess,shutil,importlib,math
import numpy as np
from PIL import ImageFilter
from pathlib import Path
from PIL import Image
import skia
import render_ep04 as inherited
from render import smooth
from src.recovery_geometry import TOP,H
import render as original
CAPTIONS={
 '05':[(.8,3.1,540,'SAME START.'),(5.0,8.0,180,'I CAN DO IT LATER.'),(15.9,18.4,180,'MOTIVATION LEFT.'),(19.1,21.8,540,'SHOW UP AGAIN.'),(26.0,29.0,900,'NO EXCUSES.'),(36.7,39.7,900,'FIND YOUR LIMIT.'),(46.8,50,540,'WHICH ONE ARE YOU?')],
 '06':[(.55,3.3,540,'SAME START.'),(5.1,8.1,180,'I CAN DO IT LATER.'),(12.6,15.1,180,'MOTIVATION LEFT.'),(16.5,19.5,540,'SHOW UP AGAIN.'),(23.6,26.8,900,'NO EXCUSES.'),(30.5,33.7,900,'BEYOND THE LIMIT.'),(46.8,50,540,'WHICH ONE ARE YOU?')]
}
class RecoveredRenderer(inherited.Episode04):
    def __init__(self,ep,width):
        self.ep=ep;self.width=width;self.factor=width/1080
        super().__init__(1,1)
    def headers(self,c,f):
        original.Renderer.headers(self,c,f)
        self.text(c,'WILLFORGE',540,111,25,tracking=8,target_width=258,color=(184,187,192),glow=0)
        for i,label in enumerate(self.ep.SKILLS[f['day']]):
            self.text(c,label,(180,540,900)[i],527,24,tracking=2.7,max_width=310,color=(193,70,82) if i==2 else (154,158,164),glow=3)
    def captions(self,c,f):
        t=f['time']
        for start,end,x,label in CAPTIONS[self.ep.__name__[-2:]]:
            if start<=t<end:
                a=min(smooth(start,start+.18,t),1-smooth(end-.18,end,t) if end<50 else 1)
                self.text(c,label,x,680 if x==540 else 850,50 if x==540 else 34,tracking=3,max_width=820 if x==540 else 338,red_words=['YOU?','LIMIT.','EXCUSES.'],alpha=a,glow=6)
    def draw_frame(self,n,im,out):
        f=self.ep.evaluate_frame(n);t=f['time'];scale=self.factor
        surf=skia.Surface(self.width,round(1920*scale));c=surf.getCanvas();c.scale(scale,scale);c.clear(skia.ColorBLACK)
        c.saveLayerAlpha(None,round(f['scene_alpha']*255));c.save();c.translate(0,-224)
        c.drawImage(self.background(f['day']==365),0,0)
        for a in f['actors']:
            p=a['points'];cx=(p['ankle_l'][0]+p['ankle_r'][0])/2
            c.drawOval(skia.Rect.MakeLTRB(cx-42,1564,cx+42,1578),original.paint((4,5,7),.39,blur=5))
        arr=np.asarray(im);alpha=Image.fromarray(np.where(arr[:,:,:3].min(axis=2)>175,arr[:,:,3],0).astype(np.uint8))
        glow=Image.new('RGBA',im.size,(235,235,235,0));glow.putalpha(alpha.filter(ImageFilter.GaussianBlur(8*scale)).point(lambda x:round(x*.12)))
        dst=skia.Rect.MakeXYWH(0,TOP,1080,H)
        for layer in (glow,im):
            si=skia.Image.fromarray(np.asarray(layer),colorType=skia.ColorType.kRGBA_8888_ColorType,alphaType=skia.AlphaType.kUnpremul_AlphaType)
            c.drawImageRect(si,skia.Rect.MakeWH(im.width,im.height),dst,skia.SamplingOptions(skia.FilterMode.kLinear))
        for a in f['actors']:
            ph=a['phone']
            if ph['visible']:
                c.save();c.translate(*ph['center']);c.rotate(ph['angle']);w,h=ph['size'];self.asset(c,'phone',(-w/2,-h/2,w/2,h/2));c.restore()
        c.restore();self.headers(c,f);self.captions(c,f);self.weather(c,f);c.restore();self.cards(c,f)
        surf.makeImageSnapshot().save(str(out/f'{n:06d}.png'),skia.kPNG)
def main(default=None):
    p=argparse.ArgumentParser()
    p.add_argument('--episode',choices=['05','06'],default=default,required=default is None)
    p.add_argument('--frames');p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int,default=3000)
    p.add_argument('--width',type=int,choices=[540,1080],default=1080);p.add_argument('--output',type=Path,required=True);p.add_argument('--samples',type=int,default=4);p.add_argument('--save-scene',action='store_true');p.add_argument('--blender',default='blender')
    a=p.parse_args();ep=importlib.import_module('src.ep'+a.episode)
    inherited.ep04=ep;inherited.SHIFT=-224
    ns=[int(x) for x in a.frames.split(',')] if a.frames else list(range(a.start,a.end))
    assert ns and all(0<=n<3000 for n in ns) and len(set(ns))==len(ns)
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True);temp=out/'blender_layers';temp.mkdir(exist_ok=True)
    cmd=[a.blender,'-b','-t','4','--python-exit-code','1','--python','tools/recovery_blender.py','--','--episode',a.episode,'--frames',','.join(map(str,ns)),'--out',str(temp),'--samples',str(a.samples),'--width',str(a.width),'--atlas','16' if a.width==540 else '8']
    if a.save_scene:cmd.append('--save-scene')
    subprocess.run(cmd,check=True)
    receipt=json.loads((temp/'atlas.json').read_text());assert [r['frame'] for r in receipt['frames']]==ns
    renderer=RecoveredRenderer(ep,a.width);current=None;atlas=None;records=[]
    for r in receipt['frames']:
        if current!=r['atlas']:
            if atlas:atlas.close()
            current=r['atlas'];atlas=Image.open(temp/current).convert('RGBA')
        im=atlas.crop(r['box']);n=r['frame'];assert im.size==(a.width,round(H*a.width/1080))
        renderer.draw_frame(n,im,out)
        path=out/f'{n:06d}.png'
        records.append({'frame':n,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size})
    if atlas:atlas.close()
    if a.save_scene:
        name=f'EP{a.episode}_RECOVERY_ATLAS.blend';shutil.copy2(temp/name,out/name)
    del receipt['frames']
    (out/'blender_receipt.json').write_text(json.dumps(receipt,indent=2))
    (out/'render_manifest.json').write_text(json.dumps(dict(fps=60,width=a.width,height=round(1920*a.width/1080),frames=records,engine='Blender Cycles planar actors + recovered EP04 environment compositor',source_status='RECONSTRUCTION'),indent=2))
    shutil.rmtree(temp)
if __name__=='__main__':main()
