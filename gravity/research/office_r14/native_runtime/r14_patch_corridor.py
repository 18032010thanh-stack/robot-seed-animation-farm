from pathlib import Path
p=Path('/workspace/scratch/0caf86e1af75/gravity_repo/gravity/illustrated_office.py');s=p.read_text();a=s.index('def _floor40_room(');b=s.index('\ndef _plant(',a)
func='''def _floor40_room(b,z,layout,contract):
    xl=layout.get('room_left_x',5.725);xr=layout.get('room_right_x',9.425)
    front=layout.get('room_front_y',8.);depth=layout.get('room_depth',8.);height=3.4
    b.box(((xl+xr)/2,front+depth/2,z+height/2),(xr-xl,depth,height),10,edge=0,width=.009,
          face_mats=[10,10,6,10,10,10])
    # Confirmed source topology: the right wall runs FORWARD from the40
    # facade toward the camera. It is actual opaque architecture and carries
    # the circular plaque on its interior face, not a floating sign in sky.
    near_y=-7.0
    b.box((xr+.075,(near_y+front)/2,z+height/2),(.15,front-near_y,height),10,edge=0,width=.009)
    sx=layout.get('sign_x',7.46);sz=z+layout.get('sign_z',2.08)
    sw=layout.get('sign_width',2.3);sh=layout.get('sign_height',1.52)
    b.box((sx,front-.038,sz),(sw,.05,sh),11,edge=0,width=.012)
    face_y=front-.068;base_z=sz-sh*.32
    scale_x=sw*.38/.88;scale_z=sh*.69/1.04;origin_x=sx-sw*.37
    def digit(points):b.face([(origin_x+x*scale_x,face_y,base_z+h*scale_z) for x,h in points],12)
    digit([(0,.42),(.51,1.04),(.78,1.04),(.30,.43)])
    digit([(0,.42),(.88,.42),(.88,.22),(0,.22)])
    digit([(.54,.72),(.77,.72),(.77,0),(.54,0)])
    outer=[];inner=[];cx=sx+sw*.22;cz=sz+sh*.014
    for i in range(48):
        angle=2*math.pi*i/48
        outer.append((cx+sw*.17*math.cos(angle),face_y,cz+sh*.35*math.sin(angle)))
        inner.append((cx+sw*.087*math.cos(angle),face_y-.001,cz+sh*.204*math.sin(angle)))
    for i in range(48):j=(i+1)%48;b.face([outer[i],outer[j],inner[j],inner[i]],12)
    values=_camera_values(contract,330)
    def wall_plaque(points,support,ring=False):
        pts=[_native_point(values,*q,**support) for q in points]
        b.face(pts,11);b.polyline(pts,.009,0,True)
        if ring:
            center=sum(pts,Vector())/4;horizontal=((pts[1]-pts[0])+(pts[2]-pts[3]))*.25
            vertical=((pts[0]-pts[3])+(pts[1]-pts[2]))*.25
            contour=[center+horizontal*.62*math.cos(i*2*math.pi/64)+vertical*.65*math.sin(i*2*math.pi/64) for i in range(65)]
            b.polyline(contour,.012,13)
    wall_plaque([[1772,454],[1876,447],[1876,659],[1772,647]],{'x':xr-.014},True)
    wall_plaque([[1104,486],[1122,481],[1122,618],[1104,624]],{'x':xl-.014},True)
    wall_plaque([[869,767],[993,764],[992,873],[871,872]],{'y':layout.get('foreground_back_y',-.3)-.035},True)

'''
s=s[:a]+func+s[b:]
s=s.replace("_floor40_room(b,z,front);_plant", "_floor40_room(b,z,front,state['contract']);_plant")
s=s.replace('def _native_point(values,px,py,*,depth=None,x=None,z=None):','def _native_point(values,px,py,*,depth=None,x=None,y=None,z=None):')
s=s.replace("elif x is not None:t=(x-origin.x)/ray.x\n    elif z", "elif x is not None:t=(x-origin.x)/ray.x\n    elif y is not None:t=(y-origin.y)/ray.y\n    elif z")
p.write_text(s);print('patched physical corridor topology')
