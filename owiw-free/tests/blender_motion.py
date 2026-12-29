"""Headless motion checks, no renderer output. Run via blender --python."""
import pathlib,sys,math,bpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import stage,cast,sets,acting,episode
from mathutils import Vector
stage.reset()
c=cast.Character('niko',(0,0,0))
# Verify planted feet while traversing an unobstructed local street path.
def check_gait(start,end,duration,run):
 dt=1/24;speed=(end-start)/duration;cycle=max(.45,2*(.48 if run else .37)/abs(speed));stance=.45 if run else .55
 samples=[];max_delta=0;stance_checks=0
 for j in range(round(duration/dt)):
  t=j*dt;acting.gait(c,t,duration,start,end,run=run);bpy.context.view_layer.update();row=[]
  for i in range(2):
   phase=t/cycle+i*.5;ix=math.floor(phase);q=phase-ix
   p=c.ankles[i].matrix_world.translation.copy()
   assert all(math.isfinite(v) for v in p)
   if j and q<stance and samples[-1][i][0]==ix and samples[-1][i][1]<stance:
    delta=(p-samples[-1][i][2]).length;max_delta=max(max_delta,delta);stance_checks+=1
   row.append((ix,q,p))
  samples.append(row)
 assert stance_checks>30 and max_delta<.035,(stance_checks,max_delta)
 print('Run' if run else 'Walk',': stance frame pairs',stance_checks,'max world ankle displacement',round(max_delta,5))
check_gait(1.8,-1.2,3,False)
check_gait(-1.2,3,2.4,True)
stage.reset();f=sets.street();flake=next(o for o in bpy.data.objects if o.name.startswith('ball') and o.data.materials and o.data.materials[0].name.startswith('f4f7ff'))
f(1,0);p0=flake.location.copy();f(2,.2);assert (flake.location-p0).length>.02
print('Snow: motion verified')
stage.reset();f=sets.shop();wisp=next(o for o in bpy.data.objects if o.name.startswith('wisp'));f(1,0);r=wisp.rotation_euler.z;f(2,.2);assert abs(wisp.rotation_euler.z-r)>.1
print('Shop: animated wisp verified')
shot={'set':'shop','say':'I bought a phone.','cast':{'niko':'happy','null':'neutral'},'action':'trade','prop':'phone','camera':'medium'}
scene=episode.build(shot,36);phone=next(o for o in bpy.data.objects if o.name=='phone')
scene.frame_set(1);a=phone.location.copy();scene.frame_set(20);b=phone.location.copy();scene.frame_set(36);d=phone.location.copy()
assert (a-b).length>.1 and (b-d).length>.03,(a,b,d)
print('Phone handover: prop world positions differ across action')
print('PASS')
