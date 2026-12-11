"""Compose the measured Vietnamese story cards and TTS over original 3D frames."""
from __future__ import annotations
import argparse, hashlib, json, math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
BOLD=Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
WIDTH,HEIGHT=1080,1920

def wrapped(text,font,width):
    probe=ImageDraw.Draw(Image.new('RGB',(4,4)))
    lines=[];current=''
    for word in text.split():
        candidate=(current+' '+word).strip()
        if current and probe.textlength(candidate,font=font)>width:
            lines.append(current);current=word
        else:current=candidate
    if current:lines.append(current)
    return lines

def font(n,bold=False):return ImageFont.truetype(str(BOLD if bold else FONT),n)

def make_card(data,index,dst):
    im=Image.new('RGBA',(WIDTH,HEIGHT),(0,0,0,0));layer=Image.new('RGBA',im.size)
    draw=ImageDraw.Draw(layer)
    segments=data['segments'];last=segments[index]['kind']=='punchline'
    meta={'index':index,'last':last,'canvas':[WIDTH,HEIGHT]}
    if not last:
        x,y,w=92,205,896;f=font(34);lh=46
        all_lines=[wrapped(s['text'],f,w-68) for s in segments[:index+1]]
        h=104+sum(len(lines)*lh for lines in all_lines)+20*max(0,index)+28
        if y+h>1435:raise ValueError(f'Card overflows safe region: {y+h}')
        draw.rounded_rectangle((x,y,x+w,y+h),radius=18,fill=(255,254,250,255),outline=(230,225,215,255),width=2)
        draw.ellipse((x+28,y+25,x+73,y+70),fill=(222,144,58,255))
        draw.text((x+40,y+29),'C',font=font(27,True),fill=(255,255,255,255))
        draw.text((x+88,y+22),'Chuyện nhà mình',font=font(27,True),fill=(37,41,44,255))
        draw.text((x+88,y+57),'Một chuyện nhớ đời',font=font(21),fill=(120,122,124,255))
        draw.text((x+w-52,y+31),'···',font=font(25,True),fill=(140,140,140,255))
        cy=y+104
        for j,lines in enumerate(all_lines):
            if j==index:
                draw.rounded_rectangle((x+17,cy+6,x+22,cy+len(lines)*lh-6),radius=2,fill=(225,143,54,255))
            for line in lines:
                draw.text((x+34,cy),line,font=f,fill=(27,30,33,255));cy+=lh
            if j<index:cy+=20
        meta.update(card_box=[x,y,x+w,y+h],font_px=34,line_height=lh,line_count=sum(map(len,all_lines)),text_ids=[s['id'] for s in segments[:index+1]])
        # A compact neutral masthead; no copied social account, logo or counts.
        draw.rounded_rectangle((92,112,446,163),radius=12,fill=(27,36,38,222))
        draw.text((112,122),'MỘT CHUYỆN NHỚ ĐỜI',font=font(21,True),fill=(255,249,229,255))
    else:
        x,y,w=92,680,896;f=font(43);lh=61
        lines=wrapped(segments[index]['text'],f,w-96)
        h=148+len(lines)*lh+55
        draw.rounded_rectangle((x,y,x+w,y+h),radius=22,fill=(255,254,250,255),outline=(230,225,215,255),width=2)
        draw.rounded_rectangle((x+37,y+33,x+239,y+75),radius=10,fill=(245,224,183,255))
        draw.text((x+55,y+40),'CÂU CHỐT',font=font(23,True),fill=(129,75,25,255))
        draw.text((x+48,y+100),'LÚ GÌ THÌ LÚ…',font=font(45,True),fill=(31,37,42,255))
        cy=y+183
        # The repeated lead is in the heading; keep the body as the remainder.
        body=segments[index]['text'].split(',',1)[1].strip()
        body=body[0].upper()+body[1:]
        body_lines=wrapped(body,f,w-96)
        for line in body_lines:
            draw.text((x+48,cy),line,font=f,fill=(35,39,42,255));cy+=lh
        meta.update(card_box=[x,y,x+w,y+h],font_px=43,line_height=lh,line_count=len(body_lines),text_ids=[segments[index]['id']])
    shadow=Image.new('RGBA',im.size)
    shadow.putalpha(layer.getchannel('A').point(lambda v:int(v*.24)))
    shadow=shadow.filter(ImageFilter.GaussianBlur(12))
    shifted=Image.new('RGBA',im.size);shifted.alpha_composite(shadow,(0,7))
    im=Image.alpha_composite(shifted,layer)
    im.save(dst,optimize=False)
    return meta

def make_ambience(duration,sr,path):
    rng=np.random.default_rng(120612);n=round(duration*sr)
    # Original quiet lava bed. Deliberately below the narration.
    control=rng.standard_normal(max(2,int(duration*90)+2))
    t=np.arange(n)/sr
    bed=np.interp(t,np.arange(len(control))/90,control)
    bed=bed/(np.max(np.abs(bed))+1e-9)*.005
    bed+=.0014*np.sin(2*np.pi*56*t)+.0008*np.sin(2*np.pi*83*t)
    # 34 actual route nodes. Soft impacts mark landings; no loud random effects.
    for i in range(1,34):
        a=round(duration*i/33*sr);length=min(round(.11*sr),n-a)
        if length<=0:continue
        q=np.arange(length)/sr
        kind='slime' if 7<=i<13 or 24<=i<29 else 'solid'
        if kind=='slime':
            cue=.018*np.sin(2*np.pi*(260*q-440*q*q))*np.exp(-q*39)
        else:cue=.012*(np.sin(2*np.pi*150*q)+.2*rng.standard_normal(length))*np.exp(-q*65)
        bed[a:a+length]+=cue
    fade=np.minimum(1,np.minimum(t/.25,np.maximum(0,duration-t)/.45))
    x=np.clip(bed*fade,-.95,.95)
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,sr,n,'NONE','not compressed'));w.writeframes((x*32767).astype('<i2').tobytes())

def run(cmd):return subprocess.run(cmd,check=True,capture_output=True,text=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--audio-dir',required=True);p.add_argument('--output',required=True);p.add_argument('--preview',type=float);p.add_argument('--cards-only',action='store_true')
    a=p.parse_args();adir=Path(a.audio_dir);out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    data=json.loads((adir/'audio_timing.json').read_text());fps=int(data['fps']);duration=min(a.preview,data['duration_seconds']) if a.preview else data['duration_seconds']
    overlays=out.parent/(out.stem+'_cards');overlays.mkdir(exist_ok=True)
    layout=[];entries=[]
    for i,s in enumerate(data['segments']):
        start=0 if i==0 else float(s['start']);end=float(data['segments'][i+1]['start']) if i+1<len(data['segments']) else float(data['duration_seconds'])
        img=overlays/f'card_{i:02d}.png';layout.append(make_card(data,i,img))
        entries.append((img,start,end))
    (overlays/'layout_validation.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2)+'\n')
    if a.cards_only:return
    # Explicit per-file framerate gives overlay timestamps the same 30fps grid.
    concat=overlays/'cards.ffconcat';lines=['ffconcat version 1.0']
    for img,start,end in entries:
        lines.extend([f"file '{img.resolve().as_posix()}'",f'option framerate {fps}',f'duration {end-start:.9f}'])
    lines.extend([f"file '{entries[-1][0].resolve().as_posix()}'",f'option framerate {fps}'])
    concat.write_text('\n'.join(lines)+'\n')
    ambience=overlays/'ambience.wav';make_ambience(data['duration_seconds'],48000,ambience)
    source=adir/'NEM_THU_NARRATION.wav'
    probe=json.loads(run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,nb_frames','-of','json',a.background]).stdout)
    stream=probe['streams'][0]
    if (stream['width'],stream['height'])!=(WIDTH,HEIGHT):
        # Preview may be smaller; final always requires native full resolution.
        if not a.preview:raise ValueError('Final background must be native 1080x1920')
    w,h=stream['width'],stream['height']
    filters=f'[1:v]fps={fps},scale={w}:{h},format=rgba[card];[0:v][card]overlay=0:0:format=auto:shortest=1,format=yuv420p[v];[2:a][3:a]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.841:level=0[a]'
    cmd=['ffmpeg','-hide_banner','-y','-threads','2','-i',a.background,'-safe','0','-f','concat','-i',str(concat),'-i',str(source),'-i',str(ambience),'-filter_complex_threads','1','-filter_complex',filters,'-map','[v]','-map','[a]','-t',f'{duration:.9f}','-r',str(fps),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(out)]
    run(cmd)
    summary=json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(out)]).stdout)
    run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'])
    receipt={'stage':'preview' if a.preview else 'final','duration_requested':duration,'fps':fps,'background_native_dimensions':[w,h],'final_dimensions':[w,h],'source_audio_reused':False,'source_file_sha256':hashlib.sha256(Path(a.background).read_bytes()).hexdigest(),'narration_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'output_bytes':out.stat().st_size,'decoded_without_error':True,'ffprobe':summary,'layout':layout,'sound_design':'Original quiet procedural lava bed and landing taps; no external music or source audio.'}
    (out.parent/(out.stem+'_receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'output':str(out),'duration':duration,'bytes':out.stat().st_size,'sha256':receipt['output_sha256']}),flush=True)

if __name__=='__main__':main()
