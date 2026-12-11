"""Extract editable colour-region contours from the permitted source face.

This is source-derived vector tracing, explicitly different from the earlier
fully manual drawing. The Blender asset contains polygon coordinates/colours,
not source pixels or a texture. This extraction is offline; renderers read only
the resulting native geometry data.
"""
import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'/tmp/pip_weights_independent/deps')
import cv2
import numpy as np
import mapbox_earcut

ROOT=Path(__file__).resolve().parents[2]
source=ROOT/'input/reference.mp4'
cap=cv2.VideoCapture(str(source));cap.set(cv2.CAP_PROP_POS_FRAMES,72)
ok,bgr=cap.read();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==73
cap.release();img=cv2.resize(bgr,(960,540),interpolation=cv2.INTER_AREA)
x0,y0,x1,y1=185,107,402,389
crop=img[y0:y1,x0:x1]
smoothed=cv2.bilateralFilter(crop,5,12,3)
# Manual outer region limits this asset to the source-visible head. Background
# colour is removed only at the outside; the cyan irises are retained.
outer=np.array([(208,128),(221,121),(235,121),(246,119),(262,117),(278,112),(284,118),(292,112),(300,118),(320,118),(330,116),(339,120),(353,119),(363,124),(375,122),(382,135),(386,185),(386,239),(393,248),(397,274),(392,299),(387,324),(383,351),(372,368),(350,381),(303,384),(265,377),(234,362),(219,341),(211,315),(207,299),(194,296),(188,281),(188,257),(193,245),(201,238),(201,188)],np.int32)
mask=np.zeros(crop.shape[:2],np.uint8);cv2.fillPoly(mask,[outer-(x0,y0)],255)
mouth=np.array([(255,312),(267,306),(281,301),(307,301),(333,303),(352,310),(360,319),(353,331),(333,339),(307,341),(282,336),(266,327)],np.int32)
mouth_mask=np.zeros_like(mask);cv2.fillPoly(mouth_mask,[mouth-(x0,y0)],255)
mouth_mask=cv2.bitwise_and(mouth_mask,mask)
face_mask=cv2.bitwise_and(mask,cv2.bitwise_not(mouth_mask))
lab=cv2.cvtColor(smoothed,cv2.COLOR_BGR2LAB).astype(np.float32)
samples=lab[mask>0];cv2.setRNGSeed(7204)
_,labels,centres=cv2.kmeans(samples,32,None,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_MAX_ITER,60,.15),3,cv2.KMEANS_PP_CENTERS)
label_map=np.full(mask.shape,-1,np.int16);label_map[mask>0]=labels[:,0]
palette=cv2.cvtColor(np.uint8(np.clip(centres,0,255))[None,:,:],cv2.COLOR_LAB2RGB)[0]
regions=[]
for part,part_mask in [('face',face_mask),('mouth',mouth_mask)]:
    for label,rgb in enumerate(palette):
        region_mask=np.uint8((label_map==label)&(part_mask>0))*255
        # OpenCV contours otherwise connect pixel centres, dropping narrow ink
        # and leaving one-pixel cracks between neighbouring colour regions.
        # Trace an8x boundary grid with a0.0625-pixel overlap instead.
        boundary_scale=8
        region_mask=cv2.resize(region_mask,None,fx=boundary_scale,fy=boundary_scale,interpolation=cv2.INTER_NEAREST)
        region_mask=cv2.copyMakeBorder(region_mask,1,1,1,1,cv2.BORDER_CONSTANT,value=0)
        region_mask=cv2.dilate(region_mask,np.ones((3,3),np.uint8))
        contours,hierarchy=cv2.findContours(region_mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
        if hierarchy is None:continue
        hier=hierarchy[0]
        for i,c in enumerate(contours):
            if hier[i][3]!=-1 or abs(cv2.contourArea(c))<.05*boundary_scale**2:continue
            rings=[]
            indices=[i];child=hier[i][2]
            while child!=-1:
                indices.append(child);child=hier[child][0]
            for idx in indices:
                cc=cv2.approxPolyDP(contours[idx],.18*boundary_scale,True)[:,0,:]
                if len(cc)<3:continue
                rings.append([[round(float((x-1+.5)/boundary_scale-.5+x0),4),round(float((y-1+.5)/boundary_scale-.5+y0),4)] for x,y in cc])
            if rings:
                vertices=np.asarray([p for ring in rings for p in ring],dtype=np.float64)
                ends=np.cumsum([len(r) for r in rings],dtype=np.uint32)
                tris=mapbox_earcut.triangulate_float64(vertices,ends).reshape(-1,3).tolist()
                regions.append({'part':part,'colour':'#'+''.join(f'{int(v):02x}' for v in rgb),'rings':rings,'vertices':vertices.tolist(),'triangles':tris,'area':round(float(cv2.contourArea(c)/boundary_scale**2),2)})
groups={}
for region in regions:
    key=(region['part'],region['colour'])
    group=groups.setdefault(key,{'part':region['part'],'colour':region['colour'],'vertices':[],'triangles':[],'region_count':0})
    offset=len(group['vertices']);group['vertices'].extend(region['vertices']);group['triangles'].extend([[i+offset for i in t] for t in region['triangles']]);group['region_count']+=1
asset={'method':'Source-derived colour-region vector tracing; no raster payload','source_frame':72,'source_sha256':'5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04','coordinate_frame':[960,540],'outer':outer.tolist(),'mouth_mask':mouth.tolist(),'palette_size':32,'groups':list(groups.values()),'native_region_count':len(regions),'coordinate_count':sum(len(r) for a in regions for r in a['rings']),'boundary_scale':8,'simplification_tolerance':.18,'approval':'STILL_REVIEWED_NOT_MOTION_APPROVED'}
out=ROOT/'src/face_contours/face_72.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(asset,separators=(',',':'))+'\n')
cv2.imwrite(str(Path(__file__).parent/'source_face_72.png'),crop)
print(json.dumps({'regions':len(regions),'points':asset['coordinate_count'],'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}))
