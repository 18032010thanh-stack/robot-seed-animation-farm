exec(open("mesh.py").read().split("if __name__==")[0])
def action(f):
 global parts,log,extra,offset,view,F
 parts=[];log=[];extra=[];offset=p(480,270);view=I;F=f
 if 700<=f<800:
  u=f-700
  view=rx(-7)
  for j in [-1,1]:
   a=sm(u,40 if j==-1 else 60,76 if j==-1 else 95)
   at=p(204*j,-45*a+27*sin(u*.05*j),0)
   place(at,rz(9*j)@ry(-8*j)@Mat.Diagonal(V((-j,1,1))),1.16)
   hand(30 if j==1 else 10,True,1-a)
   if j==-1:parts[:]=[part for part in parts if part[2] not in (13,14,15)]
 elif 800<=f<900:
  u=f-800
  a=171*sm(u,9,64);view=rz(-8)@ry(9)
  offset=p(446,234,0)
  place(p(),rz(90)@ry(a),1.70)
  hand(20,True,1-.24*sm(u,19,65))
  mount=P+R@p(0,-88,-46)*S
  place(mount,R@ry(180)@rz(-89),S)
  star(p(),37,8);pill('stem',p(0,26),p(0,41),3,14,88);ball('bead',p(0,43),(7,7,7),10,86)
 else:
  u=f-900;offset=p(480,295);view=rx(22)@ry(-11+19*sm(u,0,55))
  place(p(),I,2.25);gift()
  d=sm(u,7,41)
  for name,c,g,n,m,dat in parts:
   if name=='box' or (name=='silk' and np.ptp(dat[:,:,0])>450):continue
   dat[:,:,:3]+=array(view@p(-270*d,365*d,0))*d
for f in range(700,960):
 action(f);save('cache/%03d.mesh'%f)
