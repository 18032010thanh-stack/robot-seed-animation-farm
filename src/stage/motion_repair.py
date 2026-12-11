"""Source-observed motion repair for the wet-track shot, source [936,1009).

The frozen build_scene drawing vocabulary is reused without editing that file.
This module replaces the earlier small transform oscillation with manually
observed screen-space articulation, timed water contacts, and an accelerated
official exit.  It creates no image planes and embeds no reference media.

Source N is native Blender frame N+1.  All poses are authored at construction;
--frame selects only the render state.  A scene saved at 936 can play the range.
"""
import argparse
import importlib.util
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('frozen_stage_drawing', HERE / 'build_scene.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
W, H = 1920, 1080

# Values are hand-read from the permitted source at 3-frame intervals.  Head
# coordinates and hip Y are full-resolution pixels.  Foot soles and cuff
# centers were read on the 960x540 review and are doubled in pose().
# f, headX, headY, scale, hipY, LsoleX/Y, RsoleX/Y, LcuffX/Y, RcuffX/Y, face
# Face: 0 = open mouth / lowered open eyes; 1 = gritted teeth; 2 = closed blink.
OBSERVED = [
 (936,875,329,.78,480,426,286,445,288,405,234,464,232,0),
 (939,866,315,.80,474,424,285,445,280,406,226,463,235,1),
 (942,862,311,.80,474,425,280,446,281,409,215,463,233,0),
 (945,866,316,.81,480,426,290,443,284,406,224,465,234,0),
 (948,869,308,.82,475,426,285,445,293,403,234,464,234,1),
 (951,875,303,.83,474,427,280,444,288,402,233,465,216,1),
 (954,873,305,.84,480,423,289,444,295,402,233,466,220,0),
 (957,865,306,.85,480,423,300,445,295,401,237,466,239,1),
 (960,858,297,.88,478,420,298,445,294,400,222,466,236,1),
 (963,859,288,.90,475,421,299,444,294,400,217,467,235,0),
 (966,866,284,.92,480,423,300,442,302,398,233,469,237,1),
 (969,869,284,.94,479,424,290,444,303,398,234,467,222,1),
 (972,872,277,.98,478,419,297,443,306,394,228,468,214,0),
 (975,866,269,1.00,477,417,306,443,303,394,231,468,227,0),
 (978,852,266,1.03,475,413,307,444,303,392,223,466,233,1),
 (981,849,257,1.07,477,413,302,444,302,391,211,470,228,0),
 (984,854,259,1.10,486,418,313,440,310,389,223,470,233,0),
 (987,858,250,1.13,477,417,308,439,315,388,232,467,232,1),
 (990,862,240,1.17,476,416,300,442,316,385,225,468,210,1),
 (993,860,235,1.20,479,408,314,440,320,383,229,470,216,2),
 (996,846,234,1.23,485,408,323,441,320,379,235,468,234,1),
 (999,834,217,1.28,479,402,314,439,315,378,211,468,227,1),
 (1002,836,204,1.33,476,406,328,439,320,376,206,472,222,0),
 (1005,841,190,1.39,474,403,329,432,330,375,225,471,225,1),
 (1008,843,186,1.43,469,406,314,433,332,365,224,470,208,1),
]

COACH = [
 (936,839,366,.47,534,538),(939,807,366,.49,536,539),
 (942,770,359,.54,540,538),(945,765,353,.57,530,540),
 (948,758,346,.60,525,545),(951,748,338,.63,548,546),
 (954,740,339,.67,557,550),(957,730,329,.70,558,533),
 (960,718,321,.74,561,524),(963,706,312,.78,562,542),
 (966,692,301,.83,565,571),(969,678,280,.89,535,575),
 (972,659,271,.94,538,577),(975,637,254,1.00,575,588),
 (978,609,233,1.08,590,570),(981,578,197,1.18,597,541),
 (984,543,182,1.30,610,558),(987,499,154,1.43,628,632),
 (990,445,94,1.60,573,638),(993,373,30,1.82,559,644),
 (996,272,-17,2.12,622,681),(999,130,-105,2.44,714,683),
 (1002,-84,-197,2.80,657,602),(1005,-370,-330,3.2,668,710),
 (1008,-760,-490,3.65,715,760),
]


def args():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frame',type=int,default=975)
    p.add_argument('--output',required=True)
    p.add_argument('--blend',default='')
    p.add_argument('--resolution',default='1920x1080')
    p.add_argument('--samples',type=int,default=24)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not 936 <= a.frame <= 1008:
        p.error('The repaired shot supports source frames 936 through 1008 inclusive only.')
    return a


def curves(action):
    if hasattr(action,'fcurves'):
        return action.fcurves
    return [fc for layer in action.layers for strip in layer.strips
            for bag in strip.channelbags for fc in bag.fcurves]


def interpolation(idblock, mode='LINEAR'):
    if idblock.animation_data and idblock.animation_data.action:
        for fc in curves(idblock.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation=mode


def all_children(root):
    out=[]
    for c in root.children:
        out.append(c);out.extend(all_children(c))
    return out


def pose(row):
    f,hx,hy,s,hip,lx,ly,rx,ry,ax,ay,bx,by,face=row
    return dict(f=f,hx=hx,hy=hy,s=s,rooty=hy+342*s,hip=hip,
                left=(lx*2,ly*2),right=(rx*2,ry*2),
                leftarm=(ax*2,ay*2),rightarm=(bx*2,by*2),face=face)


POSES=[pose(row) for row in OBSERVED]


def at(f):
    if f<=POSES[0]['f']: return POSES[0]
    if f>=POSES[-1]['f']: return POSES[-1]
    for a,b in zip(POSES,POSES[1:]):
        if a['f']<=f<=b['f']:
            t=(f-a['f'])/(b['f']-a['f']);out={}
            for k,v in a.items():
                if isinstance(v,tuple):out[k]=tuple(v[i]*(1-t)+b[k][i]*t for i in range(len(v)))
                else:out[k]=v*(1-t)+b[k]*t
            return out


def local_point(p, q):
    return 866+(q[0]-p['hx'])/p['s'],613+(q[1]-p['rooty'])/p['s']


def torso_y(y,p):
    target=613+(p['hip']-p['rooty'])/p['s']
    return 333+(y-333)*(target-333)/147


def interpolate_nodes(y,nodes):
    a,b=nodes[0],nodes[1]
    if y>=nodes[-1][0]:a,b=nodes[-2],nodes[-1]
    else:
        for aa,bb in zip(nodes,nodes[1:]):
            if aa[0]<=y<=bb[0]:a,b=aa,bb;break
    t=(y-a[0])/(b[0]-a[0])
    return a[1]*(1-t)+b[1]*t,a[2]*(1-t)+b[2]*t


def leg_warp(side,rigid,x,y,p):
    center=835 if side=='left' else 887
    hipx=839 if side=='left' else 882
    sx,sy=local_point(p,p[side])
    hipy=torso_y(478,p)
    # The lifted cuff remains a rigid illustrated object. Pants and knee folds
    # deform between hip, knee and ankle, rather than shortening the whole leg.
    lifted=max(0,(max(p['left'][1],p['right'][1])-p[side][1])/p['s'])
    angle=(-.055 if side=='left' else .045)*min(1,lifted/16)
    if rigid or y>=565:
        dx=x-center;dy=y-613
        return sx+dx*math.cos(angle)-dy*math.sin(angle),sy+dx*math.sin(angle)+dy*math.cos(angle)
    ankley=sy-43
    kneey=hipy+(ankley-hipy)*.56
    kneex=hipx+(sx-hipx)*.55+(-2 if side=='left' else 2)*min(1,lifted/18)
    oldx,_=interpolate_nodes(y,[(478,hipx,478),(527,center,527),(570,center,570)])
    nx,ny=interpolate_nodes(y,[(478,hipx,hipy),(527,kneex,kneey),(570,sx,ankley)])
    return nx+(x-oldx),ny


def arm_warp(side,rigid,x,y,p):
    left=side=='leftarm'
    shoulder=(807,353) if left else (924,355)
    oldelbow=(791,405) if left else (939,400)
    cuff=(786,459) if left else (937,447)
    tx,ty=local_point(p,p[side])
    shy=torso_y(shoulder[1],p)
    ex=shoulder[0]+(-17 if left else 17)+(tx-cuff[0])*.18
    ey=shy+max(32,min(54,(ty-shy)*.65))
    if rigid:
        angle=(.11 if left else -.13)*max(0,min(1,(cuff[1]-ty)/32))
        dx=x-cuff[0];dy=y-cuff[1]
        return tx+dx*math.cos(angle)-dy*math.sin(angle),ty+dx*math.sin(angle)+dy*math.cos(angle)
    oldx,_=interpolate_nodes(y,[(shoulder[1],shoulder[0],shoulder[1]),(oldelbow[1],oldelbow[0],oldelbow[1]),(cuff[1],cuff[0],cuff[1])])
    nx,ny=interpolate_nodes(y,[(shoulder[1],shoulder[0],shy),(oldelbow[1],ex,ey),(cuff[1],tx,ty)])
    return nx+(x-oldx),ny


def morph_object(ob, warp):
    if ob.type not in {'MESH','CURVE'}:return
    basis=ob.shape_key_add(name='Basis')
    original=[tuple(v.co) for v in basis.data]
    for j,p in enumerate(POSES):
        key=ob.shape_key_add(name='Observed_source_%04d'%p['f'])
        for v,co in zip(key.data,original):
            nx,ny=warp(co[0],H-co[1],p)
            v.co=(nx,H-ny,co[2])
        if j>0:
            key.value=0;key.keyframe_insert('value',frame=POSES[j-1]['f']+1)
        key.value=1;key.keyframe_insert('value',frame=p['f']+1)
        if j<len(POSES)-1:
            key.value=0;key.keyframe_insert('value',frame=POSES[j+1]['f']+1)
        key.value=0
    interpolation(ob.data.shape_keys)


def repair_hero(root):
    root.animation_data_clear();root.location=(866,H-613,0);root.scale=(1,1,1)
    for p in POSES:
        root.location=(p['hx'],H-p['rooty'],0);root.scale=(p['s'],p['s'],1)
        root.keyframe_insert('location',frame=p['f']+1);root.keyframe_insert('scale',frame=p['f']+1)
    root['motion_authoring']='Manual head, hip, ankle and cuff observations at 3-source-frame intervals.'
    for name,side,pivot in [('Hero_left_leg','left',(839,479)),('Hero_right_leg','right',(882,478)),
                            ('Hero_left_arm','leftarm',(807,353)),('Hero_right_arm','rightarm',(924,355))]:
        group=bpy.data.objects[name];group.animation_data_clear()
        group.location=(pivot[0],H-pivot[1],0);group.rotation_euler=(0,0,0);group.scale=(1,1,1)
        for ob in all_children(group):
            if 'arm' in side:
                rigid=any(t in ob.name for t in ['wrist','cuff','fist','finger'])
                morph_object(ob,lambda x,y,p,sd=side,rg=rigid:arm_warp(sd,rg,x,y,p))
            else:
                rigid=any(t in ob.name for t in ['weight','sock'])
                morph_object(ob,lambda x,y,p,sd=side,rg=rigid:leg_warp(sd,rg,x,y,p))
    for ob in list(root.children):
        if any(ob.name.startswith(s) for s in ['hero_neck','hero_collar','hero_yellow_tank','tank_']):
            morph_object(ob,lambda x,y,p:(x,torso_y(y,p)))
        if ob.name in ['hero_ground_shadow','hero_left_contact_shadow','hero_right_contact_shadow']:
            ob.hide_render=True;ob.hide_viewport=True
    for name,mode in [('Hero_expression_clenched_teeth',1),('Hero_expression_closed_eyes',2)]:
        ob=bpy.data.objects[name];ob.animation_data_clear()
        for p in POSES:
            v=1 if p['face']==mode else 0
            ob.scale=(v,v,1);ob.keyframe_insert('scale',frame=p['f']+1)
        # Consecutive raw-frame checks refine the sampled expression changes.
        for f,face in [(947,1),(976,1),(977,1),(979,1),(980,1),(986,1),(991,0)]:
            v=1 if face==mode else 0
            ob.scale=(v,v,1);ob.keyframe_insert('scale',frame=f+1)
        interpolation(ob,'CONSTANT')
    interpolation(root)
    # Native ground shadows follow the ankle observations independently of the
    # torso scale, so the lifted foot no longer drags a planted paired shadow.
    for side in ['left','right']:
        center=POSES[0][side]
        shadow=g.ellipse('Repaired_%s_foot_shadow'%side,0,H,24,4,'#5a5664',38)
        for p in POSES:
            x,y=p[side];lift=max(p['left'][1],p['right'][1])-y
            shadow.location=(x,H-y,0);shadow.scale=(p['s']*(1-.007*lift),p['s']*.8,1)
            shadow.keyframe_insert('location',frame=p['f']+1);shadow.keyframe_insert('scale',frame=p['f']+1)
        interpolation(shadow)


def repair_coach(root):
    root.animation_data_clear()
    far=bpy.data.objects['Coach_far_leg_stride'];near=bpy.data.objects['Coach_near_leg_stride']
    for group,pivot in [(far,(614,405)),(near,(650,403))]:
        group.animation_data_clear();group.location=(pivot[0],H-pivot[1],0);group.scale=(1,1,1)
    for f,x,y,s,farsole,nearsole in COACH:
        root.location=(x-7*s,H-(y+333*s),0);root.scale=(s,s,1)
        root.keyframe_insert('location',frame=f+1);root.keyframe_insert('scale',frame=f+1)
        far.scale.y=(farsole-(y+(405-255)*s))/(171*s)
        near.scale.y=(nearsole-(y+(403-255)*s))/(186*s)
        far.keyframe_insert('scale',frame=f+1);near.keyframe_insert('scale',frame=f+1)
    for ob in all_children(root):
        if ob.type in {'MESH','CURVE'}:
            for f,hidden in [(936,True),(939,True),(940,False),(1008,False)]:
                ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=f+1)
            interpolation(ob,'CONSTANT')
    for ob in [root,far,near]:interpolation(ob)
    root['exit']='Source1002 only extreme-left fragments; source1005 onward entirely outside camera.'


def fade_material(name,color,events):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
    out=n.new('ShaderNodeOutputMaterial');mix=n.new('ShaderNodeMixShader')
    tr=n.new('ShaderNodeBsdfTransparent');e=n.new('ShaderNodeEmission')
    e.inputs['Color'].default_value=g.srgb_linear(color)+(1,)
    e.inputs['Strength'].default_value=1
    m.node_tree.links.new(tr.outputs[0],mix.inputs[1]);m.node_tree.links.new(e.outputs[0],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],out.inputs['Surface'])
    for f,v in events:
        mix.inputs[0].default_value=v;mix.inputs[0].keyframe_insert('default_value',frame=f+1)
    interpolation(m.node_tree)
    return m


def replace_material(ob,mat):
    ob.data.materials.clear();ob.data.materials.append(mat)


def contact_water():
    # Burst onsets 977/987/1006 were checked in consecutive 30fps raw frames;
    # their crowns remain visible at the QA targets 978/990/1008 respectively.
    contacts=[(930,'right'),(938,'left'),(948,'right'),(958,'left'),(967,'right'),
              (977,'left'),(987,'right'),(996,'left'),(1006,'right')]
    for number,(f,side) in enumerate(contacts):
        p=at(f);x,y=p[side];s=p['s']
        # Freeze each contact to its planted point; the crown and ripple do
        # not follow the foot upward during the next lift.
        if f==1006:x,y=POSES[-1]['right'];s=POSES[-1]['s']
        anchor=g.empty('Contact_%04d_%s'%(f,side),x,y)
        anchor['source_contact']=f;anchor['foot']=side
        events=[(f-1,0),(f,1),(f+3,.95),(f+5,.45),(f+7,0)]
        fill=fade_material('Splash_%04d_fill'%f,'#d3e1e3',events)
        edge=fade_material('Splash_%04d_edge'%f,'#586471',events)
        crown=[(-47,0),(-54,-14),(-42,-9),(-38,-28),(-29,-8),(-19,-23),(-10,-13),(-3,-32),(6,-17),(17,-29),(23,-9),(35,-23),(39,-7),(51,-17),(46,0),(30,5),(0,7),(-29,5)]
        pts=[(x+a*s,y+b*s) for a,b in crown]
        ob=g.poly('Contact_crown_%04d'%f,pts,'#d3e1e3',52,None,parent=anchor);replace_material(ob,fill)
        ink=g.line('Contact_crown_ink_%04d'%f,pts,'#586471',52.1,1.5*s,True,parent=anchor);replace_material(ink,edge)
        for ff,sx,sy in [(f-1,.1,.04),(f,.70,.72),(f+2,1,1),(f+4,1.18,.34),(f+7,1.35,.04)]:
            anchor.scale=(sx,sy,1);anchor.keyframe_insert('scale',frame=ff+1)
        interpolation(anchor)
        ripple=g.empty('Contact_ripple_%04d'%f,x,y+3*s)
        for ring,rx,ry in [(0,103,9),(1,72,6)]:
            pts=[(x+rx*s*math.cos(i*math.tau/72),y+3*s+ry*s*math.sin(i*math.tau/72)) for i in range(72)]
            line=g.line('Contact_ripple_%04d_%d'%(f,ring),pts,'#d7ddd5',37.8,2*s,True,parent=ripple)
            mat=fade_material('Ripple_%04d_%d'%(f,ring),'#d7ddd5',[(f-1,0),(f,.65),(f+3,.75),(f+8,0)])
            replace_material(line,mat)
        for ff,sc in [(f-1,.2),(f,.45),(f+3,1),(f+8,1.6)]:
            ripple.scale=(sc,sc,1);ripple.keyframe_insert('scale',frame=ff+1)
        interpolation(ripple)
        # Each droplet follows its own short ballistic arc. Locations are
        # native keys; there is no scripted render-time handler.
        for j,(dx,dy,rx,ry) in enumerate([(-48,-41,3,5),(-26,-54,4,6),(20,-55,3,5),(34,-43,5,3),(53,-31,3,5),(66,-16,4,3),(7,-38,3,5)]):
            drop=g.empty('Droplet_motion_%04d_%02d'%(f,j),x,y)
            ob=g.ellipse('Contact_droplet_%04d_%02d'%(f,j),x,y,rx*s,ry*s,'#ebf0ea',53,'#6c7580',1*s,parent=drop)
            mat=fade_material('Drop_%04d_%02d'%(f,j),'#ebf0ea',[(f-1,0),(f,1),(f+6,1),(f+8,0)])
            replace_material(ob,mat)
            ink=bpy.data.objects.get(ob.name+'_ink')
            if ink:replace_material(ink,fade_material('Drop_ink_%04d_%02d'%(f,j),'#6c7580',[(f-1,0),(f,1),(f+6,1),(f+8,0)]))
            for t in [0,2,4,6,8]:
                u=t/4;v=t/2
                px=x+dx*s*u;py=y+dy*s*1.35*v+abs(dy)*s*.3375*v*v
                drop.location=(px,H-py,0);drop.rotation_euler.z=(-.4 if dx<0 else .4)*u
                drop.keyframe_insert('location',frame=f+t+1);drop.keyframe_insert('rotation_euler',frame=f+t+1)
            interpolation(drop)


def timed_footprints():
    items=[(932,548,.16,.3,936),(944,560,.19,.2,936),(976,570,.22,.15,936),(982,581,.29,.08,936),
           (1013,592,.33,.1,939),(1022,608,.38,0,942),(1048,622,.43,.1,948),(1044,639,.48,-.07,951),
           (1085,664,.61,0,957),(1125,653,.65,.1,960),(1174,682,.8,.18,966),(1109,701,.79,0,972),
           (1200,727,.96,.18,978),(1126,758,1.02,0,984),(1305,798,1.25,.30,990),(1248,856,1.55,.03,996),
           (1561,969,2.25,.36,1002),(1420,1090,2.6,.09,1008)]
    for i,(x,y,s,a,f) in enumerate(items):
        before=set(bpy.data.objects)
        g.footprint(x,y,s,a,True)
        created=set(bpy.data.objects)-before
        for ob in created:
            if any(t in ob.name for t in ['water','sky_glint','white_glint']):
                for ff,hidden in [(936,f>936),(f-1,True),(f,False),(1008,False)]:
                    if ff>=936:
                        ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=ff+1)
                interpolation(ob,'CONSTANT')
        # One rising/rejoining droplet pair marks a new water-filled print.
        for j in range(2):
            drop=g.ellipse('Trail_contact_%02d_%d'%(i,j),x+(j*12-5)*s,y-10*s,3.5*s,4.5*s,'#e6eef1',12.7,'#424357',1.4)
            ink=bpy.data.objects.get(drop.name+'_ink')
            for ob in [drop,ink]:
                if ob is None:continue
                for ff,hidden,dy in [(936,True,0),(f-1,True,0),(f,False,0),(f+3,False,16*s),(f+6,True,0)]:
                    if ff<936:continue
                    ob.hide_render=hidden;ob.location.y=dy
                    ob.keyframe_insert('hide_render',frame=ff+1);ob.keyframe_insert('location',frame=ff+1)
                interpolation(ob)
                for fc in curves(ob.animation_data.action):
                    if fc.data_path=='hide_render':
                        for key in fc.keyframe_points:key.interpolation='CONSTANT'


def main():
    a=args();scene=g.configure(a)
    g.sky();g.trees();g.flags();g.school();g.train();g.scoreboard()
    g.floor_and_reflections();g.field_equipment();timed_footprints()
    coach=g.coach();hero=g.hero()
    # Geometry is initialized at the frozen authored pose before any new
    # transforms are evaluated. No requested-frame conditional assets exist.
    repair_coach(coach);repair_hero(hero);contact_water()
    g.haze_patch('Distance_at_track_center',647,398,473,142,'#d4d8d7',.43,20)
    g.paper_variation('#9e433b','#943d38','#ac4b40',.025)
    g.paper_variation('#a4463c','#9c4039','#ad4b40',.028)
    g.paper_variation('#a87570','#a16f6b','#b07d76',.035)
    g.paper_variation('#61685f','#58635c','#696f64',.045)
    scene['reference_source']='Permitted reference.mp4, source936-1008 reviewed every3frames;972/990/1008 inspected at1920x1080.'
    scene['repair_version']='Wet-stage motion repair01; original drawing module unchanged.'
    scene['reconstruction_scope']='Native hand-authored camera-specific2.5D shapes and shape-key articulation; no image/video payloads.'
    scene['limitations']='Manual 3-frame motion observations and interpolated contour poses; approximate anatomy/splashes, static illustrated background. Not full-film or source-motion approval.'
    scene['contact_sources']=json.dumps([930,938,948,958,967,977,987,996,1006])
    scene.frame_set(a.frame+1);bpy.context.view_layer.update()
    scene.render.filepath=os.path.abspath(a.output);os.makedirs(os.path.dirname(scene.render.filepath),exist_ok=True)
    if a.blend:
        path=os.path.abspath(a.blend);os.makedirs(os.path.dirname(path),exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
    bpy.ops.render.render(write_still=True)
    print('STAGE_MOTION_REPAIR_COMPLETE',a.frame,len(bpy.data.objects),scene.render.filepath)


if __name__=='__main__':main()
