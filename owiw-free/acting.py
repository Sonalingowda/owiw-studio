"""Deterministic blocking and joint animation for the existing OWIW rigs."""
import math
from mathutils import Vector

def ease(x):
    x=max(0,min(1,x)); return x*x*(3-2*x)

def ramp(t,a,b):
    return ease((t-a)/max(.001,b-a))

def pulse(t,a,b,c,d):
    return ramp(t,a,b)*(1-ramp(t,c,d))

def key(obj, frame, *paths):
    for p in paths: obj.keyframe_insert(p,frame=frame)

def hand(c,i):
    return c.elbows[i].matrix_world @ Vector((0,-.01,-.46))

def arm(c,i,target):
    """Two-link IK in world space, with a stable downward elbow pole."""
    import bpy
    sh,el=c.shoulders[i],c.elbows[i]
    bpy.context.view_layer.update()
    base=sh.matrix_world.translation.copy(); v=Vector(target)-base
    scale=c.root.scale.x; a=.38*scale; b=.46*scale
    d=max(.04,min(a+b-.007,v.length)); u=v.normalized() if v.length>.001 else Vector((0,-1,0))
    pole=Vector((0,0,-1)); perp=pole-u*pole.dot(u)
    if perp.length<.05: perp=Vector((0,-1,0))-u*u.dot(Vector((0,-1,0)))
    perp.normalize(); along=(a*a-b*b+d*d)/(2*d)
    elbow=base+along*u+math.sqrt(max(0,a*a-along*along))*perp
    local=sh.parent.matrix_world.to_3x3().inverted() @ (elbow-base)
    sh.rotation_mode='QUATERNION'; sh.rotation_quaternion=local.to_track_quat('-Z','Y')
    bpy.context.view_layer.update()
    local=sh.matrix_world.to_3x3().inverted() @ (base+d*u-el.matrix_world.translation)
    el.rotation_mode='QUATERNION'; el.rotation_quaternion=local.to_track_quat('-Z','Y')

def gaze(c,target,weight=1):
    import bpy
    bpy.context.view_layer.update()
    v=c.body.matrix_world.to_3x3().inverted() @ (Vector(target)-c.head.matrix_world.translation)
    yaw=max(-.85,min(.85,math.atan2(v.x,-v.y)))
    pitch=max(-.40,min(.40,-math.atan2(v.z,math.hypot(v.x,v.y))))
    c.head.rotation_euler=(pitch*weight,0,yaw*weight)

def gait(c,t,duration,start,end,run=False):
    """World-space stance targets; swing foot arcs between fixed contact points."""
    speed=(end-start)/max(duration,.001)
    c.root.location.y=start+speed*t
    if speed>0: c.root.rotation_euler.z=math.pi
    else: c.root.rotation_euler.z=0
    stride=.48 if run else .37
    cycle=max(.45,2*stride/max(.1,abs(speed)))
    L=.52; c.body.location.z=-.075
    for i in range(2):
        phase=t/cycle+i*.5
        ix=math.floor(phase); q=phase-ix
        # Each foot is fixed in the world for its stance phase.
        contact=start+speed*((ix-i*.5)*cycle+.25*cycle)
        stance=.45 if run else .55
        if q<stance: fy=contact; lift=0
        else:
            w=(q-stance)/(1-stance); fy=contact+speed*cycle*ease(w); lift=(.19 if run else .11)*math.sin(math.pi*w)
        dy=(fy-c.root.location.y)/c.root.scale.x * (-1 if speed>0 else 1)
        dz=-(1.12-.075-.14-lift)
        d=min(2*L-.002,max(.04,math.hypot(dy,dz)))
        angle=math.atan2(dy,-dz); bend=2*math.acos(d/(2*L))
        a=angle-bend/2; b=bend
        c.hips[i].rotation_euler.x=a; c.knees[i].rotation_euler.x=b
        c.ankles[i].rotation_euler.x=-a-b
        c.shoulders[i].rotation_euler.x=.45*math.sin(phase*math.tau)
        c.elbows[i].rotation_euler.x=-.30
