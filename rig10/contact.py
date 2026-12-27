# Contact space points +Y from the wrist to the held edge, +Z toward the thumb.
def clasp(q,rotation,z,grp=20,who=1,release=0):
 m=rotation
 place(q-m@p(0,123+129*release,0)*z,m,z)
 base(who==1,grp)
 for i in range(3):
  dirs=[rx(deg-19*release)@rz((1-i)*(6+9*release))@p(0,1) for deg in [-29,-7,27]]
  digit(['outer','long','index'][i],p((i-1)*50,34,-7),dirs,[(34,25,19),(41,33,23),(37,31,23)][i],25,grp)
 dirs=[p(.43,.83,.39),p(-.41,.86,.32),p(-.42,.89,-.16)]
 digit('thumb',p(38,-39,6),[rx(19*release)@d.normalized() for d in dirs],[59,60,55],25,grp,p(.91,.41,0))
 if who in (3,6):tint(grp,14 if who==3 else 11)
def turning(u,stuck):
 global offset,view
 approach=sm(u,.08,.34)
 twist=sm(u,.37,.84)
 rot=(-71*twist+5*sm(u,.84,.97)) if stuck else -161*twist
 offset=p(419,247);view=ry(-29+17*approach)@rx(14+8*twist)
 place(p(),I,1.87)
 block('wood',p(0,0,-69),(425,249,36),6,51,17)
 disk(p(0,0,-27),126,9,55,14);disk(p(0,0,-18),115,8,56,11)
 for j in range(12):
  a=j*pi/6;disk(p(102*sin(a),102*cos(a),-11),4,7,58,4)
 fish(p(0,66,1),29,9,64)
 disk(p(),46,6,65,7);ring3(p(0,0,8),44,4,9,67)
 block('slot',p(0,0,11),(10,26,4),8,68,3)
 if stuck=='socket':return
 R1=rz(rot)@rx(66)
 q=(p(0,0,5)+R1@p(0,53+69*(1-approach)))*1.87
 place(q,R1,1.87);brass(p())
 # Arc the wrist towards the axis of the socket with a short recoil at the stop.
 clasp(q+R1@p(17,47,2)*1.87,rz(96+.52*rot)@ry(-6),1.39,10,0,.78*sm(u,.86,1) if stuck else 0)
def lenshold(u):
 global offset,view
 q=sm(u,.12,.57)-.16*sm(u,.58,.85)
 offset=p(385,272);view=ry(-28+49*q)@rx(12-14*q)
 M=rz(-24+36*q);place(p(),M,2.58);glass(p())
 for i in range(3):
  ball('bead',p(57-i*4,-6-10*i,8),(3,3,3),7,72)
 clasp(M@p(153,0),M@rz(91),1.43,20,1)
def pinning(u):
 global offset,view
 offset=p(426,256);view=ry(-15+9*sm(u,0,1))
 place(p(),I,1)
 block('fabric',p(0,0,-124),(720,420,74),1,51,36)
 for j in range(8):pill('stitch',p(-194,245-j*65,-44),p(-194,209-j*65,-44),3.8,2,52)
 pill('cord',p(-115,307,-47),p(-107,64,-36),7,12,54)
 pill('tip',p(-107,68,-36),p(-107,41,-36),9,9,55)
 v=sm(u,.08,.46)
 target=p(187*(1-v),33-22*v,122*(1-v)-23-6*sm(u,.48,.6)+5*sm(u,.62,.74))
 M=rz(16*(1-v));place(target,M,1.88);medal(p())
 clasp(target+M@p(105,0,7),M@rz(95),1.32,20,1,1.92*sm(u,.59,.96))
def freeLoop(u):
 global offset,view
 lift=sm(u,.17,.61);side=sm(u,.62,.94)
 offset=p(492,244);view=rx(24-5*side)@ry(-14+20*side)
 place(p(),I,1)
 cyl('bollard',0,-382,0,68,487,6,51)
 for y in [36,78]:cyl('mark',0,y,0,69,13,9,55)
 cyl('cap',0,100,0,77,22,14,56)
 Y=-61+233*lift-167*side
 x=231*side
 def loop(a):return p(x+118*cos(a),Y+9*sin(a),119*sin(a))
 points=[p(-640,-124,104),p(-288,-83+38*lift,110),p(-212,-67+110*lift,110)]
 points+=[loop(pi*.55-i*2*pi/84) for i in range(85)]
 points+=[p(245+x,-84+161*lift,123),p(690,29,106)]
 tube('rope',[(k,14,14) for k in points],7,74,p(0,1))
 for k in range(0,84,4):ball('braid',points[3+k],(15,15,15),14,75)
 # Child braces the loose end. The partner lifts the loop over the cap.
 clasp(points[1],rz(-135)@rx(7),1.03,10,0)
 clasp(loop(0),rz(75-23*lift),1.04,30,3)
def gearfit(u):
 global offset,view
 Y=sm(u,.06,.43);seat=sm(u,.43,.63);leave=sm(u,.64,.94)
 offset=p(425,244);view=ry(-26+19*seat)@rx(12)
 place(p(),I,1.76)
 block('gearcase',p(0,0,-51),(370,231,24),8,50,14)
 gear3(p(-86,0,0),79,9,55,0)
 disk(p(86,0,-10),24,6,71,59)
 pos=p(86+51*(1-Y),62*(1-Y),76*(1-seat))
 gear3(pos,79,14,64,15+12*(1-Y))
 disk(pos+p(0,0,27),14,8,73,5)
 disk(pos+p(0,0,33+6*(1-seat)),10,9,74,5)
 clasp((pos+p(72,0,12))*1.76,rz(91+8*Y),1.23,20,1,1.95*leave)
 if seat>.96:
  place(p(86,0,42)*1.76,rz(101*sm(u,.67,.91)),1.76)
  pill('retainer',p(-17),p(17),4,7,78)
