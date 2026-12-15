"""Hand-authored native city, fractured street, people and lamp assembly.

Source frames are private review material only. No image input is used here.
"""
from pathlib import Path
import importlib.util,math,random
import bpy

ROOT=Path(__file__).resolve().parent.parent
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
C=load('frozen_broadcast_art',ROOT/'opening_broadcast_1141_r01/art.py')
L=load('frozen_lamp_grip',ROOT/'opening_lamp_1324_r01/entry.py')
D=C.D;T=C.T;B=C.B;N=C.N;P=C.P;LINE='#252434'

def shape(name,p,color,stroke=LINE,width=3,z=None,alpha=1):return D.draw(name,p,color,stroke,width,z=z,alpha=alpha)
def line(name,p,color=LINE,width=2,z=None,alpha=1):return C.line(name,p,color,width,z=z,alpha=alpha)
def group(name,obs,pivot=(960,540)):return C.group(name,obs,pivot)
def pose(ob,keys):return C.pose(ob,keys)
def visible(obs,a,b):return C.visible(obs,a,b)
def bound_visible(obs,a,b):
    """Bound a whole rig without replacing component-specific visibility."""
    for ob in obs:
        fc=next((f for f in ob.animation_data.action.fcurves if f.data_path=='hide_render'),None) if ob.animation_data and ob.animation_data.action else None
        if fc is None:
            if not ob.hide_render:C.visible(ob,a,b)
        else:
            ob.hide_render=True;ob.keyframe_insert('hide_render',frame=a-1);ob.keyframe_insert('hide_render',frame=b+1)
def recolor(obs,first,last,brightness):
    """Each copied native material keeps unrelated actors unchanged."""
    mats={}
    for ob in obs:
        if not hasattr(ob.data,'materials'):continue
        for i,ma in enumerate(ob.data.materials):
            if ma is None:continue
            if ma.name not in mats:
                cp=ma.copy();mats[ma.name]=cp
                if cp.node_tree:
                    for no in cp.node_tree.nodes:
                        if no.type=='EMISSION':
                            x=no.inputs['Strength'];v=x.default_value;x.default_value=v;x.keyframe_insert('default_value',frame=first);x.default_value=v*brightness;x.keyframe_insert('default_value',frame=last)
            ob.data.materials[i]=mats[ma.name]

def sky(first,last,searchlights=False):
    T.gradient('lampfight_native_night_sky',[(-1500,-1200),(3500,-1200),(3500,2200),(-1500,2200)],['#172636','#385263'],z=-100)
    # Broad authored cloud silhouettes have a shaded lower seam and warm holes.
    cloud='M-200 330 Q-75 318 -14 268 Q52 211 126 246 Q152 194 215 212 Q262 149 328 201 Q392 157 432 206 Q486 174 531 222 Q586 203 610 260 Q682 224 731 277 Q773 264 811 304 Q882 283 922 335 Q966 302 1041 318 Q1066 270 1132 282 Q1182 205 1231 254 Q1280 212 1325 255 Q1366 190 1436 222 Q1472 176 1537 206 Q1582 180 1647 240 Q1722 201 1766 267 Q1817 241 1871 300 Q1960 279 2020 347 L2140 510 Q1930 475 1780 480 Q1580 456 1460 472 Q1270 459 1110 491 Q900 473 730 488 Q530 475 320 505 Q150 481 -200 520 Z'
    shape('broad_cloud_canopy',cloud,'#263d50',None,z=-99)
    for path in ['M40 347 Q107 281 181 319 Q230 280 289 331 Q332 311 390 357 Q281 392 204 361 Q110 390 40 347 Z','M630 361 Q684 326 729 355 Q787 334 832 373 Q780 419 697 400 Z','M1044 365 Q1113 317 1169 348 Q1237 322 1270 372 Q1211 416 1121 402 Z','M1434 326 Q1501 288 1549 334 Q1606 312 1656 363 Q1601 404 1515 385 Z','M1739 390 Q1807 353 1854 401 Q1806 430 1739 390 Z']:
        shape('warm_cloud_opening',path,'#a48677',None,z=-98)
    line('cloud_lit_upper_edge','M-14 268 Q52 211 126 246 Q152 194 215 212 Q262 149 328 201 Q392 157 432 206 Q486 174 531 222 Q586 203 610 260','#b7c2db',5,z=-97)
    line('cloud_far_upper_edge','M1132 282 Q1182 205 1231 254 Q1280 212 1325 255 Q1366 190 1436 222 Q1472 176 1537 206 Q1582 180 1647 240','#879eb9',4,z=-97)
    if searchlights:
        for j,(q,col) in enumerate([([(130,1150),(440,210),(1150,1000)],'#d3e2e5'), ([(1800,1150),(820,40),(1470,1020)],'#b6cedb')]):
            shape('native_searchlight_volume_projection',q,col,None,z=-96+j*.01,alpha=.14)
    for i in range(14):
        x=(i*193+43)%1980;y=(i*87+18)%300;shape('distant_native_star',D.ellipse(x,y,1.5,1.4),'#a6bccb',None,z=-95)

def facade(name,q,cols,rows,z=-70,seed=1,warm=False):
    rng=random.Random(seed);shape(name+'_wall',q,'#292c3e' if not warm else '#685c59',None,z=z)
    for r in range(rows):
        for c in range(cols):
            a=(c+.10)/cols;b=(c+.90)/cols;v=(r+.07)/rows;w=(r+.93)/rows
            color=rng.choice(['#252b41','#2b3149','#303449','#373e52'])
            if rng.random()<(.27 if warm else .16):color=rng.choice(['#c6b18b','#edcd96','#a2b8c7','#9b8e82'])
            D.batch_poly([D.qlerp(q,a,v),D.qlerp(q,b,v),D.qlerp(q,b,w),D.qlerp(q,a,w)],color,z+.01)
    for c in range(cols+1):line(name+'_upright',[D.qlerp(q,c/cols,0),D.qlerp(q,c/cols,1)],'#4a4a5a',1.5,z=z+.02)
    for r in range(0,rows+1,2):line(name+'_floor',[D.qlerp(q,0,r/rows),D.qlerp(q,1,r/rows)],'#66616a',2,z=z+.03)
    D.flush_batches()

def tree(x,y,s=1,seed=2,z=-40):
    rng=random.Random(seed);line('tree_forked_trunk',[(x,y),(x-4*s,y-120*s),(x+21*s,y-186*s)],'#353742',13*s,z=z)
    line('tree_side_branch',[(x-4*s,y-105*s),(x-37*s,y-163*s)],'#353742',7*s,z=z+.01)
    for j in range(26):
        a=rng.random()*math.tau;r=rng.random()**.5*85*s;cx=x+math.cos(a)*r;cy=y-185*s+math.sin(a)*r*.65;rad=rng.uniform(17,40)*s
        pts=[(cx+math.cos(k*math.tau/9)*rad*rng.uniform(.8,1.1),cy+math.sin(k*math.tau/9)*rad*.7*rng.uniform(.8,1.1)) for k in range(9)]
        shape('tree_painted_native_lobe',pts,rng.choice(['#243a43','#30454c','#233b45','#39545a']),None,z=z+.02+j*.001)

def crowd(x,y,s=.5,variant=0,z=-35):
    skin=['#b7b6aa','#cfb4a2','#9db2b5','#d1c7b7'][variant%4];shirt=['#6e9bad','#9ba3bb','#779e99','#c5bfad'][variant%4]
    shape('spectator_head',D.ellipse(x,y-93*s,10*s,13*s),skin,LINE,1*s,z=z)
    shape('spectator_jacket',[(x-7*s,y-78*s),(x-20*s,y-72*s),(x-23*s,y-38*s),(x-15*s,y-36*s),(x-13*s,y-60*s),(x-11*s,y-42*s),(x+13*s,y-42*s),(x+14*s,y-62*s),(x+19*s,y-39*s),(x+26*s,y-42*s),(x+21*s,y-72*s),(x+7*s,y-78*s)],shirt,LINE,1*s,z=z+.1)
    shape('spectator_trousers',[(x-11*s,y-44*s),(x+13*s,y-44*s),(x+11*s,y),(x+2*s,y),(x,y-30*s),(x-3*s,y),(x-13*s,y)],'#464f62',LINE,.8*s,z=z+.1)
    if variant%5==0:
        line('spectator_raised_arm',[(x-17*s,y-69*s),(x-34*s,y-89*s),(x-30*s,y-116*s)],shirt,9*s,z=z+.2)
        shape('spectator_raised_hand',D.ellipse(x-30*s,y-116*s,5*s,7*s),skin,LINE,s,z=z+.3)

def car(x,y,s=1,col='#484956',side=False,z=-30):
    before=set(bpy.data.objects)
    # Distinct bonnet, windscreen, cabin, wheel arches, lights and wheel hubs.
    if side:
        shape('car_body',[(x-128*s,y-53*s),(x-73*s,y-64*s),(x-38*s,y-98*s),(x+60*s,y-95*s),(x+91*s,y-61*s),(x+137*s,y-48*s),(x+143*s,y-15*s),(x-139*s,y-15*s)],col,LINE,3*s,z=z)
        shape('car_side_glass',[(x-60*s,y-65*s),(x-32*s,y-91*s),(x+54*s,y-88*s),(x+78*s,y-64*s)],'#172633',LINE,2*s,z=z+.1)
        line('car_door_post',[(x+8*s,y-90*s),(x+8*s,y-20*s)],'#737a82',2*s,z=z+.2)
        for xx in [-84,89]:
            shape('car_rubber_tire',D.ellipse(x+xx*s,y-16*s,23*s,26*s),'#1c2333',LINE,2*s,z=z+.3)
            shape('car_tire_hub',D.ellipse(x+xx*s,y-16*s,12*s,15*s),'#5d6472',None,z=z+.4)
        shape('car_tail_light',[(x-139*s,y-43*s),(x-126*s,y-43*s),(x-126*s,y-33*s),(x-139*s,y-33*s)],'#a97b64',None,z=z+.3)
    else:
        shape('car_far_side',[(x+150*s,y-140*s),(x+236*s,y-94*s),(x+242*s,y-15*s),(x+164*s,y+38*s)],'#343c49',LINE,4*s,z=z)
        shape('car_roof',[(x-125*s,y-171*s),(x+94*s,y-184*s),(x+174*s,y-143*s),(x-57*s,y-121*s)],'#161e2b',LINE,4*s,z=z+.1)
        shape('car_windshield',[(x-123*s,y-165*s),(x+92*s,y-176*s),(x+146*s,y-103*s),(x-130*s,y-93*s)],'#1a2838',LINE,4*s,z=z+.2)
        shape('car_bonnet',[(x-132*s,y-95*s),(x+149*s,y-104*s),(x+181*s,y-40*s),(x-172*s,y-25*s)],col,LINE,3*s,z=z+.3)
        shape('car_front_face',[(x-173*s,y-25*s),(x+182*s,y-40*s),(x+179*s,y+45*s),(x-173*s,y+53*s)],col,LINE,3*s,z=z+.4)
        for xx in [-122,130]:
            shape('car_front_tire',D.ellipse(x+xx*s,y+42*s,22*s,47*s),'#292c41',LINE,3*s,z=z+.5)
        for xx in [-132,100]:shape('car_headlight',[(x+xx*s,y-4*s),(x+(xx+47)*s,y-8*s),(x+(xx+47)*s,y+13*s),(x+xx*s,y+17*s)],'#c9d6d2',None,z=z+.6)
        line('car_bumper',[(x-167*s,y+32*s),(x+175*s,y+23*s)],'#677181',5*s,z=z+.7)
    return set(bpy.data.objects)-before

def shopping_street(first,last,mode='rear'):
    sky(first,last)
    if mode=='lift':
        facade('left_glass_grid',[(-180,-300),(550,-90),(520,850),(-220,1110)],23,29,-86,4)
        facade('lit_central_tower',[(570,-250),(1055,-100),(1062,833),(545,855)],22,29,-85,5,True)
        facade('right_vertical_tower',[(1090,-300),(1415,-420),(1470,800),(1097,813)],13,33,-84,6)
        facade('right_gold_arcade',[(1420,150),(2110,-110),(2140,789),(1450,830)],19,19,-83,7,True)
    else:
        facade('street_far_upper',[(-200,-300),(2150,-300),(2150,270),(-200,270)],43,12,-85,8)
        shape('shopping_black_band',[(-200,260),(2140,260),(2140,480),(-200,480)],'#1b2332',None,z=-77)
        for j in range(14):
            x=-160+j*165
            yy0,yy1=(160,290) if mode=='quiet' else (280,463)
            shape('shopping_lit_window',[(x,yy0),(x+153,yy0),(x+153,yy1),(x,yy1)],'#c9a580',LINE,5,z=-75)
            if mode=='quiet':
                crowd(x+75,286,.82,j,-74)
            else:
                for k in range(4):
                    line('shop_display_shelf',[(x+8,315+k*36),(x+146,315+k*36)],'#5d5362',5,z=-74)
                    for b in range(7):
                        hh=12+(b*7+k*4)%18;shape('shop_display_bottle',[(x+13+b*18,309+k*36-hh),(x+23+b*18,309+k*36-hh),(x+23+b*18,309+k*36),(x+13+b*18,309+k*36)],['#49707b','#6c4d64','#70514c'][b%3],None,z=-73)
                line('shop_window_mullion',[(x+77,280),(x+77,463)],'#3e3644',5,z=-72)
        if mode=='quiet':line('storefront_continuous_gold_trim',[(-200,296),(2140,296)],'#d1ad5d',3,z=-70)
        for j in range(29):crowd(-50+j*73,495,.65,j,z=-68)
        for x,s in [(110,1.2),(805,1.25),(1720,1.35)]:tree(x,495,s,int(x),-66)
        for j,(x,col) in enumerate([(252,'#887331'),(795,'#44566a'),(1290,'#675e5d'),(1870,'#79664e')]):car(x,540,.75,col,True,-65)
    # Receding wet road is interrupted by hand-authored broken sidewalk below.
    shape('road_surface',[(-200,505),(2200,505),(2200,1200),(-200,1200)],'#2a3748',None,z=-60)
    for j in range(20):
        x=-400+j*165;line('street_long_joint',[(960+(x-960)*.15,505),(x,1200)],'#5a626d',2,z=-59)
    for y in [526,558,610,688,813,1012]:line('road_cross_joint',[(-200,y),(2200,y)],'#626871',2,z=-59)
    for j in range(18):
        x=(j*271)%2200-100;y=520+(j*67)%480;w=80+(j*43)%240;h=12+(j*17)%30
        shape('wet_road_native_reflection',[(x,y),(x+w,y-6),(x+w*.73,y+h),(x+12,y+h+4)],['#96836e','#475f75','#75858c'][j%3],None,z=-58,alpha=.58)
    D.Z=0

def fracture(first,last,mode='rear'):
    rng=random.Random(1469);before=set(bpy.data.objects)
    shape('fractured_pavement_chasm',[(-200,730),(2200,640),(2200,1300),(-200,1300)],'#314555',None,z=-16)
    # Individual slabs expose a brown vertical broken edge and a lit top face.
    for row in range(4):
        for col in range(10):
            x=-150+col*245+(row%2)*95;y=630+row*160;rng.seed(row*100+col+1469)
            w=rng.uniform(170,245);h=rng.uniform(100,160);off=rng.uniform(-24,25)
            if (row,col) in [(1,3),(2,4),(2,5),(3,3),(1,7)]:continue
            q=[(x,y+off),(x+w,y+rng.uniform(-30,25)),(x+w+35,y+h),(x+5,y+h+22)]
            depth=rng.uniform(24,65)
            shape('broken_slab_edge',[q[3],q[2],(q[2][0],q[2][1]+depth),(q[3][0],q[3][1]+depth)],'#50424b',LINE,2,z=-15+row*.25)
            shape('broken_slab_top',q,rng.choice(['#414452','#444752','#3b4254','#4c4b57']),LINE,2.2,z=-14.9+row*.25)
            line('slab_top_tile_joint',[((q[0][0]+q[1][0])/2,(q[0][1]+q[1][1])/2),((q[2][0]+q[3][0])/2,(q[2][1]+q[3][1])/2)],'#292d40',1.5,z=-14.8+row*.25)
            for k in range(7):
                xx=q[3][0]+(q[2][0]-q[3][0])*(k+.3)/7;yy=q[3][1]+(q[2][1]-q[3][1])*(k+.3)/7
                shape('slab_exposed_aggregate',[(xx,yy+7),(xx+8,yy+3),(xx+14,yy+13),(xx+4,yy+19)],rng.choice(['#6b575a','#6d6267','#343645']),None,z=-14.7+row*.25)
    if mode=='lift':
        g=group('low_fracture_view',set(bpy.data.objects)-before,(960,900));pose(g,[(first,960,990,1.0,0),(last,960,990,1.0,0)])
    return set(bpy.data.objects)-before

def debris(first,last,count=32,region=(40,540,1870,1000),front=False):
    rng=random.Random(first)
    for j in range(count):
        x=rng.uniform(region[0],region[2]);y=rng.uniform(region[1],region[3]);s=rng.uniform(10,40);start=set(bpy.data.objects)
        q=[(x-s,y-s*.5),(x-s*.5,y-s),(x+s*.7,y-s*.75),(x+s,y+s*.4),(x,y+s)]
        z=75+j*.01 if front else -3+j*.01
        shape('airborne_concrete_facet',q,rng.choice(['#423c48','#252637','#5d535c']),LINE,2,z=z)
        shape('airborne_concrete_shade',[q[0],(x,y),q[4]],'#242837',None,z=z+.001)
        line('rock_facet_edge',[q[1],(x,y),q[3]],'#555264',1,z=z+.002)
        g=group('airborne_rock_motion',set(bpy.data.objects)-start,(x,y));pose(g,[(first,x,y,1,0),(last,x+rng.uniform(-110,120),y+rng.uniform(20,130),.95,rng.uniform(-45,40))]);visible(set(bpy.data.objects)-start,first,last)

def shaft(first,last,p0=(-200,660),p1=(1630,455),radius=70,base=True,z=30,flash=False):
    before=set(bpy.data.objects);x0,y0=p0;x1,y1=p1;dx=x1-x0;dy=y1-y0;ln=math.hypot(dx,dy);ux=dx/ln;uy=dy/ln;nx=-uy;ny=ux
    def q(t,r):return (x0+dx*t+nx*r,y0+dy*t+ny*r)
    dark='#18212e' if flash else '#45475a';light='#e6dcc0' if flash else '#62667a'
    shape('long_lamp_faceted_shaft',[q(0,-radius),q(1,-radius*.63),q(1,radius*.63),q(0,radius)],dark,LINE,4,z=z)
    for j in range(-4,5):line('lamp_longitudinal_ridge',[q(0,j*radius/4.5),q(1,j*radius*.63/4.5)],light if j<0 else '#2c2f45',2,z=z+.1)
    for t in [.05,.62,.84,.96]:
        rr=radius*(1-.37*t);width=max(7,18*(1-.4*t));pts=[q(t-width/ln,-rr-3),q(t+width/ln,-rr-3),q(t+width/ln,rr+3),q(t-width/ln,rr+3)]
        shape('lamp_joining_collar',pts,'#53556b',LINE,3,z=z+.2)
        line('lamp_collar_specular',[q(t-width/ln,-rr-3),q(t-width/ln,rr+3)],'#868794',2,z=z+.3)
    # Polygonal open near end communicates the extrusion, not a flat bar.
    cap=[(x0+nx*math.cos(a)*radius+ux*math.sin(a)*radius*.20,y0+ny*math.cos(a)*radius+uy*math.sin(a)*radius*.20) for a in [i*math.tau/10 for i in range(10)]]
    shape('lamp_polygonal_endcap',cap,'#43475d',LINE,3,z=z+.4)
    if base:
        bx=x1+ux*90;by=y1+uy*90
        # Massive foundation is a jagged reinforced concrete prism.
        front=[(bx-100,by-230),(bx+270,by-205),(bx+330,by-125),(bx+330,by+207),(bx-90,by+234),(bx-140,by+112)]
        back=[(x+135,y-110) for x,y in front]
        shape('concrete_base_top',[front[0],front[1],back[1],back[0]],'#4c3f4f',LINE,5,z=z-.8)
        shape('concrete_base_right',[front[1],front[2],front[3],back[3],back[2],back[1]],'#221f32',LINE,4,z=z-.7)
        shape('concrete_base_broken_face',front,'#3f3545',LINE,5,z=z-.6)
        rng=random.Random(1465)
        for i in range(18):
            xx=bx+rng.uniform(-110,305);yy=by+rng.uniform(-190,190)
            shape('foundation_scar',[(xx,yy),(xx+35,yy-12),(xx+26,yy+48),(xx+10,yy+57)],rng.choice(['#514252','#292539','#464256']),None,z=z-.5)
        for i in range(13):
            xx=bx-95+i*35;yy=by-226+rng.uniform(-35,30)
            line('exposed_rebar_top',[(xx,yy+24),(xx-20,yy-105-rng.uniform(0,70)),(xx-44,yy-150-rng.uniform(0,40))],'#2b263b',9,z=z-.3)
            line('exposed_rebar_bottom',[(xx,by+172),(xx+30,by+303),(xx+65,by+275)],'#302a3d',8,z=z-.3)
        for i in [0,2,5,8]:
            xx=bx-90+i*42;line('loose_foundation_wiring',[(xx,by+214),(xx-55,by+310),(xx+8,by+347)],'#343043',4,z=z-.2)
    return group('native_lamp_assembly',set(bpy.data.objects)-before,((x0+x1)/2,(y0+y1)/2)),set(bpy.data.objects)-before

def small_hand(cx,cy,s=.32,angle=0,skin='#d7cddb',z=30):
    before=set(bpy.data.objects);D.Z=z
    hand='M-30 -20 L22 -20 L31 -8 L49 -6 Q60 -3 59 7 L52 15 L37 13 L33 27 L15 36 L-13 29 L-30 11 Z'
    aa=math.radians(angle);tr=lambda p:(cx+s*(p[0]*math.cos(aa)-p[1]*math.sin(aa)),cy+s*(p[0]*math.sin(aa)+p[1]*math.cos(aa)))
    shape('native_curled_gripping_hand',[tr(p) for p in P(hand)],skin,LINE,3.5*s)
    for xx in [-13,-2,10,21]:line('grip_finger_knuckle',[tr((xx,-17)),tr((xx+2,12))],'#797284',1.7*s)
    return set(bpy.data.objects)-before

def protagonist(first,last,mode='front',action='hold',center=(960,540),scale=1,expression='smile'):
    before=set(bpy.data.objects);D.Z=8
    # Source-design body with bare toes, rolled cuffs and layered arm-band.
    if action=='walk':
        leg1='M912 720 L973 730 L956 854 L895 992 L854 979 L906 842 Z';leg2='M971 728 L1019 716 L1026 843 L1071 974 L1037 998 L968 861 Z'
    elif action=='shoulder':
        leg1='M925 720 L976 733 L980 861 L973 1011 L923 1006 L921 861 Z';leg2='M978 728 L1025 719 L1034 854 L1041 995 L993 1009 L980 858 Z'
    else:
        leg1='M914 720 L976 733 L966 846 L910 1010 L864 1001 L909 841 Z';leg2='M973 729 L1025 719 L1044 851 L1102 982 L1052 1007 L974 858 Z'
    shape('protag_far_trouser',leg2,'#777980',LINE,4)
    shape('protag_far_trouser_shadow','M1005 735 L1025 719 L1034 854 L1041 995 L1023 999 L1016 854 Z' if action=='shoulder' else 'M1000 735 L1025 719 L1044 852 L1102 982 L1083 991 L1016 854 Z','#555a6a',None)
    shape('protag_near_trouser',leg1,'#92908b',LINE,4)
    near_dx,far_dx=(58,-62) if action=='shoulder' else (0,0)
    line('protag_leg_crease','M950 774 L948 850 L952 971' if action=='shoulder' else 'M942 774 L932 850 L891 971','#5e6170',3)
    shape('protag_near_rolled_cuff',T.moved('M869 975 L915 990 L908 1012 L863 1003 Z',near_dx,0),'#b4b0a8',LINE,3)
    shape('protag_far_rolled_cuff',T.moved('M1041 985 L1090 967 L1102 988 L1050 1011 Z',far_dx,0),'#aba8a4',LINE,3)
    shape('protag_near_bare_foot',T.moved('M866 997 L908 1006 L918 1023 L955 1035 Q964 1049 946 1050 L878 1046 L851 1034 Z',near_dx,0),'#d5c9d6',LINE,3.5)
    shape('protag_far_bare_foot',T.moved('M1053 1004 L1091 988 L1109 1007 L1141 1015 Q1157 1028 1135 1034 L1072 1038 Z',far_dx,0),'#c5bdcc',LINE,3)
    for x in [929,939,949]:line('near_toe_outline',[(x+near_dx,1033),(x+near_dx-1,1044)],'#82788c',1.4)
    for x in [1118,1128,1138]:line('far_toe_outline',[(x+far_dx,1018),(x+far_dx-2,1029)],'#82788c',1.4)
    torso='M935 447 L987 447 Q982 474 1016 484 L1052 495 Q1068 526 1052 580 L1028 728 Q973 752 911 730 L890 583 Q868 530 891 497 L923 483 Q942 470 935 447 Z'
    shape('protag_native_torso',torso,'#d9d4df',LINE,4)
    shape('protag_torso_side_plane','M984 452 Q984 476 1016 484 L1052 495 L1034 555 L1020 620 L1028 728 L998 737 L1000 623 L1014 538 L981 487 Z','#a8a2ba',None)
    if mode=='rear':
        line('protag_spine','M965 491 Q960 559 965 640 L959 709','#9f96ae',2.5)
        line('protag_shoulder_blades','M908 526 Q925 557 941 558 M986 558 Q1007 548 1023 520','#a49bb2',2.5)
    else:
        line('protag_chest_folds','M910 550 Q930 574 949 565 M976 567 Q1000 580 1024 548 M963 529 L961 582','#9e95ad',2.5)
        line('protag_collarbones','M913 496 Q934 494 951 505 M974 505 Q996 495 1018 500','#9a90a8',2.5)
        line('protag_abdomen','M927 614 L940 624 M927 629 L940 637 M1007 621 L991 632 M958 681 L964 690 L970 680','#a296ab',2)
    shape('protag_waistband','M911 716 Q968 741 1029 716 L1030 744 Q974 762 910 744 Z','#777882',LINE,3)
    line('protag_fly','M970 747 L968 804','#494b5c',2)
    if action in ('overhead','walk'):
        left='M891 494 Q870 480 865 451 L839 361 L851 263 L881 267 L879 359 L915 445 L916 485 Z'
        right='M1034 490 Q1069 480 1081 448 L1105 360 L1086 264 L1055 270 L1061 356 L1022 436 L1016 480 Z'
        wrist=[(866,263,-15),(1071,264,20)]
    elif action=='bar':
        left='M893 494 Q873 488 865 514 L844 554 L823 512 L827 439 L855 433 L861 505 L879 470 L909 476 Z'
        right='M1034 490 Q1055 482 1070 513 L1091 548 L1110 502 L1115 436 L1087 431 L1080 499 L1057 473 L1028 475 Z'
        wrist=[(842,435,-10),(1102,435,10)]
    elif action=='shoulder':
        left='M895 498 Q876 493 863 519 L823 555 L752 551 L749 580 L829 589 Q869 583 900 551 L919 524 Z'
        right='M1038 496 Q1070 500 1076 537 L1072 657 L1040 713 L1016 695 L1042 648 L1037 565 L1021 539 Z'
        wrist=[(748,567,-85)]
    else:
        left='M893 494 Q867 490 860 526 L854 575 Q850 602 872 615 L955 548 L940 520 L888 563 L913 518 Z'
        right='M1031 496 Q1066 486 1075 515 L1092 548 L1154 513 L1165 538 L1103 581 Q1080 590 1060 564 L1024 534 Z'
        wrist=[(950,533,-25),(1160,526,-40)]
    for nm,p in [('far',right),('near',left)]:
        shape('protag_'+nm+'_arm',p,'#d1cbd9',LINE,4)
        # Thin warm contour follows the lit side of each limb.
    line('protag_arm_warm_rim',P(left)[:12],'#efc691',2.4)
    for x,y,a in wrist:small_hand(x,y,.48,a,z=37)
    shape('protag_armband','M1036 534 Q1054 543 1075 535 L1080 553 Q1057 566 1038 552 Z','#8b8795',LINE,3)
    for x in range(1043,1074,7):line('protag_band_ridges',[(x,544),(x+1,552)],'#555467',2)
    shape('protag_band_ribbon','M1076 541 L1090 548 L1104 578 L1091 572 L1081 557 Z','#343044',None)
    headstart=set(bpy.data.objects);C.protag_head(first if expression=='smile' else first-40,last,960,350,212,expression=='smile');heads=set(bpy.data.objects)-headstart;C.freeze_geometry(heads,first)
    # Lowered lids and neutral mouth are independent from the earlier smile.
    if mode=='rear':
        for ob in list(heads):
            if any(k in ob.name for k in ['eye','brow','mouth','glint']):bpy.data.objects.remove(ob,do_unlink=True);heads.discard(ob)
    elif mode=='side':
        for ob in list(heads):
            if ob.name.startswith(('city_eye_left','city_brow_left','city_glint_left')):ob.hide_render=True;ob.animation_data_clear()
            if ob.name.startswith('city_eye_glint'):bpy.data.objects.remove(ob,do_unlink=True);heads.remove(ob)
    if mode!='rear':
        for ob in heads:
            if any(k in ob.name for k in ['eye','brow','mouth','glint']):ob.location.x+=60 if mode=='side' else 55
    h=group('protag_head_rig',heads,(960,350));pose(h,[(first,960,350,.495,0),(last,960,350,.495,0)])
    obs=set(bpy.data.objects)-before;g=group('protagonist_native_actor',obs,(960,700));pose(g,[(first,center[0],center[1],scale,0),(last,center[0],center[1],scale,0)])
    return g,obs

def papers(first,last,count=18):T.floating_shards(first,last,count=count,small=True)

def radial_streaks(cx,cy,first,last,seed=1480,count=110,z=120,color='#e8ddbd',width=1.4):
    rng=random.Random(seed)
    for j in range(count):
        a=rng.uniform(0,math.tau);inner=rng.uniform(50,380);outer=rng.uniform(700,2300)
        p=[(cx+math.cos(a)*inner,cy+math.sin(a)*inner*.75),(cx+math.cos(a)*outer,cy+math.sin(a)*outer*.75)]
        ob=line('native_radial_velocity_line',p,color,rng.uniform(.5,width),z=z+j*.001,alpha=rng.uniform(.3,.9));visible(ob,first,last)

def short_flash(first,last,color='#ffedc7',alpha=.62,z=400):
    ob=shape('native_electrical_flash',[(-1000,-1000),(3000,-1000),(3000,2000),(-1000,2000)],color,None,z=z,alpha=alpha);visible(ob,first,last);return ob

def spark_burst(cx,cy,first,last,z=120):
    rng=random.Random(first)
    for j in range(32):
        angle=rng.uniform(0,math.tau);r=rng.uniform(20,220)
        pts=[(cx,cy),(cx+math.cos(angle)*r*.4,cy+math.sin(angle)*r*.4),(cx+math.cos(angle+.22)*r*.7,cy+math.sin(angle+.22)*r*.7),(cx+math.cos(angle)*r,cy+math.sin(angle)*r)]
        ob=line('broken_wiring_spark',pts,'#fff6c9',rng.uniform(1.2,3.5),z=z+j*.002);visible(ob,first,last)
    glow=B.soft_glow('native_electric_glow',cx,cy,330,'#ffe3aa',.48,2);glow.location.z=z-.1;visible(glow,first,last)

def portrait_tower(first,last,posekeys=None):
    """Native facade plus two independently drawn publicity portraits."""
    before=set(bpy.data.objects)
    q=[(620,75),(1348,75),(1348,1190),(620,1190)]
    facade('portrait_tower_broad_front',q,44,56,-78,1707)
    shape('portrait_tower_gold_panel',[(1120,142),(1319,142),(1319,1180),(1120,1180)],'#e3c17f',None,z=-76)
    shape('portrait_tower_dark_panel',[(837,142),(1116,142),(1116,1180),(837,1180)],'#393645',None,z=-76)
    for j,(x,sc,dark) in enumerate([(1217,.62,False),(981,.69,True)]):
        start=set(bpy.data.objects);D.Z=-70;h,ho=C.hero(first,last,False);C.freeze_geometry(ho,first)
        for ob in list(ho):
            if ob.type in ('CURVE','MESH') and 'halo' in ob.name:bpy.data.objects.remove(ob,do_unlink=True)
        ho=set(bpy.data.objects)-start;h=next(o for o in ho if o.name.startswith('broadcast_complete_hero'))
        pose(h,[(first,x,320,sc,0),(last,x,320,sc,0)])
        # Native material tint places printed artwork inside the warm facade.
        copied={}
        for ob in ho:
            if not hasattr(ob.data,'materials'):continue
            for i,ma in enumerate(ob.data.materials):
                if ma is None:continue
                if ma.name not in copied:
                    cp=ma.copy();copied[ma.name]=cp
                    if cp.node_tree:
                        for no in cp.node_tree.nodes:
                            if no.type=='EMISSION':
                                col=no.inputs['Color'].default_value;lum=sum(col[:3])/3
                                no.inputs['Color'].default_value=(lum*(.28 if dark else 1),lum*(.26 if dark else .85),lum*(.33 if dark else .50),1)
                ob.data.materials[i]=copied[ma.name]
        C.clip_materials(ho,[(837 if dark else 1120,142),(1116 if dark else 1319,142),(1116 if dark else 1319,1180),(837 if dark else 1120,1180)],'portrait_native_panel_clip')
    # The facade's mullions are in front of its printed native figures.
    for x in range(620,1350,17):line('portrait_tower_mullion',[(x,75),(x,1190)],'#454559',3,z=65)
    for y in range(80,1200,21):line('portrait_tower_horizontal_grid',[(620,y),(1348,y)],'#5c5862',3,z=65.1)
    shape('portrait_tower_roof_header',[(614,64),(1356,64),(1356,133),(614,133)],'#3a455c','#b1c2d0',3,z=66)
    for x in range(625,1350,13):line('tower_roof_grille',[(x,72),(x,119)],'#8292a5',1.2,z=66.1)
    line('tower_roof_light',[(620,64),(1350,64)],'#dae6dc',7,z=66.2)
    for x in [646,815,991,1163,1329]:
        shape('tower_roof_uplight',[(x-5,62),(x+6,62),(x+12,50),(x,46)],'#a3b4bb',LINE,2,z=67)
    g=group('native_portrait_tower',set(bpy.data.objects)-before,(984,630));pose(g,posekeys or [(first,984,630,1,0),(last,984,630,1,0)])
    for f in [first,last]:
        g.location.z=-65;g.scale.z=.25;g.keyframe_insert('location',index=2,frame=f);g.keyframe_insert('scale',index=2,frame=f)
    return g,set(bpy.data.objects)-before

def human_alarm(first=1593,last=1648):
    before=set(bpy.data.objects);D.Z=4;B.front_actor();obs=set(bpy.data.objects)-before
    C.freeze_geometry(obs,600);bpy.context.view_layer.update()
    # Native elbow/wrist curves replace rigid shoulder rotation so the palms
    # remain correctly foreshortened inside the source camera framing.
    prefixes=('front_left_sleeve','front_left_forearm','front_left_cuff','front_left_hand','front_right_sleeve','front_right_forearm','front_right_cuff','front_right_hand','front_elbow_gold','front_bicep_fold','front_right_elbow_gold')
    for ob in list(obs):
        if ob.name.startswith(prefixes):bpy.data.objects.remove(ob,do_unlink=True)
    spec=importlib.util.spec_from_file_location('native_alarm_arm_poses',ROOT/'opening_lampfight_1456_r01/arm_pose_r04.py');arms=importlib.util.module_from_spec(spec);spec.loader.exec_module(arms)
    arms.build(D,T,N,C,B,LINE,first,last)
    obs=set(bpy.data.objects)-before
    for ob in list(obs):
        if ob.name.startswith(('front_expression_mouth','front_teeth','front_tooth_separation','front_chin_fold')):bpy.data.objects.remove(ob,do_unlink=True)
    laugh='M996 372 Q1044 396 1089 384 Q1086 420 1057 427 Q1013 431 997 398 Z'
    unsure='M1007 386 Q1044 382 1080 394 Q1060 409 1031 401 Z'
    fear='M1010 398 Q1045 392 1078 402 L1074 410 Q1045 415 1012 408 Z'
    N.morph('alarmed_hero_mouth',{first:laugh,first+17:unsure,last:fear},'#492b30',LINE,2.5,70)
    teeth=N.morph('alarmed_hero_teeth',{first:'M999 376 Q1046 398 1087 387 L1083 398 Q1040 411 1002 387 Z',first+17:'M1010 389 Q1045 386 1075 395 L1071 399 Q1042 394 1013 394 Z',last:'M1015 394 Q1045 382 1072 395 L1073 403 Q1049 394 1017 401 Z'},'#f2e6d0',None,0,65)
    # Wide eyes and raised inner brows preserve the same native facial outline.
    for nm,x,y in [('left',1018,314),('right',1091,322)]:
        eye=next(o for o in bpy.data.objects if o.name=='front_eye_'+nm)
        target=D.ellipse(x,y+2,19,14);count=len(eye.data.splines[0].points);target=D.resample(target,count,True)
        base=[pt.co.copy() for pt in eye.data.splines[0].points]
        phase=min(range(count),key=lambda i:(D.xyz(target[i],0)[0]-base[0].x)**2+(D.xyz(target[i],0)[1]-base[0].y)**2);target=target[phase:]+target[:phase]
        for pt,b,(xx,yy) in zip(eye.data.splines[0].points,base,target):
            pt.co=b;pt.keyframe_insert('co',frame=first);pt.co=(*D.xyz((xx,yy),0),1);pt.keyframe_insert('co',frame=first+20);pt.keyframe_insert('co',frame=last)
    obs=set(bpy.data.objects)-before;g=group('human_alarm_camera',obs,(1045,315));pose(g,[(first,1005,130,1.23,0),(first+23,1005,90,1.44,0),(last,1005,0,1.80,0)]);return g,obs

