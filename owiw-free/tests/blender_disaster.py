"""Check reversible architecture and counter-wish prop continuity."""
import pathlib,sys,json,bpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import newyear
root=pathlib.Path(__file__).resolve().parents[1]
def load(part,index):return json.loads((root/'stories'/'town_erases_past'/f'part{part}.json').read_text())['shots'][index]
def frame(sc,f):sc.frame_set(f);bpy.context.view_layer.update()
sc=newyear.build(load(1,3),24,12)
homes=sorted([ob for ob in bpy.data.objects if ob.name.startswith('town_house')],key=lambda o:o.name)
assert len(homes)==8 and all(len(h.children)>5 for h in homes)
frame(sc,1);assert all(abs(h.location.z)<.0001 for h in homes)
frame(sc,24);assert all(h.location.z<-.9 for h in homes)
print('PASS 8 original house groups disappear',flush=True)
sc=newyear.build(load(2,4),24,12)
homes=[ob for ob in bpy.data.objects if ob.name.startswith('town_house')]
frame(sc,1);assert all(h.location.z<-2 for h in homes)
frame(sc,24);assert all(abs(h.location.z)<.0001 for h in homes)
print('PASS same mapped houses restore',flush=True)
sc=newyear.build(load(2,3),24,12)
note=bpy.data.objects['counter_wish_paper'];old=bpy.data.objects['locked_original_wish']
frame(sc,4);a=note.location.copy();assert not note.hide_render and not old.hide_render
frame(sc,20);b=note.location.copy();assert (a-b).length>.2
frame(sc,24);assert note.hide_render and old.hide_render
print('PASS separate original wish and moving counter-wish paper enter slot',flush=True)
