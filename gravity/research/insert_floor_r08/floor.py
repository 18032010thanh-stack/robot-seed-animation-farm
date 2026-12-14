"""Correct two native floor mark mechanisms without refitting floor light.

The actual R07 floor has thin low-contrast crack cores and hard footprint
strokes. The source instead shows a broad dark gap with a soft bank and
soft worn interior arcs. Existing gap centerlines, widths, light coefficients,
basin outline and foot contact remain owned by the retained V1 background.
"""

def install(base):
 old_fill=base._feathered_fill
 def feathered_fill(p,q,fill,feather=3.,name='insert_feathered_surface'):
  # The old edge feather consumed most of a narrow gap's interior. Preserve
  # the authored outer polygon; retain a modest soft edge and a dark core.
  result=old_fill(p,q,fill,.85 if name=='insert_slab_gap' else feather,name)
  if name=='insert_slab_gap' and result:
   result['gravity_component']='insert_floor_gap_core'
  return result
 base._feathered_fill=feathered_fill
 old_background=base._background
 arcs=(
  [443,399,(434,389,450,383,471,389),(490,391,499,401,504,411)],
  [353,472,(373,481,397,477,416,470),(423,468,429,463,436,462)])
 def background(p,frame):
  old_line=p.line;changed=[0,0]
  def line(q,*args,**kwargs):
   for i,target in enumerate(arcs):
    if q==target:
     changed[i]+=1
     base._soft_ribbon(p,q,(13.5,8.5)[i],('6f6c79','474457')[i],(.50,.75)[i],True)
     obj=next(o for o in p.collection.all_objects if o.get('canvas_order')==p._draw_count)
     obj['gravity_component']='insert_floor_soft_worn_arc'
     return
   return old_line(q,*args,**kwargs)
  p.line=line
  try:old_background(p,frame)
  finally:p.line=old_line
  if changed!=[1,1]:raise RuntimeError('Retained floor arc producer changed')
 base._background=background
