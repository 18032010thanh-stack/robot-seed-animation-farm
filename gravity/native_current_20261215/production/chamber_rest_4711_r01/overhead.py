"""Native authored overhead room and resting actor F4795..4885.

The source uses an illustrated camera change. Separate near/middle/wide native
projections preserve the circular head, limb contacts and room landmarks.
This is scoped camera-facing geometry with depth, not a claimed recovered3D
source camera. No source pixels, auto tracing or raster planes are involved.
"""
import math,random,re
import bpy

def projection(f,p):
    x,y=p;dx=x-320;dy=y-190
    if f<=4865:return(x,y)
    if f==4875:return(333+.62031*dx-.09773*dy,247+.07427*dx+.61226*dy)
    return(385+.16909*dx-.07421*dy,302+.04225*dx+.19747*dy)

def wide_room(R,first,last):
    A=R.A;D=R.D;shape=R.shape;line=R.line;start=set(bpy.data.objects)
    shape('overhead_room_base',[(-600,-500),(1500,-500),(1500,1000),(-600,1000)],'#282c48',None,z=-80)
    floor=[(-160,625),(385,235),(852,368),(1090,800),(-160,800)]
    ob=shape('overhead_floor_slab',floor,'#373a59','#23253e',2,z=-60);R.pigment(ob,'#373a59',.13,(.009,.014,.02))
    walls=[([(-420,-300),(380,-190),(385,235),(-170,630)],'#41405b'), ([(380,-190),(1210,-120),(852,368),(385,235)],'#45405b')]
    rng=random.Random(4885)
    for j,(q,color) in enumerate(walls):
        ob=shape('overhead_blue_steel_wall',q,color,'#26243c',1.2,z=-55+j*.1);R.pigment(ob,color,.17,(.018,.04,.02))
        for k in range(220):
            u=rng.uniform(.01,.99);v=rng.uniform(.01,.99);du=rng.uniform(.002,.018);dv=rng.uniform(.002,.022)
            pts=[D.qlerp(q,u,v),D.qlerp(q,min(.999,u+du),v-dv*.2),D.qlerp(q,min(.999,u+du*.8),min(.999,v+dv)),D.qlerp(q,max(.001,u-du*.3),min(.999,v+dv*.7))]
            D.batch_poly(A.p2(pts),rng.choice(['#555166','#676073','#3a3a54','#76707d','#38384f']),-54+j*.1,.38)
        for u in [.14,.29,.43,.57,.71,.86]:
            line('overhead_wall_vertical_panel',[D.qlerp(q,u,0),D.qlerp(q,u,1)],'#25253f',1.1,z=-53)
            for v in [.08,.14,.21,.28,.36,.43,.50,.58,.65,.72,.79,.87,.94]:
                x,y=D.qlerp(q,u+.008,v);D.batch_poly(A.p2([(x-1,y-1),(x+1,y-1),(x+1.2,y+1),(x-1,y+1.3)]),'#b1a4aa',-52,.6)
        for v in [.2,.4,.6,.8]:line('overhead_wall_horizontal_panel',[D.qlerp(q,0,v),D.qlerp(q,1,v)],'#2d2b46',1.1,z=-53)
    D.flush_batches()
    line('overhead_corner_spine','M380 -100 L385 235 L0 510','#25233e',8,z=-48)
    line('overhead_corner_glint','M391 -100 L396 226 L8 507','#615971',1.1,z=-47)
    line('overhead_floor_wall_skirt','M-80 553 L386 235 L851 367 L973 699','#282741',13,z=-46)
    line('overhead_floor_perimeter','M-60 573 L388 252 L835 382 L944 682','#65627c',2.2,z=-45)
    # Closed vault, projected ellipse, thick rim, radial locks and warning wedges.
    c=(37,348);rx=184;ry=127;rot=-33
    for rr,col in [(1.06,'#24243c'),(1.025,'#a47329'),(1.0,'#30304e'),(.93,'#626177'),(.86,'#32364f'),(.82,'#4e5271')]:R.ellipse('closed_vault_native_rim',*c,rx*rr,ry*rr,col,'#262942',1.5,z=-42+(1.06-rr)*6,rot=rot)
    def e(t,s=1):
        t=math.radians(t);a=math.radians(rot);x=rx*s*math.cos(t);y=ry*s*math.sin(t);return(c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a))
    for k in range(30):
        t=k*12
        if k%2==0:shape('vault_hazard_segment',[e(t,1.055),e(t+6,1.055),e(t+6,1.002),e(t,1.002)],'#c79837',None,z=-40.3)
        x,y=e(t,.90);R.ellipse('vault_ring_bolt',x,y,2.5,1.9,'#292d47','#858293',.45,z=-39.8,rot=rot)
    for dy in [-46,-5,45]:
        q=[(-138,dy-12),(134,dy-12),(134,dy+12),(-138,dy+12)];a=math.radians(rot);p=[(c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a)) for x,y in q];shape('vault_crossbeam',p,'#373c5c','#242740',1,z=-39)
    R.ellipse('vault_center_plate',*c,48,31,'#424965','#24283e',1.3,z=-38,rot=rot)
    for j in range(6):
        x,y=e(j*60,.43);R.ellipse('vault_native_lock',x,y,5,3.5,'#59617b','#262a43',.7,z=-37.8,rot=rot)
    # Small observation recess and nearby technical details.
    outer=[(269,181),(342,154),(352,219),(283,252)];q=[(279,187),(337,166),(343,214),(289,240)]
    shape('overhead_observation_recess',outer,'#1d2942','#151e35',1.6,z=-35)
    shape('overhead_observation_glass',q,'#26394e','#7992a6',1,z=-34)
    shape('overhead_observation_glass_shine',[(280,190),(283,211),(320,229),(328,225)],'#b5c5ce',None,z=-33.8,alpha=.28)
    shape('window_inner_sill',[(287,232),(329,214),(343,215),(291,243)],'#647485','#263d51',1,z=-33.6)
    shape('dark_square_above_recess',[(280,127),(310,115),(315,143),(286,154)],'#24283f',None,z=-34)
    # Native small technical marks remain deliberately unreadable at this scale.
    for row in range(13):
        for col in range(9):
            x=211+col*5.8+row*1.5;y=271+row*4.8-col*2.8
            line('small_wall_technical_mark',[(x,y),(x+2,y-1),(x+2.5,y+1)],'#b0b1c5',.65,z=-32,alpha=.55)
    for x in [409,424,439,451]:line('corner_vertical_conduit',[(x-25,-100),(x-9,204),(x,239)],'#23253f',2,z=-31)
    for y in [206,221]:line('rear_wall_pipe',[(408,y),(532,y+25),(700,y+70),(842,y+118)],'#23243d',3,z=-30)
    for x in range(534,561,4):line('gold_rear_vent',[(x,223),(x,250)],'#ad8141',2.3,z=-29)
    # Wide monitor, native stencil digits in a movable native aperture.
    oq=[(529,18),(746,34),(713,178),(523,152)];iq=[(540,29),(734,43),(702,163),(535,141)]
    shape('overhead_G100_monitor_bezel',oq,'#24243e','#181d31',2,z=-28)
    screen=set(bpy.data.objects);ob=shape('overhead_G100_monitor_screen',iq,'#183c47',None,z=-27)
    R.light_pool('monitor_inner_glow',625,98,140,100,[(first,.4),(last,.4)],'#7ac7c3',.35,z=-26.8)
    R.H.stencil('wide_monitor_G','G',546,78,39,'#d4f3ed',-25,'#193b47')
    line('wide_monitor_times','M578 91 L594 111 M593 88 L580 112','#d2ede8',6,z=-24.8)
    m=set(bpy.data.objects);R.H.stencil('wide_monitor_100','100',603,55,72,'#daf6f0',-24.7,'#1b3f49',.1);g=R.group('condensed_monitor_digits',set(bpy.data.objects)-m,(603,55));R.pose(g,[(first,603,55,1,0),(last,603,55,1,0)])
    for f in [first,last]:g.scale.x=.50;g.keyframe_insert('scale',frame=f)
    R.C.clip_materials(set(bpy.data.objects)-screen,A.p2(iq),'wide_monitor_aperture')
    R.ellipse('monitor_status_led',556,55,4,4,'#94cfd3',None,z=-24.6)
    t=R.text('overhead_Mikoff_mark','Mikoff',713,203,20,'#a198a8',-25,True);t.rotation_euler.z=math.radians(-12)
    for j in range(8):shape('wide_wall_warning',[(708+j*10,208+j*2),(714+j*10,209+j*2),(720+j*10,217+j*2),(714+j*10,216+j*2)],'#ba903b',None,z=-24)
    for xx in [887,904,921]:line('rear_right_vertical_pipe',[(xx,0),(xx-15,205),(xx-41,353)],'#24243e',3,z=-28)
    # Ground rings, scratches, central plate and cracks are geometry.
    for rr in [53,100,147,195,245]:R.ring('overhead_ground_rings',426,470,rr*1.06,rr*.74,'#65738a',1.0,z=-22,alpha=.45)
    for k in range(14):
        a=math.tau*k/14;x=426+math.cos(a)*280;y=470+math.sin(a)*208;line('overhead_floor_radial_division',[(426,470),(x,y)],'#6a778e',.9,z=-21.8,alpha=.35)
    R.light_pool('blue_floor_light',480,451,265,213,[(first,.52),(last,.52)],'#75b4d4',.48,z=-21)
    R.ellipse('floor_drop_impact_plate',426,470,28,23,'#526478','#233c54',1.2,z=-20)
    for k in range(13):
        a=k*math.tau/13;pts=[]
        for j,r in enumerate([27,42,66,91,120,152]):
            a1=a+rng.uniform(-.12,.12);pts.append((426+math.cos(a1)*r,470+math.sin(a1)*r*.8))
        line('impact_ground_crack',pts,'#17283e',.9,z=-19.8)
    for x,y,rx,ry in [(418,462,4,2.6),(434,473,3.5,2.6),(430,480,4,2.1)]:R.ellipse('floor_impact_indent',x,y,rx,ry,'#314257','#718aa0',.6,z=-19.5,rot=25)
    for k in range(80):
        x=rng.uniform(456,499);y=rng.uniform(449,487);r=rng.uniform(.4,1.1);R.ellipse('impact_scattered_native_particle',x,y,r,r,'#29425a',None,z=-19.4)
    root=R.group('overhead_room_camera_projection',set(bpy.data.objects)-start,(385,302))
    R.pose(root,[(first,320,190,5.3,0),(4865,320,190,5.3,0),(4875,333,247,3.05,0),(last,385,302,1,0)])
    return root

BODY={
 'far_leg':('M574 200 L643 204 L690 221 L763 250 L788 238 L808 279 L789 295 L758 282 L683 263 L630 257 L576 247 Z','#9399a9'),
 'far_leg_shade':('M600 229 L651 233 L689 244 L766 273 L786 267 L791 294 L760 281 L682 263 L630 257 L576 247 Z','#777f93'),
 'near_leg':('M567 245 L615 260 L661 289 L761 289 L781 278 L790 319 Q781 336 753 337 L665 333 L617 314 L556 284 Z','#9099a8'),
 'near_leg_shade':('M572 263 L625 289 L662 310 L756 315 L783 305 L790 319 Q781 336 753 337 L665 333 L617 314 L556 284 Z','#707c91'),
 'far_foot':('M769 240 Q768 219 775 218 Q782 221 783 237 L797 253 L808 281 Q811 292 800 294 L788 287 L780 269 Z','#d7d9e4'),
 'near_foot':('M759 286 Q758 270 767 270 L774 276 L777 295 L788 311 L784 326 Q774 333 768 325 L760 313 Z','#d5d7e4'),
 'far_arm':('M483 133 L527 115 Q538 110 553 117 L606 139 L641 145 L649 160 L632 169 L599 157 L548 145 L531 140 L494 163 Z','#e2e1eb'),
 'far_arm_shadow':('M499 148 L531 131 L549 137 L607 155 L636 159 L642 167 L631 169 L598 157 L548 145 L531 140 L494 163 Z','#aaaac3'),
 'far_hand':('M635 145 L647 149 L661 157 L676 163 Q683 167 676 171 L664 167 L674 173 Q676 178 671 178 L658 172 L665 179 Q664 183 660 180 L649 172 L649 178 Q646 181 642 175 L637 165 L629 162 Z','#dedeea'),
 'shirt':('M433 151 L460 139 L484 145 L506 168 L548 183 L597 196 L593 248 L578 297 L534 281 L487 274 L454 263 L420 269 L413 238 L425 207 Z','#9b9fac'),
 'shirt_shadow':('M433 173 L446 184 L451 225 L472 257 L516 270 L573 281 L583 249 L593 248 L578 297 L534 281 L487 274 L454 263 L420 269 L413 238 L425 207 Z','#7e879b'),
 'far_sleeve':('M451 143 Q467 126 484 132 L502 144 L498 167 L484 178 L462 164 Z','#989dab'),
 'near_sleeve':('M417 265 Q436 259 452 274 L458 298 L421 308 L412 289 Z','#959dac'),
 'near_arm':('M422 302 L454 297 L460 334 L481 361 L520 391 L515 411 L501 414 L466 389 L443 365 L432 342 Z','#dedeea'),
 'near_arm_shadow':('M431 308 L440 337 L454 359 L476 384 L510 406 L501 414 L466 389 L443 365 L432 342 L422 302 Z','#a5a8c1'),
 'near_hand':('M513 387 L524 386 L535 392 L548 390 Q556 390 556 396 Q554 400 540 399 L551 408 L567 417 Q574 421 569 424 L553 417 L567 428 Q570 433 564 433 L547 423 L560 437 Q562 442 556 440 L539 428 L548 441 Q548 446 542 442 L527 428 L518 421 L510 414 L504 405 Z','#dedeea'),
 'neck':('M392 176 Q411 182 432 161 L451 166 L453 203 Q449 240 429 259 L404 247 L392 225 Z','#d9d8e5')
}

def child_and_pad(R,first,last):
    A=R.A;D=R.D;body_start=set(bpy.data.objects)
    frames=[first,4865,4875,last]
    def paths(p):return {f:[projection(f,q) for q in A.points(p)] for f in frames}
    # The pad uses separately observed near/wide corners, not a transformed raster.
    pads=[('pad_dark_base',[(-120,-80),(360,-80),(210,397),(-150,358)],[(334,253),(412,268),(362,329),(307,315)],'#a47b43'),('pad_canvas',[(-109,-80),(351,-80),(204,379),(-141,345)],[(336,254),(408,270),(359,323),(312,311)],'#384a57'),('orange_cushion',[(-60,246),(216,259),(202,347),(-89,330)],[(320,301),(363,311),(354,323),(311,311)],'#a57338')]
    for i,(name,near,wide,col) in enumerate(pads):
        mid=[(near[j][0]*.53+wide[j][0]*.47,near[j][1]*.53+wide[j][1]*.47) for j in range(4)]
        D.Z=-10+i*.15;ob=R.morph(name,{first:near,4865:near,4875:mid,last:wide},col,'#24263f',1.5,80);R.pigment(ob,col,.10,(.01,.06,.03))
    # Broad native cloth folds, masked by the authored mat aperture in each pose.
    for p in ['M48 -40 L-25 201','M190 -40 L116 224','M270 5 L205 217']:
        D.Z=-8;R.morph('pad_canvas_fold',paths(p),None,'#71838d',7,70,False)
    shadow=set(bpy.data.objects)
    for name,(p,col) in BODY.items():
        if name.endswith('shade') or name.endswith('shadow') or name in ('neck','far_sleeve','near_sleeve'):continue
        q=[(x+24,y+18) for x,y in A.points(p)];D.Z=10;R.morph('lying_child_contact_shadow',paths(q),'#1b1f33',None,0,100)
    R.opacity(set(bpy.data.objects)-shadow,[(first,.5),(4830,.5),(4860,.30),(last,.3)],'resting_floor_contact')
    D.Z=20
    for key,(p,col) in BODY.items():R.morph('supine_child_'+key,paths(p),col,None if key.endswith('shade') or key.endswith('shadow') else R.INK,2.1,130)
    for p in ['M461 145 L470 161 M494 145 L487 167','M420 276 L449 273 M423 302 L449 296','M439 317 L444 342 L472 378 L507 401','M538 121 L547 136 L595 151','M594 206 L588 243 M643 221 L648 240 M675 226 L666 244','M664 294 L652 313 L662 327 M676 297 L668 318','M761 289 L772 302 M774 246 L786 261','M524 404 L541 420 M531 402 L548 415 M538 404 L555 416','M647 158 L661 166 M649 163 L659 171','M433 184 L429 207 L423 225 M413 240 L433 246']:
        for part in re.findall('[Mm][^Mm]*',p):
            D.Z=25;R.morph('resting_child_cloth_or_digit_detail',paths(part),None,'#77758f',1.05,80,False)
    # 100G follows the shirt-plane projection, preserving the actual value.
    cursor=0
    for ch in '100G':
        for j,p in enumerate(R.H.GLYPHS[ch]):
            q=[(484-y*.35,177+(x+cursor)*.35) for x,y in A.points(p)];D.Z=27+j*.03;R.morph('resting_shirt_100G',paths(q),'#545c6b' if j==0 else '#9b9fac',None,0,80)
        cursor+=36
    for ob in set(bpy.data.objects)-body_start:
        if ob.type=='CURVE' and ob.data.bevel_depth>0:
            width=ob.data.bevel_depth
            for f,s in [(first,1),(4865,1),(4875,.61),(last,.19)]:ob.data.bevel_depth=width*s;ob.data.keyframe_insert('bevel_depth',frame=f)
    head=R.round_head(first,last,{first:0,4797:.4,4800:1,last:1},'supine_child_round_head')
    R.pose_head(head,[(first,320,190,.85,70),(4865,320,190,.85,70),(4875,333,247,.49,62),(last,385,302,.155,45)],(15,-61),.70)
    return head

def build(R,first=4795,last=4885):
    room=wide_room(R,first,last);head=child_and_pad(R,first,last)
    pool=R.light_pool('moving_warm_flashlight_floor_pool',448,270,520,300,[(first,.96),(4820,.96),(4830,.84),(4845,.42),(4860,0),(last,0)],'#fff0ba',.78,z=8)
    for f,x,y in [(first,448,270),(4820,448,270),(4830,285,370),(4845,-110,390),(4860,-620,350),(last,-620,350)]:
        pool.location.x=R.D.xyz((x*2,y*2),0)[0];pool.location.y=R.D.xyz((x*2,y*2),0)[1];pool.keyframe_insert('location',frame=f)
    return {'room':room,'head':head}
