exec(open('wide.py').read().split('for x,w in [(-3.1')[0])
s.render.resolution_x=s.render.resolution_y=512
s.cycles.samples=10;s.render.film_transparent=True
c='ffb214';p=mat(c).node_tree.nodes.get("Principled BSDF");p.inputs['Metallic'].default_value=.62;p.inputs['Roughness'].default_value=.28
b.ops.mesh.primitive_uv_sphere_add(segments=80,ring_count=48,radius=1);o=b.context.object;o.data.materials.append(mat(c))
for f in o.data.polygons:f.use_smooth=True
for x in [-.41,.41]:
 t=ob(c,(x,-.92,-.34),(.22,.88,.22),2,0,(pi/2,0,0))
 q=o.modifiers.new("port","BOOLEAN");q.object=t;t.hide_render=True
t=ob(c,(0,-.95,-.34),(.83,1,.058),0,.01);q=o.modifiers.new("slot","BOOLEAN");q.object=t;t.hide_render=True
ob('431b38',(0,0,0),(1.87,1.87,1.87),1)
b.ops.mesh.primitive_torus_add(major_radius=.991,minor_radius=.05,location=(0,0,.076));b.context.object.data.materials.append(mat(c))
area(-3,-3,5,(0,0,0),580,2);area(4,-2,1,(0,0,0),195,2,(1,.64,.18));area(2,2,4,(0,0,0),490,2)
b.ops.object.camera_add();cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=2.16;cam.location=(0,-6,.87);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=os.path.abspath('bg/gold.png');b.ops.render.render(write_still=True)
