"""Niko v2 — original block-avatar prototype, real reusable geometry.

Same pivot contract as cast.Character, so the existing episode engine animates
this exact geometry. No downloaded character assets or image-to-video tricks.
"""
from __future__ import annotations
import math
import bpy

VERSION = 'niko-block-v2'


def build(character, loc, facing):
    from cast import box, empty, link, mat, strand
    C = character
    C.name = 'niko'
    C.root = empty('Niko_Block_v2', loc)
    C.root['character_asset'] = VERSION
    C.root.rotation_euler.z = facing
    C.body = B = empty('body', parent=C.root)
    C.chest = B
    skin = mat('e3aa79', .62)
    sleeve = mat('c2592b', .78, .08, 108)
    hoodie = mat('c45a2b', .78, .08, 108)
    cuff = mat('a84322', .85, .08, 102)
    orange_edge = mat('d56d38', .8)
    trousers = mat('b2a38d', .83, .06, 125)
    pocket = mat('b9a991', .82)
    shoe = mat('575c60', .6)
    sole = mat('e7dccb', .8)
    lace = mat('eee0cc', .82)
    hair = mat('3f2b20', .56)
    hair_light = mat('513627', .57)
    hair_dark = mat('332219', .72)
    ink = mat('291c18', .64)
    lip = mat('673a2d', .68)

    def cube(parent, name, at, dims, material, bevel=.035, rot=(0, 0, 0), taper=1):
        o = box(at, dims, material, parent, bevel, rot, taper=taper)
        o.name = name
        if bevel:
            # Flat, readable faces with rounded edges rather than a pill shape.
            mod = o.modifiers.new('Face weighted normals', 'WEIGHTED_NORMAL')
            mod.keep_sharp = True
        return o

    def trim(parent, name, pts, radius, material):
        o = strand(pts, radius, material, parent)
        o.name = name
        for bp in o.data.splines[0].bezier_points:
            bp.radius = 1.0
        return o

    def hair_chunk(name, outline, front, back, material):
        # Rounded sculpted wedges rather than thin tube-like strands. Front is -Y.
        n = len(outline)
        verts = [(x, front, z) for x, z in outline] + [(x, back, z) for x, z in outline]
        faces = [tuple(range(n-1,-1,-1)), tuple(range(n,2*n))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces); mesh.update(); mesh.materials.append(material)
        o = link(bpy.data.objects.new(name, mesh), C.head)
        bevel = o.modifiers.new('Sculpted bevel','BEVEL'); bevel.width = .035; bevel.segments = 4
        bevel.harden_normals = True
        for p in mesh.polygons: p.use_smooth = True
        mod = o.modifiers.new('Face weighted normals','WEIGHTED_NORMAL'); mod.keep_sharp = True
        return o

    # Engine contract: hip, knee, shoe and hand pivots retain the tested positions.
    C.hips=[]; C.knees=[]
    cube(B,'Waist',(0,0,1.105),(.68,.38,.20),trousers,.06)
    for side in (-1,1):
        tag = 'L' if side < 0 else 'R'
        hip = empty('hip_'+tag,(side*.17,0,1.12),B)
        knee = empty('knee_'+tag,(0,0,-.52),hip)
        C.hips.append(hip); C.knees.append(knee)
        cube(hip,'Cargo upper '+tag,(0,0,-.235),(.33,.365,.59),trousers,.045)
        cube(knee,'Cargo lower '+tag,(0,0,-.23),(.325,.35,.59),trousers,.045)
        cube(hip,'Cargo pocket '+tag,(side*.17,-.01,-.27),(.075,.24,.22),pocket,.022)
        cube(hip,'Pocket flap '+tag,(side*.197,-.01,-.19),(.045,.25,.08),pocket,.016)
        cube(knee,'Hem '+tag,(0,0,-.465),(.34,.36,.09),trousers,.018)
        # Shoes are direct knee children below -.50, so the walk engine reparents
        # every shoe layer to its actual ankle pivot.
        cube(knee,'Sneaker '+tag,(0,-.07,-.56),(.35,.49,.18),shoe,.052)
        cube(knee,'Sole '+tag,(0,-.07,-.63),(.355,.50,.055),sole,.018)
        cube(knee,'Toe panel '+tag,(0,-.215,-.55),(.325,.19,.105),sole,.036)
        for i in range(3):
            cube(knee,'Lace '+tag,(0,-.075-i*.045,-.504),(.17,.018,.012),lace,.004)

    # Outfit: coherent silhouette, minimal readable seams, actual 3D pocket and hood.
    cube(B,'Hoodie torso',(0,0,1.52),(.72,.45,.70),hoodie,.075,taper=1.02)
    cube(B,'Hoodie hem',(0,0,1.208),(.73,.455,.108),cuff,.025)
    for x in (-.30,-.25,-.20,-.15,-.10,-.05,0,.05,.10,.15,.20,.25,.30):
        cube(B,'Hem rib',(x,-.230,1.21),(.011,.014,.073),orange_edge,.003)
    cube(B,'Kangaroo pouch',(0,-.238,1.38),(.44,.066,.21),hoodie,.032,taper=.79)
    for side in (-1,1):
        trim(B,'Pocket opening',[(side*.175,-.279,1.46),(side*.145,-.281,1.40),(side*.105,-.279,1.37)],.008,cuff)
    cube(B,'Folded hood back',(0,.12,1.86),(.62,.36,.21),hoodie,.075)
    for side in (-1,1):
        trim(B,'Hood collar',[(side*.27,.105,1.93),(side*.28,-.10,1.87),(side*.14,-.24,1.78),(0,-.245,1.77)],.054,hoodie)
        trim(B,'Hood drawstring',[(side*.085,-.272,1.78),(side*.11,-.272,1.66),(side*.10,-.271,1.58)],.009,lace)
        cube(B,'Cord tip',(side*.10,-.271,1.57),(.022,.022,.045),lace,.006)

    C.shoulders=[]; C.elbows=[]
    for side in (-1,1):
        tag = 'L' if side < 0 else 'R'
        sh = empty('shoulder_'+tag,(side*.43,0,1.76),B)
        el = empty('elbow_'+tag,(side*.04,0,-.38),sh)
        C.shoulders.append(sh); C.elbows.append(el)
        cube(sh,'Upper sleeve '+tag,(0,0,-.16),(.285,.33,.52),sleeve,.065)
        cube(el,'Lower sleeve '+tag,(0,0,-.13),(.275,.31,.40),sleeve,.055)
        cube(el,'Cuff '+tag,(0,0,-.32),(.275,.31,.092),cuff,.022)
        cube(el,'Hand '+tag,(0,-.005,-.45),(.215,.205,.18),skin,.042)
        for j in (-1,0,1):
            cube(el,'Finger '+tag,(j*.064,-.036,-.55),(.059,.115,.095),skin,.024)
        cube(el,'Thumb '+tag,(-side*.11,-.067,-.454),(.068,.105,.145),skin,.032,(0,side*.30,0))
        sh.rotation_euler.y = -side*.035

    C.head = H = empty('head',(0,0,1.88),B)
    cube(H,'Neck',(0,0,.05),(.22,.23,.14),skin,.035)
    cube(H,'Head',(0,0,.375),(.66,.565,.60),skin,.10)
    for side in (-1,1):
        cube(H,'Ear',(side*.325,0,.32),(.10,.15,.19),skin,.042)
    # Small rectangular eyes and eyebrows are modeled, not decals.
    C.eyes=[]; C.brows=[]
    for x in (-.135,.135):
        C.eyes.append(cube(H,'Eye',(x,-.283,.348),(.066,.018,.086),ink,.012))
        br=cube(H,'Brow',(x,-.287,.445),(.128,.018,.031),hair_dark,.008);br['x']=x;C.brows.append(br)
    # Face intentionally minimal, without a bulbous nose or oversized pupils.
    cube(H,'Nose',(0,-.291,.268),(.039,.022,.043),skin,.012)
    def mouth(name, pts, radius=.010):
        return [trim(H,name,[(x,-.291,z) for x,z in pts],radius,lip)]
    C.mouths={
        'neutral':mouth('Neutral mouth',[(-.060,.196),(0,.189),(.060,.196)]),
        'smile':mouth('Smile',[(-.080,.214),(-.042,.183),(.040,.183),(.080,.214)],.012),
        'smirk':mouth('Smirk',[(-.068,.190),(0,.183),(.080,.216)],.011),
        'frown':mouth('Frown',[(-.068,.177),(0,.202),(.068,.177)],.011),
        'open':[cube(H,'Open mouth',(0,-.291,.195),(.092,.022,.112),lip,.039)],
    }
    C.expression('neutral')

    # Angular-swept hair cap with a distinct silhouette: original sculpted chunks.
    cube(H,'Hair crown',(0,.035,.661),(.70,.58,.23),hair,.085)
    cube(H,'Back hair',(0,.255,.42),(.67,.18,.52),hair_dark,.055)
    for side in (-1,1):
        cube(H,'Side hair',(side*.316,.077,.50),(.13,.39,.34),hair,.065,(0,side*.13,0))
    # Each wedge has its own shape and height; no repeated sausage-like curls.
    hair_chunk('Swept fringe left',[(-.36,.67),(-.29,.79),(-.08,.82),(.04,.73),(-.11,.60),(-.26,.55),(-.34,.46)],-.309,-.115,hair)
    hair_chunk('Swept fringe center',[(-.23,.73),(-.08,.84),(.12,.81),(.21,.73),(.08,.67),(-.06,.60),(-.14,.56)],-.332,-.125,hair_light)
    hair_chunk('Swept fringe right',[(.01,.77),(.19,.82),(.32,.76),(.37,.65),(.32,.53),(.22,.59),(.14,.67)],-.314,-.10,hair)
    hair_chunk('Side part sweep',[(-.34,.69),(-.20,.80),(-.02,.80),(-.10,.73),(-.23,.66),(-.34,.57)],-.345,-.245,hair_light)
    C.root['rig_contract'] = 'owiw-v1-pivots'
