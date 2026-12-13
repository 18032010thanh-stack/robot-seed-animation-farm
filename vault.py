from stage import *
from props import *
import stage as st
def lounge():
    # vinyl sectional, stitched slab cushions
    base=mat('31323d',.59,0,29)
    seat=mat('595a69',.62,0,54)
    box((1.89,4.086,.214),(3.56,1.18,.319),base,.068)
    for x in (.76,1.89,3.02):
        box((x,4.093,.483),(1.105,.913,.285),seat,.104)
        box((x,4.577,.829),(1.106,.29,1.1),base,.107,(-.23,0,0))
    for x in (.18,3.61):box((x,4.108,.498),(.32,1.174,.654),base,.084)
    for x in (.529,3.17):box((x,4.166,.909),(.495,.211,.45),mat('eca72b',.8,0,48),.084,(-.19,.19,.02))
    for x in [-3.67,-2.56]:
        box((x,4.557,.905),(.89,.797,1.81),'171a25',.072)
        box((x,4.119,1.492),(.86,.139,.71),'303245',.014)
        box((x,4.027,1.52),(.728,.048,.531),mat('20334a',.28,.3,0,.5),.019)
        for j in range(6):box((x+U(-.28,.28),3.99,U(1.36,1.72)),(.084,.014,.037),mat(random.choice(['54ffee','ffaa18','ea4330']),.3,0,0,1.28))
        box((x,3.977,1.115),(.902,.493,.123),'b52f40',.017)
        rod((x-.21,3.887,1.121),(x-.21,3.887,1.312),.028,'444451')
        cyl((x-.21,3.887,1.313),.084,.091,'e43d22',b=.03)
        for j in range(3):cyl((x+j*.088,3.855,1.191),.026,.035,'ffdb4a')
        box((x,4.074,1.974),(.905,.267,.273),mat('342553',.3,0,0,.52),.018)
        label('TURBO',(x,3.923,1.984),.216,mat('ffb448',.3,0,0,2.32))
def pit():
    toolbox(-2.73,4.334);toolbox(-1.68,4.334);tires(-3.71,3.83,4);tires(3.85,2.75,3)
    metal=mat('48494e',.28,.74)
    for x in [1.933,2.77,3.609]:
        box((x,4.779,1.144),(.776,.642,2.288),metal,.017)
        box((x,4.45,1.558),(.728,.083,1.351),'232632',.012)
        box((x,4.393,1.523),(.49,.04,.068),'797d83',.01)
        for j in range(4):box((x,4.452,.129+.203*j),(.736,.089,.181),'a41819',.009)
    box((-2.32,5.079,1.643),(2.146,.137,1.354),'1a1b21',.021)
    for j in range(8):
        x=-3.11+.215*j
        rod((x,4.951,1.727),(x,4.951,1.162+j*.026),.024,metal)
        hoop((x,4.951,1.771),.057-.002*j,.018,'bcbdc6',(pi/2,0,0))
def gym():
    steel=mat('393b40',.25,.81)
    for x in [-3.8,-2.2]:
        box((x,4.053,.051),(.11,1.443,.097),steel,.011)
        box((x,4.366,1.192),(.116,.119,2.37),steel,.009)
        for i in range(15):box((x,4.273,.58+.102*i),(.043,.092,.045),'0f1117')
    rod((-3.8,4.366,2.34),(-2.2,4.366,2.34),.05,steel)
    rod((-4.322,4.18,1.589),(-1.655,4.18,1.589),.027,'c1c1c5')
    for x in [-4.064,-1.922]:
        for i in [-1,0,1]:cyl((x+i*.099,4.18,1.589),.229,.093,'101218',(0,pi/2,0),.014,40)
    box((2.771,4.217,.52),(2.659,.634,.92),steel,.025)
    for j in range(8):
        x=1.711+j*.3
        rod((x,3.83,1.087),(x,4.416,1.087),.025,'91929c')
        for y in [3.921,4.355]:cyl((x,y,1.087),.143,.15,'16171c',(pi/2,0,0),.017,8)
def floor(key):
    lev=int(key[-1])
    accent=['','fd3721','2794ff','ffab30'][lev]
    cool=['','f7faff','bcdfff','ffead8'][lev]
    world('c2c8e1',.22)
    st.S.cycles.samples=8
    con=mat('81828a',.68,.07,2);black=mat('171920',.31,.59);steel=mat('3b3c44',.31,.69,7)
    white=mat('fff9f2',.22,.1,0,3)
    fire=mat(accent,.24,.08,0,4)
    # polished terrazzo panels
    for i in range(-3,4):
        for j in range(-4,4):
            box((i*1.734,1.713*j,-.073),(1.731,1.71,.122),mat('97969b',.28,.18,7),.004)
    box((0,5.43,2.45),(11.97,.32,5.03),con)
    box((0,5.241,2.525),(11,.084,2.77),mat('282932',.46,.19,2))
    for i in range(-18,19):
        box((.288*i,5.18,2.56),(.264,.089,2.683),mat('353740',.47,.21,3),.007)
    label('B'+str(lev),(0,5.033,2.88),2.19,mat('f2f1ee',.49,.06,0,.67),squeeze=.97)
    for i in [-1,1]:
        box((i*5.51,0,2.475),(.23,14.1,5.017),con)
        for j in range(-2,3):
            y=j*2.46
            box((i*5.122,y,2.481),(.4,.333,4.94),steel,.025)
            box((i*4.912,y,2.21),(.027,.106,3.641),fire,.007)
            for k in range(6):
                box((i*5.31,y+(.242+k*.343),2.45),(.1,.327,4.723),black,.019)
        box((i*3.372,5.124,3.06),(3.957,.085,.059),fire,.008)
        light((i*2.5,4.82,3.02),(i*2.5,5.278,2.982),54,2.967,accent,.096)
        box((i*4.297,5.09,2.31),(.395,.5,4.703),steel,.017)
        for j in range(8):box((i*4.297,4.831,.23+j*.127),(.396,.053,.071),accent,0,(0,-.13,0))
        for j in range(3):rod((i*(3.6+j*.144),-5,4.28),(i*(3.6+j*.144),5.15,4.28),.057,accent if j==0 else steel)
        for j in [-1,1]:
            lamp(3.195*i,j*2.62,4.321,4.757,.12,pi/2,253,cool)
            lamp(1.81*i,j*2.62,4.321,4.752,.069,pi/2,116,cool)
    box((0,0,4.79),(11.21,14,.23),black)
    for i in range(-4,4):
        box((0,i*1.39,4.556),(10.72,.133,.228),steel,.008)
        if i%2==0:lamp(0,i*1.39,4.305,3.525,.147,0,135,cool)
    for x in [-3.42,3.42]:
        light((x,-1,2.12),(0,0,1),238,4.471,cool,.39).rotation_euler.rotate_axis('Z',pi/2)
    light((0,-3.3,3.32),(0,1,.22),347,3.32,'fff6f0',1.22)
    light((0,3.34,2.1),(0,0,.41),226,4.29,accent,.5)
    # inset turntable and illuminated reveal
    cyl((0,.48,-.019),2.875,.064,steel,b=.02,n=168)
    cyl((0,.48,.014),2.752,.011,mat('545762',.288,.28,4),n=168)
    hoop((0,.48,.021),2.794,.015,fire,n=168)
    hoop((0,.48,.018),2.648,.009,black,n=168)
    for j in range(48):
        a=j*pi/24;stripe(2.7*sin(a),.48+2.7*cos(a),.022,.06,.011,'d3d3d8',pi/2-a)
    [None,pit,gym,lounge][lev]()
    car(0,.68,.031,[0,-28,32,-22][lev],['','e51c23','1479f2','ffad12'][lev],.957)
    cam((.12,-5.79,1.388),(0,.6,1.217),24.77)
    if key.startswith('detail'):
        cam((-2.42,-3.218,.714),(-.68,.203,.656),31,(2.7,3.7))
    st.S.view_settings.exposure=.27
def keyring():
    start(5)
    st.S.render.resolution_x=st.S.render.resolution_y=512
    st.S.render.film_transparent=True
    st.S.render.image_settings.color_mode='RGBA'
    world('c8d3f8',.62)
    metal=mat('b5bfcc',.262,.87);rubber=mat('121319',.36,.08,163)
    c=mat('fdad2c',.24,.34)
    a=[box((0,0,0),(.89,.264,1.551),metal,.123),box((0,-.071,.004),(.791,.227,1.458),rubber,.102),box((0,.081,0),(.746,.148,1.364),rubber,.073)]
    for j in [-1,1]:
        a.append(box((.387*j,-.105,0),(.065,.134,1.126),c,.03))
    a.append(label('B3',(0,-.201,0),.444,c))
    a.append(label('B3',(0,.174,0),.44,c,rot=(pi/2,0,pi)))
    for j in [-1,1]:a.append(box((0,-.18,j*.376),(.53,.045,.053),metal,.016))
    a.append(hoop((0,0,.979),.312,.038,metal,(pi/2,0,0)))
    root=group('Fob • spin',(0,0,.17),a)
    light((2,-4,3),(0,0,0),520,3.1,'fff1d2',.53)
    light((-2,1,1),(0,0,0),360,2,'cdeaff')
    cam((0,-4.21,.17),(0,0,.17),61)
    st.S.frame_start=1;st.S.frame_end=27
    for i in range(27):
        st.S.frame_set(i+1);u=i/26
        root.rotation_euler=(.23*sin(2*pi*u),u*2*pi-.24,.49*sin(2*pi*u))
        root.keyframe_insert(data_path='rotation_euler')
    st.S.frame_set(1);save('fob')
    for i in range(27):
        st.S.frame_set(i+1);shoot('fob%02d'%i)
