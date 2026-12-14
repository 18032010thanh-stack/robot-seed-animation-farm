"""Authored mountain/contact symbol for the actual two-frame impact insert.

These are manually observed construction anchors and simple vector primitives,
not sampled masks, converted reference pixels or image textures.
"""
import math

START,END=21714,21715
# R02: bounded re-authoring of the same 23 semantic ridge stations after
# actual comparison. No reference pixel/mask extraction constructs geometry.
RIDGE=[(0,640),(95,638),(180,634),(285,630),(370,626),(460,608),
       (550,580),(640,539),(725,492),(800,447),(875,394),(960,369),
       (1045,408),(1120,465),(1190,515),(1265,556),(1345,590),
       (1412,606),(1513,615),(1600,624),(1745,629),(1810,636),(1920,635)]


def ridge_points(offset):
    """A continuous authored ridge with bounded dry-edge variation."""
    result=[]
    for i,((x0,y0),(x1,y1)) in enumerate(zip(RIDGE,RIDGE[1:])):
        left=RIDGE[max(0,i-1)];right=RIDGE[min(len(RIDGE)-1,i+2)]
        m0=(y1-left[1])/(x1-left[0]);m1=(right[1]-y0)/(right[0]-x0)
        count=max(2,math.ceil((x1-x0)/4))
        for j in range(count):
            t=j/count;x=x0+(x1-x0)*t
            y=(2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*(x1-x0)*m0
            y+=(-2*t**3+3*t*t)*y1+(t**3-t*t)*(x1-x0)*m1
            # Fixed native pigment edge; no raster sample drives its points.
            edge=.75*math.sin(x*.31)+.5*math.sin(x*.83)+.35*math.sin(x*1.37)
            result.append((x,y+offset+edge))
    result.append((1920,RIDGE[-1][1]+offset))
    return result


def draw(canvas,frame):
    if frame not in (START,END):raise ValueError('Actual mountain impact is two frames only')
    first=frame==START
    sky='f0e7d2' if first else '0b0a13'
    ground='120f19' if first else 'f5e9d3'
    canvas.box(0,0,1920,1080,sky)
    points=ridge_points(0 if first else -10)
    canvas.path([points[0][0],points[0][1],*points[1:],(1920,1080),(0,1080),'Z'],ground,None)
    if first:
        canvas.el(960,374,90,90,ground)
        canvas.el(960,374,40,40,'ffefcf')
        canvas.box(0,0,1920,6,'0d0810')
    else:
        canvas.el(961,364,150,150,'fdf5e0')
        canvas.el(961,364,73,73,canvas.grad((961,364,73),[
            (0,'ffffff'),(.93,'ffffff'),(1,'fff9ea')]))
        canvas.box(0,1077,1920,3,'090710')
    return {'semantic_objects':['mountain_silhouette','summit_contact_disc','contact_core'],
            'source_frame':frame,'polarity':'dark_mountain' if first else 'pale_mountain',
            'contact_center':[960,374] if first else [961,364],
            'outer_radius_px':90 if first else 150,'core_radius_px':40 if first else 73,
            'ridge_anchor_count':len(RIDGE),'ridge_image_extraction':False}
