"""Native television plates for F4886..5026.

The four human portraits, broadcast text, facade and exterior scenes are
independent authored curves/meshes. No raster production inputs or tracing.
Design plane:960x540, converted2x by the immutable Gravity drawing core.
"""
import importlib.util,math,random
from pathlib import Path
import bpy

ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
H=module('tv_frozen_training_art',ROOT/'chamber_training_3719_r01/art.py')
A=H.A;D=A.D;C=A.C
shape=A.shape;line=A.line;ellipse=A.ellipse;ring=A.ring;pose=A.pose;visible=A.visible
INK='#272333'

def group(name,objects,pivot=(480,270)):
    # The immutable core shifts children around the pivot but leaves the empty
    # at zero. Static plate sub-rigs must explicitly restore their anchor.
    ob=A.group(name,objects,pivot);ob.location=D.xyz((2*pivot[0],2*pivot[1]),0);return ob

def text(name,body,x,y,size,col,z=30,bold=False):
    before=set(bpy.data.objects);D.text_obj(name,body,2*x,2*y,2*size,col,z,bold)
    ob=next(iter(set(bpy.data.objects)-before))
    if bold:ob.data.offset=1.15
    return ob

def opacity(obs,keys,name):return H.opacity(obs,keys,name)

def plate_gradient(name,colors,z=-40):
    """Native generated-coordinate color ramp, invariant to rig placement."""
    ob=shape(name,[(0,0),(960,0),(960,540),(0,540)],colors[0],None,z=z)
    ma=ob.data.materials[0].copy();ob.data.materials[0]=ma;n=ma.node_tree.nodes;l=ma.node_tree.links
    em=next(q for q in n if q.type=='EMISSION');tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB')
    for i,col in enumerate(colors):
        e=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(i/(len(colors)-1));e.position=i/(len(colors)-1);e.color=(*D.rgb(col),1)
    l.new(tc.outputs['Generated'],sep.inputs[0]);l.new(sep.outputs['Y'],r.inputs[0]);l.new(r.outputs[0],em.inputs['Color']);return ob

def panora(x=17,y=17,s=1,z=90):
    before=set(bpy.data.objects)
    shape('panora_dark_capsule','M31 14 L136 14 Q153 14 153 33 Q153 51 136 51 L31 51 Z','#343646',None,z=z,alpha=.84)
    ellipse('panora_circle',32,32,16.7,16.7,'#162d40','#d9e4e0',1.2,z=z+.1)
    shape('panora_teal_half','M16 33 L48 33 Q45 47 32 48 Q19 47 16 33 Z','#477f82',None,z=z+.2)
    line('panora_equator',[(16,33),(48,33)],'#d1e8df',.8,z=z+.3)
    ellipse('panora_small_glint',36,26,2.5,2.5,'#cbd8e7',None,z=z+.4)
    text('panora_logotype','PANORA',55,39,18,'#d4d8e1',z+.5,True)
    root=group('panora_native_logo',set(bpy.data.objects)-before,(17,17))
    root.location.x+=2*(x-17);root.location.y-=2*(y-17);root.scale=(s,s,1)
    return root,set(bpy.data.objects)-before

def lowerthird(first,last,animated=True,z=91):
    before=set(bpy.data.objects)
    shape('four_title_drop_shadow',[(49,439),(488,439),(488,477),(49,477)],'#1d2432',None,z=z,alpha=.18)
    shape('four_title_dark_edge',[(47,435),(53,435),(53,472),(47,472)],'#193043',None,z=z+.1)
    shape('four_title_white_bar',[(53,435),(484,435),(484,472),(53,472)],'#edf4f3',None,z=z+.2)
    text('four_title_words','THE UNDEFEATED FOUR',67,462,25.5,'#15243a',z+.3,True)
    root=group('four_title_native_rig',set(bpy.data.objects)-before,(266,454))
    if animated:
        pose(root,[(first,-340,454,1,0),(4988,-340,454,1,0),(4994,239,454,1,0),(4997,266,454,1,0),(last,266,454,1,0)])
    return root,set(bpy.data.objects)-before

def curly_portrait():
    """Short curly light-brown hair, youthful round face and blue jacket."""
    before=set(bpy.data.objects)
    shape('curly_blue_jacket','M189 290 L208 273 L226 257 L236 250 L263 252 L285 266 L306 276 L322 294 L190 294 Z','#91aebc',INK,1.0,z=21)
    shape('curly_jacket_left_shade','M191 291 L211 274 L225 269 L217 283 L233 294 Z','#4c768b',None,z=21.1)
    shape('curly_jacket_right_shade','M272 260 L298 279 L312 277 L321 292 L308 294 L291 278 L280 273 Z','#4d6f87',None,z=21.2)
    shape('curly_inner_sweater','M230 265 L267 263 L279 294 L241 294 Z','#c8b79a','#595a57',.6,z=22)
    line('curly_sweater_seams','M248 274 L249 293 M252 273 L252 294','#8f8777',.6,z=22.1)
    shape('curly_neck','M242 248 L260 246 L267 266 L248 268 L240 258 Z','#e8b783','#705b4f',.8,z=23)
    shape('curly_left_collar','M231 253 L235 270 L245 275 L237 254 Z','#c4d0cd','#586f77',.7,z=24)
    shape('curly_right_collar','M265 249 L277 266 L291 275 L276 272 L266 258 Z','#4e7598','#354b69',.8,z=24.1)
    shape('curly_face','M230 214 Q233 204 251 203 Q270 204 275 218 L276 239 Q270 254 254 261 Q243 262 233 249 L226 238 L227 223 Z','#efbb84',INK,1.1,z=25)
    shape('curly_face_right_shadow','M268 214 L275 218 L276 239 Q269 254 255 261 L252 256 Q264 247 265 235 Z','#a27b6b',None,z=25.1)
    shape('curly_hair_mass','M223 220 Q217 220 220 214 Q216 210 224 205 Q221 198 228 198 Q229 191 238 193 Q243 188 250 190 Q256 185 262 190 Q269 187 273 194 Q280 194 282 200 Q288 202 286 208 Q290 213 285 219 L284 226 L275 225 L270 219 Q247 214 226 221 Z','#ab9677',INK,1.0,z=26)
    shape('curly_hair_light','M224 209 Q231 205 236 207 Q234 199 241 197 Q250 196 253 202 Q259 192 266 197 Q274 198 273 207 Q281 204 282 212 L278 220 Q254 215 226 220 Z','#b8a184',None,z=26.1)
    for x,y,r in [(228,208,4),(239,199,5),(251,197,5),(263,196,4),(276,205,4),(281,216,4)]:
        ellipse('curly_hair_small_lock',x,y,r,r*.8,'#b7a184',None,z=26.2)
    line('curly_left_brow','M237 226 Q242 223 247 225','#6b5140',1.5,z=27)
    line('curly_right_brow','M257 226 Q262 223 267 225','#6b5140',1.5,z=27)
    shape('curly_left_eye','M238 232 Q242 228 246 232 Q242 234 238 232 Z','#44352f',None,z=27.2)
    shape('curly_right_eye','M258 232 Q262 229 266 233 Q262 234 258 232 Z','#44352f',None,z=27.2)
    shape('curly_nose_shadow','M250 234 L253 242 L258 244 L252 247 L247 244 Z','#9a6a53',None,z=27.3)
    line('curly_nose_edge','M251 235 L251 243 L247 244','#775541',.6,z=27.4)
    line('curly_closed_smile','M245 251 Q251 256 258 251','#7c5544',.9,z=27.5)
    line('curly_chin','M248 257 Q254 259 258 255','#b08060',.55,z=27.6)
    line('curly_jacket_folds','M200 286 L214 286 L220 291 M282 281 L291 280 L302 292 M228 270 L232 283','#46677b',.65,z=28)
    shape('curly_bent_glove','M262 294 L267 288 Q269 282 274 285 Q278 277 281 281 L286 278 L293 285 L294 294 Z','#e8e7d5','#70818a',.8,z=28.2)
    return group('portrait_curly_human',set(bpy.data.objects)-before,(255,244))

def visor_portrait():
    """Tall angular male face, swept dark hair and transparent gold visor."""
    before=set(bpy.data.objects)
    shape('visor_body','M378 292 L379 267 Q383 250 397 251 L409 255 L416 247 L450 246 L459 252 Q476 247 486 254 L497 269 L497 293 Z','#24232a',INK,1.0,z=21)
    shape('visor_left_shoulder','M379 272 Q377 253 390 253 Q403 253 407 270 L407 284 L379 283 Z','#20212a','#30272d',.7,z=21.2)
    shape('visor_right_shoulder','M466 255 Q485 246 494 264 L497 280 L468 284 Z','#25232a','#30272d',.7,z=21.3)
    shape('visor_yellow_left_arm',[(379,283),(407,284),(407,294),(379,294)],'#e9ba3f',None,z=21.4)
    shape('visor_yellow_right_arm',[(469,282),(497,280),(497,294),(469,294)],'#d9ad3c',None,z=21.4)
    shape('visor_neck','M417 236 L447 236 L452 255 Q441 271 434 276 Q425 269 414 258 Z','#e6c3a1',INK,.9,z=22)
    shape('visor_neck_shadow','M439 240 L447 236 L450 254 L439 259 L430 252 Z','#b18d7b',None,z=22.1)
    line('visor_neck_tendons','M422 244 L424 257 M442 244 L437 258','#8d6f60',.7,z=22.2)
    shape('visor_hair_back','M409 202 Q405 179 416 169 Q432 156 449 166 Q466 175 465 198 L461 217 L452 221 L414 216 Z','#201b23',INK,1,z=23)
    shape('visor_face','M413 184 Q421 173 430 180 Q444 186 449 178 Q459 184 460 200 L458 222 Q452 240 438 248 Q426 248 418 237 L413 224 L410 206 Z','#edd0ac',INK,.9,z=24)
    shape('visor_face_right_shade','M450 181 Q461 187 460 201 L458 222 Q452 239 438 248 L435 244 L443 232 L446 214 Z','#bd927e',None,z=24.1)
    shape('visor_left_ear','M410 203 Q405 197 407 211 L411 217 L414 214 L413 204 Z','#d2ab93','#5e4945',.7,z=24.2)
    shape('visor_right_ear','M459 201 Q468 195 465 212 L460 219 L458 216 Z','#bb8b7b','#574146',.7,z=24.2)
    line('visor_ear_inner','M461 204 L463 205 L461 212','#76534f',.7,z=24.3)
    shape('visor_hair_front','M410 197 Q407 177 421 168 Q434 157 449 165 Q466 175 465 198 L460 204 L455 184 Q449 174 442 181 L431 183 Q423 181 420 179 L414 185 L413 202 Z','#241e25',INK,1,z=25)
    shape('visor_gold_hair_stripe','M435 180 Q437 170 441 164 L447 166 Q443 172 441 181 Z','#f1c43d','#bd8a25',.5,z=25.1)
    line('visor_left_brow','M415 199 Q422 196 429 199','#4e3936',1.1,z=26)
    line('visor_right_brow','M436 199 Q444 196 451 200','#4e3936',1.1,z=26)
    for side,x in [('left',422),('right',444)]:
        shape('visor_'+side+'_white',f'M{x-6} 204 Q{x} 200 {x+6} 205 Q{x} 209 {x-6} 204 Z','#eee4c6',None,z=26.1)
        ellipse('visor_'+side+'_iris',x,204,2.5,3.5,'#82755b',None,z=26.2)
        ellipse('visor_'+side+'_pupil',x,204,1.1,2,'#2b2b30',None,z=26.3)
        ellipse('visor_'+side+'_eye_glint',x-.7,202.7,.8,.8,'#fcf0c6',None,z=26.4)
    line('visor_nose','M430 207 L428 217 L431 220 M433 220 L435 219','#866756',.7,z=26.5)
    line('visor_mouth','M425 229 Q433 232 441 229','#8e6b59',.75,z=26.6)
    line('visor_chin_crease','M427 240 Q436 243 442 238','#c2a07e',.5,z=26.7)
    shape('visor_transparent_yellow_lens',[(409,195),(456,194),(459,208),(410,209)],'#edd54e','#5b4e30',1.1,z=27,alpha=.55)
    line('visor_lens_top',[(407,195),(457,194)],'#29262b',1.3,z=27.1)
    line('visor_lens_side',[(457,194),(462,198)],'#2a272c',1.1,z=27.2)
    line('visor_lens_glint','M413 198 L426 198 M441 197 L452 197','#fff6ab',.7,z=27.3,alpha=.8)
    return group('portrait_visor_human',set(bpy.data.objects)-before,(435,226))

def bob_portrait():
    """Narrow tilted female face, asymmetric black bob and purple collar."""
    before=set(bpy.data.objects)
    shape('bob_back_hair','M581 198 Q577 174 589 164 Q606 153 624 163 Q641 172 639 195 L632 227 Q629 232 624 228 L614 215 L584 214 Z','#211d2d',INK,1.1,z=21)
    shape('bob_left_shoulder','M539 261 L557 271 L571 284 L572 294 L539 294 Z','#e5b8a1',INK,1,z=22)
    shape('bob_right_shoulder','M626 269 Q636 262 644 268 L675 294 L630 294 Z','#e3b9a8',INK,1,z=22)
    shape('bob_high_dark_bodice','M583 245 L612 241 L628 274 L649 294 L559 294 L572 267 Z','#302337',INK,1.1,z=23)
    shape('bob_neck','M589 216 L606 214 L607 243 L598 250 L586 244 Z','#e7bc9f','#65454c',.9,z=24)
    shape('bob_neck_shade','M600 217 L606 214 L607 242 L598 247 L597 233 Z','#b88880',None,z=24.1)
    line('bob_neck_tendon','M590 225 L593 241 M600 230 L600 242','#ad7770',.65,z=24.2)
    shape('bob_purple_collar','M585 242 L607 242 L612 279 L584 278 Z','#815397','#3e2a48',1,z=25)
    line('bob_collar_lit_edge',[(586,245),(604,246),(609,277)],'#af7dbd',.8,z=25.1)
    ellipse('bob_collar_button',596,261,2.3,3.1,'#edc5be',None,z=25.2)
    shape('bob_face','M590 176 Q603 169 616 178 L625 186 L621 202 Q613 216 601 223 Q590 226 583 216 L579 205 L582 188 Z','#e7bfa7',INK,1,z=26)
    shape('bob_face_right_shadow','M613 179 L625 186 L621 202 Q613 216 601 223 L594 224 Q605 215 610 200 Z','#ad7f81',None,z=26.1)
    shape('bob_hair_front','M583 204 Q578 191 581 180 Q584 166 596 162 L610 159 L624 165 Q637 173 637 188 L630 210 L624 226 L616 219 L624 192 L619 184 Q601 182 592 174 Q587 184 587 198 Q588 208 583 211 Q576 210 578 203 Z','#221d2d',INK,1.1,z=27)
    shape('bob_purple_hair_plane','M592 166 Q609 161 623 171 L632 181 L630 188 Q615 181 603 181 L592 174 Z','#46324c',None,z=27.1)
    line('bob_hair_strands','M586 177 Q581 194 583 204 M626 173 Q632 180 630 193 M632 193 L624 216','#675173',.75,z=27.2)
    line('bob_left_brow','M589 185 Q595 183 600 187','#4c3037',1.3,z=28)
    line('bob_right_brow','M607 190 Q614 189 618 194','#4c3037',1.3,z=28)
    shape('bob_left_lash','M587 192 Q594 189 599 194 L597 196 Q591 193 587 192 Z','#29212d',None,z=28.1)
    shape('bob_right_lash','M605 198 Q612 195 619 198 L620 200 Q612 199 608 201 Z','#29212d',None,z=28.1)
    line('bob_upper_lash_flourish','M587 192 L585 190 M618 198 L622 197',INK,.7,z=28.2)
    shape('bob_nose_side','M601 193 L597 204 L599 208 L604 204 Z','#b58077',None,z=28.3)
    line('bob_nose_tip','M597 204 Q597 209 602 207','#80504e',.7,z=28.4)
    shape('bob_smile_lip','M589 210 Q595 213 601 211 Q596 219 591 216 Z','#995e66',None,z=28.5)
    line('bob_lip_edge','M589 211 Q595 215 600 211','#4e303f',.7,z=28.6)
    line('bob_cheek_light','M584 203 L588 209','#f7d8bc',.7,z=28.7)
    return group('portrait_bob_human',set(bpy.data.objects)-before,(603,222))

def halo_portrait(first,last):
    """Broad older smiling human; independently projected for the plate."""
    before=set(bpy.data.objects)
    # Glow/rings are native geometry/materials; no image halo.
    for radius,w,col,alpha in [(53,6,'#e8bb4c',.06),(52,2.5,'#f8d36c',.2),(51,1.05,'#ffe79a',1)]:ring('portrait_halo',784,193,radius,radius,col,w,z=19+radius*.001,alpha=alpha,strength=1.2)
    shape('halo_white_uniform','M714 290 L728 267 L750 252 L764 238 L790 236 L810 250 L830 262 L849 284 L849 294 L714 294 Z','#ece8d8',INK,1.1,z=21)
    shape('halo_uniform_right_plane','M789 241 L809 250 L830 262 L847 284 L849 294 L801 294 L793 264 Z','#b1a4b5',None,z=21.1)
    line('halo_gold_uniform_seams','M724 268 L744 293 M816 264 L802 293','#d8b458',1.7,z=22)
    shape('halo_neck','M761 219 L798 220 L804 243 L779 253 L756 240 Z','#c7a581',INK,.9,z=23)
    shape('halo_neck_shadow','M786 222 L798 220 L804 243 L787 248 L782 237 Z','#8f7169',None,z=23.1)
    shape('halo_head','M758 186 Q755 165 767 157 Q781 148 795 155 Q808 162 807 183 L806 205 L801 224 Q793 237 780 238 Q767 237 760 226 L757 211 Z','#d8b48b',INK,1.1,z=24)
    shape('halo_face_shadow','M792 162 Q808 163 807 185 L806 205 L801 224 Q794 237 781 238 L780 233 L787 224 L788 205 Z','#92756c',None,z=24.1)
    shape('halo_ear','M803 190 Q812 184 810 197 L807 211 L802 214 Z','#b59278','#59484c',.8,z=24.2)
    shape('halo_hair_dark','M757 190 L756 177 Q755 163 765 157 Q783 146 797 157 Q810 164 808 188 L804 198 L801 184 L795 179 L790 174 Q774 171 762 181 L760 193 Z','#585252',INK,1,z=25)
    shape('halo_hair_light','M759 177 Q756 165 768 158 Q780 152 790 157 L791 167 L788 173 L791 180 L785 177 L780 174 L775 178 L773 174 L769 182 L766 176 L760 187 Z','#b8af8d',None,z=25.1)
    for p in ['M764 160 Q762 168 765 177','M770 157 Q773 164 771 175','M777 156 Q780 163 776 173','M784 156 Q781 166 785 176','M791 157 L794 173','M800 165 L798 180']:
        line('halo_hair_lock',p,'#70644f',.8,z=25.2)
    for p in ['M764 160 L765 169','M773 158 L776 165','M785 158 L785 169']:
        line('halo_hair_highlight',p,'#d4c4a0',.65,z=25.3)
    line('halo_left_brow','M762 187 Q768 182 775 186','#62503b',1.7,z=26)
    line('halo_right_brow','M785 185 Q792 183 799 188','#62503b',1.7,z=26)
    for nm,cx,cy in [('left',770,191),('right',793,192)]:
        shape('halo_'+nm+'_eye_white',f'M{cx-6} {cy} Q{cx} {cy-4} {cx+6} {cy} Q{cx} {cy+2} {cx-6} {cy} Z','#e8d8b9',None,z=26.1)
        ellipse('halo_'+nm+'_pupil',cx,cy,2,2.1,'#332b33',None,z=26.2)
        line('halo_'+nm+'_upper_lid',f'M{cx-7} {cy} Q{cx} {cy-5} {cx+7} {cy}',INK,.95,z=26.3)
        line('halo_'+nm+'_lower_crease',f'M{cx-6} {cy+6} Q{cx} {cy+9} {cx+5} {cy+5}','#8e7158',.6,z=26.4)
    shape('halo_nose_plane','M778 187 L781 188 L781 200 L785 204 L783 207 L775 206 L772 203 L777 201 Z','#a48264',None,z=26.5)
    line('halo_nose_tip','M772 202 Q774 207 777 204 Q782 207 786 203','#72543f',.75,z=26.6)
    line('halo_smile_folds','M769 201 Q762 207 762 214 M789 202 Q797 209 798 216','#9a765c',.7,z=26.7)
    shape('halo_broad_grin_lip','M760 210 Q780 217 798 210 Q799 223 790 228 Q778 234 766 227 Q760 220 760 210 Z','#80564d',INK,.9,z=27)
    shape('halo_grin_cavity','M762 212 Q779 218 796 212 Q795 221 789 224 Q779 230 768 224 Q763 220 762 212 Z','#342732',None,z=27.1)
    shape('halo_upper_teeth','M763 212 Q780 218 796 212 L794 217 Q780 221 765 216 Z','#f4e5c8','#967b5e',.4,z=27.2)
    for x in [768,772,776,781,785,789,793]:line('halo_tooth_seam',[(x,215),(x,218)],'#ab9576',.35,z=27.3)
    shape('halo_lower_teeth','M770 224 Q780 228 790 223 L788 226 Q780 230 772 226 Z','#dac7a5',None,z=27.4)
    line('halo_chin_fold','M770 232 Q779 236 789 231','#8f7056',.65,z=27.5)
    shape('halo_high_collar_left','M756 236 L779 239 L779 260 L723 262 Q743 249 750 237 Z','#f0edde',INK,1.0,z=29)
    shape('halo_high_collar_right','M781 238 L801 235 L830 261 L783 260 Z','#f2eee1',INK,1.0,z=29.1)
    line('halo_collar_gold','M752 239 L774 241 M786 241 L802 239','#d9b458',1.0,z=29.2)
    return group('portrait_halo_human',set(bpy.data.objects)-before,(783,221))

def four_portraits(first=4968,last=5026,lowerthird=True,progress=True,logo=True):
    """Native plate and reusable four portrait roots; default is source timing.

    Use progress=False for the fully illuminated hold after5026. Camera motion
    is owned by the caller. Returned root pivot=(480,270), design960x540.
    """
    before=set(bpy.data.objects)
    # Native linear sky gradient and distant evening blocks.
    plate_gradient('four_plate_evening_sky',['#d9a279','#bd9b98','#6d7395'],z=-40)
    rng=random.Random(5026)
    for j,(x,w,y) in enumerate([(-30,40,352),(5,88,395),(98,40,430),(853,34,432),(870,89,355),(951,43,416)]):
        shape('four_plate_distant_building',[(x,y),(x+w,y-4),(x+w,540),(x,540)],'#a68d9e','#5a4e69',.7,z=-35+j*.02)
        for row in range(6):
            for col in range(max(1,int(w/24))):
                xx=x+8+col*26;yy=y+12+row*38
                if yy<538:shape('distant_window',[(xx,yy),(xx+13,yy),(xx+13,yy+21),(xx,yy+21)],'#d8bd8c' if rng.random()<.24 else '#948293','#706279',.4,z=-34+j*.02)
    shape('four_plate_facade',[(120,75),(841,75),(841,560),(120,560)],'#686985','#34334d',1.1,z=-25)
    shape('four_plate_facade_left_lit_edge',[(121,80),(164,80),(164,560),(121,560)],'#9b94ab',None,z=-24.8)
    for row in range(8):
        for col in range(22):
            x=175+col*30.4;y=326+row*33.8
            if x+18>837 or y>539:continue
            shape('four_plate_grid_window',[(x,y),(x+18,y),(x+18,y+22),(x,y+22)],'#eacb8b' if rng.random()<.39 else '#484b70','#32334f',.7,z=-23)
    shape('four_plate_left_pinnacle',[(108,15),(132,15),(137,85),(104,85)],'#6b6985',INK,1.4,z=-20)
    shape('four_plate_right_pinnacle',[(826,15),(849,15),(856,86),(823,86)],'#555571',INK,1.4,z=-20)
    for x in [120,839]:ellipse('four_plate_roof_lamp',x,9,5.1,5.1,'#e6dcc0',INK,1,z=-19)
    shape('four_plate_parapet',[(120,58),(840,58),(840,84),(120,84)],'#8884a0',INK,1.2,z=-18)
    line('four_plate_parapet_rim',[(120,59),(839,59)],'#ddd3c5',1.1,z=-17.8)
    panels=[(184,112,327,294,'#7ea6c3'),(361,112,501,294,'#c2ae67'),(535,112,676,294,'#9e88bf'),(711,112,850,294,'#d3ac5f')]
    for i,(x,y,r,b,col) in enumerate(panels):
        shape('four_portrait_heavy_frame',[(x-4,y-5),(r+4,y-5),(r+4,b+5),(x-4,b+5)],'#29273f',None,z=10+i*.01)
        shape('four_portrait_cream_liner',[(x,y),(r,y),(r,b),(x,b)],'#eee4cd',None,z=11+i*.01)
        shape('four_portrait_color_field',[(x+3,y+3),(r-3,y+3),(r-3,b-3),(x+3,b-3)],col,None,z=12+i*.01)
        shape('four_portrait_small_label',[(x+57,b+9),(x+82,b+9),(x+82,b+17),(x+57,b+17)],'#3e3e5e','#30334b',.6,z=14+i*.01)
    roots=[curly_portrait(),visor_portrait(),bob_portrait(),halo_portrait(first,last)]
    for i,(x,y,r,b,col) in enumerate(panels):
        dark=shape('four_portrait_unlit_overlay',[(x+3,y+3),(r-3,y+3),(r-3,b-3),(x+3,b-3)],'#161b21',None,z=78+i*.01,alpha=.66)
        if progress:
            a,bf=[(4989,4996),(4998,5005),(5004,5011),(5015,5024)][i]
            opacity([dark],[(first,1),(a,1),(bf,0),(last,0)],'portrait_brightness_'+str(i))
        else:dark.hide_render=True
    if logo:panora(z=90)
    title=None
    if lowerthird:title,_=globals()['lowerthird'](first,last,progress,z=91)
    # Thin native scanline geometry is intentionally low contrast.
    for y in range(0,540,2):line('native_tv_scanline',[(0,y),(960,y)],'#272b46',.23,z=99,alpha=.16)
    root=group('four_portraits_native_plate',set(bpy.data.objects)-before,(480,270))
    return {'root':root,'objects':set(bpy.data.objects)-before,'portrait_roots':roots,'title_root':title,'pivot':(480,270),'size':(960,540)}
