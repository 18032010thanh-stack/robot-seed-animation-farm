"""Local refinement of the frozen three-body bronze asset, in its1280x720 space.

All silhouette, carving, ink and shadow use the same continuous native view
control. No frame textures or reference pixels enter this scene.
"""
import math


def refined_bronze(A, name='ARC_R03_THREE_BRONZE_BODIES', z=0):
    # The same three body placements and the same palette family as the frozen
    # asset. Narrow joints, distinct neck/head masses and carved limb planes
    # replace the broad repeated bars which read as fingers when inverted.
    all_objects=[]
    body=(
        'M -9 -61 Q -22 -65 -23 -82 Q -25 -100 -11 -106 '
        'Q 6 -112 17 -99 L 23 -88 L 20 -81 L 15 -78 L 15 -65 '
        'L 7 -58 L 14 -51 Q 31 -47 36 -32 L 39 -13 L 30 9 '
        'L 23 30 L 29 51 L 27 73 L 38 116 L 34 142 L 29 184 '
        'L 39 194 L 39 201 L 19 204 L 14 194 L 14 145 L 10 122 '
        'L 1 83 L -7 83 L -14 119 L -24 150 L -23 190 '
        'L -14 196 L -17 204 L -36 205 L -40 195 L -38 149 '
        'L -32 119 L -31 80 L -26 53 L -21 29 L -27 5 '
        'L -37 -17 Q -39 -40 -21 -49 L -9 -54 Z')
    poses=[(-61,18,.87,-.07),(65,10,.84,.06),(0,0,1,0)]
    for k,(dx,dy,scale,shear) in enumerate(poses):
        p=A.Art(f'{name}_HUMAN_{k+1}')
        layer=z+k*3
        def points(spec):
            src=A.lib.path(spec) if isinstance(spec,str) else spec
            return [(640+dx+(x+shear*y)*scale,355+dy+y*scale) for x,y in src]
        def shape(spec,color,lev=0,width=1.75):
            p.shape(points(spec),color,layer+lev,'#48301f' if width else None,width)
        def line(spec,color='#624020',width=1.25,lev=.5):
            p.stroke(points(spec),color,width,layer+lev)
        # Connected shoulder/upper arm/forearm contours sit behind the torso.
        if k==0:
            left='M -28 -43 Q -48 -40 -52 -62 L -57 -112 L -61 -155 Q -62 -167 -53 -170 L -45 -165 L -43 -112 L -39 -75 L -18 -51 Z'
            right='M 25 -44 Q 43 -40 47 -18 L 50 13 L 36 37 L 30 28 L 35 7 L 29 -14 L 16 -35 Z'
        elif k==1:
            left='M -28 -43 L -50 -24 L -63 -3 L -90 -17 L -107 -28 Q -116 -32 -120 -24 L -117 -17 L -96 -2 L -66 17 Q -54 22 -44 8 L -20 -21 Z'
            right='M 26 -46 Q 46 -48 50 -26 L 56 13 L 41 56 L 31 51 L 39 12 L 34 -13 L 18 -31 Z'
        else:
            left='M -26 -46 Q -43 -41 -49 -20 L -58 7 L -83 -7 L -109 -25 Q -119 -29 -122 -22 L -120 -14 L -93 8 L -62 26 Q -51 32 -43 18 L -28 -7 L -15 -30 Z'
            right='M 27 -46 Q 43 -48 47 -68 L 45 -101 L 34 -132 Q 30 -142 37 -147 L 45 -143 L 61 -105 L 65 -72 Q 66 -52 49 -33 L 31 -22 Z'
        shape(left,'#95602b',-.45)
        # The central right arm is the long-view arm constructed below. It
        # replaces this limb instead of adding extra appendages.
        if k!=2:shape(right,'#a26c31',-.35)
        shape(body,'#ae7837')
        # Large form planes stay inside the continuous silhouette.
        shape('M -20 -45 L -6 -53 L 8 -49 L 22 -39 L 25 -22 L 8 -17 L 2 -6 L -14 -11 L -25 -27 Z','#c18e45',.12,0)
        shape('M -20 -44 L -29 -32 L -28 -14 L -17 9 L -15 31 L -24 52 L -29 82 L -29 117 L -34 148 L -33 190 L -24 193 L -28 151 L -15 118 L -6 79 L -9 48 L -8 24 L -14 9 L -13 -7 Z','#7d5126',.18,0)
        shape('M 13 38 L 24 53 L 20 76 L 30 117 L 26 140 L 23 187 L 31 194 L 20 196 L 18 145 L 12 120 L 3 81 L 0 61 Z','#d0a255',.2,0)
        shape('M -18 -83 Q -20 -98 -8 -102 L 3 -99 L -2 -90 L 5 -84 L 0 -74 L -11 -68 L -16 -74 Z','#7a4e24',.25,0)
        shape('M -3 -101 L 9 -99 L 16 -88 L 11 -83 L 12 -77 L 5 -70 L 0 -78 L 4 -86 L -2 -92 Z','#d0a05a',.27,0)
        line('M -23 -27 Q -8 -32 0 -22 L 0 -11 M 3 -23 Q 16 -33 28 -25')
        line('M -14 5 Q -3 10 9 6 M -15 20 Q -3 26 14 20 M -22 43 L -6 52 L 0 65 L 7 50 L 22 43')
        line('M -18 82 L -22 116 L -28 145 M 16 84 L 26 118 L 23 145',width=1.45)
        line('M -13 -91 L -6 -92 M 6 -90 L 13 -89 M 4 -87 L 1 -80 L 7 -78 M -1 -72 L 7 -72',width=.9)
        p.flush();all_objects.extend(p.objects)
    # One long carved arm stays connected at the central shoulder. The old
    # two independent T-shaped bars were not separate limbs in this view.
    # Its distal view changes about a fixed shoulder: the silhouette seen
    # from below is short/axial, the side view opens toward the release.
    p=A.Art(name+'_LONG_VIEW_LINKED_ARM')
    p.shape('M654 318 Q672 312 672 292 L666 263 L659 236 L656 198 L654 161 L653 119 L647 101 Q645 94 638 96 L631 101 L635 122 L638 166 L639 202 L638 234 Q636 253 641 276 L644 304 Z','#a26c31',z+5.65,'#48301f',1.7)
    p.poly('M643 100 L648 119 L650 162 L652 199 L654 237 L662 266 L666 291 L659 307 L652 308 L652 278 L645 252 L645 232 L645 201 L643 164 L640 122 L636 103 Z','#c18e45',z+5.80)
    p.stroke('M651 310 L647 278 L642 252 L642 233 M647 232 L649 202 L646 163 L643 121','#624020',1.2,z+5.9)
    p.flush();arm_objects=p.objects[:];all_objects.extend(arm_objects)
    # One semantic foreshortening channel moves every fill, ink and carving
    # vertex together. It opens continuously during the overhead-to-side turn.
    for ob in all_objects:
        ob.shape_key_add(name='Basis')
        if ob in arm_objects:
            # A native mesh view rig: fill/ink/shadow use the same fixed
            # shoulder and four targets. Interpolation is geometric.
            view_states=[(745,1,0,1),(750,.13,35,.80),(755,0,0,.72),(758,.18,0,.85)]
            for frame,foreshorten,angle,length in view_states:
                key=ob.shape_key_add(name=f'ARM_VIEW_F{frame:06d}')
                for v in key.data:
                    x=v.co.x/1.5;y=720-v.co.y/1.5
                    dx=x-650;dy=(y-315)*length
                    # Blend wrist rotation away from the attached shoulder.
                    w=min(1,max(0,(315-y)/55))
                    ax=math.radians(angle)*w;ca,sa=math.cos(ax),math.sin(ax)
                    x=650+dx*ca-dy*sa;y=315+dx*sa+dy*ca
                    rx=(x-640)*1.5;ry=(355-y)*1.5
                    v.co.x=960+rx*(1-.14*foreshorten)+ry*.035*foreshorten
                    v.co.y=(720-355)*1.5+ry*(1-.36*foreshorten)
                for f,_,_,_ in view_states:
                    key.value=1 if f==frame else 0;key.keyframe_insert('value',frame=f)
            A.PL.linear_keys(ob.data.shape_keys)
            continue
        key=ob.shape_key_add(name='OVERHEAD_FORESHORTENING')
        for v in key.data:
            x=v.co.x-960;y=v.co.y-(720-355)*1.5
            v.co.x=960+x*.86+y*.035
            v.co.y=(720-355)*1.5+y*.64
        for f,value in [(745,1),(750,.13),(755,0),(758,.18)]:
            key.value=value;key.keyframe_insert('value',frame=f)
        A.PL.linear_keys(ob.data.shape_keys)
    return all_objects
