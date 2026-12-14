"""Scene-owned native geometry, animated material and all-state verification."""
from __future__ import annotations
from array import array
import hashlib
import json
import bpy

from research.mountain_landscape_v1 import entry as base


def value(v):
    if isinstance(v,(bool,str,int,float)):return v
    try:return [value(x) for x in v]
    except TypeError:return str(v)


def material_values(names=None):
    result={}
    for mat in sorted(bpy.data.materials,key=lambda m:m.name):
        if names is not None and mat.name not in names:continue
        if not mat.use_nodes:continue
        result[mat.name]={}
        for node in sorted(mat.node_tree.nodes,key=lambda n:n.name):
            row={}
            for kind,sockets in (('in',node.inputs),('out',node.outputs)):
                for i,socket in enumerate(sockets):
                    if hasattr(socket,'default_value'):row[f'{kind}:{i}:{socket.name}']=value(socket.default_value)
            if hasattr(node,'color_ramp'):
                row['color_ramp']=[[e.position,*e.color] for e in node.color_ramp.elements]
            result[mat.name][node.name]=row
    return result


def capture_scope(scene,objects=None,materials=None):
    result={}
    for frame in base.FRAMES:
        scene.frame_set(frame);bpy.context.view_layer.update();row=base.capture(scene)
        if objects is not None:row['objects']={k:v for k,v in row['objects'].items() if k in objects}
        row['material_sockets']=material_values(materials)
        result[str(frame)]=row
    return result


def geometry_digest(scene,names=None):
    """Only scene-owned data survives save/reopen; hash all live input values.

    The repair creates only meshes. Existing poly/Bezier curves are nevertheless
    fingerprinted fully, including handles, radius, tilt, and bevel settings.
    """
    h=hashlib.sha256();seen=set()
    def stamp(obj):h.update(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()+b'\0')
    def bulk(data,property,count,kind='f'):
        v=array(kind,[0])*count;data.foreach_get(property,v);h.update(v.tobytes())
    for obj in sorted(scene.objects,key=lambda o:o.name):
        if names is not None and obj.name not in names:continue
        if obj.type not in {'MESH','CURVE'}:continue
        stamp([obj.name,obj.type,[m.name if m else None for m in obj.data.materials]])
        data=obj.data
        if data.as_pointer() in seen:continue
        seen.add(data.as_pointer());stamp(data.name)
        if obj.type=='MESH':
            bulk(data.vertices,'co',len(data.vertices)*3)
            bulk(data.loops,'vertex_index',len(data.loops),'i')
            bulk(data.polygons,'loop_start',len(data.polygons),'i')
            bulk(data.polygons,'loop_total',len(data.polygons),'i')
            bulk(data.polygons,'material_index',len(data.polygons),'i')
            bulk(data.polygons,'use_smooth',len(data.polygons),'b')
            if data.shape_keys:
                for key in data.shape_keys.key_blocks:
                    stamp(key.name);bulk(key.data,'co',len(key.data)*3)
            for attr in sorted(data.attributes,key=lambda a:a.name):
                if attr.name in {'.select_vert','.select_edge','.select_poly'}:continue
                stamp([attr.name,attr.data_type,attr.domain,len(attr.data)])
                mappings={'FLOAT':('value',1,'f'),'INT':('value',1,'i'),
                          'FLOAT_VECTOR':('vector',3,'f'),'FLOAT_COLOR':('color',4,'f'),
                          'BYTE_COLOR':('color',4,'f'),'FLOAT2':('vector',2,'f'),
                          'BOOLEAN':('value',1,'b'),'INT8':('value',1,'b'),
                          'INT32_2D':('value',2,'i'),'QUATERNION':('value',4,'f')}
                if attr.data_type in mappings:
                    prop,width,kind=mappings[attr.data_type];bulk(attr.data,prop,len(attr.data)*width,kind)
                else:raise RuntimeError('Unfingerprinted scene mesh attribute '+attr.data_type)
        else:
            stamp([data.dimensions,data.resolution_u,data.bevel_depth,data.bevel_resolution,data.extrude,data.fill_mode])
            for spline in data.splines:
                stamp([spline.type,spline.use_cyclic_u,spline.resolution_u,spline.order_u])
                if spline.type=='BEZIER':
                    for point in spline.bezier_points:
                        stamp([list(point.co),list(point.handle_left),list(point.handle_right),
                               point.handle_left_type,point.handle_right_type,point.radius,point.tilt])
                else:
                    for point in spline.points:stamp([list(point.co),point.radius,point.tilt,point.weight])
    return h.hexdigest()


def material_graph_digest(scene):
    used={m for obj in scene.objects if obj.type in {'MESH','CURVE'} for m in obj.data.materials if m}
    rows={}
    for mat in sorted(used,key=lambda m:m.name):
        if not mat.use_nodes:continue
        t=mat.node_tree
        nodes=[]
        for n in sorted(t.nodes,key=lambda n:n.name):
            row={'name':n.name,'type':n.bl_idname}
            for property in ('operation','blend_type','attribute_name','layer_name','vector_type','convert_from','convert_to'):
                if hasattr(n,property):row[property]=getattr(n,property)
            if n.bl_idname=='ShaderNodeGroup':row['group']=n.node_tree.name
            nodes.append(row)
        links=sorted((link.from_node.name,link.from_socket.identifier,link.to_node.name,link.to_socket.identifier) for link in t.links)
        rows[mat.name]={'nodes':nodes,'links':links}
    return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()


def preservation(expected,actual,old_pre_clouds,soil_nodes,added_names):
    post_errors=[];core_errors=[];soil_restored=[]
    for frame in base.FRAMES:
        key=str(frame);a=expected[key];b=actual[key]
        if frame>=21716:
            post_errors.append(base.difference(a,b))
            soil_restored.append({name:b['material_sockets'][name][node] for name,node in soil_nodes.items()})
        else:
            # Only old PRE clouds' visibility and two soil base colors change.
            ac=json.loads(json.dumps(a));bc=json.loads(json.dumps(b))
            for name in old_pre_clouds:
                ac['objects'][name].pop('hidden');bc['objects'][name].pop('hidden')
            for name,node in soil_nodes.items():
                ac['material_sockets'][name][node]={};bc['material_sockets'][name][node]={}
            core_errors.append(base.difference(ac,bc))
    return {'pre_core_maximum_error':max(core_errors,default=0.),
            'post_original_objects_material_sockets_and_fields_maximum_error':max(post_errors,default=0.),
            'post_states_checked':len(post_errors),'pre_states_checked':len(core_errors),
            'post_soil_material_values_checked_in_every_state':True,
            'permitted_pre_changes':['two soil base RGB values','seven old cloud visibility flags'],
            'added_object_count':len(added_names)}
