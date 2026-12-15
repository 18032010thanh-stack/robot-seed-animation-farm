"""Native room and garden geometry. No image textures or source pixels."""
import math,random
import environment as E
D=E.Draw;INK=E.INK


def kitchen(name='HOME_KITCHEN',wide=False):
    p=D(name);p.poly([(-300,-200),(1260,-200),(1260,700),(-300,700)],'#786071',-40)
    p.poly([(-30,158),(841,205),(858,423),(-30,475)],'#9b7b9c',-39)
    # The backsplash is constructed as small skewed tiles, with grout and
    # occasional dark glaze, rather than a raster image.
    rng=random.Random(2398)
    for row in range(12):
        for col in range(26):
            x=-28+col*34;y=160+row*25+x*.052
            p.shape([(x,y),(x+33,y+1.7),(x+33,y+24),(x,y+22.3)],rng.choice(['#9f81a2','#a188a7','#a78aa7','#977ba1','#a88ca9'] if rng.random()>.06 else ['#75608c','#82678e']),-38, '#8e7994',.6)
    p.poly([(824,-60),(1060,-60),(1060,512),(858,423),(825,209)],'#59516e',-35)
    p.stroke('M823 -20 L834 211 L858 423','#312d42',1.4,-34)
    # Upper cupboard has separate sides, underside and very fine wood grain.
    p.shape([(449,-65),(813,-55),(833,220),(455,173)],'#9a8790',-31,INK,1.7)
    p.shape([(455,173),(833,220),(789,241),(414,197)],'#6c626f',-30,INK,1.1)
    p.shape([(414,-65),(449,-65),(455,173),(414,197)],'#776675',-29,INK,1.1)
    for x in range(456,817,8):p.stroke([(x,-45),(x+5,170+(x-455)*.13)],rng.choice(['#94828e','#b199a0','#8e7b88']),.65,-28)
    for x in [575,698]:p.stroke([(x,-40),(x+4,188+(x-575)*.13)],'#85747e',.8,-27)
    p.shape([(-40,65),(214,105),(214,119),(-40,80)],'#a88b6f',-28,INK,1.1)
    p.shape([(-40,80),(214,119),(186,149),(-40,104)],'#70574e',-27,INK,1.1)
    for x,y,w,h in [(4,-5,61,83),(112,36,57,59)]:
        p.shape([(x,y),(x+w*.32,y-5),(x+w*.86,y),(x+w,y+8),(x+w-3,y+h),(x+3,y+h-6)],'#a18a7c',-26,INK,1.2)
        for u in [.25,.53,.8]:p.stroke([(x+w*u,y+2),(x+w*u,y+h-4)],'#65565a',.8,-25)
    # Counter, range and a metal splash panel preserve the camera perspective.
    p.shape([(84,278),(425,287),(428,461),(78,461)],'#8c718d',-20,INK,1.8)
    p.poly([(78,287),(84,278),(78,461),(67,466)],'#5c526f',-19)
    p.shape([(69,454),(510,433),(947,432),(954,452),(618,502),(87,537)],'#a58f9e',-18,INK,1.7)
    p.shape([(618,502),(954,452),(954,612),(620,620)],'#867382',-17,INK,1.5)
    for x in range(628,949,13):p.stroke([(x,502-(x-618)*.15),(x,610)],'#9a8691',.6,-16)
    p.shape([(86,462),(510,444),(600,463),(614,474),(111,531)],'#705c51',-15,INK,1.4)
    p.shape([(110,531),(614,474),(614,548),(111,593)],'#413b53',-14,INK,1.5)
    for x,y,w in [(198,458,39),(233,479,47),(437,455,41)]:
        p.ellipse(x,y,w,8,'#8d7a71',-13,n=50);p.ring(x,y,w,8,'#3a3344',1.2,-12.8,n=50);p.stroke([(x-w,y+3),(x-w,y+11),(x+w,y+11),(x+w,y+3)],'#514651',1,-12.7)
    # Small calendar and a shade on the counter are drawn in the scene.
    p.shape([(636,244),(724,247),(714,365),(633,352)],'#c0b2b2',-12,INK,1)
    p.shape([(644,252),(715,254),(709,303),(642,298)],'#a4aab6',-11.8,INK,.6)
    p.poly([(644,282),(660,271),(675,275),(690,288),(710,283),(709,303),(642,298)],'#999e73',-11.6)
    p.poly([(643,288),(668,286),(688,294),(710,293),(709,303),(642,298)],'#748a60',-11.4);p.ellipse(690,269,7,7,'#c0a476',-11.3,n=30)
    for y in range(312,351,6):
        for x in range(647,706,8):p.shape([(x,y),(x+3,y),(x+3,y+3),(x,y+3)],'#a297a4',-11,None,0)
    p.ring(674,334,5,5,'#836c77',.7,-10.8,n=25)
    p.shape([(739,358),(769,359),(782,430),(727,428)],'#b6a7ad',-10,INK,1)
    for x in [743,751,761]:p.stroke([(x,360),(x+3,428)],'#8e7d89',.7,-9.8)
    # Soft angular afternoon illumination follows native wall planes.
    for q in [[(493,214),(538,220),(599,457),(549,457)],[(582,224),(611,228),(683,445),(643,451)],[(740,244),(785,241),(862,422),(812,432)]]:p.poly(q,'#ecd3a7',-8,alpha=.13)
    p.flush();E.material_grain(p,['#786071','#9a8790','#8c718d','#a58f9e','#867382'],95,.045)
    return E.group(name+'_ROOT',p.objects)


def outside_window(frame):
    p=D('HOME_KITCHEN_OUTSIDE_FRAME')
    for q,n in [([(-80,-20),(249,-20),(249,590),(-80,590)],29),([(698,-20),(1040,-20),(1040,590),(698,590)],29),([(249,-20),(698,-20),(698,65),(249,65)],4),([(249,446),(698,446),(698,590),(249,590)],7)]:E.boards(p,q,n,-5,['#c6b4a3','#d2bdac','#cdb8a6','#d2beae'])
    # Opaque wall geometry surrounds an open aperture. No compositing of the
    # reference view is performed; the independently built room is behind it.
    aperture=(252,65,698,446)
    p.shape([(246,57),(704,57),(704,448),(246,448)],'#3c304b',-65,INK,1.5)
    p.flush();wall=E.group('HOME_WINDOW_WALL_ROOT',p.objects)
    q=D('HOME_WINDOW_FRONT_FRAME')
    for pts,col in [([(216,20),(732,20),(732,52),(216,56)],'#efcfb5'),([(224,57),(249,57),(249,448),(223,447)],'#e9c8b1'),([(698,56),(725,52),(725,450),(698,448)],'#e4c5b0'),([(205,450),(711,444),(714,460),(204,466)],'#f0d3b8')]:q.shape(pts,col,60,INK,1.3)
    q.shape([(249,57),(268,70),(268,443),(249,448)],'#79677d',59,INK,1)
    q.shape([(681,69),(698,56),(698,448),(680,443)],'#786471',59,INK,1)
    q.shape([(268,70),(681,69),(676,128),(272,130)],'#8d7350',58,INK,1)
    for x in range(274,682,18):q.stroke([(x,71),(x+1,126)],'#66533f',.65,58.1)
    for x1,x2 in [(269,342),(613,680)]:
        q.shape([(x1,74),(x2,77),(x2,443),(x1,443)],'#766052',58.5,INK,.8)
        for x in range(x1+6,x2,16):q.stroke([(x,77),(x+2,442)],'#56444b',.65,58.6)
    q.shape([(212,479),(732,482),(729,555),(214,555)],'#9b632e',63,INK,1)
    for x in range(217,731,6):q.stroke([(x,482),(x+1,548)],'#67462d',.65,63.1)
    rng=random.Random(2370)
    for x in range(215,732,18):
        y=463+rng.uniform(-4,4);q.shape([(x-6,y+18),(x-8,y),(x+1,y-10),(x+11,y),(x+13,y+17)],rng.choice(['#698d45','#537b46','#77974a']),64,INK,.7)
        q.shape([(x,y-4),(x+7,y-12),(x+16,y-9),(x+19,y-3),(x+9,y+2)],rng.choice(['#b08c96','#a37487','#9c7387']),65,INK,.7)
    q.flush();return wall,E.group('HOME_WINDOW_FRAME_ROOT',q.objects)


def window_kitchen():
    p=D('KITCHEN_WINDOW_INTERIOR');p.poly([(268,70),(681,70),(681,444),(268,444)],'#473655',-40)
    for x1 in [346,563]:
        p.shape([(x1,151),(x1+47,151),(x1+47,261),(x1,261)],'#2c2848',-31,INK,1)
        for x in range(x1+4,x1+45,4):p.stroke([(x,156),(x,258)],'#3f3656',.6,-30)
    p.shape([(347,263),(613,263),(613,353),(347,353)],'#777098',-28,INK,1)
    rng=random.Random(2360)
    for row in range(11):
        for col in range(22):
            x=348+col*12;y=264+row*8;p.shape([(x,y),(x+11,y),(x+11,y+7),(x,y+7)],rng.choice(['#76709a','#81769d','#796e96','#6d648e'] if rng.random()>.12 else ['#494b7e','#514a80']),-27,'#68658c',.4)
    p.shape([(416,248),(470,248),(470,256),(416,256)],'#685249',-26,INK,.8)
    for x in [420,444]:p.shape([(x,227),(x+14,227),(x+14,248),(x,248)],'#66514d',-25,INK,.7)
    p.shape([(441,297),(549,297),(549,444),(435,444),(435,351),(441,351)],'#5d477c',-20,INK,1.2)
    p.shape([(445,370),(539,370),(539,384),(445,384)],'#241e3b',-19,INK,1)
    p.shape([(450,403),(535,403),(535,445),(450,445)],'#29223c',-19,INK,1)
    p.stroke([(444,348),(547,348)],'#2b263e',3,-18)
    for x1,x2 in [(347,420),(559,613)]:
        p.shape([(x1,355),(x2,355),(x2,444),(x1,444)],'#35364c',-17,INK,1)
        for x in range(x1+3,x2,5):p.stroke([(x,359),(x,442)],'#4a435b',.65,-16)
        p.stroke([(x1-3,352),(x2+3,352)],'#a391ac',4,-15)
    p.flush();return E.group('KITCHEN_WINDOW_INTERIOR_ROOT',p.objects)


def wet_car(name='HOME_MINT_CAR',x=680,y=310,scale=1):
    p=D(name);p.ellipse(102,107,128,13,'#33374a',0,n=60)
    p.shape('M-20 53 L-8 8 Q10 -8 28 -12 L147 -9 Q180 -1 207 33 L231 43 L237 94 L216 108 L-5 108 L-25 88 Z','#9bc0ae',1,INK,2)
    p.poly('M-9 15 L7 7 L28 0 L145 3 L182 36 L-14 37 Z','#6a7b87',2)
    p.stroke('M33 0 L39 37 M107 1 L112 36 M151 9 L180 35','#a9cab4',3.3,3)
    p.poly('M7 12 L29 6 L32 32 L-5 32 Z','#8a9eaa',3.2)
    p.shape('M-24 51 Q37 47 113 49 L220 44 L232 69 L230 95 L-19 96 Z','#a7c9b6',3.5,INK,1.2)
    p.shape('M39 59 L132 57 L134 84 L37 85 Z','#5b6766',4,INK,1)
    for y1 in range(62,83,4):p.stroke([(42,y1),(129,y1-1)],'#849386',1.2,4.1)
    for x1 in [-5,178]:p.shape([(x1,55),(x1+28,53),(x1+31,77),(x1-2,79)],'#d4d7b7',4,INK,1.2)
    p.shape('M-23 94 L235 91 L232 102 L-19 105 Z','#768d89',5,INK,1.1);p.shape('M64 94 L114 93 L115 108 L63 109 Z','#c2bd9f',6,INK,1)
    for x1 in [0,185]:p.shape([(x1,100),(x1+24,99),(x1+22,119),(x1+1,119)],'#343944',7,INK,1)
    p.flush();root=E.group(name+'_ROOT',p.objects,(0,0),9);root.location=(x*2,(540-y)*2,9);root.scale=(scale,scale,1);return root


def garden(name='HOME_SIDE_GARDEN'):
    roots={'sky':E.sky(name+'_SKY')};p=D(name)
    # A side view of the same clapboard, cream trim and slate-shingle house.
    E.boards(p,[(-75,246),(334,191),(339,382),(-75,436)],31,-6)
    E.boards(p,[(340,188),(625,231),(628,382),(339,382)],28,-5.8)
    E.gable_boards(p,[(340,188),(502,68),(625,231)],7,-5.7)
    E.shingles(p,[(-55,189),(256,109),(502,68),(340,190)],37,12,-5)
    p.stroke('M-55 193 L340 194 L502 64 L632 234','#ead1b9',5,-4)
    p.shape([(243,142),(243,122),(258,124),(258,145)],'#b69f9f',-3.8,INK,1.1)
    E.window(p,495,107,45,67,-3);E.window(p,428,235,77,87,-3);E.window(p,235,244,55,100,-3);E.window(p,42,269,57,95,-3)
    p.shape([(119,270),(170,261),(170,385),(119,392)],'#454352',-2.5,INK,1.1)
    for x in [127,147]:p.shape([(x,279),(x+16,276),(x+16,318),(x,321)],'#57505b',-2.3,INK,.7)
    p.shape([(125,329),(164,322),(164,377),(125,383)],'#56505a',-2.3,INK,.8)
    p.shape([(-40,402),(339,379),(628,380),(638,401),(338,401),(-40,432)],'#9c8e88',-.5,INK,1.3)
    p.shape([(-40,244),(180,177),(335,193),(108,252)],'#e4cbb5',0,INK,1.7)
    p.shape([(-40,244),(108,252),(335,193),(335,205),(108,265),(-40,256)],'#b8a6b2',.2,INK,1.4)
    for x,y,h in [(27,248,153),(170,247,150),(319,210,177)]:
        p.shape([(x-3,y),(x+4,y-1),(x+4,y+h),(x-3,y+h)],'#d7c0ba',1,INK,1);p.stroke([(x+2,y+3),(x+2,y+h-2)],'#9f8fa5',.9,1.1)
    p.stroke('M27 263 Q90 277 169 262 Q237 258 319 228',INK,1.1,2)
    for x,y in [(47,269),(75,273),(104,273),(135,270),(169,268),(197,265),(226,258),(254,250),(281,242),(304,234)]:p.ellipse(x,y+4,2.3,4,'#f4d99b',2.1,n=16)
    for x in range(33,321,10):
        y=376-(x-33)*.035;p.stroke([(x,y-54),(x,y)],'#60536a',3,3);p.stroke([(x+1,y-53),(x+1,y)],'#bbabb5',1,3.1)
    p.stroke([(28,323),(321,312)],'#d7c0ba',5,3.3);p.stroke([(28,320),(321,309)],INK,1,3.4)
    p.shape('M143 312 Q138 302 141 290 L142 282 L148 289 L154 285 L158 291 Q164 301 157 311 Z','#795566',2.7,INK,.8)
    rng=random.Random(2481)
    for x in range(-10,646,21):
        y=412-(x+10)*.045;r=rng.uniform(10,17);p.ellipse(x,y,r,8,rng.choice(['#6c7d4b','#64714f','#7f8663','#8d8b71']),4,n=13)
    p.poly([(-70,415),(1050,355),(1060,660),(-70,660)],'#a0a345',0)
    p.poly('M390 387 L425 384 L480 660 L306 660 Z','#b9b58a',.2)
    for j in range(20):
        y=407+j*12;p.stroke([(389-(y-400)*.30,y),(427+(y-400)*.15,y-3)],'#8f9164',.6,.3)
    p.flush();roots['house']=E.group(name+'_HOUSE_ROOT',p.objects)
    roots['backtree']=E.tree(name+'_REAR_TREE',562,334,93,False,2288,-20)
    roots['fence']=E.fence(name+'_FENCE',370,1100,373,340,40,5,())
    roots['tree']=E.tree(name+'_FOREGROUND_TREE',780,442,173,False,2299,20)
    roots['grass']=E.grass(name+'_GRASS',(-80,405,1060,640),39,1600,False,4)
    q=D(name+'_CLOTHESLINE');q.stroke([(524,319),(943,292)],'#514857',1.2,12)
    for x,y,w,h,col in [(561,316,33,65,'#e6d1b2'),(609,312,35,53,'#d9b35c'),(658,310,42,72,'#9cb2bf'),(716,307,43,67,'#d1c7b6'),(779,303,34,54,'#adb4a9'),(829,300,39,66,'#8c9cbb')]:
        q.shape([(x,y),(x+w,y-2),(x+w-3,y+h),(x+3,y+h+3)],col,12.2,INK,.9)
        q.stroke([(x+8,y+8),(x+9,y+h-3)],'#82798b',.55,12.3);q.stroke([(x+2,y-4),(x+3,y+6),(x+w-4,y+4),(x+w-3,y-5)],'#6e5a48',1,12.5)
    q.flush();roots['laundry']=E.group(name+'_CLOTHESLINE_ROOT',q.objects)
    return roots


def rain(frame):
    p=D('HOME_RAIN');rng=random.Random(2423)
    for i in range(170):
        x=rng.uniform(-100,1060);y=(rng.uniform(-100,640)+(frame-2423)*25)%740-100;h=rng.uniform(10,32)
        p.stroke([(x,y),(x-4,y+h)],'#c8d5e1',.6,48,alpha=.45)
    for i in range(23):
        x=rng.uniform(-30,980);y=rng.uniform(390,560);s=((frame+i*9)%23)/23
        p.ring(x,y,5+s*19,1+s*3,'#b1bdc4',.65,47,alpha=(1-s)*.5,n=30)
    p.flush();return E.group('HOME_RAIN_ROOT',p.objects)


def grass_boundary():
    roots={'sky':E.sky('GRASS_BOUNDARY_SKY')}
    roots['left_tree']=E.tree('BOUNDARY_TREE',169,247,120,False,2650,-25)
    p=D('GARDEN_STONE_BOUNDARY');E.gable_boards(p,[(483,168),(749,17),(917,190)],11,-18)
    p.stroke([(482,169),(749,17),(917,190)],'#49415b',7,-17)
    p.poly([(-50,149),(1010,218),(1010,590),(-50,590)],'#5b4c71',0)
    rng=random.Random(2586)
    for row in range(7):
        for col in range(16):
            x=-25+col*71+((row%2)*31)+rng.uniform(-16,16);y=191+row*53+x*.057;rx=rng.uniform(31,58);ry=rng.uniform(20,36)
            p.ellipse(x,y,rx,ry,rng.choice(['#8c7388','#887287','#9e8291','#826b86','#aa8d98']),1+row*.05,n=24,rotation=rng.uniform(-.35,.35));p.ellipse(x-rx*.2,y-ry*.22,rx*.61,ry*.51,'#b199a2',1.2+row*.05,alpha=.15,n=23)
    p.shape([(-40,126),(1010,195),(1010,222),(-40,153)],'#925152',3,INK,1)
    for row in [0,1]:
        for i in range(23):
            x=-70+i*51+row*25;y=127+x*.066+row*12;p.stroke([(x,y),(x,y+12)],'#ad9394',1,3.2)
        p.stroke([(-40,138+row*12),(1010,207+row*12)],'#ad9394',1,3.2)
    for x,y,rx,ry in [(274,299,90,85),(945,245,42,58)]:
        pts=[(x+math.cos(j*math.tau/11)*rx*rng.uniform(.9,1.08),y+math.sin(j*math.tau/11)*ry*rng.uniform(.9,1.08)) for j in range(11)];p.shape(pts,'#3e6543',5,INK,1.2);p.ellipse(x-15,y+20,rx*.55,ry*.5,'#7c8c4b',5.1,alpha=.2,n=30)
    p.flush();roots['wall']=E.group('GARDEN_STONE_BOUNDARY_ROOT',p.objects)
    q=D('BOUNDARY_FLOWER_STEMS')
    for x,top in [(82,77),(217,33),(964,165)]:
        q.stroke([(x-20,450),(x,top)],'#607548',5,20)
        for j in range(7):
            yy=top+j*42;xx=x-(yy-top)*.045+rng.uniform(-9,9)
            for k in range(5):a=k*math.tau/5;q.ellipse(xx+math.cos(a)*7,yy+math.sin(a)*7,6,6,rng.choice(['#df9eb5','#d9adc3','#f1cec3']),21,n=15)
            q.ellipse(xx,yy,2.4,2.8,'#9e788d',21.2,n=15)
    q.flush();roots['flowers']=E.group('BOUNDARY_FLOWERS_ROOT',q.objects)
    return roots
