"""Reusable footprint visual effects. The locked cast meshes are never modified."""
import math
import bpy
from cast import link,mat,empty
from mathutils import Vector

COLORS={'blue':'1288ff','green':'20df65','white':'f2f7ff','red':'ff2327'}
def mark(x,y,heading,color,cat=False):
    """Flat emissive sole/paw geometry placed slightly above actual cobblestones."""
    g=empty('footprint_'+color,(x,y,.043));g.rotation_euler.z=heading
    m=mat(COLORS[color],rough=.65,emit=2.6)
    def oval(cx,cy,rx,ry):
        verts=[(cx+rx*math.cos(i*math.tau/20),cy+ry*math.sin(i*math.tau/20),0) for i in range(20)]
        mesh=bpy.data.meshes.new('print');mesh.from_pydata(verts,[],[tuple(range(20))]);mesh.materials.append(m)
        link(bpy.data.objects.new('print',mesh),g)
    if cat:
        oval(0,.015,.052,.045)
        for k in range(4):
            a=math.pi*(.13+.245*k);oval(math.cos(a)*.067,-math.sin(a)*.075,.022,.022)
    else:
        verts=[(-.09,.16,0),(.09,.16,0),(.115,.10,0),(.095,.02,0),(.13,-.055,0),(.12,-.16,0),(.06,-.21,0),(-.065,-.21,0),(-.12,-.15,0),(-.13,-.055,0),(-.09,.025,0),(-.115,.10,0)]
        mesh=bpy.data.meshes.new('sole');mesh.from_pydata(verts,[],[tuple(range(12))]);mesh.materials.append(m);link(bpy.data.objects.new('sole',mesh),g)
    return g

def reveal(obj,f):
    for child in obj.children:
        if f>1:
            child.hide_render=True;child.keyframe_insert('hide_render',frame=1)
            child.hide_render=True;child.keyframe_insert('hide_render',frame=f-1)
        child.hide_render=False;child.keyframe_insert('hide_render',frame=f)

def tracks(spec,frames):
    x,y,_=spec['at'];direction=spec['direction'];size=.22 if spec.get('cat') else .45
    objects=[]
    for i in range(spec['count']):
        g=mark(x+(-1)**i*(.10 if spec.get('cat') else .17),y+direction*i*size,math.pi if direction>0 else 0,spec['color'],spec.get('cat',False))
        f=1 if spec.get('static') else 1+round(i/max(1,spec['count']-1)*(frames-1)*.86)
        reveal(g,f);objects.append(g)
    return objects

def contact(c,side,frame,color):
    chain=c.root.matrix_basis@c.body.matrix_basis@c.hips[side].matrix_basis
    if c.rigid_legs:
        p=chain@Vector((0,-.07,-1.12))
    else:
        chain=chain@c.knees[side].matrix_basis
        if getattr(c,"ankles",[]):
            p=chain@c.ankles[side].matrix_basis@Vector((0,-.06,-.10))
        else:
            p=chain@Vector((0,-.06,-.655))
    g=mark(p.x,p.y,c.root.rotation_euler.z,color);reveal(g,frame);return g
