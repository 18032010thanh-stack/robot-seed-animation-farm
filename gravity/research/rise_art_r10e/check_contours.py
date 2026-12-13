"""All60 authored boundaries before native meshing; no mesh build/render."""
import hashlib,json,math,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import check_candidate as proof
import bpy
from volumetric.character import _rise_targets,_skeleton
from volumetric import illustration
art=proof.art


class Context:
    clips=[]
    def save(self):pass
    def restore(self):pass
    def new_path(self):pass
    def move_to(self,*a):pass
    def line_to(self,*a):pass
    def curve_to(self,*a):pass
    def close_path(self):pass
    def clip(self):pass


class Sink:
    def __init__(self):self.c=Context()
    def path(self,*a,**kw):pass
    def grad(self,*a,**kw):return None


class Captured(Exception):pass


def main():
    started=time.monotonic();runtime=proof.runtime_hashes();protected=proof.protected_source()
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    camera=illustration._design_camera(scene);raw=art._shared_garment_guides
    # Retained lower-leg reflections are outside the modified contours and
    # protected by literal parity. The sink skips their material meshing.
    art._surface_reflection=lambda *a,**kw:None
    rows=[];active=[None]
    def capture(*a):
        g=raw(*a);checks={}
        for name,path in [('front',g['front_surface']),('return',g['hem_return_fill']),('lip',g['hem_return_band'])]:
            points=proof.flatten(path);area=abs(proof.signed_area(points));cross=proof.polygon_crossings(points)
            if cross or area<=1.e-4:
                (HERE/'contour_failure.json').write_text(json.dumps({'frame':active[0],'name':name,'area':area,'crossings':cross,'guide':g,'section':a[2]},indent=2)+'\n')
                raise RuntimeError(f'Contour{active[0]} {name}: area{area}, crossings{cross}')
            checks[name]={'area_design_px2':area,'coarse_crossings':cross}
        assert g['hem_intersection']['intersection_error']<1e-6
        assert g['return_intersection']['intersection_error']<1e-6
        rows.append({'frame':active[0],'checks':checks,'guide':proof.serial(g),'section':proof.serial(a[2])})
        raise Captured()
    art._shared_garment_guides=capture
    for f in range(8058,8118):
        active[0]=f;_,controls=art.wide_layout(f)
        _,markers,_=_skeleton(_rise_targets(f));xy,_=illustration._project(camera,markers['head'])
        controls['Skull']=(xy.x,xy.y,controls['Skull'][2])
        try:art.draw_character(Sink(),f,controls)
        except Captured:pass
        else:raise RuntimeError('Contour capture point was not reached')
    assert len(rows)==60 and not bpy.data.meshes
    assert proof.runtime_hashes()==runtime
    report={'schema':'gravity.rise.r10e.all60-contours.v1','status':'CONTOURS_ONLY_NO_NATIVE_MESH_OR_VISUAL_APPROVAL',
      'frames':[r['frame'] for r in rows],'candidate_sha256':proof.sha(HERE/'character_native.py'),
      'checker_sha256':proof.sha(Path(__file__)),'protected_source':protected,'runtime_unchanged':True,
      'rows':rows,'mesh_objects_built':0,'render_calls':0,'source_image_inputs':0,
      'elapsed_seconds':time.monotonic()-started,'G1':False,'G2':False,'G3':False}
    p=HERE/'contour_receipt.json';p.write_text(json.dumps(report,indent=2)+'\n')
    print('R10E_CONTOURS',json.dumps({'frames':60,'seconds':report['elapsed_seconds'],'candidate':report['candidate_sha256'],'return_trimmed_frames':[r['frame'] for r in rows if r['guide']['return_intersection']['trimmed_by_front']]}),flush=True)


if __name__=='__main__':main()
