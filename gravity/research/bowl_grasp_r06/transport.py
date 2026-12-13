"""Anatomical frame transport; no camera-facing pixel or per-frame roll reset."""
import numpy as np

def unit(v):
    v=np.asarray(v,dtype=float);return v/max(float(np.linalg.norm(v)),1e-12)

def axis_rotation(axis,angle):
    a=unit(axis);x,y,z=a;c=np.cos(angle);s=np.sin(angle)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
    return np.eye(3)*c+(1-c)*np.outer(a,a)+s*K

def shortest_transport(old_axis,new_axis,old_transverse):
    a,b=unit(old_axis),unit(new_axis);dot=np.clip(np.dot(a,b),-1,1)
    if dot>.999999999:rot=np.eye(3)
    elif dot<-.999999999:rot=axis_rotation(old_transverse,np.pi)
    else:rot=axis_rotation(np.cross(a,b),np.arccos(dot))
    x=rot@old_transverse;x-=b*np.dot(x,b);x=unit(x)
    return np.column_stack((x,b,unit(np.cross(x,b))))

def first_frame(axis,anatomical_transverse):
    y=unit(axis);x=np.asarray(anatomical_transverse)-y*np.dot(anatomical_transverse,y)
    if np.linalg.norm(x)<1e-7:raise ValueError('Degenerate first anatomical frame; explicit alternate required')
    x=unit(x);return np.column_stack((x,y,unit(np.cross(x,y))))

def continuous_frames(axes,initial_transverse,desired_transverses=None):
    frames=[];rolls=[];prev=None;previous_roll=0.
    for i,axis in enumerate(axes):
        base=first_frame(axis,initial_transverse) if prev is None else shortest_transport(prev[:,1],axis,prev[:,0])
        roll=0.
        if desired_transverses is not None:
            d=np.asarray(desired_transverses[i]);d=d-base[:,1]*np.dot(d,base[:,1])
            if np.linalg.norm(d)<1e-7:raise ValueError('Wrist roll reference parallel to forearm')
            d=unit(d);roll=float(np.arctan2(np.dot(d,base[:,2]),np.dot(d,base[:,0])))
            roll+=2*np.pi*round((previous_roll-roll)/(2*np.pi))
        frames.append(base);rolls.append(roll);prev=base;previous_roll=roll
    return np.array(frames),np.array(rolls)
