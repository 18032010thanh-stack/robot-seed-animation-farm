"""Reusable native screen-space carry rig; source images are never loaded.

Joint centers, projected limb shortening and boot-facing controls are authored
per action phase. The late approach holds its flight pose instead of easing to
the standing pose. F231 starts with only a soft knee, after the existing cut.
"""
from math import sin, cos, radians, hypot, sqrt, atan2, degrees, pi


def mix(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(mix(x, y, t) for x, y in zip(a, b))
    return a + (b-a)*t


def key(frame, rows):
    if frame <= rows[0][0]: return rows[0][1]
    for (fa,a),(fb,b) in zip(rows,rows[1:]):
        if frame <= fb: return mix(a,b,(frame-fa)/(fb-fa))
    return rows[-1][1]


def add(a,b): return (a[0]+b[0],a[1]+b[1])
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def mul(a,s): return (a[0]*s,a[1]*s)
def length(a): return hypot(*a)
def unit(a):
    d=length(a); assert d>1e-9
    return mul(a,1/d)
def rotate(a,angle):
    c,s=cos(radians(angle)),sin(radians(angle))
    return (a[0]*c-a[1]*s,a[0]*s+a[1]*c)


def state(frame):
    assert 231 <= frame <= 308
    return {
      'frame':frame,
      'flight':key(frame,[(231,.10),(243,.13),(250,.30),(254,.85),(256,1.),(268,1.),
                          (269,1.),(280,.94),(292,.88),(300,.86),(308,.86)]),
      'boot_facing':key(frame,[(231,.03),(243,.05),(250,.10),(254,.90),(256,1.),(308,1.)]),
      'body_projection':key(frame,[(231,1.),(250,1.),(256,.62),(260,.38),(268,.55),
                                  (269,.75),(280,.88),(292,1.),(308,1.)]),
      'front_foreshortening':key(frame,[(231,0.),(250,0.),(254,.3),(268,.9),
                                       (269,1.),(280,.5),(292,0.),(308,0.)]),
      'free_wrist':key(frame,[(231,(-66,-245)),(243,(-66,-253)),(250,(-66,-275)),
                             (256,(-90,-360)),(260,(-105,-350)),(268,(-155,-310)),
                             (269,(-145,-314)),(280,(-100,-310)),(292,(-65,-315)),
                             (300,(-55,-312)),(308,(-52,-312))]),
      'free_elbow':key(frame,[(231,(-76,-353)),(250,(-79,-365)),(256,(-118,-405)),
                             (268,(-152,-408)),(269,(-145,-408)),(280,(-122,-390)),
                             (292,(-90,-373)),(300,(-84,-373)),(308,(-82,-373))]),
      'carry_projection':key(frame,[(231,.85),(250,.90),(254,1.20),(268,1.10),
                                   (269,.70),(280,.85),(292,1.0),(308,1.0)]),
      'camera_zoom':key(frame,[(231,1.),(243,1.22),(250,1.),(308,1.)]),
      'receiver_back':254<=frame<=268,
      'receiver_face_width':key(frame,[(231,1.),(269,1.),(280,.85),(292,.22),(300,.04),(308,.04)]),
    }


def actor_poses(frame, frozen_poses):
    grey,gold=frozen_poses(frame)
    if 251<=frame<=268:
        grey=key(frame,[(250,(805,755,1.03,2)),(253,(995,590,.60,1)),
                        (256,(976,470,.43,0)),(260,(1068,402,.38,0)),
                        (268,(1122,225,.29,0))])
        gold=key(frame,[(250,(645,695,1.02,3)),(253,(900,775,.60,3)),
                        (256,(920,620,.43,-4)),(260,(1271.97,323.14,.33,-100)),
                        (268,(1228.70,271.79,.31,-25))])+(state(frame)['flight'],)
    return grey,tuple(gold[:4])+(state(frame)['flight'],)


def mapped(point, state):
    x,y=point
    if y>-470: y=-470+(y+470)*state['body_projection']
    return x,y


def knee_controls(side, s):
    f=s['flight']; close=s['front_foreshortening']
    if side=='left':
        h=(-29,-276); k=mix((-9,-158),(-21,-166),f)
        a=mix((-36,-53),(-39,-102),f); sole=mix((-31,-18),(-42,-55),f)
    else:
        h=(25,-276); k=mix((45,-151),(42,-160),f)
        a=mix((40,-51),(35,-90),f); sole=mix((43,-15),(31,-41),f)
    # The close front view exposes bent shins/soles while shortening their
    # projection. This remains a persistent flight control through F308.
    k=(k[0],k[1]-24*close);a=(a[0],a[1]-54*close);sole=(sole[0],sole[1]-57*close)
    return {'hip':mapped(h,s),'knee':mapped(k,s),'ankle':mapped(a,s),
            'sole':mapped(sole,s),'sole_facing':s['boot_facing'],
            'anatomical_knee_flex_degrees':mix(12,62,f)}


def elbow_ik(shoulder,wrist,s):
    upper=125*s['carry_projection'];lower=115*s['carry_projection']
    delta=sub(wrist,shoulder);distance=length(delta)
    assert abs(upper-lower)+1e-6<distance<upper+lower-1e-6, ('Unreachable carry joint',s['frame'],distance,upper+lower)
    along=(upper*upper-lower*lower+distance*distance)/(2*distance)
    height=sqrt(max(0.,upper*upper-along*along));v=unit(delta)
    # Keep the elbow on the outside of the silhouette, with a continuous
    # branch across the turn. No independent wrist/hand pose is sampled.
    elbow=add(add(shoulder,mul(v,along)),mul((-v[1],v[0]),-height))
    return elbow,upper,lower


def limb_outline(points,radii):
    # One continuous native contour follows the same three joint centers.
    # Hermite tangents remove the miter corners; rounded endpoint caps fill
    # the actual shoulder overlap and cuff contact, without moving a joint.
    tangents=[sub(points[1],points[0]),mul(sub(points[2],points[0]),.5),sub(points[2],points[1])]
    centers=[];directions=[];widths=[]
    for segment in range(2):
        a,b=points[segment:segment+2];ta,tb=tangents[segment:segment+2]
        for j in range(11 if segment==1 else 10):
            t=j/10;t2=t*t;t3=t2*t
            center=add(add(mul(a,2*t3-3*t2+1),mul(ta,t3-2*t2+t)),
                       add(mul(b,-2*t3+3*t2),mul(tb,t3-t2)))
            tangent=add(add(mul(a,6*t2-6*t),mul(ta,3*t2-4*t+1)),
                        add(mul(b,-6*t2+6*t),mul(tb,3*t2-2*t)))
            centers.append(center);directions.append(unit(tangent));widths.append(mix(radii[segment],radii[segment+1],t))
    normals=[(-v[1],v[0])for v in directions]
    left=[add(p,mul(n,r))for p,n,r in zip(centers,normals,widths)]
    right=[add(p,mul(n,-r))for p,n,r in zip(centers,normals,widths)]
    end_angle=atan2(directions[-1][1],directions[-1][0]);start_angle=atan2(directions[0][1],directions[0][0])
    endcap=[add(points[-1],(radii[-1]*cos(end_angle+pi/2-j*pi/12),radii[-1]*sin(end_angle+pi/2-j*pi/12)))for j in range(1,13)]
    startcap=[add(points[0],(radii[0]*cos(start_angle-pi/2-j*pi/12),radii[0]*sin(start_angle-pi/2-j*pi/12)))for j in range(1,13)]
    return left+endcap+list(reversed(right[:-1]))+startcap


def round_polygon(points,radius):
    rounded=[]
    for i,p in enumerate(points):
        previous=points[i-1];following=points[(i+1)%len(points)]
        a=add(p,mul(unit(sub(previous,p)),min(radius,length(sub(previous,p))*.3)))
        b=add(p,mul(unit(sub(following,p)),min(radius,length(sub(following,p))*.3)))
        rounded.append(a)
        for j in range(1,7):
            t=j/6;u=1-t;rounded.append(add(add(mul(a,u*u),mul(p,2*u*t)),mul(b,t*t)))
    return rounded


def clip_horizontal(points,boundary,keep_above):
    result=[]
    def inside(p):return p[1]>=boundary if keep_above else p[1]<=boundary
    for a,b in zip(points,points[1:]+points[:1]):
        ia,ib=inside(a),inside(b)
        if ia:result.append(a)
        if ia!=ib:
            t=(boundary-a[1])/(b[1]-a[1]);result.append(mix(a,b,t))
    clean=[]
    for p in result:
        if not clean or length(sub(p,clean[-1]))>1e-7:clean.append(p)
    if len(clean)>1 and length(sub(clean[0],clean[-1]))<1e-7:clean.pop()
    return clean


def projected_area(points):
    return abs(sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(points,points[1:]+points[:1])))/2


class HeroPainter:
    def __init__(self, base, s, contact, frozen):
        self.base,self.s,self.contact,self.frozen=base,s,contact,frozen
        self.name=base.name;self.scale=base.scale
        self.legs_drawn=False;self.free_drawn=False;self.carry_drawn=False;self.hips=None
        self.records={}
    def points(self,points):
        if isinstance(points,str):points=self.frozen.D.path(points)
        return [mapped(p,self.s)for p in points]
    def xy(self,p):return self.base.xy(mapped(p,self.s))
    def inverse(self,p):return self.base.inverse(p)
    def poly(self,name,points,color,stroke='#262333',width=2.5,alpha=1):
        if name=='hips':
            self.hips=(self.points(points),color,stroke,width,alpha);return
        if name=='far_arm':self.free_arm();return
        if name=='hanging_fist':return
        if name=='gripping_arm':self.carry_arm();return
        if name=='grip_hand':return
        if any(name.startswith(side+'_')for side in ['left','right']) and any(token in name for token in ['_leg','_boot']):
            if not self.legs_drawn:self.legs()
            return
        return self.base.poly(name,self.points(points),color,stroke,width,alpha)
    def line(self,name,points,color=None,width=1.3,alpha=1,strength=1):
        if name in {'knuckle','gripping_elbow','gold_cuff','grip_finger'}:return
        if name in {'left_gold_boot_band','right_gold_boot_band'}:return
        if self.legs_drawn and name in {'left_gold_seam','right_gold_seam'}:return
        return self.base.line(name,self.points(points),color or self.frozen.INK,width,alpha,strength)
    def direct_poly(self,name,points,color,stroke=None,width=2.5):
        return self.base.poly(name,points,color,stroke if stroke is not None else self.frozen.INK,width)
    def legs(self):
        self.legs_drawn=True;M=self.frozen;s=self.s
        for side in ['left','right']:
            c=knee_controls(side,s);h,k,a,sole=(c[t]for t in ['hip','knee','ankle','sole'])
            self.direct_poly('carry_'+side+'_leg',limb_outline([h,k,a],[23,21,18]),M.WHITE)
            self.base.poly('carry_'+side+'_leg_shadow',limb_outline([add(h,(-9,0)),add(k,(-8,0)),add(a,(-7,0))],[9,9,7]),M.SHADE,None)
            self.base.line('carry_'+side+'_gold_seam',[add(h,(12,0)),add(k,(11,0)),add(a,(10,0))],M.GOLD,2.5)
            f=c['sole_facing'];project=s['body_projection']
            # A single linked boot contour includes ankle, heel and sole.
            # The sole stays visible through the facade approach.
            top=a;bottom=add(sole,(0,39*max(project,.72)))
            toe=mix((36,4),(0,0),f)
            boot=[add(top,(-24,-8)),add(top,(23,-7)),add(sole,(26,-8)),
                  add(bottom,(22+toe[0],-12)),add(bottom,(22+toe[0],0)),add(bottom,(-22,1)),add(sole,(-25,-4))]
            boot=round_polygon(boot,6)
            self.direct_poly('carry_'+side+'_boot',boot,M.WHITE)
            self.base.line('carry_'+side+'_boot_band',[add(top,(-24,-8)),add(top,(23,-7))],M.GOLD,6)
            # The visible pad belongs to the plantar surface: a rounded toe
            # and heel filling the boot bottom, not an oval badge on its front.
            ry=mix(2.5,31.5,f)*max(project,.72)
            # Derive the pad from the lower boot envelope itself. Profile-to-
            # sole foreshortening cannot push the pad outside the footwear.
            pad=clip_horizontal(boot,bottom[1]-2*ry-2,True)
            pad=clip_horizontal(pad,bottom[1]-2,False)
            center=(sum(p[0]for p in pad)/len(pad),sum(p[1]for p in pad)/len(pad))
            points=[(center[0]+(p[0]-center[0])*.90,center[1]+(p[1]-center[1])*.92)for p in pad]
            points=round_polygon(points,min(3,ry*.25))
            self.direct_poly('carry_'+side+'_boot_sole',points,'#b6b2cc',M.INK,1.7)
            c['native_sole_object']=self.name+'_carry_'+side+'_boot_sole'
            c['native_boot_object']=self.name+'_carry_'+side+'_boot'
            c['native_leg_object']=self.name+'_carry_'+side+'_leg'
            c['authored_sole_area']=projected_area(points);self.records[side+'_leg']=c
        if self.hips:
            points,color,stroke,width,alpha=self.hips
            self.base.poly('hips',points,color,stroke,width,alpha)
    def free_arm(self):
        if self.free_drawn:return
        self.free_drawn=True;M=self.frozen;s=self.s
        shoulder=mapped((-48,-462),s);elbow=s['free_elbow'];wrist=s['free_wrist']
        self.direct_poly('carry_free_arm',limb_outline([shoulder,elbow,wrist],[20,17,12]),M.WHITE)
        self.base.poly('carry_free_arm_shadow',limb_outline([add(shoulder,(-8,0)),add(elbow,(-7,0)),add(wrist,(-5,0))],[7,6,4]),M.SHADE,None)
        v=unit(sub(wrist,elbow));n=(-v[1],v[0]);cuff=add(wrist,mul(v,-9))
        self.base.line('carry_free_cuff',[add(cuff,mul(n,-13)),add(cuff,mul(n,13))],M.GOLD,5)
        points=[(-12,-7),(6,-10),(14,-2),(17,8),(7,19),(-7,16),(-14,6)]
        angle=degrees(atan2(v[1],v[0]))-90
        self.direct_poly('carry_free_fist',[add(wrist,rotate(p,angle))for p in points],'#d2ba97',M.INK,1.7)
        for x in [-7,-1,5]:self.base.line('carry_free_knuckle',[add(wrist,rotate((x,5),angle)),add(wrist,rotate((x+1,13),angle))],'#795f50',.8)
        self.records['free_arm']={'shoulder':shoulder,'elbow':elbow,'wrist':wrist}
    def carry_arm(self):
        if self.carry_drawn:return
        self.carry_drawn=True;M=self.frozen;s=self.s
        shoulder=mapped((45,-462),s);wrist=self.base.inverse(self.contact)
        elbow,upper,lower=elbow_ik(shoulder,wrist,s);v=unit(sub(wrist,elbow));n=(-v[1],v[0])
        self.direct_poly('carry_gripping_arm',limb_outline([shoulder,elbow,add(wrist,mul(v,-6))],[22,18,13]),M.WHITE)
        self.base.poly('carry_gripping_arm_shadow',limb_outline([add(shoulder,(-7,0)),add(elbow,(-6,0)),add(add(wrist,mul(v,-6)),(-4,0))],[7,6,4]),M.SHADE,None)
        cuff=add(wrist,mul(v,-15));self.base.line('carry_grip_cuff',[add(cuff,mul(n,-15)),add(cuff,mul(n,15))],M.GOLD,7)
        hand=[(-17,-8),(-13,-22),(4,-25),(17,-15),(23,-3),(17,8),(-8,8)]
        self.direct_poly('carry_neck_grip_hand',[add(wrist,p)for p in hand],'#d6bc98',M.INK,1.8)
        for dy in [-9,-3,3]:self.base.line('carry_contact_finger',[add(wrist,(5,dy)),add(wrist,(17,dy+2))],'#806455',.8)
        self.records['carry_arm']={'shoulder':shoulder,'elbow':elbow,'wrist':wrist,
            'upper_projected_length':upper,'lower_projected_length':lower,
            'world_contact':self.contact,'native_hand_object':self.name+'_carry_neck_grip_hand'}


class ReceiverPainter:
    FACE={'brow_left','brow_right','eye_left','eye_right','mouth','brow','eye'}
    FRONT_BODY={'sternum','pectoral_left','pectoral_right','ribs'}
    def __init__(self,base,s,frozen):self.base,self.s,self.frozen=base,s,frozen
    def transformed(self,name,points):
        if isinstance(points,str):points=self.frozen.D.path(points)
        if name in self.FACE and self.s['frame']>=269:
            w=self.s['receiver_face_width'];shift=(1-w)*48
            return [(x*w+shift,y)for x,y in points]
        return points
    def poly(self,name,points,color,stroke='#262333',width=2.5,alpha=1):
        if self.s['receiver_back'] and name in self.FACE:return
        return self.base.poly(name,self.transformed(name,points),color,stroke,width,alpha)
    def line(self,name,points,color=None,width=1.3,alpha=1,strength=1):
        if self.s['receiver_back'] and (name in self.FACE or name in self.FRONT_BODY):return
        if name in self.FRONT_BODY and self.s['frame']>=269:alpha*=self.s['receiver_face_width']
        return self.base.line(name,self.transformed(name,points),color or self.frozen.INK,width,alpha,strength)
    def ellipse(self,name,*args,**kwargs):return self.base.ellipse(name,*args,**kwargs)
    def xy(self,p):return self.base.xy(p)


def contains(point, polygon):
    x,y=point;inside=False
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside
