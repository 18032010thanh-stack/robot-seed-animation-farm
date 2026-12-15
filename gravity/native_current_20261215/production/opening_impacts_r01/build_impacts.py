"""Native Blender authored impact and fist insert, source frames 60--70.

All visible pixels originate from Blender meshes/materials/curves/compositor.
Paths below are manually authored drawing controls, in a 1920x1080 design space.
The source movie is used privately for observation; this program never reads it.
Each saved native scene contains the short shot's animation, including the
impact palette inversion, hand recoil, background travel and pressure wave.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import time

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

SOURCE_SHA = 'b20791a83a5193b20554a2651c5d9606c2f7195cec93926b4168a41ef21ea95b'
INK = '#17131f'


def linear(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def rgba(color, alpha=1):
    if isinstance(color, str):
        color = color.lstrip('#')
        color = [int(color[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(linear(v) for v in color[:3]) + (alpha,)


def path(spec, steps=14):
    """Expand only hand-authored M/L/C/Q/Z controls into native vertices."""
    tokens = re.findall(r'[MLCQZmlcqz]|[-+]?(?:\d*\.\d+|\d+)', spec)
    pts, i, cmd, pos, first = [], 0, None, (0., 0.), None
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i].upper(); i += 1
            if cmd == 'Z':
                break
        if cmd in ('M', 'L'):
            pos = (float(tokens[i]), float(tokens[i+1])); i += 2
            pts.append(pos)
            if first is None: first = pos
            if cmd == 'M': cmd = 'L'
        elif cmd == 'C':
            a = (float(tokens[i]),float(tokens[i+1])); b = (float(tokens[i+2]),float(tokens[i+3])); c = (float(tokens[i+4]),float(tokens[i+5])); i += 6
            p0 = pos
            for j in range(1,steps+1):
                t = j/steps; u = 1-t
                pts.append(tuple(u*u*u*p0[k]+3*u*u*t*a[k]+3*u*t*t*b[k]+t*t*t*c[k] for k in (0,1)))
            pos = c
        elif cmd == 'Q':
            a = (float(tokens[i]),float(tokens[i+1])); c = (float(tokens[i+2]),float(tokens[i+3])); i += 4
            p0 = pos
            for j in range(1,steps+1):
                t=j/steps; u=1-t
                pts.append(tuple(u*u*p0[k]+2*u*t*a[k]+t*t*c[k] for k in (0,1)))
            pos=c
        else:
            raise ValueError((cmd,tokens[i:i+8]))
    return pts


class Painter:
    """Batch same-material native faces; no object for each stroke or window."""
    def __init__(self, name, parent=None):
        self.name=name; self.groups={}; self.materials={}; self.objects=[]; self.parent=parent

    def mat(self,color,alpha=1,boost=1):
        key=(str(color),round(alpha,5),round(boost,4))
        if key not in self.materials:
            m=bpy.data.materials.new(self.name+'_'+str(len(self.materials)))
            m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
            out=nt.nodes.new('ShaderNodeOutputMaterial')
            em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=rgba(color); em.inputs['Strength'].default_value=boost
            if alpha < .99999:
                tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=alpha
                nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
            else: nt.links.new(em.outputs[0],out.inputs[0])
            self.materials[key]=m
        return key

    def poly(self,pts,color,z=0,alpha=1,boost=1):
        if isinstance(pts,str): pts=path(pts)
        if len(pts)<3: return
        clean=[]
        for p in pts:
            if not clean or math.dist(clean[-1],p)>1e-5: clean.append(p)
        if len(clean)>2 and math.dist(clean[0],clean[-1])<1e-5: clean.pop()
        pts=clean
        key=self.mat(color,alpha,boost)
        verts,faces=self.groups.setdefault(key,([],[]))
        base=len(verts)
        coords=[Vector((float(x),1080-float(y),float(z))) for x,y in pts]
        triangles=tessellate_polygon([coords])
        idx={tuple(v):j for j,v in enumerate(coords)}
        verts.extend(tuple(v) for v in coords)
        for tri in triangles:
            faces.append(tuple(base+(v if isinstance(v,int) else idx[tuple(v)]) for v in tri))

    def stroke(self,pts,color=INK,width=3,z=1,closed=False,alpha=1,boost=1):
        if isinstance(pts,str): pts=path(pts)
        if len(pts)<2:return
        if closed: pts=pts+[pts[0]]
        for a,b in zip(pts,pts[1:]):
            dx=b[0]-a[0]; dy=b[1]-a[1]; le=math.hypot(dx,dy)
            if le<1e-7: continue
            nx=-dy/le*width*.5; ny=dx/le*width*.5
            self.poly([(a[0]+nx,a[1]+ny),(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny)],color,z,alpha,boost)
        # Circular joins avoid cracks and preserve varying path tangent.
        if width>1.5:
            for p in pts: self.ellipse(p[0],p[1],width*.5,width*.5,color,z,alpha=alpha,n=8,boost=boost)

    def shape(self,spec,color,z=0,stroke=INK,width=4):
        pts=path(spec) if isinstance(spec,str) else spec
        self.poly(pts,color,z)
        if stroke and width:self.stroke(pts,stroke,width,z+.05,True)

    def ellipse(self,x,y,rx,ry,color,z=0,alpha=1,n=64,boost=1,rotation=0):
        co,si=math.cos(rotation),math.sin(rotation)
        pts=[]
        for i in range(n):
            a=2*math.pi*i/n; xx=rx*math.cos(a); yy=ry*math.sin(a)
            pts.append((x+xx*co-yy*si,y+xx*si+yy*co))
        self.poly(pts,color,z,alpha,boost)

    def ring(self,x,y,rx,ry,color,width,z=0,alpha=1,n=140,boost=1):
        pts=[(x+rx*math.cos(2*math.pi*i/n),y+ry*math.sin(2*math.pi*i/n)) for i in range(n)]
        self.stroke(pts,color,width,z,True,alpha,boost)

    def flush(self):
        for key,(verts,faces) in self.groups.items():
            mesh=bpy.data.meshes.new(self.name+'_geometry'); mesh.from_pydata(verts,[],faces); mesh.update()
            ob=bpy.data.objects.new(self.name+'_'+str(len(self.objects)),mesh)
            bpy.context.scene.collection.objects.link(ob); ob.data.materials.append(self.materials[key])
            if self.parent:ob.parent=self.parent
            self.objects.append(ob)
        self.groups.clear()
        return self.objects


def empty(name,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o.location=loc
    return o


def init_scene(name,args,start,end):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.name=name
    s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=args.samples
    s.cycles.use_denoising=False; s.cycles.max_bounces=2; s.cycles.transparent_max_bounces=48
    s.render.resolution_x=args.width; s.render.resolution_y=args.height; s.render.resolution_percentage=100
    s.render.fps=30; s.render.film_transparent=False
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='8'
    s.render.threads_mode='FIXED'; s.render.threads=args.threads
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.view_settings.exposure=0; s.view_settings.gamma=1
    s.frame_start=start; s.frame_end=end
    cam=bpy.data.cameras.new('Exact_1920_1080_design_camera'); ob=bpy.data.objects.new('Camera',cam); s.collection.objects.link(ob)
    cam.type='ORTHO';cam.ortho_scale=1920;cam.clip_start=.1;cam.clip_end=5000
    ob.location=(960,540,2000); s.camera=ob
    w=bpy.data.worlds.new('Unlit_native_drawing');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1);s.world=w
    s.use_nodes=True; nt=s.node_tree; nt.nodes.clear()
    rl=nt.nodes.new('CompositorNodeRLayers'); gl=nt.nodes.new('CompositorNodeGlare'); gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.2;gl.size=7
    co=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],gl.inputs['Image']);nt.links.new(gl.outputs[0],co.inputs[0])
    s['source_global_frames']=f'{start}..{end}';s['source_reference_sha256']=SOURCE_SHA
    s['provenance']='Manually authored native vector surfaces; no source-image input, no raster trace.'
    s['quality_status']='CANDIDATE_REQUIRES_VISUAL_AND_MOTION_REVIEW'
    return s


def animate_material(mat,c0,c1,f0,f1):
    em=next(n for n in mat.node_tree.nodes if n.type=='EMISSION')
    em.inputs['Color'].default_value=rgba(c0);em.inputs['Color'].keyframe_insert('default_value',frame=f0)
    em.inputs['Color'].default_value=rgba(c1);em.inputs['Color'].keyframe_insert('default_value',frame=f1)
    for fc in mat.node_tree.animation_data.action.fcurves:
        for p in fc.keyframe_points:p.interpolation='CONSTANT'


def impact_tableau(args):
    s=init_scene('OPEN_002_NATIVE_IMPACT_F60_62',args,60,62)
    p=Painter('Impact')
    bg='#1d202f'; cream='#f0e5c8'; dark='#0b0e15'
    p.poly([(-20,-20),(1940,-20),(1940,1100),(-20,1100)],bg,-100)
    # Deliberately layered floor impact shapes and pressure starburst.
    p.poly([(960,640),(654,846),(201,1041),(391,1002),(777,843),(590,960)],'#10151f',-95)
    p.poly([(974,643),(1122,883),(1262,1085),(1219,946),(1289,1018),(1178,811)],'#32384e',-95)
    rng=random.Random(6031)
    for j in range(81):
        angle=rng.uniform(0,math.tau); dy=math.sin(angle)*.37;dx=math.cos(angle)
        length=rng.uniform(280,1460);tip=(950+dx*length,640+dy*length)
        near=rng.uniform(25,160); w=rng.uniform(1.2,22)
        inner=(950+dx*near,640+dy*near)
        p.poly([(inner[0]-dy*w,inner[1]+dx*w),tip,(inner[0]+dy*w,inner[1]-dx*w)],cream,-70+j*.015)
    for pts in [ [(0,610),(206,629),(266,619),(326,631),(386,633),(950,642)], [(0,771),(208,741),(219,700),(358,656),(362,645),(950,642)], [(952,644),(1212,683),(1274,709),(1245,732),(1433,778),(1587,823)], [(960,642),(1234,562),(1296,549),(1320,560),(1480,499),(1469,487)],[(950,640),(807,810),(771,802),(816,858),(875,902),(850,1080)] ]:
        p.stroke(pts,cream,5,-65)
    for x,y,w,h in [(725,313,12,95),(802,188,7,356),(850,162,12,472),(1033,197,5,151),(1133,440,13,166),(1201,469,10,137),(1255,381,17,250),(1291,423,13,195),(506,534,10,85),(535,512,13,108),(649,508,13,109),(777,541,12,82)]:
        p.poly([(x-w*.5,y+h),(x,y),(x+w*.5,y+h)],cream,-60)
    # Soft native halo layers. No image or texture is involved.
    for k in range(16,0,-1):
        p.ring(725,363,91+k*1.6,109+k*1.6,cream,3.0,-45,alpha=.013)
    p.ring(725,363,91,109,dark,10,-44)
    debris=Painter('Rising_impact_debris')
    for pts in [[(678,175),(710,160),(731,174),(753,179),(755,197),(727,220),(695,220)],[(781,127),(805,129),(818,143),(799,161),(782,148)],[(1031,137),(1053,145),(1052,174),(1035,171),(1018,158)],[(584,276),(604,259),(629,266),(623,288),(604,292)],[(1264,335),(1282,333),(1274,351)],[(1281,349),(1320,339),(1357,348),(1336,384)],[(1258,398),(1297,375),(1322,399),(1312,427),(1284,426)],[(1427,437),(1442,408),(1467,416),(1469,446),(1447,454)],[(1238,462),(1247,447),(1267,453),(1261,471)]]:
        debris.poly(pts,cream,-40)
    for j in range(25):
        x=rng.uniform(10,1920);y=rng.uniform(523,1034)
        if 840<x<1120:continue
        debris.ellipse(x,y,rng.uniform(3,12),rng.uniform(2,5),cream,-35,n=16,rotation=-.3)
    debris.flush()
    for ob in debris.objects:
        ob.location.y=0;ob.keyframe_insert('location',frame=60)
        ob.location.y=24;ob.keyframe_insert('location',frame=62)
    # Receiver: one continuous outline through curl, head, neck, trunk and legs.
    receiver='M967 1115 L950 842 C944 838 935 836 935 823 L936 792 Q918 785 924 774 L935 757 L936 670 L923 654 L935 636 C931 600 949 563 956 545 L953 521 C893 490 856 444 861 388 C865 324 911 277 980 260 L981 250 C966 258 945 253 940 243 C931 224 952 205 971 214 C992 222 995 241 996 260 C1066 261 1123 307 1129 379 C1136 440 1106 491 1047 516 C1049 538 1066 555 1071 575 L1083 620 L1117 650 Q1125 657 1116 663 Q1108 667 1102 660 L1086 648 L1085 709 L1074 737 L1079 820 Q1079 833 1067 836 L1067 1115 Z'
    p.shape(receiver,cream,2,dark,3)
    # Attacker profile with shoulder, abdomen, arm and silhouette cape.
    hero='M-30 111 L3 139 L0 186 L27 217 L45 229 L78 269 C112 269 155 252 182 242 L193 230 L216 225 L244 229 L268 222 L302 219 C325 204 350 222 380 246 L414 250 L451 264 L507 287 L545 306 L594 319 L651 342 L658 357 C675 343 673 370 704 385 C722 350 741 335 774 339 C805 339 837 358 847 385 C856 414 834 437 818 449 L849 463 C893 484 914 527 931 565 L951 618 L965 627 L976 608 L977 627 L1002 631 L976 638 L990 655 L967 646 L945 659 L942 645 L923 644 L902 654 L897 638 L917 631 L923 618 C892 616 852 598 825 579 L789 550 L722 533 L651 512 L616 499 L608 550 L590 570 L548 648 L532 643 L546 592 L562 557 L582 511 C532 524 487 504 451 482 L398 446 L349 418 L320 397 L298 390 C243 401 182 402 129 409 C72 418 35 401 7 369 L-30 333 Z'
    p.shape(hero,dark,5,cream,2)
    p.flush()
    for painter in (p,debris):
        for key,m in painter.materials.items():
            c=key[0]
            if c==bg:animate_material(m,bg,'#d3c8ac',61,62)
            elif c==dark:animate_material(m,dark,'#292b43',61,62)
            elif c==cream:
                # Receiver remains light; separated material assignment below.
                animate_material(m,cream,'#34364e',61,62)
    # Receiver occupies a separate object/material to preserve the exact polarity.
    # Rebuild just the receiver in front of effect strokes and behind attacker.
    body=Painter('Receiver_fixed_cream')
    body.shape(receiver,cream,3,dark,2.8)
    body.ellipse(963,235,14,10,bg,3.2,n=40)
    body.flush()
    for key,m in body.materials.items():
        if key[0]==dark:animate_material(m,dark,'#34364e',61,62)
        elif key[0]==bg:animate_material(m,bg,'#d3c8ac',61,62)
    return s


def city_background():
    """Hand designed distant facades; native soft-window layers, no raster cache."""
    root=empty('CITY_BACKGROUND_TRAVEL')
    p=Painter('Defocused_city',root)
    p.poly([(-200,-100),(2100,-100),(2100,1200),(-200,1200)],'#2b3742',-150)
    rng=random.Random(63123)
    towers=[(-90,-180,382,1230,'#27323e'),(250,-330,277,1420,'#242b38'),(515,-130,382,1360,'#293541'),(880,-230,430,1450,'#212633'),(1284,-250,307,1430,'#2c2936'),(1550,-150,440,1330,'#272630')]
    for n,(x,y,w,h,col) in enumerate(towers):
        p.poly([(x,y),(x+w,y+35),(x+w,y+h),(x,y+h-25)],col,-142+n*.1)
        for j in range(14):
            yy=y+55+j*99
            for k in range(4):
                if rng.random()<.30:continue
                xx=x+25+k*w/4;ww=w/7;hh=rng.uniform(28,57)
                bright=rng.choice(['#736453','#836c54','#b19874','#656463','#3f5362'])
                # Soft windows are several native translucent layers.
                for pad,al in [(1,1.0)]:
                    p.poly([(xx-pad,yy-pad),(xx+ww+pad,yy-pad-5),(xx+ww+pad,yy+hh+pad),(xx-pad,yy+hh+pad+6)],bright,-135+n*.1+pad*.001,alpha=al)
        for j in range(1,12):
            yy=y+j*100
            p.stroke([(x,yy),(x+w,yy+10)],'#242e3b',12,-128+n*.1)
    p.poly([(215,810),(224,807),(224,873),(215,876)],'#267680',-120)
    # Broad navy haze keeps the background secondary to contact contours.
    # Native compositor handles defocus without stochastic translucent facades.
    p.flush()
    root.location.x=0;root.keyframe_insert('location',frame=63)
    root.location.x=-25;root.keyframe_insert('location',frame=70)
    return p


def fist_insert(args):
    s=init_scene('OPEN_003_NATIVE_CONTACT_F63_70',args,63,70)
    city_background()
    torso_root=empty('UPRIGHT_RECEIVER_NO_RECOIL')
    t=Painter('Receiver_torso',torso_root)
    light='#f3eadb';shadow='#8681a7'
    t.shape('M1001 -80 L1511 -80 L1535 19 C1552 87 1521 157 1537 229 L1690 1028 Q1694 1072 1672 1140 L758 1140 C750 1050 753 986 787 866 C757 791 770 707 780 633 C771 565 775 520 789 450 C802 338 858 204 925 134 C954 105 978 86 1005 75 Z',light,3,INK,7)
    t.poly('M1009 -20 L1129 -20 L1114 54 C1069 48 1030 54 1009 65 Z','#e6d9ce',3.2)
    # Chest and flank form shadow is drawn, as in the source.
    t.poly('M798 401 C800 444 815 467 816 511 L820 673 L824 789 C823 834 808 852 793 866 C778 815 763 743 779 645 C770 567 776 478 798 401 Z',shadow,4)
    t.poly('M788 867 C816 843 831 855 822 893 C797 942 774 1003 765 1052 L755 1104 C751 1022 758 947 788 867 Z',shadow,4)
    t.stroke('M790 854 C816 837 843 844 881 858',INK,3,5)
    t.ellipse(925,874,2,2,INK,5,n=12)
    t.poly('M950 146 C988 112 1044 99 1118 99 C1061 111 1003 124 950 146 Z','#c4b9be',4)
    # Foreground arm continuous contour; no torso seam or exposed neck patch.
    t.shape('M1128 -80 C1109 -2 1106 55 1119 109 C1135 167 1177 198 1212 259 C1249 323 1258 397 1278 475 L1318 640 C1361 797 1406 943 1404 1130 L1681 1130 C1710 1069 1688 1015 1680 972 L1560 334 C1543 253 1517 194 1528 120 C1542 57 1536 -15 1514 -80 Z',light,6,INK,7)
    t.poly('M1123 130 C1151 151 1218 145 1232 192 C1224 235 1219 261 1250 319 L1270 385 C1232 357 1213 311 1200 280 C1164 229 1132 194 1123 130 Z',shadow,6.3)
    t.poly('M1511 -15 C1488 22 1445 76 1449 110 C1452 146 1508 164 1527 195 C1524 148 1539 97 1531 50 Z',shadow,6.3)
    t.poly('M1315 640 C1329 698 1345 747 1333 806 C1329 847 1283 909 1228 938 C1285 938 1354 918 1384 892 Z',shadow,6.3)
    t.poly('M1668 967 C1684 999 1680 1022 1658 1043 L1640 1115 L1682 1115 Q1708 1055 1668 967 Z',shadow,6.3)
    t.stroke([(1278,480),(1317,633)],'#aab2d8',2.1,6.4)
    t.flush()
    torso_root.location.x=0;torso_root.keyframe_insert('location',frame=63)
    torso_root.location.x=11;torso_root.keyframe_insert('location',frame=70)
    # One native hand: fist silhouette, individual knuckles, thumb pad and nail.
    hand_root=empty('HERO_HAND_CONTACT_RECOIL')
    h=Painter('Hero_fist',hand_root)
    skin='#edbf8d';skinshade='#8a747f'
    h.shape('M395 383 C465 384 540 381 608 366 C633 348 676 336 700 354 C718 365 729 385 726 405 C740 418 747 437 738 457 C770 468 789 497 779 523 C799 542 817 567 803 594 C790 607 787 612 787 626 C803 659 787 683 765 686 L734 700 C716 733 687 739 658 721 C625 702 622 703 596 710 C561 718 531 699 506 681 C468 656 435 639 397 629 Z',skin,12,INK,8)
    h.poly('M486 469 C529 457 569 441 594 439 L618 468 L686 479 L716 509 C695 520 655 519 631 507 C602 507 593 531 587 554 L601 598 L618 648 L649 695 C617 682 596 674 568 674 C544 678 523 669 511 653 C495 637 484 624 477 613 C470 573 461 530 481 515 C466 506 471 481 486 469 Z',skinshade,12.2)
    h.poly('M397 610 C432 629 465 641 503 667 C531 694 554 710 592 705 L622 703 C644 710 663 730 687 729 L717 712 L713 683 L671 697 L651 686 L636 665 L596 675 L555 663 L518 630 L470 611 L430 550 Z',skinshade,12.3)
    # Top knuckle curves and bent fingertip.
    h.shape('M586 452 C570 436 560 412 570 394 C579 373 596 376 618 384 C647 367 679 347 701 364 C718 376 724 397 722 413 C742 430 746 451 725 465 C706 484 678 474 647 466 C624 463 602 464 586 452 Z',skin,13,INK,6)
    h.poly('M573 430 C596 441 611 434 629 436 C655 441 670 458 691 453 C714 453 725 447 739 439 C742 456 725 470 708 474 C681 479 659 466 635 465 L604 461 Z',skinshade,13.2)
    h.stroke('M624 384 Q643 398 665 398',INK,5,13.4)
    h.stroke('M577 394 Q591 398 581 422','#8a747f',2,13.4)
    h.shape('M591 460 C613 465 629 469 647 469 C670 476 696 482 719 471 C745 470 768 480 777 502 C786 525 762 550 734 548 C702 546 678 534 655 536 C626 541 604 536 586 518 C572 501 566 479 591 460 Z',skin,14,INK,6)
    h.poly('M582 508 C601 517 616 512 636 509 C661 512 679 528 702 524 C739 537 755 528 776 515 C773 540 748 552 723 548 C696 546 677 535 653 536 C620 542 596 527 582 508 Z',skinshade,14.2)
    h.stroke('M589 468 Q580 478 585 490','#8a747f',2,14.3)
    h.shape('M599 536 C616 535 633 543 654 542 C683 541 705 554 729 554 C758 552 777 548 791 566 C809 591 788 620 758 626 C730 635 701 618 674 618 C649 621 625 621 609 606 C588 584 571 552 599 536 Z',skin,15,INK,6)
    h.poly('M586 563 C607 578 629 591 653 585 C681 582 698 598 725 596 C759 608 781 592 798 585 C801 608 781 623 757 626 C724 631 703 618 674 618 C638 626 612 616 601 600 Z',skinshade,15.2)
    h.shape('M715 624 C736 621 760 625 781 614 C798 636 791 659 776 673 C765 685 742 686 725 682 L712 665 Z',skin,15.4,INK,5)
    h.poly('M718 650 C740 650 756 659 770 651 C785 644 790 631 790 632 C797 654 780 679 755 683 L724 679 Z',skinshade,15.5)
    h.shape('M642 615 C660 592 681 583 699 593 C717 603 714 624 722 643 C734 659 739 683 726 709 C713 735 686 739 666 726 C650 715 637 706 634 686 C631 663 632 633 642 615 Z',skin,17,INK,6)
    h.poly('M651 645 C669 642 687 640 704 623 C709 647 717 657 723 671 C739 702 719 734 691 732 C664 729 650 709 651 684 Z',skinshade,17.3)
    h.shape('M703 615 C686 627 679 649 684 668 C687 683 701 688 712 675 C711 659 705 638 703 615 Z','#a28c9a',17.5,'#5b4f66',3)
    h.stroke('M697 609 L708 613','#f6ddae',2,17.6)
    # Golden cuff and white sleeve share the same transform as the hand.
    h.shape('M271 307 C335 318 389 334 416 376 C433 407 439 455 428 511 C419 557 396 599 367 614 C319 632 255 626 198 606 C264 566 292 463 288 396 C286 357 281 325 271 307 Z','#e2a833',18,INK,7)
    h.poly('M284 470 C303 446 326 468 345 472 C371 461 400 446 432 410 C443 473 429 538 403 583 C381 620 334 632 290 625 L208 609 C262 552 279 501 284 470 Z','#725522',18.3)
    h.shape('M-100 174 C-3 195 78 226 128 251 C182 278 222 301 274 311 C299 350 300 417 290 467 C279 536 250 584 211 602 C159 613 133 596 90 605 L-100 606 Z','#eee5d1',20,INK,7)
    h.poly('M-80 316 C-12 364 21 415 71 415 C105 424 141 381 181 389 C215 392 250 427 292 448 C282 510 260 570 212 600 C160 611 131 596 91 605 L-80 598 Z','#86829f',20.3)
    h.flush()
    hand_root.location=(0,0,0);hand_root.keyframe_insert('location',frame=63)
    hand_root.location=(-30,0,0);hand_root.keyframe_insert('location',frame=70)
    # Pressure ring is an expanding thin native ellipse: no static full-shot hold.
    wave_root=empty('PRESSURE_WAVE_CONTACT_ANCHOR',(777,1080-573,0))
    wave=Painter('Pressure_wave',wave_root)
    pts=[(20*math.cos(i*math.tau/180),1080-250*math.sin(i*math.tau/180)) for i in range(180)]
    wave.stroke(pts,'#fff3d5',3.5,50,True,1.0,boost=1.4)
    wave.flush()
    # Expand the ellipse centerline while preserving stroke thickness.
    for ob in wave.objects:
        ob.shape_key_add(name='Basis')
        end=ob.shape_key_add(name='Expanded_pressure_front')
        for v in end.data:
            x,y,z=v.co
            angle=math.atan2(y/250,x/20)
            cx,cy=20*math.cos(angle),250*math.sin(angle)
            v.co.x=86*math.cos(angle)+(x-cx)
            v.co.y=625*math.sin(angle)+(y-cy)
        end.value=0;end.keyframe_insert('value',frame=63)
        end.value=1;end.keyframe_insert('value',frame=70)
    wave_root.location.x=777;wave_root.keyframe_insert('location',frame=63)
    wave_root.location.x=706;wave_root.keyframe_insert('location',frame=70)
    sparks_root=empty('CONTACT_FLASH_FADE')
    fx=Painter('Contact_sparks',sparks_root)
    for pts in [[(678,333),(738,483)],[(780,315),(778,474)],[(820,318),(797,475)],[(743,700),(697,847)],[(761,702),(736,854)],[(803,699),(841,852)]]:
        fx.stroke(pts,'#2a2431',15,55)
        fx.stroke(pts,'#ffe4a3',10,55.1,boost=1.1)
    rng=random.Random(6301)
    for j in range(25):
        x=rng.uniform(690,825);y=rng.uniform(462,743);r=rng.uniform(1.1,6)
        fx.ellipse(x,y,r,r,'#fff2cf',54,alpha=1,n=12,boost=1.7)
        if r>3:fx.ring(x,y,r,r,'#635771',1,54.2,n=20)
    fx.flush()
    setup_contact_compositor(s,args)
    return s



def setup_contact_compositor(scene,args):
    """Composite only native render layers; no image files or reference pixels."""
    groups={name:bpy.data.collections.new(name) for name in ('BACKGROUND_NATIVE','FOREGROUND_NATIVE','PRESSURE_NATIVE','SPARKS_NATIVE')}
    for col in groups.values():scene.collection.children.link(col)
    for ob in list(scene.objects):
        if ob.type!='MESH':continue
        key='BACKGROUND_NATIVE' if ob.name.startswith('Defocused_city') else 'PRESSURE_NATIVE' if ob.name.startswith('Pressure_wave') else 'SPARKS_NATIVE' if ob.name.startswith('Contact_sparks') else 'FOREGROUND_NATIVE'
        for col in list(ob.users_collection):col.objects.unlink(ob)
        groups[key].objects.link(ob)
    scene.render.film_transparent=True
    layer_names=('FOREGROUND_NATIVE','BACKGROUND_NATIVE','PRESSURE_NATIVE','SPARKS_NATIVE')
    scene.view_layers[0].name=layer_names[0]
    for name in layer_names[1:]:scene.view_layers.new(name)
    for layer in scene.view_layers:
        for child in layer.layer_collection.children:
            if child.name in groups:child.exclude=(child.name!=layer.name)
    nt=scene.node_tree;nt.nodes.clear()
    renders={}
    for name in layer_names:
        n=nt.nodes.new('CompositorNodeRLayers');n.layer=name;n.label=name;renders[name]=n
    blur=nt.nodes.new('CompositorNodeBlur');blur.filter_type='FAST_GAUSS'
    blur.size_x=round(args.width*40/1920);blur.size_y=round(args.height*28/1080)
    nt.links.new(renders['BACKGROUND_NATIVE'].outputs['Image'],blur.inputs['Image'])
    comp=nt.nodes.new('CompositorNodeAlphaOver');comp.inputs[0].default_value=1
    nt.links.new(blur.outputs[0],comp.inputs[1]);nt.links.new(renders['FOREGROUND_NATIVE'].outputs['Image'],comp.inputs[2])
    waveblur=nt.nodes.new('CompositorNodeBlur');waveblur.filter_type='FAST_GAUSS';waveblur.size_x=max(1,round(args.width*3/1920));waveblur.size_y=max(1,round(args.height*3/1080))
    nt.links.new(renders['PRESSURE_NATIVE'].outputs['Image'],waveblur.inputs['Image'])
    waveover=nt.nodes.new('CompositorNodeAlphaOver');waveover.inputs[0].default_value=.48
    nt.links.new(comp.outputs[0],waveover.inputs[1]);nt.links.new(waveblur.outputs[0],waveover.inputs[2])
    sparks=nt.nodes.new('CompositorNodeAlphaOver');sparks.inputs[0].default_value=1
    sparks.inputs[0].keyframe_insert('default_value',frame=63)
    sparks.inputs[0].default_value=0;sparks.inputs[0].keyframe_insert('default_value',frame=69)
    nt.links.new(waveover.outputs[0],sparks.inputs[1]);nt.links.new(renders['SPARKS_NATIVE'].outputs['Image'],sparks.inputs[2])
    gl=nt.nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.1;gl.size=7
    nt.links.new(sparks.outputs[0],gl.inputs['Image'])
    out=nt.nodes.new('CompositorNodeComposite');nt.links.new(gl.outputs[0],out.inputs[0])


def frames_arg(raw):
    out=[]
    for group in raw.split(','):
        if '-' in group:
            a,b=map(int,group.split('-'));out.extend(range(a,b+1))
        else:out.append(int(group))
    if not out or any(f<60 or f>70 for f in out):raise ValueError('This native source supports global frames 60..70 only')
    return sorted(set(out))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--frames',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--width',type=int,default=1920);ap.add_argument('--height',type=int,default=1080)
    ap.add_argument('--samples',type=int,default=16);ap.add_argument('--threads',type=int,default=3)
    ap.add_argument('--build-only',action='store_true');args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    wanted=frames_arg(args.frames);out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
    evidence=out/'native_evidence';evidence.mkdir(exist_ok=True)
    receipt={'schema':'gravity-opening-impact/1','backend':'cloud' if not os.environ.get('GITHUB_ACTIONS') else 'github','source_reference_sha256':SOURCE_SHA,'source_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'frames_requested':wanted,'frames':[],'visual_final':False}
    for shot,subset,builder in [('OPEN_002',[f for f in wanted if f<=62],impact_tableau),('OPEN_003',[f for f in wanted if f>=63],fist_insert)]:
        if not subset:continue
        started=time.perf_counter();scene=builder(args)
        for data in list(bpy.data.images):
            if data.name not in ('Render Result','Viewer Node'):raise RuntimeError('Unexpected image input '+data.name)
        scene.frame_set(subset[0]);
        # Native binary stores editable geometry, materials, camera and F-curves.
        script=bpy.data.texts.new('BUILD_SOURCE.py');script.write(Path(__file__).read_text())
        blend=evidence/(shot+'_ANIMATED_NATIVE.blend');bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
        build=time.perf_counter()-started
        receipt.setdefault('scenes',[]).append({'shot':shot,'objects':len(scene.objects),'materials':len(bpy.data.materials),'native_blend':str(blend),'build_seconds':build,'animation_range':[scene.frame_start,scene.frame_end],'input_images':0})
        for frame in subset:
            if args.build_only:continue
            scene.frame_set(frame);scene.render.filepath=str(out/f'F{frame:06d}.png');start=time.perf_counter()
            bpy.ops.render.render(write_still=True)
            file=Path(scene.render.filepath)
            receipt['frames'].append({'frame':frame,'file':file.name,'seconds':time.perf_counter()-start,'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
            (evidence/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
        (evidence/'render_receipt.json').write_text(json.dumps(receipt,indent=2))
    print('GRAVITY_NATIVE_RECEIPT '+json.dumps(receipt),flush=True)


if __name__=='__main__':main()
