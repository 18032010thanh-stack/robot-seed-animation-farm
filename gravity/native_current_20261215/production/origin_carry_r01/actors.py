"""Source-specific carrying and lowering views in native world-space meshes.

The child palette, curl and sun-ray recipe continue frozen HOME373 people.py
(814fd8d1a1242c94fa0180449c0a1889ad2c8de503cb3d186bcbc6e1e7d7c19b).
The raised hands, long trousers, worried eyes and hidden/rear grip are new poses.
"""
import math
import bpy
from native import Canvas,mix
from support import Draw,keyed,ease,lerp,clamp,tint_object

INK='2D2938';SKIN='DEA16F';SHIRT='A29B80';CHILD='D7D8E2'

def limb(d,p,widths,color,outline=INK,w=1):
    normals=[]
    for i,q in enumerate(p):
        a=p[max(0,i-1)];b=p[min(len(p)-1,i+1)];x,y=b[0]-a[0],b[1]-a[1];r=math.hypot(x,y) or 1;normals.append((-y/r,x/r))
    left=[(q[0]+n[0]*s/2,q[1]+n[1]*s/2) for q,n,s in zip(p,normals,widths)]
    right=[(q[0]-n[0]*s/2,q[1]-n[1]*s/2) for q,n,s in zip(p,normals,widths)]
    d.path(left+right[::-1],color,outline,w)

def hand(d,x,y,s=1,angle=0,grip=False,color=SKIN):
    p=Draw(d.c,x,y,s,angle=angle)
    if grip:
        p.path('M -4 -1 L 2 -2 L 4 1 L 4 3 L 7 5 L 7 9 L 4 12 L 0 12 L -3 10 L -5 11 L -7 7 L -5 3 Z',color,INK,.8)
        p.line('M -3 4 L -1 7 L 2 7 M 1 2 L 3 5 M 3 4 L 5 7 M -4 8 L -1 10','865B46',.55)
    else:
        p.path('M -4 -2 L 3 -1 L 4 4 L 6 8 L 7 13 L 5 14 L 2 8 L 4 17 L 2 18 L -1 9 L 0 20 L -2 20 L -4 9 L -5 17 L -7 16 L -7 5 L -10 1 L -8 -2 L -5 2 Z',color,INK,.75)
        p.line('M -3 3 L 0 6 L 2 4 M -4 8 L 1 9','97694E',.5)

def head_front(d):
    d.path('M -8 -188 L -8 -178 L 8 -177 L 9 -190 Z','CD9467',INK,.7)
    d.path('M -13 -209 Q -10 -221 2 -220 Q 14 -218 15 -205 L 13 -193 L 8 -185 L -2 -184 L -11 -191 L -14 -202 Z','E2AA7C',INK,1)
    d.path('M -13 -209 Q -9 -222 3 -221 Q 14 -218 15 -207 L 11 -211 L 2 -213 L -5 -211 L -10 -205 L -11 -195 L -14 -202 Z','4A3530',INK,.8)
    d.path('M -13 -202 L -8 -204 L -7 -193 L -2 -186 L -9 -189 L -13 -196 Z','B17C5D',None)
    d.path('M 9 -201 L 12 -199 L 10 -191 L 5 -186 L -1 -184 L 2 -188 Z','C58B64',None)
    d.line('M -8 -204 Q -4 -206 -1 -204 M 4 -204 L 10 -203','44312E',1.05)
    d.line('M -7 -201 L -2 -200 M 5 -200 L 9 -201',INK,.75)
    d.line('M 1 -202 L -1 -196 L 3 -194 M -3 -190 Q 2 -188 6 -191','8A5D48',.65)
    d.ellipse(-13,-199,2,4,'D39A6D',INK,.55,n=32);d.ellipse(14,-198,1.5,3.5,'D39A6D',INK,.5,n=30)

def adult_front(d,f):
    phase=(f-2655)*math.tau/22;v=math.sin(phase)
    lf=(-9+10*v,-max(0,-v)*12);rf=(9-16*v,-max(0,v)*10)
    lk=(-13+5*v,-52-max(0,-v)*8);rk=(14-7*v,-53-max(0,v)*9)
    limb(d,[(-12,-103),lk,lf],[25,20,13],'9E9274',w=1.25)
    limb(d,[(12,-103),rk,rf],[25,21,14],'8E846A',w=1.25)
    limb(d,[(-18,-98),(-18+4*v,-58),(-13+10*v,-18-max(0,-v)*10)],[6,6,5],'71634F',None)
    limb(d,[(5,-98),(8-6*v,-63),(7-16*v,-17-max(0,v)*8)],[6,5,4],'70684E',None)
    d.line([(-23,-54),(lk[0],lk[1]+5),(-4,-54)],'645C4D',.75)
    d.line([(4,-54),(rk[0],rk[1]+6),(24,-54)],'645C4D',.75)
    for (x,y),sg in [(lf,-1),(rf,1)]:
        p=Draw(d.c,x,y)
        p.path('M -7 -37 Q 0 -40 7 -36 L 7 -10 L 11 -4 L 14 1 L 13 5 L -7 5 L -9 0 Z','211E1A',INK,1)
        p.path('M -5 -34 L -1 -35 L -2 -5 L 6 1 L -4 2 L -7 -1 Z','37332A',None)
        p.line('M -7 2 L 11 3','645A48',.7)
    # Torso, high collar and jacket seams are articulated independently of walk legs.
    d.path('M -8 -184 L 8 -184 L 12 -178 L 28 -176 Q 34 -170 32 -154 L 28 -108 L 25 -98 L -24 -98 L -27 -108 L -31 -156 Q -32 -172 -23 -176 L -13 -178 Z',SHIRT,INK,1.25)
    d.path('M -25 -174 L -16 -176 L -17 -149 L -13 -114 L -16 -101 L -25 -100 L -29 -155 Z','7C765F',None)
    d.path('M 19 -175 L 29 -173 L 31 -157 L 27 -109 L 24 -99 L 17 -100 L 20 -131 L 17 -151 Z','81795F',None)
    d.path('M -8 -184 L -12 -176 L -1 -170 L 3 -176 L 11 -173 L 8 -184 Z','AFA388',INK,.9)
    d.path('M -25 -103 L 26 -103 L 25 -97 L -24 -96 Z','252522',INK,.8)
    d.line('M 1 -172 L 3 -107 M -14 -159 Q -2 -149 9 -152 M -15 -133 L -5 -129 M 8 -127 L 17 -133 M -14 -112 L -7 -108','686451',.7)
    for y in [-161,-143,-124]:d.ellipse(3,y,.8,.9,'3A3932',None,n=18)
    # Visible left arm hangs and swings; the carry-side hand is behind the child head.
    ex=-31+v*2;wx=-29-v*4
    limb(d,[(-26,-171),(ex,-132),(wx,-100)],[16,15,12],SHIRT,w=1.2)
    limb(d,[(-31,-168),(ex-3,-132),(wx-3,-103)],[4,4,3],'7A725F',None)
    d.line([(wx-7,-104),(wx+6,-103)],'565143',1.1);hand(d,wx,-99,.62,angle=-.10-v*.08)
    limb(d,[(25,-173),(38,-178),(56,-157)],[17,17,11],SHIRT,w=1.1)
    d.line('M 31 -174 L 38 -172 L 45 -160','706852',.8)
    hand(d,55,-157,.65,grip=True)
    head_front(d)

def adult_rear(d,f):
    phase=(f-2655)*math.tau/22;v=math.sin(phase)
    lx=-12+10*v;rx=12-2*v;ll=max(0,v)*8;rl=max(0,-v)*8
    limb(d,[(-12,-102),(-12+4*v,-52),(lx,-ll)],[25,22,15],'252735',w=1.2)
    limb(d,[(12,-102),(15-2*v,-53),(rx,-rl)],[25,22,15],'1C2030',w=1.2)
    for x,y,bright in [(lx,-ll,True),(rx,-rl,False)]:
        p=Draw(d.c,x,y)
        p.path('M -8 -38 L 8 -38 L 8 -8 L 11 -1 L 11 5 L -6 6 L -10 1 L -8 -8 Z','141619',INK,1)
        if bright:p.path('M -8 -2 L 1 1 L 9 -1 L 11 4 L -5 6 L -10 1 Z','635843',None)
        else:p.path('M -5 -5 L 5 -8 L 10 -1 L 11 4 L 4 6 L -6 5 L -8 1 Z','665A43',None)
        p.line('M -7 -33 L -7 -8','7A7259',.8)
    d.ellipse(-12+4*v,-52,11,6,'837A5D',INK,.7,n=48)
    d.ellipse(15-2*v,-53,10,6,'8E8465',INK,.7,n=48)
    d.path('M -10 -184 L 10 -184 L 21 -178 Q 31 -173 31 -157 L 29 -113 L 24 -100 L -25 -100 L -30 -118 L -31 -161 Q -31 -175 -19 -178 Z','202435',INK,1.2)
    d.path('M -27 -130 Q -2 -121 29 -126 L 27 -109 L -27 -111 Z','292B40',None)
    d.path('M -25 -103 Q 0 -98 25 -103 L 25 -95 Q 0 -91 -25 -98 Z','817962',INK,.8)
    d.path('M -27 -112 Q -2 -107 28 -112 L 26 -105 Q -1 -101 -26 -106 Z','111823',INK,.7)
    limb(d,[(26,-172),(31,-135),(31,-103)],[17,16,12],'232738',w=1.1)
    d.line('M 30 -168 L 32 -141 M 25 -126 L 36 -126 M 25 -108 L 37 -108','4D4A50',.6)
    hand(d,32,-101,.63,color='AD7A57')
    # Carry elbow rises above the child's back head, then opens for placement.
    release=ease((f-2761)/8);elbow=(-52+24*release,-207+60*release);wrist=(-55+23*release,-child_z(f)-keyed(f,[(2738,0),(2750,8),(2760,18),(2769,-15)]))
    limb(d,[(-24,-172),elbow,wrist],[18,17,12],'222536',w=1.2)
    d.line([(-29,-173),elbow,(-54+22*release,wrist[1]+1)],'4C4951',.7)
    d.path('M -9 -189 L -10 -176 Q -8 -168 0 -168 Q 11 -169 12 -176 L 9 -191 Z','DF9C64',INK,.7)
    d.path('M -13 -211 Q -7 -222 4 -220 Q 15 -218 16 -204 L 14 -187 L 7 -183 L -5 -186 L -13 -197 Z','87583E',INK,1)
    d.path('M -13 -210 Q -7 -222 4 -220 Q 15 -218 16 -205 L 12 -202 L 4 -205 L -4 -201 L -10 -199 Z','3E2D2A',INK,.7)
    d.path('M -12 -199 L -4 -195 L 5 -195 L 14 -199 L 13 -189 L 7 -185 L -5 -187 Z','A9774F',None)
    d.line('M -11 -212 Q -4 -220 6 -217','8A714E',1)

def sun_back(d,x,y,s=1):
    # Outer ray geometry adapted from the immutable HOME373 sun_toy recipe.
    center=d.points([(x,y)])[0];p=Draw(d.c,center[0],center[1],d.sx*s,d.sy*s,angle=d.angle);pts=[]
    for j in range(24):
        a=-math.pi/2+j*math.tau/24;r=28 if j%2==0 else 17;pts.append((math.cos(a)*r,math.sin(a)*r))
    p.path(pts,'E5B23F',INK,1.5)
    p.ellipse(0,0,15,15,'EDC34E','AB7A2A',.6,n=64)
    p.ellipse(0,12,2.3,2.0,'F4D981','BC9239',.5,n=24)

def child_body(d,f,back=False):
    shirt='A8ABB7' if not back else 'CAC9D0';shadow='8E93A3' if not back else '9E9EAE'
    if back:sun_back(d,23,36,.50)
    settle=ease((f-2738)/31) if back else 0;hem=105+20*settle
    d.path(f'M -23 {hem-4} L 23 {hem-4} L 23 143 Q 12 149 3 145 L 0 {max(117,hem+7)} L -4 145 Q -15 149 -26 143 Z','8E94A5',INK,1.7)
    d.path('M -21 104 L -16 104 L -15 142 L -23 143 Z','737C91',None)
    d.path('M 4 104 L 9 105 L 10 144 L 4 145 Z','747D91',None)
    for x in [-15,13]:
        d.path([(x-6,143),(x+5,143),(x+5,153),(x+1,157),(x-4,156),(x-6,151)],CHILD,INK,1.5)
    if settle<.65:d.line('M -19 112 L -7 117 M -17 120 L -6 122 M 7 114 L 17 110 M 8 122 L 19 119','4D5267',1.1)
    shoulder=43+12*settle if back else 54;neck=30+6*settle if back else 36
    d.path(f'M -12 {neck} L 12 {neck} L 15 {shoulder-6} L 26 {shoulder} L 36 {hem} Q -1 {hem+6} -36 {hem-1} L -24 {shoulder+1} L -14 {shoulder-6} Z',shirt,INK,1.8)
    d.path(f'M -23 {shoulder+2} L -15 {shoulder-2} L -10 {hem-10} L 10 {hem+1} L -33 {hem-1} Z',shadow,None)
    d.path(f'M 14 {shoulder-2} L 23 {shoulder+1} L 35 {hem-2} L 25 {hem-1} L 17 {shoulder+18} Z',shadow,None)
    d.line(f'M -13 {shoulder-6} Q -1 {shoulder+4} 13 {shoulder-6} M -15 {hem-23} Q 0 {hem-18} 16 {hem-23}','767D90',.9)
    if back:
        limb(d,[(-23,43+12*settle),(-31-12*settle,35+13*settle),(-25-6*settle,27+7*settle)],[12,11,8],CHILD,w=1.5)
        limb(d,[(23,43+12*settle),(31+6*settle,33+13*settle),(27+4*settle,27+7*settle)],[12,11,8],CHILD,w=1.5)
    else:
        limb(d,[(-23,57),(-34,48),(-17,27)],[13,12,8],CHILD,w=1.4)
        limb(d,[(23,56),(32,44),(15,22)],[13,12,8],CHILD,w=1.4)

def child_head(d,f,back=False):
    angle=math.radians(keyed(f,[(2738,-30),(2745,-25),(2755,-12),(2765,5),(2769,15)])) if back else math.sin((f-2655)*.15)*.02
    q=Draw(d.c,d.x,d.y,d.sx,d.sy,angle)
    q.ellipse(0,0,37,39,CHILD,INK,2.1,n=120)
    q.path('M 10 -37 Q 36 -28 37 -3 Q 39 25 14 37 L -2 39 Q 23 26 24 1 Q 25 -24 10 -37 Z','AAA7C7',None)
    q.ellipse(0,0,37,39,None,INK,2.1,n=120)
    q.line('M -5 -39 Q -5 -55 4 -53 Q 11 -51 7 -46 Q 1 -43 -1 -49',INK,2.4)
    if back:
        q.line('M -32 -18 Q -24 -34 -8 -37','E8C992',1.3)
        return
    q.line('M -22 -17 L -9 -24 M 8 -25 L 22 -17 M -4 -28 L -3 -16 M 1 -28 L 2 -16','44485A',1.3)
    for x,y,angle in [(-14,-1,-.15),(14,0,.15)]:
        q.ellipse(x,y,10,11,'D2D4DC','42485C',1.1,angle=angle,n=60)
        q.ellipse(x+(-2 if x>0 else 2),y+4,3,4.5,'AEB5C7','42485C',.8,n=32)
        q.ellipse(x+(-2 if x>0 else 2),y+4.5,1.2,2,'42485C',None,n=24)
    q.path('M -9 16 Q -1 11 8 17 L 6 25 L -7 26 Z','55536B',INK,.8)
    q.path('M 29 -11 Q 25 -4 28 -1 Q 32 0 32 -4 Z','DADDE4','677087',.65)
    q.path('M -28 11 Q -31 17 -28 20 Q -24 20 -25 16 Z','DADDE4','677087',.6)

def child_z(f):
    return keyed(f,[(2738,172),(2745,165),(2750,157),(2755,143),(2760,131),(2765,119),(2769,110)])

def carry_child(d,f,back=False):
    child_body(d,f,back);child_head(d,f,back)
    if not back:
        sun_back(d,3,34,1)
        for x,angle in [(-16,-.5),(18,.5)]:
            p=Draw(d.c,d.x,d.y,d.sx,d.sy)
            # Fingers sit over the sun edge while its face points toward the child.
            p.path([(x-3,16),(x-1,13),(x+2,16),(x+3,21),(x+5,24),(x+3,27),(x,26),(x-2,21)],CHILD,INK,1)
            p.line([(x,17),(x+1,23)],'757C90',.6)

def put_world(c,collection,x,y,z=0,back=False):
    obj=c.mesh()
    for v in obj.data.vertices:
        xx,up,layer=v.co
        v.co=(x-xx if back else x+xx,y+layer*32 if back else y-layer*32,z+up)
    obj.data.update();return obj

def reflection(obj,collection):
    m=obj.data.copy();r=bpy.data.objects.new(obj.name+'_NATIVE_FLOOR_REFLECTION',m);collection.objects.link(r)
    for v in m.vertices:v.co.z=-v.co.z
    m.materials[0]=m.materials[0].copy();tint_object(r,.78,'1A1A28');r['reflection_method']='Native actor geometry mirrored across world floor Z=0'
    return r

def build_actors(collection,reflect_collection,f):
    back=f>=2738
    if not back:
        x=keyed(f,[(2655,400),(2685,420),(2700,435),(2715,465),(2737,497)])
        y=keyed(f,[(2655,-3),(2685,-140),(2700,-260),(2715,-420),(2737,-550)])
        child_offset=-154+math.sin((f-2655)*math.tau/22)*1.5
    else:
        x=keyed(f,[(2738,500),(2769,490)]);y=keyed(f,[(2738,-580),(2769,-850)]);child_offset=-child_z(f)
    adult=Canvas('CARRY_NATIVE_ADULT',collection,0,.05);d=Draw(adult)
    adult_rear(d,f) if back else adult_front(d,f)
    adult_obj=put_world(adult,collection,x,y,back=back)
    if back:
        # Source rear entry uses strong foreshortening at the foreground leg.
        # This view-specific deformation settles as the adult recedes.
        strength=1-ease((f-2738)/31)
        for v in adult_obj.data.vertices:
            z=v.co.z;delta=keyed(z,[(0,0),(50,25),(100,40),(180,22),(240,22)])
            v.co.z=z+strength*delta
        adult_obj.data.update()
    child_x=keyed(f,[(2738,-55),(2769,-58.5)]) if back else 55
    child=Canvas('CARRY_NATIVE_CHILD',collection,0,.04);d=Draw(child,child_x,child_offset,.70)
    carry_child(d,f,back)
    child_y=keyed(f,[(2738,-540),(2760,-720),(2769,-740)]) if back else y-2
    child_obj=put_world(child,collection,x,child_y,back=back)
    if not back:
        dark=keyed(f,[(2655,.95),(2688,.91),(2698,.22),(2710,0),(2737,0)])
        if dark:tint_object(adult_obj,dark,'101827');tint_object(child_obj,dark*.76,'263047')
    else:
        # The visible rear hand is placed over the back of the child's head.
        # We preserve the source occlusion, without inventing a grip on the curl.
        release=ease((f-2761)/8);hand_z=child_z(f)+keyed(f,[(2738,0),(2750,8),(2760,18),(2769,-15)])
        c=Canvas('CARRY_NATIVE_VISIBLE_REAR_HAND',collection,0,.04);q=Draw(c)
        hand(q,child_x+23*release,-hand_z,.63,grip=f<2765,color='8F5F43')
        h=put_world(c,collection,x,child_y+2,back=True);reflection(h,reflect_collection)
    reflection(adult_obj,reflect_collection);reflection(child_obj,reflect_collection)
    return {'adult_world':[x,y,0],'child_head_world':[x-child_x if back else x+child_x,child_y,-child_offset],'child_floor_clearance':-child_offset-156*.70,'native_floor_reflection':True}
