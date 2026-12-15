"""Reused authored human anatomy with local placement and face acting.

Origin: opening_throw_r01.wave_face, copied before throw freeze. This file is
independent; later throw edits do not mutate this descent source closure.
"""
import math
from native import path_points, affine

def sample(pts,n=112,closed=True):
    pts=pts+[pts[0]] if closed else pts
    lengths=[0]
    for a,b in zip(pts,pts[1:]):lengths.append(lengths[-1]+math.dist(a,b))
    total=lengths[-1] or 1;j=0;out=[]
    for i in range(n):
        dist=total*i/(n if closed else n-1)
        while j+1<len(lengths)-1 and lengths[j+1]<dist:j+=1
        t=(dist-lengths[j])/(lengths[j+1]-lengths[j] or 1)
        out.append(tuple(pts[j][k]+(pts[j+1][k]-pts[j][k])*t for k in (0,1)))
    return out

class FaceDraw:
    def __init__(self,c,x,y,sx,sy):self.c=c;self.m=(sx,0,0,sy,x-1045*sx,y-300*sy);self.ws=(sx+sy)/2
    def draw(self,name,p,fill=None,stroke=None,width=2,**kw):self.c.path(affine(path_points(p),self.m),fill,stroke,width*self.ws)
    def line(self,name,p,col,width=1,**kw):self.c.line(affine(path_points(p),self.m),col,width*self.ws)
    def ellipse(self,x,y,rx,ry):return [(x+rx*math.cos(math.tau*i/64),y+ry*math.sin(math.tau*i/64)) for i in range(64)]

def human_face(c,x,y,sx=.5,sy=.45,turn=1,speech=0):
    D=FaceDraw(c,x,y,sx,sy);LINE='211B28';SKIN='EFC59D'
    def morph(name,keys,fill=None,stroke=None,width=2,n=112,closed=True):
        f=429+14*turn+17*speech*turn if name in ('wave_smile','wave_teeth') else 429+14*turn
        ks=sorted(keys);f=max(ks[0],min(ks[-1],f));lo=max(k for k in ks if k<=f);hi=min(k for k in ks if k>=f);t=(f-lo)/(hi-lo or 1)
        a=sample(path_points(keys[lo]),n,closed);b=sample(path_points(keys[hi]),n,closed)
        pts=[(x+(u-x)*t,y+(v-y)*t) for (x,y),(u,v) in zip(a,b)]
        if closed:D.draw(name,pts,fill,stroke,width)
        else:D.line(name,pts,stroke,width)
    # Face construction is authored as named anatomy, with independent facial
    # turning and mouth poses, rather than scaling a face bitmap.
    front='M 986 245 Q 1002 217 1046 218 Q 1092 220 1102 257 L 1102 321 Q 1096 361 1073 380 Q 1039 398 1008 375 Q 992 359 990 330 L 984 305 Z'
    side='M 987 245 Q 1017 215 1057 224 Q 1090 231 1101 260 L 1100 323 Q 1088 360 1064 383 Q 1024 390 999 373 L 992 355 L 990 339 L 976 337 L 974 328 L 986 312 L 985 278 Z'
    morph('wave_neck',{429:'M 1014 367 L 1015 395 L 1110 411 L 1093 346 Z',450:'M 1014 367 L 1015 395 L 1110 411 L 1093 346 Z'},'#b08a7b',LINE,3)
    morph('wave_head',{429:side,443:front,467:front},SKIN,LINE,4.2)
    morph('wave_face_shadow',{429:'M 1071 237 Q 1102 250 1103 279 L 1100 327 Q 1085 366 1064 383 L 1039 385 L 1039 361 L 1056 343 L 1065 294 Z',450:'M 1064 239 Q 1096 249 1102 275 L 1101 326 Q 1090 363 1074 379 L 1047 388 L 1053 357 L 1067 338 Z'},'#9b7374',None,0)
    D.draw('wave_hair','M 986 272 Q 975 237 1003 218 Q 1041 198 1081 219 Q 1111 233 1104 283 L 1081 276 L 1058 259 L 1051 270 L 1040 257 L 1032 271 L 1024 253 L 1014 274 L 1006 252 L 997 272 L 993 252 Z','#d1c9a9',LINE,3.3)
    D.draw('wave_hair_shadow','M 1043 214 Q 1085 211 1104 242 L 1104 283 L 1080 276 L 1060 261 L 1054 236 Z','#a39e88',None)
    for p in ['M 999 221 Q 991 238 997 257','M 1009 218 Q 1008 237 1016 256','M 1023 213 Q 1022 236 1031 259','M 1038 214 Q 1042 234 1047 256','M 1051 217 Q 1060 237 1058 256']:
        D.line('wave_hair_strand',p,'#77735e',1.1)
    D.draw('wave_ear','M 1087 284 Q 1098 280 1100 294 Q 1099 310 1092 320 L 1085 312 Z','#c39a84',LINE,2)
    D.line('wave_ear_fold','M 1091 290 Q 1097 289 1094 304','#6d5152',1.4)
    for nm,a,b in [
      ('far_brow','M 989 281 Q 997 274 1007 280','M 994 285 Q 1007 276 1021 285'),
      ('near_brow','M 1009 279 Q 1020 269 1034 278','M 1041 279 Q 1056 272 1070 281'),
      ('nose','M 997 287 L 994 306 L 983 317 Q 994 324 1005 315','M 1031 292 L 1029 311 L 1022 318 Q 1034 325 1044 317'),
      ('eye_a','M 989 290 Q 998 283 1007 291','M 995 293 Q 1007 285 1020 294'),
      ('eye_b','M 1010 288 Q 1021 280 1033 288','M 1043 288 Q 1055 281 1068 289')]:
        morph('wave_'+nm,{429:a,443:b,467:b},None,LINE,2.2 if 'brow' in nm else 1.9,40,False)
    for name,x0,y0,x1,y1 in [('left',999,291,1009,294),('right',1025,288,1057,289)]:
        morph('wave_iris_'+name,{429:D.ellipse(x0,y0,3.2,3.0),443:D.ellipse(x1,y1,3.2,3.4),467:D.ellipse(x1,y1,3.2,3.4)},'#262336',None,0,24)
        morph('wave_eye_white_'+name,{429:D.ellipse(x0-1,y0-1,.8,.8),443:D.ellipse(x1-1,y1-1,.8,.8),467:D.ellipse(x1-1,y1-1,.8,.8)},'#f6e6cd',None,0,16)
    for p in ['M 994 301 Q 1008 308 1020 300','M 1044 299 Q 1055 306 1068 298','M 1043 306 Q 1055 312 1066 306','M 1000 327 Q 996 343 1007 350','M 1071 322 Q 1081 334 1071 345','M 1026 373 L 1030 378']:
        D.line('wave_face_crease',p,'#765353',1.3)
    closed='M 1009 346 Q 1035 350 1055 333 Q 1044 355 1011 355 Z'
    opened='M 1004 341 Q 1030 351 1068 337 Q 1072 361 1050 371 Q 1022 378 1006 357 Z'
    morph('wave_smile',{429:'M 988 346 Q 1006 343 1019 336 Q 1005 356 990 359 Z',443:closed,457:closed,460:opened,467:opened},'#3d2431',LINE,2.2)
    morph('wave_teeth',{429:'M 990 347 Q 1004 343 1017 339 L 1008 347 L 994 351 Z',443:'M 1010 347 Q 1035 350 1052 337 L 1047 345 Q 1032 355 1012 352 Z',457:'M 1010 347 Q 1035 350 1052 337 L 1047 345 Q 1032 355 1012 352 Z',460:'M 1007 344 Q 1033 353 1066 341 L 1064 349 Q 1036 361 1009 352 Z',467:'M 1007 344 Q 1033 353 1066 341 L 1064 349 Q 1036 361 1009 352 Z'},'#f8e9cc',None,0)
