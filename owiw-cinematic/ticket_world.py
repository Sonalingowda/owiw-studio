"""Original locations and physical props for The Town That Chooses Who Enters 2027."""
import math, random
import bpy
from cast import box, mat, empty, strand, cloth
from sets import ball, cyl
import cast, stage, bright, world, hero

ROLES={
 'mara':dict(h=1.0,style='pony',hair='60382c',skin='e8b993',top='932f67',sleeve='932f67',legs='32273b',shoes='d5b097'),
 'arjun':dict(h=1.06,style='swept',hair='29242b',skin='b98661',top='263b72',sleeve='263b72',legs='232536',shoes='25232c'),
 'other':dict(h=1.0,style='bob',hair='413027',skin='c58e6c',top='267f78',sleeve='267f78',legs='243b39',shoes='ded8c8'),
 'sweeper':dict(h=.99,style='swept',hair='bcb8ae',skin='bd9068',top='6a5746',sleeve='6a5746',legs='49453f',shoes='4d3d33'),
 'owner':dict(h=.99,style='swept',hair='bcb8ae',skin='bd9068',top='172e42',sleeve='172e42',legs='202b3d',shoes='35291f'),
}
def role(c,a):
    if a['who']=='owner':
        box((0,-.27,1.65),(.23,.035,.46),mat('f4eee2'),c.body,.012)
        box((0,-.30,1.62),(.075,.035,.34),mat('cda35a',.45),c.body,.01)
        box((.22,-.28,1.66),(.13,.025,.04),mat('f6eada'),c.body,.005)
    if a.get('broom'):
        g=empty('sweeping broom',(.05,-.1,-.50),c.elbows[1])
        cyl((0,0,-.65),.035,1.5,mat('8b633f'),g)
        box((0,0,-1.37),(.50,.25,.25),mat('ac7833'),g,.035)
    if a.get('key'):
        g=empty('golden key',(0,-.12,-.48),c.elbows[1])
        gold=mat('e7b54b',.22,emit=.35)
        strand([(.12*math.cos(i*math.tau/32),0,.12*math.sin(i*math.tau/32)+.18) for i in range(33)],.04,gold,g)
        box((0,0,-.09),(.075,.055,.42),gold,g,.015)
        box((.095,0,-.25),(.20,.06,.07),gold,g,.012)
    if a.get('phone'):
        g=empty('phone prop',(0,-.14,-.49),c.elbows[1])
        box((0,0,0),(.23,.045,.40),mat('171b29',.2),g,.032)
        box((0,-.027,0),(.20,.013,.35),mat('d9eaff',emit=1.0),g,.016)

def ticket(c,a):
    g=empty('physical golden ticket',(0,-.17,-.54),c.elbows[1])
    dark=a.get('ticket_state')=='black'
    base=mat('17131e' if dark else 'f0bc4b',.32,emit=.03 if dark else .7)
    ink=mat('f1e3bb' if dark else '503524',.65)
    box((0,0,0),(.43,.035,.27),base,g,.018)
    for x in (-.19,.19): box((x,-.022,0),(.008,.005,.22),ink,g,0)
    world.text('2027',(0,-.026,.065),.058,ink,g)
    world.text(a.get('ticket',''),(0,-.026,-.035),.046,ink,g)
    return g

def gold_gate():
    gold=hero.surface('gate brass','d8a543',.27,30,.012)
    light=mat('ffe891',emit=6)
    for x in (-2.35,2.35):
        box((x,6.6,2.45),(.62,.65,4.9),gold,bevel=.12)
        for z in (.44,4.55): box((x,6.6,z),(.88,.85,.23),gold,bevel=.045)
        box((x,6.24,2.65),(.065,.045,3.65),light,bevel=.02)
    box((0,6.6,4.95),(5.35,.72,.56),gold,bevel=.09)
    world.text('2027',(0,6.18,5.07),.36,light)
    portal=box((0,6.78,2.45),(4.15,.04,4.6),mat('ffdb77',emit=3.7),bevel=.02)
    doors=[]
    for side in (-1,1):
        root=empty('hinge',(side*2.05,6.5,.2));doors.append(root)
        box((-side*1.02,0,2.22),(2.03,.18,4.44),gold,root,.07)
        for j in (0,1,2):
            box((-side*1.02,-.10,.75+j*1.43),(1.66,.08,1.09),mat('9e692b',.33),root,.04)
    stage.area((0,5.8,3),500,3,(1,.76,.35),(0,0,2))
    return doors

def party():
    stage.box_floor('564052'); wall=mat('403149',.55); gold=mat('ffd27f',emit=4); wood=mat('754d3a',.5)
    box((0,4,2.5),(12,.23,5),wall)
    for x in (-5.8,5.8): box((x,0,2.5),(.24,8,5),wall)
    for x in (-3.6,0,3.6): 
        box((x,3.84,2.7),(2.7,.05,3.2),mat('b06cba',emit=.65),bevel=.04)
        for j in range(5):box((x-1.3+j*.65,3.79,2.7),(.045,.08,3.25),wood,bevel=.005)
    world.text('NEW YEAR PARTY',(0,3.70,4.35),.47,gold)
    for y in (-1.8,1.8,3.0):
        hero.bulbs((-5,y,4.4),(5,y,4.4),.45,22)
    for x in (-4.4,4.4):
        for y in (1.2,3.0):
            cyl((x,y,0),.17,1.1,wood);cyl((x,y,1.11),.63,.095,wood)
    stage.lights(key=(1,.65,.50),fill=(.55,.65,1),power=1.5,world=(.10,.07,.13))
    stage.area((0,3,4),300,3,(.78,.37,1),(0,0,1.5))

def estate():
    stage.box_floor('6d826b')
    stone=hero.surface('estate limestone','e3d9c3',.48,18,.018)
    glass=mat('6a92b1',.23,emit=.25); gold=mat('b89754',.33)
    box((0,12,3.65),(13,4.0,7.3),stone,bevel=.12)
    for x in (-6,-3.5,0,3.5,6):
        box((x,9.7,3.25),(.45,.6,6.5),stone,bevel=.055)
    for x in (-4.7,-1.7,1.7,4.7):
        for z in (2.05,5.3):
            box((x,9.92,z),(1.9,.09,2.2),glass,bevel=.035)
            box((x,9.85,z),(.055,.08,2.2),gold,bevel=.006)
    box((0,9.48,1.75),(2.1,.12,3.50),mat('343d4d',.38),bevel=.06)
    box((0,9.35,7.25),(13.7,4.9,.38),stone,bevel=.06)
    for j in range(5):
        box((0,8.6-j*.26,.13+j*.015),(5.2+j*.4,2.05,.24-j*.018),stone,bevel=.025)
    box((0,2,-.035),(5.5,16,.10),mat('c5b6a1',.72),bevel=.008)
    for side in (-1,1):
        for y in (-2,1,4,7):
            box((side*4.4,y,.28),(2.5,2.25,.55),mat('37583d',.8),bevel=.1)
            cyl((side*4.4,y,0),.11,2.2,mat('6f4d31'))
            ball((side*4.4,y,2.6),.85,mat('3f7450'))
    for i,c in enumerate(('183f74','b84c3a','272a30','d9d7cc')):
        p=bright.proto('estate sports car '+str(i),bright.car(c))
        bright.place(p,((-1)**i*(3.7+(.8 if i>1 else 0)), -2+(i//2)*3.0,.03),math.pi/2)
    # City skyline at a safe distance from the foreground mansion.
    r=random.Random(27)
    for i in range(24):
        x=-38+(i%12)*6.9; y=23+(i//12)*8; h=r.uniform(8,24)
        m=mat(r.choice(['67768c','8798a7','526473','9a9f9d']),.35)
        box((x,y,h/2),(5.0,5.5,h),m,bevel=.1)
        for z in range(2,int(h)-1,2):
            for dx in (-1.5,0,1.5):box((x+dx,y-2.78,z),(.8,.045,.9),glass,bevel=.012)
    bright.sky(False)
    stage.area((-5,-4,8),650,5,(1,.87,.71),(0,0,1.8))
    stage.area((4,-2,4),210,4,(.7,.85,1),(0,0,1.8))

def interior(final=False):
    stage.box_floor('c7b89f')
    wall=mat('ede4d6')
    for x in (-4.55,-1.45,1.45,4.55):box((x,4,2.4),(.30,.22,4.8),wall,bevel=.02)
    for z in (.33,4.45):box((0,4,z),(10,.22,.65),wall,bevel=.02)
    for x in (-2.9,0,2.9):
        for z in (.68,4.1):box((x,3.77,z),(2.65,.13,.08),mat('5d5449'),bevel=.012)
    rng=random.Random(93)
    for i in range(14):
        x=-22+i*3.4;y=14+(i%2)*4;h=rng.uniform(4,12)
        box((x,y,h/2),(2.7,3,h),mat('54637e' if final else '8fabb9',.45),bevel=.07)
        for z in range(1,int(h),2):
            for dx in (-.65,.65):box((x+dx,y-1.52,z),(.46,.045,.70),mat('ffce78' if final else 'd2e1e9',emit=2 if final else .2),bevel=.012)
    if final:
        glow=mat('ffca75',emit=8)
        for x,z in ((-3,6.5),(1,7.2),(5,6.5)):
            for n in range(24):
                angle=n*math.tau/24
                strand([(x+math.cos(angle)*.38,12,z+math.sin(angle)*.38),(x+math.cos(angle)*1.18,12,z+math.sin(angle)*1.18)],.018,glow,None)
    table=mat('75533c',.42)
    for x in (-.8,.8): box((x,0,.5),(.12,1.0,1),table,bevel=.03)
    box((0,0,1.04),(2.2,1.05,.13),table,bevel=.06)
    stage.lights(power=1.7,world=(.36,.42,.48))
    bright.sky(bool(final))
    stage.area((0,3,3.9),450,4,(.64,.85,1),(0,0,1.0))

def message_card(shot):
    # Text is rendered in the actual shot on a smartphone prop.
    g=empty('phone closeup',(0,0,1.55))
    box((0,0,0),(1.35,.18,2.25),mat('222631',.2),g,.1)
    box((0,-.11,0),(1.24,.04,2.10),mat('e9eff7',emit=.55),g,.07)
    world.text('Mara',(0,-.14,.83),.12,mat('252e43'),g)
    for j,line in enumerate(shot['message']):
        box((0,-.145,.4-j*.31),(1.09,.03,.27),mat('c8e0d9' if shot.get('reply') else 'd2dce9'),g,.045)
        world.text(line,(0,-.17,.4-j*.31),.088,mat('293649'),g)
    return g

def insert_tickets(shot):
    # Actual close foreground props parented to the animated camera.
    cards=[]
    names=shot['ticket_insert']
    for i,name in enumerate(names):
        g=empty('ticket insert '+name)
        black=shot.get('black_last') and i==len(names)-1
        base=mat('18121c' if black else 'eeb54c',.30,emit=.08 if black else .75)
        ink=mat('f7e5ba' if black else '483019')
        box((0,0,0),(.70,.04,.43),base,g,.035)
        world.text('2027',(0,-.026,.095),.10,ink,g)
        world.text(name,(0,-.026,-.075),.095,ink,g)
        for x in (-.31,.31):box((x,-.027,0),(.012,.012,.35),ink,g,.002)
        cards.append(g)
    return cards

def final_phone():
    g=empty('phone laid down',(0.35,0.12,1.26))
    box((0,0,0),(.27,.045,.47),mat('151923',.22),g,.04)
    box((0,-.027,0),(.22,.013,.41),mat('d4e5f4',emit=.5),g,.02)
    return g
