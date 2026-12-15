"""New frontal guard/flashlight view, drawn for source4738..4766.

The frozen profile guard4307 helper is intentionally not forced into this view.
All surfaces are authored native curves and geometry, with no raster inputs.
"""
import math,random
import bpy

def build(R,first=4738,last=4766):
    A=R.A;D=R.D;shape=R.shape;line=R.line;ellipse=R.ellipse;INK=R.INK
    start=set(bpy.data.objects)
    shape('guard_back_wall',[(-300,-200),(1300,-200),(1300,800),(-300,800)],'#6c6664',None,z=-60)
    shape('guard_left_wall',[(-200,-100),(239,-100),(240,403),(-100,496)],'#414c61','#30384f',1.5,z=-59)
    ob=shape('guard_back_warm_wall',[(239,-100),(1100,-100),(1100,474),(240,403)],'#786f69',None,z=-58);R.pigment(ob,'#786f69',.10,(.005,.01,.02))
    shape('guard_wall_wainscot',[(241,284),(1100,300),(1100,467),(241,402)],'#517078','#303d50',1.2,z=-57)
    for y in [297,316,339,363,389]:line('guard_wall_panel_seam',[(242,y),(1060,y+26)],'#3b5664',.7,z=-56)
    rng=random.Random(4738)
    for j in range(36):
        x=rng.uniform(450,1100);y=rng.uniform(300,440);line('guard_wainscot_grain',[(x,y),(x+rng.uniform(15,55),y+rng.uniform(-3,4))],'#304b5b',.6,z=-55.5,alpha=.5)
    line('guard_back_wall_seams','M240 -40 L240 403 M425 -40 L425 290 M732 -40 L732 296','#4e4b54',1.1,z=-55)
    shape('guard_high_small_window',[(231,3),(287,-3),(288,109),(236,117)],'#4c5367','#303a50',1.5,z=-54)
    shape('guard_high_window_light',[(242,13),(275,10),(276,102),(242,108)],'#b0cad6',None,z=-53)
    shape('guard_floor',[(0,458),(239,402),(1110,490),(1120,820),(-200,820)],'#38425a','#2d344e',1.4,z=-51)
    line('guard_floor_corner','M239 402 L239 -40 M239 402 L1000 492 M239 402 L-100 488','#28364d',1.3,z=-50)
    # Opposite window retains its own native human, gesture and glass layers.
    win=R.sound_window(first-14,last,True)
    for ob in win['objects']:
        if ob.name.startswith('sound_view_background'):ob.hide_render=True
    R.pose(win['root'],[(first-14,840,219,.41,0),(last,840,219,.41,0)])
    # Skinny uniform silhouette, with anatomically separate neck, sleeves/arms.
    shape('guard_dark_trousers','M312 365 L373 371 L380 444 L354 443 L344 384 L335 436 L308 432 Z','#505760',INK,1.7,z=52)
    shape('guard_belt','M312 365 L376 372 L375 383 L310 376 Z','#3c444b',INK,1,z=53)
    shape('guard_neck','M333 157 L356 157 L362 204 L330 211 L325 196 Z','#a6b2b4','#46474c',1.1,z=55)
    shape('guard_neck_strong_shadow','M332 159 L341 166 L342 195 L354 201 L332 209 L325 196 Z','#55616b',None,z=55.1)
    shape('guard_uniform_torso','M327 201 L359 199 L381 214 L403 228 L388 288 L372 331 L374 374 Q342 385 309 371 L307 325 L282 280 L277 234 Q295 214 327 201 Z','#9eacb1',INK,1.45,z=56)
    shape('guard_uniform_shadow','M308 238 L324 265 L332 302 L328 369 L310 372 L307 325 L283 280 L277 238 Z','#76858f',None,z=56.1)
    shape('guard_collar_left','M327 193 L333 215 L314 226 L307 213 Z','#afbdc1','#596775',.9,z=57)
    shape('guard_collar_right','M357 191 L374 209 L383 218 L347 223 L343 210 Z','#94a8b4','#566674',.9,z=57.1)
    line('guard_shirt_seams','M342 224 L342 367 M308 260 Q320 274 323 293 M365 260 L355 291 M374 307 L362 342','#637687',.85,z=57.3)
    shape('guard_pocket_edge','M355 245 L379 240 L376 261 L357 267 Z','#a7b5bc','#728793',.7,z=57.5)
    shape('guard_right_sleeve','M380 216 Q404 212 414 238 L430 286 Q435 302 421 312 L371 344 L357 327 L401 297 L385 263 Z','#9daeb8',INK,1.25,z=58)
    shape('guard_right_sleeve_shadow','M398 241 L416 283 L419 299 L363 336 L357 327 L401 297 L386 263 Z','#7e909d',None,z=58.1)
    line('guard_sleeve_fold','M405 288 L420 298 L398 316 M366 336 L356 327','#667b8b',.8,z=58.2)
    shape('guard_right_cuff','M357 324 L374 339 L367 349 L350 332 Z','#b0bec3','#647785',.8,z=59)
    shape('guard_hanging_hand','M352 330 L346 323 L340 313 Q338 306 342 306 L348 314 L344 299 Q344 294 348 296 L354 310 L354 298 Q356 294 359 299 L363 313 L367 324 L360 336 Z','#bbc7c7','#596778',.9,z=60)
    line('guard_hand_fingers','M348 314 L355 321 M354 310 L360 320','#7d8e99',.6,z=60.1)
    # Front-left human face: narrow jaw, long nose and asymmetric shadow.
    shape('guard_head','M319 103 Q318 90 335 88 L351 89 Q365 92 370 111 L369 131 L362 151 L352 165 Q344 173 335 166 L324 153 L318 138 L315 119 Z','#b9c4c2','#343844',1.45,z=66)
    shape('guard_face_dark_half','M319 105 L329 106 L336 119 L335 137 L345 152 L342 169 L334 164 L323 151 L318 136 L315 119 Z','#626e78',None,z=66.1)
    shape('guard_ear','M366 118 Q377 111 374 126 L370 140 L364 140 Z','#afbcbd','#526170',.8,z=66.2)
    line('guard_ear_inner','M369 122 Q373 119 370 132','#6a7a84',.7,z=66.3)
    shape('guard_short_hair','M317 108 L316 92 Q319 79 338 80 Q357 79 367 94 L370 115 L365 119 L360 104 L350 98 L330 99 L319 106 Z','#97957f','#46494b',1.1,z=67)
    shape('guard_hair_top_spikes','M328 84 Q319 66 324 64 Q329 64 334 80 Q329 63 334 63 Q340 64 342 81 Q341 68 346 70 Q351 72 351 83 Z','#686d63','#4e5352',.7,z=67.1)
    shape('guard_hair_light_band','M318 95 Q329 85 346 88 Q357 89 365 99 L360 103 Q338 96 319 103 Z','#b0aa8d',None,z=67.2)
    line('guard_left_brow','M319 114 Q327 109 334 116','#464f57',2,z=68)
    line('guard_right_brow','M339 113 Q349 106 358 114','#59605e',2.2,z=68)
    for nm,cx,cy,rx,ry in [('left',326,122,6.4,4.7),('right',350,121,8.4,6.1)]:
        q=f'M{cx-rx} {cy} Q{cx} {cy-ry*1.4} {cx+rx} {cy-1} Q{cx+1} {cy+ry} {cx-rx} {cy} Z'
        shape('guard_'+nm+'_eye_white',q,'#dde3df',None,z=68.2)
        ir=ellipse('guard_'+nm+'_iris',cx+1,cy-.5,3.8,4.8,'#829d9d',None,z=68.3);pu=ellipse('guard_'+nm+'_pupil',cx+1,cy,2.1,3.3,'#313c50',None,z=68.4);gl=ellipse('guard_'+nm+'_eye_glint',cx+1.9,cy-2,1.1,1.1,'#f1f3e9',None,z=68.5)
        R.C.clip_materials([ir,pu,gl],A.p2(A.points(q)),'guard_'+nm+'_eye_aperture')
        line('guard_'+nm+'_upper_lid',f'M{cx-rx} {cy} Q{cx} {cy-ry*1.4} {cx+rx} {cy-1}','#414b58',.9,z=68.6)
    shape('guard_nose_light','M336 119 L342 120 L341 134 L347 139 L339 143 L333 139 Z','#cfd7ce',None,z=69)
    line('guard_nose_edge','M337 120 L334 136 L340 141 L347 139','#64727b',.75,z=69.1)
    line('guard_lips','M333 151 Q341 147 349 151 M338 154 L345 154','#59656f',.8,z=69.2)
    line('guard_chin_highlight','M337 160 Q344 163 350 158','#d1dad3',.7,z=69.3)
    # Flashlight grip: curled digits and cylinder move together; no floating lamp.
    handstart=set(bpy.data.objects)
    shape('guard_left_sleeve','M281 233 Q267 236 264 253 L257 291 Q253 309 268 315 Q281 319 291 306 L310 277 L294 263 L282 283 L287 253 Z','#a6b5bc',INK,1.3,z=72)
    shape('guard_lamp_grip','M272 263 Q278 255 283 260 L289 269 L296 272 L295 284 L287 291 L274 285 L265 274 Z','#cbd3ce','#5a6572',1,z=73)
    for i in range(3):line('guard_curled_finger',[(275+i*4,265+i*3),(281+i*4,272+i*3),(279+i*4,278+i*3)],'#819196',.7,z=73.2)
    shape('guard_flashlight_body','M277 258 L291 253 L304 272 L292 286 L281 278 Z','#4d606d','#273b50',1.1,z=74)
    ellipse('guard_flashlight_metal_rim',297,275,11.7,12.6,'#b9c9ca','#758d99',1,z=74.2,rot=-27)
    ellipse('guard_flashlight_glowing_lens',297,275,8.8,10.1,'#fffced',None,z=74.4,rot=-27)
    A.glow('guard_lens_small_halo',297,275,28,'#fff9df',.7,2,75)
    grip=R.group('guard_flashlight_and_hand',set(bpy.data.objects)-handstart,(286,278));R.pose(grip,[(first,292,274,1,5),(4752,286,278,1,0),(last,281,283,1,-3)])
    # Broad reflective glass bands sit in front of the human and opposite room.
    for q,alpha in [([(41,-80),(92,-80),(602,540),(535,540)],.38),([(91,-80),(154,-80),(453,473),(386,473)],.36),([(189,-80),(217,-80),(505,474),(475,474)],.35),([(524,-80),(594,-80),(385,438),(348,429)],.10)]:shape('guard_glass_light_band',q,'#d7e0df',None,z=100,alpha=alpha)
    shape('guard_lower_glass_blue',[(0,453),(239,402),(1000,485),(1050,600),(-100,600)],'#7890ab',None,z=101,alpha=.13)
    # Foreground observation recess masks the lower body at the sill, as in the source view.
    shape('guard_observation_lower_recess',[(0,417),(246,371),(960,428),(1040,562),(-90,562)],'#24283f','#24283b',1.6,z=112)
    line('guard_sill_inner_edge',[(0,417),(246,371),(960,428)],'#68748d',1.4,z=112.2)
    shape('guard_observation_front_sill',[(-100,434),(960,526),(1040,610),(-100,610)],'#50617d','#282e47',1.7,z=113)
    line('guard_sill_top_highlight',[(-20,425),(960,518)],'#7788a1',1.2,z=113.1)
    R.glass_flare(first,last,[(first,.06),(4748,.13),(4755,.23),(4760,.4),(4764,.86),(last,1.0)],(286,284),130)
    root=R.group('guard_window_complete_view',set(bpy.data.objects)-start,(480,270));R.pose(root,[(first,480,270,1,0),(last,474,276,1.035,0)])
    return root
