"""Read-only I2/I3 raster audit using the authored final-hem support.

No mask is fitted to the actual delta. The support is the unchanged last
cubic, old 4-design-pixel ink width, and 3-native-pixel AA margin.
"""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageDraw
from check_character_r11_cloth_g import load,record,flatten

R=Path(__file__).resolve().parents[2]
H=R/'qa/reproposals'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
I2=load(H/'character_r11_trouser_i2.py')
F=load(H/'character_r10_ankle_f.py')
rows=[]
yy,xx=np.indices((1080,1920))
def summary(m,d):
    y,x=np.where(m)
    return {'pixels':int(m.sum()),'max_RGB_delta':int(d[m].max()) if m.any() else 0,
            'bbox_native_xyxy':[int(x.min()),int(y.min()),int(x.max())+1,int(y.max())+1] if len(x) else None}

for frame in (8058,8117):
    paths={tag:R/f'outputs/{folder}/frame_{frame:06d}.png' for tag,folder in
           [('F','local-r11-integrated'),('I2','local-r11-trouser-i2'),('I3','local-r11-trouser-i3')]}
    paths['SOURCE']=R/f'private_reference/qa/r08_motion/SOURCE_F{frame:06d}.png'
    arr={k:np.asarray(Image.open(p).convert('RGB')).astype(int) for k,p in paths.items()}
    cam=F['wide_camera'](frame);cx,cy,width,*_=cam;scale=960/width
    project=lambda q:[((480+(x-cx)*scale)*2,(270+(y-cy)*scale)*2) for x,y in flatten(q)]
    rs=record(I2,frame).records
    old=next(z for z in rs if z[0]=='path' and z[1][0][:2]==[389,275] and z[1][2:]==('090817',4.0))
    q=old[1][0];hem=[*q[3][-2:],q[4]];points=project(hem)
    mask=Image.new('L',(1920,1080));draw=ImageDraw.Draw(mask)
    stroke_width=round(4.0*scale*2)+6
    draw.line(points,fill=255,width=stroke_width,joint='curve')
    radius=2.0*scale*2+3
    for x,y in (points[0],points[-1]):draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=255)
    support=np.asarray(mask)>0
    delta=np.abs(arr['I3']-arr['I2']);changed=delta.max(axis=2)>0;outside=changed&~support
    sleeve=outside&(xx>=1090)&(xx<1150)&(yy>=570)&(yy<620)
    crack=outside&(xx>=865)&(xx<910)&(yy>=690)&(yy<760)
    other=outside&~sleeve&~crack
    r={'frame':frame,'image_sha256':{k:sha(p) for k,p in paths.items()},
       'camera':list(cam),'final_hem_path_world':hem,
       'mask_rule':'Identical final cubic; old4-designpx ink plus3-nativepx AA margin. Endpoint disks use old halfwidth+3px. Never expanded from actual delta.',
       'narrow_hem_delta':summary(changed&support,delta),
       'outside_narrow_hem':{'total':summary(outside,delta),'far_sleeve':summary(sleeve,delta),
                             'foreground_crack':summary(crack,delta),'unclassified':summary(other,delta)},
       'feet':{}}
    f_records=record(F,frame).records
    for name,foot in [('near',next(z[1][0] for z in f_records if z[0]=='path' and '24212e' in str(z[1][1]))),
                      ('far',f_records[0][1][0])]:
        foot_mask=Image.new('L',(1920,1080));ImageDraw.Draw(foot_mask).polygon(project(foot),fill=255)
        region=np.asarray(foot_mask)>0
        ch=changed&region
        item={'I2_to_I3':summary(ch,delta)}
        if name=='near':
            lower=region&(((yy/2-270)/scale+cy)>344.5)
            fd=np.abs(arr['I3']-arr['F']);item['below_world_y344_5_F_to_I3']=summary(lower&(fd.max(axis=2)>0),fd)
            item['changed_pixels_matching_F_exactly']=int((ch&np.all(arr['I3']==arr['F'],axis=2)).sum())
            item['changed_pixel_details']=[{'native_xy':[int(x),int(y)],
              'SOURCE':arr['SOURCE'][y,x].tolist(),'F':arr['F'][y,x].tolist(),
              'I2':arr['I2'][y,x].tolist(),'I3':arr['I3'][y,x].tolist()} for y,x in zip(*np.where(ch))]
        r['feet'][name]=item
    rows.append(r)

result={'schema':1,'status':'ACTUAL_TWO_KEY_LOCALIZED_RASTER_AUDIT_NOT_FINAL_PASS',
 'candidate':'qa/reproposals/character_r11_trouser_i3.py','candidate_sha256':sha(H/'character_r11_trouser_i3.py'),
 'script_sha256':sha(Path(__file__)),
 'native_source_sha256':'3f78407204c2b1d54d32d7bbbf3f434ff73617000f0689b0f8904158b7d8ff3f',
 'frames':rows,
 'limits':['Nonzero changes outside the authored hem are retained, not hidden by a wider mask.',
   'Far-sleeve/crack classification is spatial evidence. Draw-order/alpha attribution is inferred from the prior saved-blend G2 audit, not isolated by a new controlled render.',
   'Restoring old F pixels does not establish source likeness; the source low glint remains wider/brighter.']}
out=R/'qa/trouser_r11i3_pixel_support.json';data=json.dumps(result,indent=2)+'\n'
if out.exists():assert out.read_text()==data,'Frozen support differs.'
else:out.write_text(data)
print(json.dumps({'output':str(out.relative_to(R)),'sha256':sha(out),'summary':[{'frame':r['frame'],'hem':r['narrow_hem_delta'],'outside':r['outside_narrow_hem'],'feet':r['feet']} for r in rows]}))
