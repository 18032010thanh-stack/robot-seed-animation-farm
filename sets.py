from props import shutter as door_slats
from props import *
from stage import *
import stage as st
import os,json
V=Vector
wall='cbc4b7';dark='252730'
def env(clear=False):
    S=st.S;nt=S.world.node_tree
    t=nt.nodes.new('ShaderNodeTexEnvironment')
    t.image=D.images.load(os.path.abspath('assets/Park.hdr'))
    t.location=(-420,0)
    nt.links.new(t.outputs[0],nt.nodes['Background'].inputs[0])
    nt.nodes['Background'].inputs[1].default_value=.58
    if clear:
        sky=nt.nodes.new('ShaderNodeTexEnvironment');sky.image=D.images.load(os.path.abspath('assets/Sky.hdr'))
        sky.location=(-440,-310)
        sel=nt.nodes.new('ShaderNodeMixRGB');sel.location=(-105,60)
        rays=nt.nodes.new('ShaderNodeLightPath');rays.location=(-412,270)
        nt.links.new(rays.outputs['Is Camera Ray'],sel.inputs[0])
        nt.links.new(t.outputs[0],sel.inputs[1]);nt.links.new(sky.outputs[0],sel.inputs[2])
        nt.links.new(sel.outputs[0],nt.nodes['Background'].inputs[0])
    l=D.lights.new('Rim sun','SUN');l.energy=3.4;l.angle=.13;l.color=lin('fff0d8')[:3]
    o=D.objects.new('Sun',l);S.collection.objects.link(o);o.location=(-6,-5,9);look(o,(0,0,0))
def window(x,y,z,w,h):
    box((x,y,z),(w+.14,.15,h+.14),dark,.022)
    box((x,y-.09,z),(w,.04,h),mat('505b69',.098,.91),.01)
    box((x,y-.124,z-h*.5),(w+.2,.22,.08),'9c9896',.01)
    for j in (-1,1):box((x+.21*w*j,y-.139,z),(.036,.04,h),dark)
    box((x,y-.147,z+.22*h),(w,.033,.033),dark)
def road(w):
    box((0,0,-.123),(160,55,.163),mat('6a863e',.88,0,4))
    box((0,-6.7,-.11),(120,5.8,.19),mat('49484a',.88,0,5))
    for i in range(-5,6):
        box((i*3,-6.69,.001),(1.65,.09,.004),'fff0bd')
        for y in [-9.97,-3.41]:box((i*3,y,.016),(2.993,.88,.077),mat('c7c2b4',.82,0,3),.012)
    for i in range(4):
        box((0,-2.615+i*.81,0),(w+1.24,.804,.076),mat('acaba5',.76,0,3),.006)
    for x in (-1,1):
        for j in range(12):
            cyl((x*(.5*w+.75),1+j*.3,.29),.031,.65,mat('888e65',.7,0,5),n=9)
        tree(x*(.5*w+1.9),.9,5.9,True)
        tree(x*(.5*w+3.2),4.4,7.9,True)
        for j in range(8):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.36,location=(x*(.5*w+.67),.27+j*.58,.21))
            bpy.context.object.data.materials.append(mat('496332',.84,0,7))
def exterior(key):
    env(key!='lawn')
    if key=='lawn':
        box((0,2,-.1),(15,32,.18),mat('597934',.88,0,2))
        for i in range(9):box((.5,1.86*i,0),(2.2,1.847,.03),mat('c5bcae',.7,0,5),.005)
        tree(-2.28,2.9,5.9);tree(2.82,5.1,6.5)
        cam((0,-2,1.52),(0,4,1.95),29)
        return
    n=dict(double=2,triple=3,shed=1)[key]
    w=n*3.25+.44;road(w)
    for side in (-1,1):
        for j in range(15):
            x=side*(w*.5+1+j*.54)
            box((x,3.6,.64),(.53,.14,1.29),mat('80705a',.75,0,3),.008)
        for j in range(3):
            box((side*(w*.5+3+j*2.8),7,1.6),(2.81,3.74,3.24),mat('b6ae9d',.78,0,3))
        box((side*(w*.5+5.8),6.8,3.28),(9.3,4.46,.17),'333435')
    for j in (-1,1):
        box((j*(w*.5+4.1),-3.86,.026),(6.91,.16,.113),'aeaaa2',.009)
    masonry=mat('e1dccf',.64,0,4)
    wood=mat('a36a45',.68,0,5)
    black=mat('25262b',.33,.64,3)
    steel=mat('726e64',.68,.39,4)
    box((0,3,1.58),(w,6,3.16),masonry if n!=1 else steel,.022)
    for i in range(n):
        x=(i-(n-1)/2)*3.25
        if n==1:
            for j in range(39):box((-w/2+j*.096,-.046,1.55),(.061,.082,3.1),steel,.005)
        for j in [-1,1]:
            box((x+j*1.47,-.14,1.32),(.16,.23,2.64),black if n!=2 else masonry,.016)
            box((x+j*1.546,-.245,2.12),(.12,.11,.36),black,.018)
            box((x+j*1.546,-.31,2.12),(.071,.04,.26),mat('ffdb98',.3,0,0,2),.012)
        door=door_slats(x,-.128,2.79,2.61,.03,['','625d59','d6d1c9','39373a'][n])
        for z in [.57,1.11,1.65,2.19]:
            box((x,-.203,z),(2.8,.024,.022),dark)
        if n!=1:
            for j in range(4):window(x-1.008+j*.673,-.23,2.252,.485,.207)
        else:
            box((0,-.239,2.905),(2.09,.08,.44),'702724',.018)
            label('ONE CAR ONLY',(0,-.293,2.91),.25,'fff4d1')
            for j in [-1,1]:
                box((1.7*j,-.163,.34),(.2,.14,.68),mat('a55227',.8,0,5))
            for x1 in (-2.27,2.23):
                cyl((x1,-.8,.448),.071,.94,'c9872a',b=.012)
                for z in (.5,.73):cyl((x1,-.8,z),.072,.097,'29292c')
    if n==1:
        box((0,2.6,3.25),(w+.46,6.3,.19),black,.035)
        for x in [-3.4,4]:
            for i in range(13):box((x-.91+i*.157,.5,.736),(.148,.117,1.51),wood,.008)
        rod((3.14,2,0),(3.14,2,6.2),.114,wood)
        box((3.14,2,5.65),(1.22,.15,.112),black)
        for j in (-1,0,1):
            for k in range(-4,5):
                def wire(u):return (3.14+.45*j+u*2.7,2+u,5.75+.015*u*u-.066*u)
                rod(wire(k),wire(k+1),.011,black,6)
        tires(-2.37,.15,3)
    if n==2:
        box((1.41,4.9,2.72),(w+3.3,6.45,5.5),masonry,.018)
        for j in range(42):
            box((1.41,1.63,.06+j*.129),(w+3.3,.1,.124),masonry,.004)
        for x in [-1.86,.22,2.32,4.49]:window(x,1.501,4.27,1.245,1.63)
        window(5,1.52,1.4,1.19,1.71)
        for x in (-1,1):
            box((x*1.79,2.93,3.723),(4.068,6.76,.185),black,.022,(0,x*.34,0))
            box((x*1.79,-.458,3.723),(4.099,.135,.22),wall,.011,(0,x*.34,0))
        mesh('Gable',[(-3.6,-.021,3.075),(3.6,-.021,3.075),(0,-.021,4.28)],[(0,1,2)],masonry)
        for j in [-1,1]:box((1.41,4.9+1.9*j,6.093),(w+4.01,4.27,.22),black,.017,(-j*.34,0,0))
    if n==3:
        box((.22,3.45,4.63),(w+.2,6.42,2.92),masonry,.017)
        box((0,2.64,3.16),(w+.79,6.68,.32),black,.02)
        box((.22,2.92,6.2),(w+1,7.25,.31),masonry,.018)
        window(-1.84,.106,4.64,6.2,2.46)
        for i in range(35):box((1.48+i*.102,-.01,4.66),(.068,.3,2.9),wood,.007)
        for i in range(10):box((-4.74+i*.645,-.62,3.814),(.049,.052,1.08),black)
        for z in (3.53,3.73,3.93,4.17,4.33):box((-1.852,-.62,z),(5.81,.042,.045),black)
    distance=[0,8.1,12.7,16.6][n]
    cam(([-1,-2.19,2.9,-3.12][n],-distance,1.41),(0,0,1.5+.18*n),[0,31,30,28][n])
def Garage(clutter):
    # one fixed shell for all three time-lapse states
    world('c3ddff',.55)
    con=mat('9c9385',.84,0,2);steel=mat('41424b',.33,.54,4)
    box((0,1,-.12),(7,12,.22),mat('8c8883',.54,.16,3))
    box((0,5.45,2.43),(7,.18,4.86),con)
    for side in [-1,1]:
        box((side*3.21,1,2.43),(.16,10,4.86),con)
        for j in range(4):
            box((3.045*side,-2+j*2.25,2.36),(.18,.17,4.72),steel,.016)
        for z in (1,1.16,3.85):rod((3.01*side,-1,z),(3.01*side,5.32,z),.028,steel)
    for k in range(4):
        y=.21+k*1.23
        box((3.108,y,2.49),(.072,1.155,2.21),steel)
        for a in (-.273,.273):
            for b in (-.78,-.26,.26,.78):
                box((3.05,y+a,2.49+b),(.03,.513,.486),mat('fff3d5',.4,0,0,2.1))
        light((2.965,y,2.49),(-2,y+1,.6),128,1.12,'fff1da',2.12)
    box((0,1,4.75),(6.5,10,.18),steel)
    for i in range(5):
        y=i*1.71-1.7;box((0,y,4.45),(6.36,.12,.27),steel)
        if i%2:lamp(-.6,y,4.24,2.4,.105,0,72)
    for x in (-1.83,1.83):box((x,5.25,2.33),(.26,.26,4.72),steel)
    for y in [.92,4.2]:rod((-2.83,y,4.21),(2.83,y,4.21),.051,'963726')
    toolbox(-2.21,3.53);tires(2.26,3.4)
    for k in range(4):
        box((-2.59,1.09,.14+.58*k),(.72,2.51,.062),steel)
    for y in [-.13,2.31]:
        for x in [-2.91,-2.26]:box((x,y,1),(.062,.062,2.02),steel)
    if clutter:
        cardboard=mat('a77a4b',.83,0,4)
        for j in range(24 if clutter==2 else 8):
            x=U(-2,2);y=U(.35,4.52)
            if clutter==1 and x>-.1:continue
            w=U(.44,.76);r=U(-.37,.35)
            for k in range(random.randint(1,3)):
                z=(k+.5)*.438
                box((x,y,z),(w,.477,.438),cardboard,.01,(0,0,r))
                box((x,y,z+.002),(.102,.48,.44),mat('c39b64',.43),.003,(0,0,r))
        for i in range(42 if clutter==2 else 14):
            box((U(-2.1,1.85),U(-1.25,4.51),U(.02,.12)),(U(.27,1.56),.121,.044),random.choice(['70533b','a57143','a9aeb5']),.011,(U(-.2,.2),.08,U(-1,1)))
        for j in range(3 if clutter==2 else 1):
            tires(-1.65+j*1.5,.67+j*.13,random.randint(2,4))
    else:
        box((0,2,.014),(3.39,5.38,.048),steel,.014)
        for j in [-1,1]:
            box((1.61*j,2,.045),(.124,5.27,.018),'f1af3a')
            for i in range(22):stripe(1.61*j,-.51+.235*i,.056,.145,.077,'161723',.38)
            box((.98*j,2,.044),(.47,5.03,.019),mat('121821',.62,.21,31),.008)
            box((1.78*j,4.79,1.9),(.365,.32,3.8),steel,.023)
            rod((1.78*j,4.59,.32),(1.78*j,4.59,3.72),.076,mat('dadbde',.21,.93))
        for i in range(12):stripe(0,-.42+.432*i,.048,1.206,.028,'313137')
        label('LIFT',(0,5.315,2.43),.79,'efeee8')
    light((-1,-3,3.25),(0,2,1.6),322,4,'cce1ff')
    cam((.18,-4.1,1.62),(0,2.21,1.49),19.6)
def panel():
    world('cad3e9',.27);metal=mat('83878d',.34,.83,12)
    box((0,0,1.57),(4,.32,4),mat('3b404c',.49,.47,4))
    box((0,-.189,1.48),(.424,.102,.993),mat('0c0e14',.38,.5),.018)
    box((0,-.242,1.48),(.398,.021,.963),metal,.012)
    for j in [-1,1]:
        for k in [-1,1]:
            cyl((j*.17,-.257,1.48+.444*k),.011,.016,'242326',(pi/2,0,0),.003)
            box((j*.17,-.267,1.48+.444*k),(.015,.003,.0025),'60646b',0,(0,.83,0))
    box((0,-.261,1.723),(.321,.031,.266),'101017',.009)
    label('G',(0,-.282,1.73),.213,mat('ff4c23',.3,0,0,3))
    for i,(z,c) in enumerate([(1.434,'373943'),(1.198,'f4ac29')]):
        cyl((0,-.27,z),.105,.043,'161923',(pi/2,0,0),.004,n=80)
        cyl((0,-.302,z),.092,.032,mat(c,.34,.3,0,.5),(pi/2,0,0),.006,n=80)
        for j in [-1,1]:box((j*.022,-.32,z),(.069,.009,.013),'111214',.003,(0,j*(.73 if i==0 else -.73),0))
    light((-1.13,-.92,1.9),(0,0,1.6),64,.12,'ffebc5',2.04)
    light((.72,-.89,2.26),(0,0,1.55),51,.84,'d2ebff',.06)
    cam((.36,-1.14,1.488),(0,-.262,1.443),28)
    print('Switch',project((0,-.32,1.198)))
def build(key):
    if key=='keyring':
        from vault import keyring
        return keyring()
    start(7 if key in ['panel','lawn','shed'] else 5)
    if key in ('triple','double','shed','lawn'):exterior(key)
    elif key[:4]=='work':Garage(int(key[-1]))
    elif key=='panel':panel()
    else:
        from vault import floor
        floor(key)
    save(key)
    if key in ("double","triple","shed","lawn"):
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.file.make_paths_relative()
        save(key)
    shoot(key)
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:build(k)
