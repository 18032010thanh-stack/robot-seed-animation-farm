"""Frozen native semantic asset copies with local camera adapters."""
import math,re
from native import path_points,affine,halo,mix
INK='211B2B';FINE='75697B';SUIT='F3EFE7';SHADE='ABA5BE'
WHITE='E9E6EF';PANTS='85858B';GOLD='DFA932';GOLD_LIGHT='FFE2A1'
SKIN='EDC399';SKIN_SHADE='A37B75'

class Actor:
    def __init__(self,c,m=(1,0,0,1,0,0),warp=None):
        self.c=c;self.m=m;self.warp=warp
        self.ws=(math.hypot(m[0],m[2])+math.hypot(m[1],m[3]))/2
    def path(self,p,fill=None,stroke=INK,width=2.7,steps=12,closed=True):
        pts=path_points(p,steps)
        if self.warp:pts=[self.warp(x,y) for x,y in pts]
        self.c.path(affine(pts,self.m),fill,stroke,width*self.ws,closed=closed)
    def line(self,p,color=FINE,width=.8,steps=12):self.path(p,None,color,width,steps,False)
    def ellipse(self,x,y,rx,ry,fill=None,stroke=None,width=1,angle=0,n=72):
        ca,sa=math.cos(angle),math.sin(angle)
        pts=[]
        for i in range(n):
            a=math.tau*i/n;u=rx*math.cos(a);v=ry*math.sin(a)
            pts.append((x+u*ca-v*sa,y+u*sa+v*ca))
        self.path(pts,fill,stroke,width)

def star(d,x,y,s=1,angle=0):
    pts=[]
    for i in range(16):
        a=math.tau*i/16+angle;r=(20 if i%2==0 else 7)*s
        pts.append((x+math.cos(a)*r,y+math.sin(a)*r))
    # Short quadratic corners preserve the source's rounded sun-ray tips.
    rounded=[]
    for i,p in enumerate(pts):
        a=pts[i-1];b=pts[(i+1)%len(pts)]
        q=(p[0]+(a[0]-p[0])*.12,p[1]+(a[1]-p[1])*.12)
        r=(p[0]+(b[0]-p[0])*.12,p[1]+(b[1]-p[1])*.12)
        rounded.append(('M' if not i else 'L')+f' {q[0]} {q[1]} Q {p[0]} {p[1]} {r[0]} {r[1]}')
    d.path(' '.join(rounded)+' Z',GOLD,'6B562D',1)
    d.ellipse(x-1*s,y-1*s,4*s,4*s,GOLD_LIGHT,None)

def front_face(d,turn=0,speech=0):
    # Local correction of the reused head design: softly modelled eye sockets,
    # blue irises, irregular blond fringe and the source's restrained smile.
    d.path('M 578 262 L 577 282 L 619 287 L 619 259 Z','A17D78',INK,1.7)
    d.path('M 571 216 C 568 200 576 190 591 188 C 609 185 625 194 628 209 L 628 242 Q 630 262 614 272 Q 594 280 580 265 C 571 253 567 234 571 216 Z',SKIN,INK,2.5)
    d.path('M 613 194 Q 625 199 628 214 L 627 244 Q 629 261 615 271 L 603 275 L 609 266 L 613 250 L 609 236 L 614 221 Z',SKIN_SHADE,None)
    d.path('M 571 220 C 568 208 568 198 576 193 Q 591 183 605 190 Q 622 191 628 207 L 628 220 L 623 218 L 620 208 L 617 216 L 613 205 L 611 216 L 607 213 L 604 203 L 601 215 L 597 211 L 595 203 L 591 216 L 588 211 L 584 218 L 583 211 L 578 222 L 577 213 Z','DDD4AF',INK,1.5)
    d.path('M 609 191 Q 622 193 627 208 L 628 220 L 621 216 L 616 207 L 614 214 L 611 211 L 614 199 Z','96917A',None)
    for p in ['M 579 194 Q 575 204 579 212','M 586 190 Q 581 202 585 210','M 594 190 Q 601 197 596 208','M 605 192 Q 602 203 606 210','M 617 198 L 621 211']:
        d.line(p,'7F7B64',.65)
    d.path('M 573 229 Q 567 226 568 236 Q 569 245 574 247 L 576 242 Z',SKIN,INK,1)
    d.line('M 571 233 L 572 241','8E655E',.7)
    # The face turns subtly during the camera push; its head does not detach.
    old=d.warp
    def fwarp(x,y):
        x+=4*turn
        return old(x,y) if old else (x,y)
    d.warp=fwarp
    d.path('M 578 220 Q 585 216 592 220 L 592 222 Q 584 220 578 223 Z','9D895F',None)
    d.path('M 603 219 Q 610 214 616 219 L 617 221 Q 609 218 603 222 Z','9D895F',None)
    d.path('M 578 226 Q 585 222 592 226 Q 587 231 579 229 Z','6C5157',None)
    d.path('M 603 225 Q 609 221 616 225 L 616 229 Q 609 231 603 228 Z','6C5157',None)
    d.path('M 579 227 Q 585 223 591 227 Q 585 230 579 229 Z','DCD9C6',INK,.55)
    d.path('M 604 226 Q 610 223 616 226 L 615 229 Q 609 230 604 228 Z','DCD9C6',INK,.55)
    d.ellipse(585.5,227,2.0,1.65,'467691',INK,.4)
    d.ellipse(610.5,226.5,1.9,1.7,'467691',INK,.4)
    d.ellipse(585.8,227, .85,1.1,'211C29',None)
    d.ellipse(610.8,226.5,.8,1.1,'211C29',None)
    d.ellipse(585,226.5,.5,.4,'F5ECDD',None)
    d.ellipse(610,226,.45,.4,'F5ECDD',None)
    d.line('M 579 232 Q 585 234 591 231','95706C',.7)
    d.line('M 604 232 Q 610 234 616 231','95706C',.65)
    d.path('M 597 220 L 600 221 L 602 238 L 607 242 L 600 245 L 594 243 L 594 241 L 599 241 Z','BB8E7E',None)
    d.line('M 598 221 L 600 238 L 605 241 Q 599 245 594 242',INK,.8)
    d.path('M 587 236 L 592 240 L 590 244 L 587 249 L 585 247 Z','A27A72',None)
    d.path('M 608 239 L 612 243 L 615 249 L 613 250 L 609 245 Z','AC7F70',None)
    d.line('M 581 237 L 585 242','9E756D',.65)
    y=253+speech*.8
    d.path([(589,y),(594,y-1),(602,y),(611,y-2),(610,y+.5),(603,y+2),(595,y+2)],'462B31',None)
    d.line([(590,y-.4),(596,y-.2),(603,y+.2),(609,y-1)],'F5DAC0',.65)
    d.line('M 594 259 Q 601 261 607 258','AE7E6D',.65)
    d.line('M 583 257 Q 587 263 592 264','A17166',.65)
    d.line('M 600 265 L 599 268',INK,.7)
    d.warp=old
