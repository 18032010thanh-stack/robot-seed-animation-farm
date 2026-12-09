"""LON-01 original soda-can creature: pinned CC0 HM08 face data.
Geometry and three expression composites. No Workshop assets.
"""
import argparse, hashlib, json, math, sys, urllib.request
from collections import Counter, defaultdict, deque
from pathlib import Path

RADIUS=.33
BASE_REF="3dd4b202ab5c2f1ac47e391d89302e0258ca3803"
TARGET_REF="7eaba3453134385bb5ea9811ef0b33b85b4b556d"
BASE_SHA="d26635e9326e3cca30778fd7b9c00062b03cce09"
TARGET_SHA={
"jawOpen":"90f04864def8db6e873499225a9145ea1fb122f0",
"eyeWideLeft":"644dc97fa2862ada3ad4ac54cbb599a747eb50b2",
"eyeWideRight":"ffc7a3ea10e557a597c6f3074e72a5dbdede753d",
"browInnerUp":"d2e9f5300843e331af87b4985b6fdd890b45df9c",
"browOuterUpLeft":"a0809a1d86dc456ad3e9f653b60475cf93c0eaa9",
"browOuterUpRight":"99fc0438bec0109fca8e6af6da8530f99254bdf5",
"mouthStretchLeft":"813bd333bd6c2e707abe43fd8d3d2cafff95fd57",
"mouthStretchRight":"a0197b3f81eba0a21bddfbbb43ea32357701880a",
"mouthSmileLeft":"0099ea117286fe7bcceb0d5b999ced31c100e5ee",
"mouthSmileRight":"b99c320c7b2233140b2a9be9f90e6bce9a8d987c",
"noseSneerLeft":"a149ddf36ea31afe56909f9efab633c3d085b9e7",
"noseSneerRight":"808797295ff9342d43afde142a6061a3a5f38f81"}
POSES={
"Fear":{"jawOpen":.8,"eyeWideLeft":.85,"eyeWideRight":.85,"browInnerUp":.65,"browOuterUpLeft":.3,"browOuterUpRight":.3,"mouthStretchLeft":.35,"mouthStretchRight":.35},
"Grin":{"jawOpen":.2,"mouthSmileLeft":.85,"mouthSmileRight":.85,"eyeWideLeft":.45,"eyeWideRight":.45,"browInnerUp":.2},
"Threat":{"jawOpen":.65,"noseSneerLeft":.8,"noseSneerRight":.8,"mouthStretchLeft":.4,"mouthStretchRight":.4,"eyeWideLeft":.65,"eyeWideRight":.65}}
PARTS=("helper-l-eye","helper-r-eye","helper-upper-teeth","helper-lower-teeth","helper-tongue")
def sha(data): return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
def sources():
    yield "base.obj",f"https://raw.githubusercontent.com/makehumancommunity/mpfb2/{BASE_REF}/src/mpfb/data/3dobjs/base.obj",BASE_SHA
    for name,h in TARGET_SHA.items():
        yield name+".target",f"https://raw.githubusercontent.com/makehumancommunity/extra-targets/{TARGET_REF}/assets/faceunits01/targets/faceunits/{name}.target",h
def acquire(root,download):
    root.mkdir(parents=True,exist_ok=True)
    for name,url,h in sources():
        p=root/name
        if not p.exists():
            if not download: raise FileNotFoundError(p)
            with urllib.request.urlopen(url,timeout=60) as r: data=r.read(8*1024*1024+1)
            if len(data)>8*1024*1024 or sha(data)!=h: raise ValueError(name)
            p.write_bytes(data)
        if sha(p.read_bytes())!=h: raise ValueError(p)
def parse_obj(path):
    v=[]; g=defaultdict(list); name=""
    for line in path.read_text().splitlines():
        if line.startswith("v "): v.append(tuple(map(float,line.split()[1:4])))
        elif line.startswith("g "): name=line[2:].strip()
        elif line.startswith("f ") and (name=="body" or name in PARTS): g[name].append(tuple(int(s.split("/")[0])-1 for s in line.split()[1:]))
    assert len(v)==19158 and len(g["body"])==13378
    assert all(0<=i<len(v) for fs in g.values() for f in fs for i in f)
    return v,g
def targets(root,nv):
    out={}
    for name in TARGET_SHA:
        d={}
        for line in (root/(name+".target")).read_text().splitlines():
            line=line.strip()
            if not line or line.startswith("#"): continue
            i,*xyz=line.split(); i=int(i); xyz=tuple(map(float,xyz))
            assert len(xyz)==3 and 0<=i<nv and i not in d and all(map(math.isfinite,xyz))
            d[i]=xyz
        out[name]=d
    return out
def edges(f): return [tuple(sorted((a,b))) for a,b in zip(f,f[1:]+f[:1])]
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def mul(a,k): return tuple(x*k for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def norm(a): return math.sqrt(dot(a,a))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a): return mul(a,1/norm(a))
def triangles(fs):
    for f in fs:
        for j in range(1,len(f)-1): yield f[0],f[j],f[j+1]
def face_data(v,g,t):
    def inside(i):
        x,y,z=v[i];return abs(x)<=.76 and 6.55<=y<=8.02 and z>=.52
    skin=[f for f in g["body"] if all(map(inside,f))]
    ec=Counter(e for f in g["body"] for e in edges(f))
    pc=Counter(e for f in skin for e in edges(f))
    cut=[e for e,n in pc.items() if n==1 and ec[e]>1]
    border={i for e in cut for i in e}
    assert set(Counter(i for e in cut for i in e).values())=={2}
    assert len({i for f in skin for i in f})==3021 and len(skin)==2908 and len(border)==226
    graph=defaultdict(set)
    for a,b in pc: graph[a].add(b);graph[b].add(a)
    d=dict.fromkeys(border,0);q=deque(sorted(border))
    while q:
        a=q.popleft()
        for b in graph[a]:
            if b not in d: d[b]=d[a]+1;q.append(b)
    parts={"Skin":skin,**{name:g[name] for name in PARTS}}
    ids=sorted({i for fs in parts.values() for f in fs for i in f})
    positions={}
    for name,pose in {"Neutral":{},**POSES}.items():
        pos={}
        for i in ids:
            w=min(1.,d.get(i,8)/8);w=w*w*(3-2*w)
            delta=tuple(sum(k*t[n].get(i,(0.,0.,0.))[j] for n,k in pose.items()) for j in range(3))
            x0,y0,z0=add(v[i],mul(delta,w))
            x=.29*x0;z=.64+.38*(y0-7.27)
            assert abs(x)<RADIUS
            y=-(math.sqrt(RADIUS**2-x*x)+w*max(.005,.065+.13*(z0-1.05)))
            pos[i]=(x,y,z)
        positions[name]=pos
    return parts,border,positions
def face_audit(parts,border,positions):
    base=positions["Neutral"];ids={i for f in parts["Skin"] for i in f};report={}
    for name,p in positions.items():
        rr={"seam_max_mm":max(norm(sub(p[i],base[i])) for i in border)*1000,
            "skin_inside_cylinder":sum(math.hypot(*p[i][:2])<RADIUS-1e-8 for i in ids),
            "normal_turn_gt90":0,"area_lt_10pct":0,"area_gt_3x":0}
        for a,b,c in triangles(parts["Skin"]):
            n0=cross(sub(base[b],base[a]),sub(base[c],base[a]))
            n1=cross(sub(p[b],p[a]),sub(p[c],p[a]))
            ar=norm(n0)
            if ar<1e-12:continue
            ratio=norm(n1)/ar
            rr["normal_turn_gt90"]+=dot(n0,n1)<0
            rr["area_lt_10pct"]+=ratio<.1
            rr["area_gt_3x"]+=ratio>3
        report[name]=rr
    return {"skin_vertices":len(ids),"skin_polygons":len(parts["Skin"]),"all_vertices":len(base),"border_vertices":len(border),"poses":report,"warning":"Numerical checks only; collision, shading and render unverified."}
def shell_mesh(n=96):
    profile=[(.285,.04),(.315,.055),(.332,.075),(.330,.105),(.330,1.025),(.315,1.075),(.282,1.09),(.300,1.105),(.300,1.12)]
    v=[(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),z) for r,z in profile for j in range(n)]
    f=[];m=[]
    for k in range(len(profile)-1):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n;f.append((a,b,b+n,a+n));m.append(0 if k in (3,4) else 1)
    f += [tuple(reversed(range(n))),tuple(range((len(profile)-1)*n,len(profile)*n))]
    return v,f,m+[1,1]
def tube_mesh(points,radii,n=12):
    v=[]
    for k,p in enumerate(points):
        t=unit(sub(points[min(len(points)-1,k+1)],points[max(0,k-1)]))
        ref=(0,0,1) if abs(t[2])<.85 else (1,0,0)
        u=unit(cross(t,ref));q=cross(t,u)
        v.extend(add(p,add(mul(u,radii[k]*math.cos(2*math.pi*j/n)),mul(q,radii[k]*math.sin(2*math.pi*j/n)))) for j in range(n))
    f=[]
    for k in range(len(points)-1):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n;f.append((a,b,b+n,a+n))
    f += [tuple(reversed(range(n))),tuple(range((len(points)-1)*n,len(points)*n))]
    return v,f,[2]*len(f)
def tab_mesh(n=48):
    v=[(rx*math.cos(2*math.pi*j/n),.005+ry*math.sin(2*math.pi*j/n),z) for rx,ry,z in [(.058,.096,1.121),(.058,.096,1.131),(.034,.060,1.131),(.034,.060,1.121)] for j in range(n)]
    f=[(k*n+j,k*n+(j+1)%n,((k+1)%4)*n+(j+1)%n,((k+1)%4)*n+j) for k in range(4) for j in range(n)]
    return v,f,[1]*len(f)
def body_parts():
    yield "Can_shell",shell_mesh()
    yield "Pull_tab",tab_mesh()
    for a in (-1,1):
        for b in (-1,1):
            yield f"Leg_{a}_{b}",tube_mesh([(.24*a,.18*b,.24),(.42*a,.30*b,.42),(.56*a,.39*b,.08),(.67*a,.47*b,-.16)],[.045,.032,.023,.014])
def body_audit():
    out={}
    for name,(v,f,m) in body_parts():
        assert len(f)==len(m) and all(0<=i<len(v) for p in f for i in p)
        ec=Counter(e for p in f for e in edges(p))
        deg=sum(norm(cross(sub(v[b],v[a]),sub(v[c],v[a])))<1e-12 for a,b,c in triangles(f))
        assert not deg and set(ec.values())=={2},name
        out[name]={"vertices":len(v),"polygons":len(f),"degenerate_triangles":deg,"boundary_edges":sum(n==1 for n in ec.values())}
    return out
def build(parts,positions,native,save):
    import bpy
    from mathutils import Vector
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    def mat(name,c,metal=0.,rough=.55):
        m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
        p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
        return m
    metal=mat("Dark teal aluminum",(.035,.19,.18),.68,.33)
    silver=mat("Brushed aluminum",(.38,.42,.44),.82,.28)
    limb=mat("Metal limbs",(.065,.075,.08),.55,.42)
    skin=mat("Skin proxy",(.46,.27,.19),0,.56)
    sclera=mat("Sclera proxy",(.73,.70,.64),0,.29)
    iris=mat("Iris proxy",(.13,.18,.16),0,.35)
    pupil=mat("Pupil proxy",(.012,.015,.016),0,.25)
    teeth=mat("Teeth proxy",(.74,.69,.56),0,.4)
    tongue=mat("Tongue proxy",(.36,.09,.08),0,.55)
    root=bpy.data.objects.new("LON-01_ROOT",None);bpy.context.collection.objects.link(root)
    def make(name,v,f,materials,indices=None):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
        o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.parent=root
        for m in materials:mesh.materials.append(m)
        for i,p in enumerate(mesh.polygons):
            p.use_smooth=True
            if indices is not None:p.material_index=indices[i]
        return o
    for name,(v,f,m) in body_parts():make(name,v,f,[metal,silver,limb],m)
    for name,fs in parts.items():
        ids=sorted({i for f in fs for i in f});local={i:k for k,i in enumerate(ids)}
        mats=[skin] if name=="Skin" else [teeth] if "teeth" in name else [tongue] if "tongue" in name else [sclera,iris,pupil]
        indices=None
        if name.endswith("eye"):
            cx=sum(native[i][0] for i in ids)/len(ids);cy=sum(native[i][1] for i in ids)/len(ids)
            indices=[]
            for f in fs:
                x,y,z=(sum(native[i][k] for i in f)/len(f) for k in range(3));rr=math.hypot(x-cx,y-cy)
                indices.append(2 if z>1.35 and rr<.035 else 1 if z>1.33 and rr<.08 else 0)
        o=make(name,[positions["Neutral"][i] for i in ids],[tuple(local[i] for i in f) for f in fs],mats,indices)
        o.shape_key_add(name="Basis")
        for pose in POSES:
            key=o.shape_key_add(name=pose);key.slider_min=0;key.slider_max=1
            for k,i in enumerate(ids):key.data[k].co=positions[pose][i]
        for frame,active in [(1,None),(10,"Fear"),(12,"Fear"),(15,None),(22,"Grin"),(26,"Grin"),(29,None),(36,"Threat"),(42,"Threat"),(48,None)]:
            for name in POSES:
                k=o.data.shape_keys.key_blocks[name];k.value=float(name==active);k.keyframe_insert(data_path="value",frame=frame)
    scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=48;scene.render.fps=24
    scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=8
    def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(1.35,-3.35,1.2));cam=bpy.context.object;aim(cam,(0,0,.53));cam.data.lens=46;scene.camera=cam
    for name,loc,power,size in [("Key",(-2,-3,3),350,2),("Fill",(2,-1,2),130,2),("Rim",(0,2,2.6),250,1.6)]:
        d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size
        o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,(0,0,.5))
    bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.161));bpy.context.object.data.materials.append(mat("Diagnostic ground",(.18,.18,.18),0,.72))
    scene.frame_set(1);scene["QA_status"]="Unverified seam and mouth collision; static legs; diagnostic only"
    save.parent.mkdir(parents=True,exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(save.resolve()))
def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--asset-dir",type=Path,default=Path("lon01_sources"));p.add_argument("--download",action="store_true");p.add_argument("--save",type=Path);p.add_argument("--report",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    report={"body":body_audit()}
    if a.save:
        acquire(a.asset_dir,a.download);v,g=parse_obj(a.asset_dir/"base.obj");t=targets(a.asset_dir,len(v));parts,border,pos=face_data(v,g,t)
        report["face"]=face_audit(parts,border,pos);build(parts,pos,v,a.save)
    if not a.self_test and not a.save:p.error("Choose --self-test or --save")
    if a.report:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
