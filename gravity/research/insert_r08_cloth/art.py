"""Bounded V1 insert cloth repair based on five exact source keys.

The inherited R07 camera, hand construction, feet, chalk and floor are
unchanged. This changes two real cloth producers and adds one native mark
before the retained upper chest is drawn. No reference image is a runtime input.
"""
import importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('gravity_retained_insert_r07',ROOT/'research/insert_r07/art.py')
R07=importlib.util.module_from_spec(spec);spec.loader.exec_module(R07)
BASE=R07.BASE
OLD_TROUSERS=BASE._trousers
KEYS=(8118,8126,8130,8137,8143)

# Five observed action keys; these are authored garment-fold curves, not
# contours converted from source pixels. The chest owns their upper occlusion.
DIAGONAL_FOLD=(
 [501,274,(530,246,582,229,625,218),(650,209,675,195,690,182)],
 [494,267,(530,236,579,214,626,203),(652,191,680,173,692,161)],
 [497,256,(520,224,566,186,610,169),(643,155,675,144,690,131)],
 [501,225,(523,194,560,163,594,145),(622,129,646,116,674,105)],
 [516,197,(533,170,561,137,588,118),(615,98,650,76,672,62)])

# Folded lower shirt shadow. A continuous curved band replaces the former
# detached pointed patch. Its lower boundary is the existing garment itself.
HEM_TOP=(
 [285,243,(307,280,345,305,384,307),(423,314,460,289,493,270),
  (524,250,553,231,581,216)],
 [277,235,(302,269,340,294,380,299),(421,305,457,283,491,260),
  (521,237,551,219,577,202)],
 [276,223,(299,258,338,278,380,280),(421,287,458,265,490,245),
  (517,220,546,200,573,185)],
 [267,209,(294,240,336,253,379,255),(419,262,460,243,489,226),
  (512,207,534,191,553,177)],
 [251,190,(282,214,331,234,390,235),(431,239,468,230,498,217),
  (520,199,541,180,561,162)])

# Canonical hand-authored 100G lettering on the loose shirt. Affine cloth
# charts follow five observed source states. The upper chest naturally covers
# part of this mark in early poses; no frame mask or visibility key is used.
# Each row is origin x/y and the two local chart axes in 960x540 design units.
LABEL_CHART=(
 [504,226,1.16,-.055,-.70,.82],
 [493,214,1.16,-.035,-.76,.82],
 [496.5,179,1.12,-.025,-.78,.83],
 [495,134.5,1.10,0.,-.83,.83],
 [496,99,1.08,.015,-.80,.83])
INK='1e2233'


def _old_shadow(frame):
 return BASE._path_at(frame,[
  [304,166,(309,209,321,276,362,305),(337,296,310,279,291,255),(284,225,291,191,304,166),'Z'],
  [292,146,(302,188,317,255,365,279),(340,271,309,252,282,228),(273,201,279,169,292,146),'Z'],
  [269,110,(289,156,313,209,367,237),(342,228,307,210,258,195),(249,165,256,134,269,110),'Z']])


def _old_fold(frame):
 return BASE._path_at(frame,[
  [511,252,(550,240,604,225,644,225)],
  [513,228,(553,218,610,207,650,204)],
  [517,203,(560,203,624,202,675,198)]])


def _hem_band(frame):
 top=BASE._frame_path(frame,KEYS,HEM_TOP)
 seat=BASE._seat_path_n(frame)
 # Follow the actual retained lower silhouette back toward the left leg.
 # The new form remains a surface-owned pigment domain, with no outline.
 return top+[(seat[5][-2],seat[5][-1]),seat[6],seat[7],
             (seat[8][-2],seat[8][-1]),(top[0],top[1]),'Z']


def _mark(p,frame):
 x,y,ux,uy,vx,vy=BASE._frame_path(frame,KEYS,LABEL_CHART)
 def transform(a,b):return (x+ux*a+vx*b,y+uy*a+vy*b)
 def path(q,fill=None,stroke=None,width=1):
  return p.path(BASE._map_path(q,transform),fill,stroke,width)
 before=p._draw_count
 # A compact bold numeral and rounded counters. These generic authored
 # glyphs do not contain a raster/font asset or a sampled reference outline.
 path([0,5,(8,0),(15,0),(15,24),(7,24),(7,7),(0,10),'Z'],INK)
 for center in (32,56):
  q=[center,2,(center+7,2,center+8,6,center+8,12),
     (center+8,19,center+6,23,center,23),
     (center-7,23,center-8,18,center-8,12),
     (center-8,5,center-6,2,center,2),'Z']
  path(q,None,INK,5.4)
 path([94,5,(90,1,81,1,77,5),(72,9,72,18,77,22),
       (82,26,91,23,94,19),(94,13),(84,13)],None,INK,5.2)
 for o in p.collection.all_objects:
  if o.get('canvas_order',-1)>before:
   o['gravity_component']='insert_shirt_mark_100G'
   o['source_method']='authored_glyphs_on_five_pose_charts'


def trousers(p,frame):
 old_path,old_line=p.path,p.line
 shadow,fold=_old_shadow(frame),_old_fold(frame)
 changed={'shadow':0,'fold':0}
 def path(q,*args,**kwargs):
  if q==shadow:
   changed['shadow']+=1
   result=old_path(_hem_band(frame),'242a3b',None)
   o=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
   o['gravity_component']='insert_lower_shirt_shadow';return result
  return old_path(q,*args,**kwargs)
 def line(q,*args,**kwargs):
  if q==fold:
   changed['fold']+=1
   result=old_line(BASE._frame_path(frame,KEYS,DIAGONAL_FOLD),BASE.INK,7.0)
   o=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
   o['gravity_component']='insert_diagonal_shirt_fold';return result
  return old_line(q,*args,**kwargs)
 p.path,p.line=path,line
 try:OLD_TROUSERS(p,frame)
 finally:p.path,p.line=old_path,old_line
 if changed!={'shadow':1,'fold':1}:raise RuntimeError('Frozen cloth producer contract changed: '+str(changed))
 _mark(p,frame)


BASE._trousers=trousers
draw_closeup=BASE.draw_closeup
