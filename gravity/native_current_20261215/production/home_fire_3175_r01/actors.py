"""Scoped native portrait and child-carry views, using frozen facial design."""
import importlib.util,math,re,sys
from pathlib import Path
import environment as E
import people as H
ROOT=Path(__file__).resolve().parent.parent
for p in (ROOT/'opening_r01',ROOT/'opening_bridge_r01'):
    if str(p) not in sys.path:sys.path.insert(0,str(p))
from drawing import Actor
from scoped_faces import hero_head
INK='#302737'

class Sink:
    def __init__(self,name,z=40):self.p=E.Draw(name);self.z=z
    def path(self,pts,fill=None,stroke=None,width=1,closed=True):
        self.z+=.006
        if fill:self.p.poly(pts,'#'+fill.lstrip('#'),self.z)
        if stroke and width>0:self.p.stroke(pts+([pts[0]] if closed else []),'#'+stroke.lstrip('#'),width,self.z+.002)
    def flush(self):self.p.flush();return self.p.objects

def star(p,x,y,r,z):
    pts=[]
    for i in range(16):
        a=i*math.pi/8;rr=r if i%2==0 else r*.38;pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    p.shape(pts,'#DDA63D',z,'#745A35',1.2);p.ellipse(x,y,r*.22,r*.22,'#FFE2A1',z+.1,n=32)

def portrait_head(p,t):
    # Newly observed three-quarter head. Coordinates describe authored contours
    # in a 560x660 head construction grid, mapped into the native scene.
    def pts(path):return [(485+x*.5,50+y*.5) for x,y in E.lib.path(path)]
    def shape(path,col,z,stroke=INK,width=2):p.shape(pts(path),col,z,stroke,width)
    def line(path,col,z,width=1):
        for part in re.findall('[Mm][^Mm]*',path):p.stroke(pts(part),col,width,z)
    def oval(x,y,rx,ry,col,z,outline=None,width=1):
        p.ellipse(485+x*.5,50+y*.5,rx*.5,ry*.5,col,z,n=56)
        if outline:p.ring(485+x*.5,50+y*.5,rx*.5,ry*.5,outline,width,z+.001,n=56)
    shape('M181 484 L166 529 L192 547 L223 560 L238 533 L368 525 L357 444 Z','#9A716B',40)
    shape('M147 239 Q151 189 183 179 L307 187 Q374 217 379 300 L374 408 Q360 458 328 481 Q286 514 224 515 Q175 516 151 492 Q136 479 136 452 L139 369 L137 298 Z','#E7AE77',41,INK,2.4)
    shape('M296 241 Q342 248 376 298 L376 407 Q363 454 330 481 Q295 507 246 511 Q275 490 279 452 L292 355 Z','#875D59',41.1,None,0)
    shape('M210 300 L231 302 Q225 333 232 358 L241 387 Q237 400 215 402 L190 397 Q181 399 174 394 L170 402 Q167 393 175 382 L183 351 L189 310 Z','#966B60',42,None,0)
    shape('M141 277 Q125 211 151 176 Q168 151 204 152 Q269 148 323 169 Q389 196 394 267 L392 361 L381 372 L377 318 Q346 308 315 283 L288 260 L280 234 L284 277 L269 265 L262 245 L264 280 L249 265 L242 241 L244 272 L232 258 L228 234 L227 268 L213 254 L207 232 L201 259 L188 255 L180 270 L175 254 L159 261 L152 287 Z','#B78F59',43,INK,2.7)
    shape('M182 165 Q253 151 319 175 Q386 204 389 273 L385 345 Q367 315 329 298 L287 263 L282 237 Q297 204 269 175 Z','#514047',43.1,None,0)
    shape('M154 183 Q139 215 144 259 L152 289 L158 256 L160 221 L170 191 Z','#857358',43.2,None,0)
    for path in ['M179 179 Q164 201 168 229 L166 251','M190 176 Q178 199 181 230','M212 174 Q199 201 204 232','M239 176 Q235 205 247 235','M257 179 Q256 209 270 240','M290 185 Q300 212 288 236','M324 190 Q328 220 315 255','M351 210 Q348 238 341 265']:
        line(path,'#776249',43.3,1.5)
    shape('M351 336 Q360 330 370 341 Q388 362 370 392 Q358 419 350 409 Q345 387 348 360 Z','#9D7065',44,INK,1.7)
    line('M355 345 Q372 346 375 365 Q374 384 357 399','#523C3F',44.1,1.25)
    shape('M146 307 Q167 291 184 305 L184 315 Q167 306 149 316 Z','#8F713F',44,INK,.7)
    shape('M210 302 Q240 288 268 303 L276 311 Q246 301 215 313 Z','#987A42',44,INK,.7)
    shape('M148 329 Q165 316 184 329 Q172 344 153 341 Z','#E7D4AE',45,INK,1.1)
    shape('M223 330 Q250 310 280 329 Q261 345 231 339 Z','#EEDBB3',45,INK,1.2)
    for x,y,rx in [(169,332,9),(252,330,11)]:
        oval(x,y,rx,10,'#CEAA45',45.1,INK,.7);oval(x,y,rx*.39,8,INK,45.2);oval(x-2,y-3,2.5,3,'#FFF2CD',45.3)
    line('M149 325 Q166 315 183 326 M223 325 Q248 313 278 325','#392B32',45.4,1.8)
    line('M190 334 Q182 353 178 373 M171 395 Q185 390 195 396 Q209 399 217 390 Q222 385 217 381','#5E413B',45.5,1.4)
    shape('M284 353 Q274 373 255 392 L269 373 Z','#94675B',45.4,None,0)
    line('M163 410 L158 429 M234 408 L239 427 M196 475 L195 486 M273 454 Q257 476 242 485','#906453',45.6,1)
    # Mouth shape expands smoothly; eyes and skull remain fixed to the head.
    bot=441+9*t;top=435-2*t
    shape(f'M158 {top} Q191 {top+5} 228 {top-4} Q230 {bot} 194 {bot+3} Q169 {bot+4} 158 {top} Z','#3D2B32',46,None,0)
    if t>.05:shape(f'M164 {top+1} Q194 {top+5} 226 {top-3} Q219 {top+5+4*t} 194 {top+6+4*t} Q172 {top+5+3*t} 164 {top+1} Z','#E9D9B6',46.1,None,0)
    shape('M177 454 Q196 459 213 451 Q201 465 186 462 Z','#A78555',46.2,None,0)

def portrait(frame):
    p=E.Draw('SUNSET_HERO_NATIVE');p.ring(609,214,116,113,'#F7CD61',4,25,n=150,boost=1.5);p.ring(609,214,119,116,'#E7AC41',1.1,25.1,n=150,boost=1.2)
    p.shape('M654 343 L704 362 L794 575 L670 575 L625 427 Z','#A57931',26,INK,2)
    p.poly('M700 365 L723 386 L793 572 L755 572 L710 441 Z','#D5AA50',26.1)
    p.shape('M552 305 L578 314 L626 312 L660 305 L675 340 L704 353 Q741 348 764 376 Q796 421 821 570 L395 570 Q402 468 418 423 Q432 384 462 376 L511 363 Z','#F0EBDD',28,INK,3)
    p.poly('M462 376 Q485 365 505 377 L522 414 Q492 449 466 470 L459 568 L395 570 Q404 466 420 423 Q433 387 462 376 Z','#A9A1B3',28.1)
    p.poly('M730 360 Q755 361 772 391 L796 461 L822 570 L790 570 L765 464 L745 408 L718 388 Z','#B3ACC6',28.2)
    p.shape('M550 307 L578 317 L572 340 L545 374 L510 365 Z','#F6F0E4',29,INK,2)
    p.shape('M590 315 L624 314 L655 307 L675 341 L707 357 L579 358 Z','#E7E0D8',29,INK,2)
    p.stroke('M553 313 L571 319 M595 319 L624 319 L647 314 M518 377 Q500 404 506 439 L530 569 M700 365 Q650 398 605 443 L578 570 M748 402 L779 523','#D8A34A',4.2,30)
    star(p,551,503,28,31);p.flush();objects=list(p.objects)
    t=max(0,min(1,(frame-3284)/20));face=E.Draw('SUNSET_HERO_THREE_QUARTER_FACE');portrait_head(face,t);face.flush();objects+=face.objects
    root=E.group('SUNSET_HERO_ROOT',objects,(600,330),0);root.scale=(1+t*.025,1+t*.025,1);return root

def rescue(frame):
    # Feet reach the same visible porch plane; restrained stagger is scoped
    # to this emerging carry view, not a reused standing child geometry.
    phase=(frame-3463)*math.tau/32;leftlift=max(0,math.sin(phase))*5;rightlift=max(0,-math.sin(phase))*5
    p=E.Draw('RESCUER_NATIVE_BODY');p.ring(486,136,48,49,'#E8C36D',2,26,n=100,boost=1.3)
    p.shape('M528 187 L565 223 L586 347 L620 440 L548 423 L511 296 Z','#A67735',27,INK,1.4)
    p.shape('M443 334 L480 339 L478 405 L468 458 L460 499 L437 500 L441 439 Z','#E7DCCC',30,INK,1.5)
    p.poly('M444 341 L451 345 L451 411 L443 460 L437 500 L441 439 Z','#B9A9B2',30.1)
    p.shape('M479 338 L531 335 L534 399 L531 449 L539 507 L513 511 L495 450 L487 402 Z','#F1E8D7',30,INK,1.5)
    p.poly('M520 340 L531 337 L535 400 L529 444 L538 506 L527 510 L512 448 L518 401 Z','#C4B6C0',30.1)
    for x,dy in [(447,leftlift),(523,rightlift)]:
        p.shape([(x-13,449-dy),(x+12,449-dy),(x+12,491-dy),(x+17,507-dy),(x+13,519-dy),(x-15,520-dy),(x-16,507-dy)],'#ECE3CC',31,INK,1.4)
        p.ellipse(x,451-dy,13,5,'#F1D58A',31.1,n=36);p.stroke([(x-12,452-dy),(x-10,471-dy),(x+8,485-dy),(x+12,506-dy)],'#BFA073',1.1,31.2)
    p.shape('M465 175 L488 179 L511 175 L520 184 L542 198 L554 222 L547 281 L535 337 Q489 349 444 335 L438 282 L440 226 L448 195 Z','#EEE5D6',32,INK,1.7)
    p.poly('M446 200 L455 204 L452 249 L460 294 L454 337 L444 335 L438 282 L441 225 Z','#B5A6B0',32.1)
    p.shape('M463 175 L486 181 L480 198 L452 205 L447 196 Z','#F3EADD',33,INK,1)
    p.shape('M489 180 L511 176 L520 186 L540 199 L486 198 Z','#E4DACD',33,INK,1)
    p.stroke('M464 178 L480 183 M492 183 L511 179 M454 210 Q465 234 463 261 L469 333 M531 205 Q504 224 497 253 L501 337','#D2AA57',2,34)
    p.shape('M444 328 Q488 340 537 328 L536 340 Q490 350 445 341 Z','#B6893F',34,INK,1)
    p.ellipse(490,340,8,4,'#DAB65F',34.1,n=32);star(p,492,248,15,34)
    # Supporting arm stays behind the child, visible hand below the tunic.
    p.shape('M451 204 Q432 200 421 222 L408 272 L408 315 L422 339 L436 333 L428 305 L433 264 L449 239 Z','#D4C9C7',35,INK,1.4)
    p.shape('M417 326 L429 325 L438 338 L437 351 L432 354 L430 344 L429 357 L425 357 L424 344 L423 359 L419 357 L419 344 L416 353 L412 351 L414 337 Z','#AE7959',38,INK,1.1)
    p.flush();objects=list(p.objects)
    sink=Sink('RESCUER_FROZEN_FACE',39);hero_head(Actor(sink,(.28,0,0,.245,345,102)),turn=0,down=.15,expression='rest',mouth=0,closed=.25);objects+=sink.flush()
    c=E.Draw('RESCUED_CHILD_NATIVE');skin='#EEE5D5'
    c.shape('M417 209 L443 216 L454 251 L459 318 L414 320 L399 306 L402 241 Z','#DED3C6',40,INK,1.5)
    c.poly('M439 220 L451 245 L459 315 L448 320 L437 301 L435 248 Z','#BCAEB5',40.1)
    c.shape('M445 314 L465 316 L467 337 L461 344 L448 340 Z','#A69AA4',40.2,INK,1.1)
    c.shape('M458 337 L468 337 L471 343 L468 349 L455 347 Z','#D7C8CB',41,INK,1)
    c.ellipse(418,162,43,46,skin,42,n=100);c.ring(418,162,43,46,INK,1.6,42.1,n=100)
    c.shape('M444 126 Q469 152 452 188 Q443 205 422 208 Q449 193 451 168 Q455 143 444 126 Z','#BBA8AE',42.2,None,0)
    c.shape('M406 235 L416 251 L439 245 L446 238 L451 242 L446 249 L453 246 L455 251 L444 260 L415 267 L399 247 Z',skin,44,INK,1.2)
    c.shape('M433 224 L445 230 L436 240 L426 241 L418 233 L420 226 Z',skin,44,INK,1.1)
    c.flush();objects+=c.objects
    toy=H.sun_toy('RESCUE_SUN_TOY');toy.location=(430*2,(540-276)*2,44);toy.scale=(.76,.76,1)
    # Front sleeve, cuff and observed protective palm across the child's head.
    a=E.Draw('RESCUER_PROTECTIVE_ARM');a.shape('M532 194 Q550 197 551 213 Q550 233 534 239 L476 234 L435 214 L411 186 L424 172 L451 194 L484 205 L528 203 Z','#EFE4D2',47,INK,1.8)
    a.poly('M437 212 L477 229 L535 235 Q547 230 549 214 Q549 235 534 239 L476 234 L435 214 Z','#C5B4BD',47.1)
    a.stroke('M430 180 L455 202 L483 215 L534 216','#D5AE5F',2,47.2)
    a.shape('M411 184 L400 168 L392 148 L388 142 L392 138 L403 151 L393 135 L398 132 L409 148 L401 132 L406 131 L417 149 L411 136 L415 137 L426 157 L431 175 L423 184 Z','#AD7656',49,INK,1.4)
    a.stroke('M398 143 L414 164 M403 139 L418 159 M411 141 L422 158','#6F483C',.8,49.1);a.flush();objects+=a.objects
    root=E.group('RESCUER_AND_CHILD_ROOT',objects,(480,520),0)
    toy.parent=root;toy.location=((430-480)*2,(520-276)*2,44)
    t=max(0,min(1,(frame-3465)/40));root.location.y-=math.sin(phase)*1.2;root.scale=(1+t*.035,1+t*.035,1)
    return [root]
