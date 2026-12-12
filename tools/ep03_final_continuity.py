"""Audit absolute-time render boundaries and final video PTS. No pose or artwork changes."""
import argparse,json,subprocess,hashlib
from pathlib import Path
from fractions import Fraction
from math import dist
from PIL import Image,ImageChops,ImageStat,ImageDraw
from src import ep03 as ep
from tools.frame_manifest import discover_frames
p=argparse.ArgumentParser();p.add_argument("--frames",type=Path,required=True);p.add_argument("--video",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
frames=discover_frames(a.frames);assert sorted(frames)==list(range(ep.N_FRAMES))
bounds=list(range(144,2304,144))+[2304] if False else list(range(144,2304,144))
# Last shard: starts 2016, second chunk 2160, end 2309.
assert bounds[-1]==2160
ref=[ep.evaluate_frame(n) for n in range(ep.N_FRAMES)]
def delta(n):
    x,y=ref[n-1],ref[n]
    if x["day"]!=y["day"]:return None
    return max(dist(q["points"][k],r["points"][k]) for q,r in zip(x["actors"],y["actors"]) for k in q["points"])
def pixels(n):
    with Image.open(frames[n]) as im:return im.convert("RGB").resize((270,480),Image.Resampling.BOX)
def mad(x,y):return sum(ImageStat.Stat(ImageChops.difference(x,y)).mean)/3
proof=Image.new("RGB",(4*216, len(bounds)*384),(15,15,16));draw=ImageDraw.Draw(proof)
records=[]
for j,n in enumerate(bounds):
    seq=list(range(n-3,n+4));ims=[pixels(k) for k in seq];changes=[mad(x,y) for x,y in zip(ims,ims[1:])]
    row={"boundary_frame":n,"time_seconds":n/60,"global_pose_delta_px":delta(n),"nearby_pose_deltas_px":[delta(k) for k in range(n-2,n+3)],"image_mad":changes[2],"nearby_image_mad":changes,"same_day":ref[n-1]["day"]==ref[n]["day"],"exact_duplicate_png":hashlib.sha256(frames[n-1].read_bytes()).digest()==hashlib.sha256(frames[n].read_bytes()).digest()}
    # Within a visible chapter, no unexpected reset of joint positions.
    if row["same_day"] and min(ref[n-1]["scene_alpha"],ref[n]["scene_alpha"])>.90:assert row["global_pose_delta_px"]<55,(n,row)
    records.append(row)
    for i,k in enumerate(range(n-2,n+2)):
        im=Image.open(frames[k]).convert("RGB").resize((216,384),Image.Resampling.LANCZOS);proof.paste(im,(i*216,j*384))
        draw.rectangle((i*216,j*384,i*216+85,j*384+20),fill=(12,12,14));draw.text((i*216+4,j*384+4),str(k),fill="white")
proof.save(a.out/"join_review.jpg",quality=88)
data=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_streams","-show_frames","-show_entries","stream=time_base,avg_frame_rate,width,height:frame=best_effort_timestamp,pkt_duration","-of","json",str(a.video)]))
s=data["streams"][0];tb=Fraction(s["time_base"]);pts=[int(f["best_effort_timestamp"]) for f in data["frames"]]
assert len(pts)==ep.N_FRAMES and Fraction(s["avg_frame_rate"])==60 and (s["width"],s["height"])==(1080,1920)
assert pts[0]==0 and all((q-p)*tb==Fraction(1,60) for p,q in zip(pts,pts[1:]))
subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(a.video),"-f","null","-"],check=True)
transition=[]
for n in range(1,ep.N_FRAMES):
    if ref[n]["day"]!=ref[n-1]["day"]:
        transition.append({"frame":n,"from":ref[n-1]["day"],"to":ref[n]["day"],"alpha_before":ref[n-1]["scene_alpha"],"alpha_after":ref[n]["scene_alpha"]})
assert [x["to"] for x in transition]==[30,365]
out={"frames":ep.N_FRAMES,"fps":60,"duration":ep.N_FRAMES/60,"constant_pts":True,"decode_pass":True,"boundary_count":len(records),"boundaries":records,"chapter_transitions":transition,"method":"Single contiguous PNG sequence encoded once. No clip concatenation, interpolation, frame rate conversion, animation clock reset, or pose modifications. Numeric and sampled visual review cannot guarantee subjective motion quality."}
(a.out/"continuity_qa.json").write_text(json.dumps(out,indent=2))
print(json.dumps({"frames":ep.N_FRAMES,"boundaries":len(records),"pts":"PASS","decode":"PASS","transitions":transition}))
