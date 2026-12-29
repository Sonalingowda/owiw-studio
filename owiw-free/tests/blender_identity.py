"""Verify principal cast geometry/material identity across every approved story beat."""
import hashlib,pathlib,sys,json,bpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import cast,stage,newyear
ROOT=pathlib.Path(__file__).resolve().parents[1]
def signature(root):
    parts=[]
    for o in root.children_recursive:
        if o.type not in ('MESH','CURVE'):continue
        if o.type=='MESH':geo=[tuple(round(v,5) for v in p.co) for p in o.data.vertices]
        else:
            geo=[tuple(round(v,5) for v in p.co) for spline in o.data.splines for p in spline.bezier_points]
        colors=[]
        for m in o.data.materials:
            bs=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
            if bs:colors.append(tuple(round(v,5) for v in bs.inputs['Base Color'].default_value))
        parts.append(hashlib.sha256(repr((o.type,geo,colors)).encode()).hexdigest())
    return hashlib.sha256(''.join(sorted(parts)).encode()).hexdigest()
stage.reset()
base={name:signature(cast.Character(name).root) for name in cast.SPECS}
count=0
for part in (1,2):
    doc=json.loads((ROOT/'stories'/'town_erases_past'/f'part{part}.json').read_text())
    for idx,shot in enumerate(doc['shots']):
        sc=newyear.build(shot,4,24)
        for name in shot['cast']:
            ob=bpy.data.objects[name]
            assert signature(ob)==base[name],(part,idx,name)
            count+=1
print(f'PASS: {count} principal-character instances across all 12 shots retain base geometry and color.',flush=True)
