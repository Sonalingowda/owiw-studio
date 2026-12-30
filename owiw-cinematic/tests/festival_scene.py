"""Integration checks of the actual reusable New Year town meshes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy
import bright, stage, world
class Scene:
    def __init__(self): self.anim=[]
def houses():
    return sorted((tuple(round(x,5) for x in o.location),o.instance_collection.name)
                  for o in bpy.context.scene.objects if o.instance_type=='COLLECTION'
                  and o.instance_collection.name in {f'h{i}' for i in range(7)})
stage.reset(); day=Scene();bright.build(day,False)
day_positions=houses()
assert len(day_positions)>100
assert bpy.data.objects.get('New Year 2027') is None
stage.reset();night=Scene();bright.build(night,True)
assert houses()==day_positions
year=bpy.data.objects.get('New Year 2027')
assert year and year.data.body=='2027' and abs(year.location.x)<.001 and abs(year.location.y+11.53)<.001
bulbs=[o for o in bpy.context.scene.objects if o.instance_type=='COLLECTION' and o.instance_collection.name=='festival lamp bulb']
assert len(bulbs)>500
print('PASS',len(day_positions),'identical house positions day/night;',len(bulbs),'instanced street bulbs and physical year sign')
stage.reset(); test=Scene();world.Town.fireworks(test,wide=True)
assert len(test.anim)==7
for up in test.anim:up(46,1.5)
groups=[o for o in bpy.context.scene.objects if o.name.startswith('fw') and o.type=='EMPTY']
assert len(groups)==7 and all(o.scale.x>.1 for o in groups)
assert max(o.location.x for o in groups)>25 and min(o.location.x for o in groups)<-25
print('PASS seven actual animated fireworks throughout the town')
