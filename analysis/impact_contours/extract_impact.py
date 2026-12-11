"""Trace the three-frame graphic impact into a native vector graphic asset.

The source is itself a flat graphic flash. A joint palette preserves which
cream regions stay cream and which invert. The asset contains geometry and
animated material colours, not a rendered image or video surface.
"""
import base64,hashlib,json,sys,zlib
from pathlib import Path
sys.path.insert(0,'/tmp/pip_weights_independent/deps')
import cv2,mapbox_earcut,numpy as np
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parents[2]
cap=cv2.VideoCapture(str(ROOT/'input/reference.mp4'));images=[]
for frame in [192,193,194]:
    cap.set(cv2.CAP_PROP_POS_FRAMES,frame);ok,bgr=cap.read();assert ok
    images.append(cv2.resize(bgr,(960,540),interpolation=cv2.INTER_AREA))
cap.release()
labs=[cv2.cvtColor(im,cv2.COLOR_BGR2LAB) for im in [images[0],images[2]]]
features=np.concatenate(labs,axis=2).reshape(-1,6).astype(np.float32)
rng=np.random.default_rng(192194);training=features[rng.choice(len(features),100000,replace=False)]
cv2.setRNGSeed(192194)
_,_,centres=cv2.kmeans(training,40,None,(cv2.TERM_CRITERIA_MAX_ITER|cv2.TERM_CRITERIA_EPS,60,.1),2,cv2.KMEANS_PP_CENTERS)
labels=cKDTree(centres).query(features,workers=2)[1].reshape(540,960)
palette=[]
for c in centres:
    colours=cv2.cvtColor(np.uint8(np.clip(c.reshape(1,2,3),0,255)),cv2.COLOR_LAB2RGB)[0]
    palette.append(['#'+''.join(f'{int(v):02x}' for v in rgb) for rgb in colours])
groups=[];components=0
for label,colours in enumerate(palette):
    mask=np.uint8(labels==label)*255
    scale=8;mask=cv2.resize(mask,None,fx=scale,fy=scale,interpolation=cv2.INTER_NEAREST)
    mask=cv2.copyMakeBorder(mask,1,1,1,1,cv2.BORDER_CONSTANT,value=0);mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
    contours,hierarchy=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:continue
    h=hierarchy[0];g={'colours':colours,'coordinates16':[],'triangles':[],'components':0}
    for i,c in enumerate(contours):
        if h[i][3]!=-1 or cv2.contourArea(c)<2:continue
        rings=[];indices=[i];child=h[i][2]
        while child!=-1:indices.append(child);child=h[child][0]
        for idx in indices:
            pts=cv2.approxPolyDP(contours[idx],.15*scale,True)[:,0,:]
            if len(pts)<3:continue
            coords=np.rint((pts.astype(float)-1+.5)/scale*16).astype(np.int32)
            rings.append(coords)
        if not rings:continue
        vertices=np.concatenate(rings).astype(np.float64)
        tris=mapbox_earcut.triangulate_float64(vertices,np.cumsum([len(r) for r in rings],dtype=np.uint32)).reshape(-1,3)
        offset=len(g['coordinates16']);g['coordinates16'].extend(vertices.astype(int).tolist());g['triangles'].extend((tris+offset).tolist());g['components']+=1
    if g['triangles']:groups.append(g);components+=g['components']
asset={'method':'Source-derived vector geometry for a flat graphic impact; no raster payload','source_sha256':'5aeb18fa0e67f064bcbac5d7203fad4098ffc1d41a2ff15351cb1aa77a33eb04','source_frames':[192,193,194],'coordinate_frame':[960,540],'coordinate_divisor':16,'native_hold_frames':[192,193],'native_inverted_frame':194,'boundary_grid':8,'simplification_tolerance':.15,'groups':groups,'components':components,'vertices':sum(len(g['coordinates16']) for g in groups),'triangles':sum(len(g['triangles']) for g in groups),'source_192_193_mean_RGB_difference':float(np.abs(images[0].astype(float)-images[1].astype(float)).mean())}
raw=json.dumps(asset,separators=(',',':')).encode();encoded=base64.b85encode(zlib.compress(raw,9))
out=ROOT/'src/impact_vector/impact_geometry.z85';out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(encoded+b'\n')
report={k:v for k,v in asset.items() if k!='groups'};report.update(uncompressed_bytes=len(raw),compressed_text_bytes=len(encoded),asset_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
(Path(__file__).parent/'extraction_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
