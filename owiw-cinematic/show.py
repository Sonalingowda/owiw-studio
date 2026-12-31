"""Scene builder for stories/<episode>.json. One shot = one camera setup in the persistent world."""
import bpy, math, random, sys, os, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import cast, stage, world, footprints, ticket_world
from mathutils import Vector
from pipeline_utils import valid_png, require_free_space
from motion import step_target, solve_leg, rigid_leg_pose
from cast import box, mat, cloth, empty, strand
from sets import ball, cyl, pane
FPS = int(os.environ.get("OWIW_FPS", "30"))

# Public action allowlist shared with the text compiler.  The extra legacy
# actions remain valid for the two approved New Year episodes.
ACTIONS = frozenset((
    'walk', 'run', 'talk', 'sit', 'stand', 'hug', 'laugh', 'cry', 'point',
    'wave', 'look', 'hold', 'write', 'cheer', 'fall', 'shrug', 'nod', 'lean',
    'kneel', 'read', 'eat', 'drink', 'phone', 'idle', 'hold_up', 'write_to_slot',
    'look_hands', 'reach', 'whisper', 'look_up', 'pound',
))

def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def kf(o, f, *paths):
    for p in paths: o.keyframe_insert(p, frame=f)

def make_actor(a, i):
    if a['who'] == 'girl': c = cast.Character('girl', (0, 0, 0), 0, world.GIRL)
    elif a['who'] in ticket_world.ROLES: c = cast.Character(a['who'], (0,0,0), 0, ticket_world.ROLES[a['who']])
    elif a['who'] == 'res': c = world.resident(a.get('id', i), (0, 0, 0), 0)
    else: c = cast.Character(a['who'], (0, 0, 0), 0)
    ticket_world.role(c,a)
    if a.get('worker'):
        hat = mat('f5c518', .3); vest = mat('ff6a12', .6, emit=.15)
        ball((0, .02, .72), .4, hat, c.head).scale = (.42, .40, .30); box((0, -.04, .69), (.86, .84, .06), hat, c.head, .025)
        box((0, 0, 1.52), (.74, .42, .52), vest, c.body, .1)
        for z in (1.38, 1.6): box((0, 0, z), (.76, .44, .055), mat('e8f0f0', .2, emit=.5), c.body, .01)
    # Add ankle pivots only to locomotion actors. Original shoe geometry and rest position stay intact.
    if a.get('act') in ('walk', 'run') and not getattr(c, 'rigid_legs', False):
        c.ankles=[]
        for knee in c.knees:
            shoes=[ob for ob in knee.children if ob.type=='MESH' and ob.location.z < -.50]
            ankle=empty('ankle', (0, 0, -.55), knee)
            for ob in shoes:
                ob.parent=ankle
                ob.location.z+=.55
            c.ankles.append(ankle)
    return c

def paper(c):
    g = empty('paper', (0, -.16, -.55), c.elbows[1]); box((0, 0, 0), (.28, .02, .36), mat('fff2b0', emit=2.0), g, .004); return g

def pose(c, a, f, t, u, i):
    """Keyframe one actor at time t (seconds), u = 0..1 through the shot."""
    start = a.get('at', (0, 0, 0)); end = a.get('to', start); act = a.get('act', 'idle')
    if act not in ACTIONS:
        raise ValueError(f"unknown action '{act}'. Valid actions: {', '.join(sorted(ACTIONS))}")
    move = ease(u) if act in ('walk', 'run') else 0
    p = lerp(start, end, move); face = a.get('face', 0.0)
    for j in c.hips + c.knees + c.shoulders + c.elbows: j.rotation_euler = (0, j.rotation_euler.y, 0)
    rigid = getattr(c, 'rigid_legs', False)
    if rigid:
        for hip in c.hips: hip.location.z = 1.12
    bz = .008 * math.sin(t * 2.2 + i); lean = 0.0
    head = [.02 * math.sin(t * 1.3 + i), 0, .07 * math.sin(t * .8 + i * 1.7)]
    if act in ('walk', 'run'):
        dx,dy=end[0]-start[0],end[1]-start[1]
        if math.hypot(dx,dy)>1e-5: face=math.atan2(dx,-dy)
        scale=float(c.root.scale.x)
        dist=math.dist(start,p)/scale
        step=.54 if act=='walk' else .70
        ph=dist/step*math.pi
        lean=0.0
        if rigid:
            angles, lifts, bz = rigid_leg_pose(dist, step, .10 if act=='walk' else .20)
            for k,side in enumerate((1,-1)):
                c.hips[k].rotation_euler.x=angles[k]
                c.hips[k].location.z=1.12+lifts[k]
                c.shoulders[k].rotation_euler.x=-(.42 if act=='walk' else .72)*side*math.sin(ph)
                c.elbows[k].rotation_euler.x=-.3 if act=='walk' else -1.05
        else:
            # Legacy articulated actors retain their existing gait.
            bz=-.075 if act=='walk' else -.13
            for k,side in enumerate((1,-1)):
                y,lift=step_target(dist,step,k,.13 if act=='walk' else .26)
                hip,knee=solve_leg(y,.105+lift-bz-1.12)
                c.hips[k].rotation_euler.x=hip
                c.knees[k].rotation_euler.x=knee
                if getattr(c,'ankles',[]):
                    c.ankles[k].rotation_euler.x=-(hip+knee)
                    kf(c.ankles[k],f,'rotation_euler')
                c.shoulders[k].rotation_euler.x=-(.42 if act=='walk' else .72)*side*math.sin(ph)
                c.elbows[k].rotation_euler.x=-.3 if act=='walk' else -1.05
    elif act in ('talk', 'stand', 'look', 'hold', 'write', 'write_to_slot', 'read', 'phone'):
        c.shoulders[1].rotation_euler.x = -.5; c.elbows[1].rotation_euler.x = -1.2; head[0] = .18
        if act in ('write', 'write_to_slot'):
            c.shoulders[0].rotation_euler.x = -.55; c.elbows[0].rotation_euler.x = -1.15 + .12 * math.sin(t * 13)
        elif act == 'read':
            c.shoulders[0].rotation_euler.x = -.72; c.elbows[0].rotation_euler.x = -1.05; head[0] = .28
        elif act == 'phone':
            c.shoulders[1].rotation_euler.x = -1.0; c.elbows[1].rotation_euler.x = -1.15; head[0] = .24
        if act == 'write_to_slot':
            q = ease((u - .45) / .25)
            c.shoulders[1].rotation_euler.x = -.5 - 1.4*q; c.elbows[1].rotation_euler.x = -1.2 + .95*q
            c.shoulders[0].rotation_euler.x *= 1-q; c.elbows[0].rotation_euler.x *= 1-q
    elif act == 'hold_up':
        for k in (0, 1): c.shoulders[k].rotation_euler.x = -1.75; c.elbows[k].rotation_euler.x = -.55
        head[0] = -.12
    elif act in ('cheer', 'laugh', 'wave'):
        b = abs(math.sin(t * 5 + i))
        if act in ('cheer', 'wave'):
            for k in (0, 1): c.shoulders[k].rotation_euler.x = -2.6 + .25 * math.sin(t * 7 + i + k)
            if act == 'wave': c.elbows[1].rotation_euler.z = .35 * math.sin(t * 10)
        else:
            lean = -.08 + .16 * b; head[0] = -.18 * b; c.shoulders[1].rotation_euler.x = -1.35; c.elbows[1].rotation_euler.x = -.2   # pointing
    elif act == 'cry':
        head[0] = .24; lean = .08
        for k in (0, 1): c.shoulders[k].rotation_euler.x = -.8; c.elbows[k].rotation_euler.x = -1.0
    elif act == 'point':
        c.shoulders[1].rotation_euler.x = -1.35; c.elbows[1].rotation_euler.x = -.15; head[2] = -.12
    elif act == 'hug':
        for k in (0, 1): c.shoulders[k].rotation_euler.x = -1.0; c.elbows[k].rotation_euler.x = -1.4
    elif act == 'sit':
        if rigid:
            c.hips[0].rotation_euler.x = -math.pi/2; c.hips[1].rotation_euler.x = -math.pi/2; lean = -.08
        else:
            c.body.location.z = -.18; c.hips[0].rotation_euler.x = -.95; c.hips[1].rotation_euler.x = -.95
            c.knees[0].rotation_euler.x = 1.35; c.knees[1].rotation_euler.x = 1.35; lean = -.08
    elif act == 'kneel':
        if rigid:
            # Stylized bow instead of literal kneeling (no knee joints).
            lean = .28; c.hips[0].rotation_euler.x = -.18; c.hips[1].rotation_euler.x = -.18
        else:
            c.body.location.z = -.16; c.knees[0].rotation_euler.x = 1.45; c.knees[1].rotation_euler.x = 1.45; lean = .10
    elif act in ('shrug', 'nod'):
        if act == 'shrug':
            c.shoulders[0].rotation_euler.x = -.35; c.shoulders[1].rotation_euler.x = -.35
        else: head[0] = .12 * math.sin(t * 4.5)
    elif act == 'lean':
        lean = -.22
    elif act in ('eat', 'drink'):
        c.shoulders[1].rotation_euler.x = -.9; c.elbows[1].rotation_euler.x = -1.1; head[0] = .20 + .06 * math.sin(t * 3)
    elif act == 'fall':      # trips forward, then grabs for the rope
        k = ease((u - .15) / .35); lean = 1.05 * k - .55 * ease((u - .55) / .35)
        p = (p[0] + .25 * math.sin(face) * k, p[1] - .25 * math.cos(face) * k, p[2])
        c.hips[0].rotation_euler.x = -.8 * k
        if rigid: c.hips[1].rotation_euler.x = .35 * k
        else: c.knees[1].rotation_euler.x = .9 * k
        for s in (0, 1): c.shoulders[s].rotation_euler.x = -2.2 * k; c.elbows[s].rotation_euler.x = -.3
        bz = -.22 * k
        c.shoulders[1].rotation_euler.x = -2.95 * k; c.elbows[1].rotation_euler.x = -.1
    elif act == 'pound':
        for s in (0, 1): c.shoulders[s].rotation_euler.x = -1.55 + .35 * max(0, math.sin(t * 11 + s * math.pi)); c.elbows[s].rotation_euler.x = -.7
        lean = .12
    elif act == 'look_hands':
        for s in (0, 1):
            c.shoulders[s].rotation_euler.x = -.95
            c.shoulders[s].rotation_euler.y = (.20 if s==0 else -.20)
            c.elbows[s].rotation_euler.x = -1.05
        head[0] = .24
    elif act == 'reach':
        k = ease(u * 1.3); c.shoulders[1].rotation_euler.x = -1.9 * k; c.elbows[1].rotation_euler.x = -.25; lean = .12 * k
    elif act == 'whisper': lean = .28; head[2] = a.get('turn', .3)
    elif act == 'look_up': head[0] = -.32
    if a.get('handoff'):
        give=a['handoff']=='give';k=0 if give else 1
        reach=ease(u/.28) if give else ease((u-.14)/.25)
        if give: reach*=1-ease((u-.56)/.28)
        c.shoulders[k].rotation_euler.x=-.35-1.02*reach
        c.shoulders[k].rotation_euler.y=0
        c.elbows[k].rotation_euler.x=-.40-.23*reach
        head[0]=.12+.12*reach;head[2]=-.12 if give else .12
        if not give:
            # Draw the received key back toward the chest without floating the prop.
            pull=ease((u-.58)/.30)
            c.shoulders[k].rotation_euler.x+=.42*pull
            c.elbows[k].rotation_euler.x-=.6*pull
    if a.get('broom'):
        c.shoulders[1].rotation_euler.x = -.25 + .18*math.sin(t*3)
        c.elbows[1].rotation_euler.x = -.22
        c.shoulders[1].rotation_euler.y = .25*math.sin(t*3)
    if a.get('lean_toward'):
        head[2]=float(a['lean_toward'])*ease(u)
    if a.get('jacket_reveal'):
        c.shoulders[0].rotation_euler.x=-.9*math.sin(math.pi*u);c.shoulders[1].rotation_euler.x=-.9*math.sin(math.pi*u)
    c.root.location = p; c.root.rotation_euler.z = face
    c.body.location.z = bz; c.body.rotation_euler.x = lean; c.head.rotation_euler = head
    kf(c.root, f, 'location', 'rotation_euler'); kf(c.body, f, 'location', 'rotation_euler'); kf(c.head, f, 'rotation_euler')
    for j in c.hips + c.knees + c.shoulders + c.elbows: kf(j, f, 'rotation_euler')
    if rigid:
        for hip in c.hips: kf(hip, f, 'location')
    e = a.get('expr', 'neutral')
    if isinstance(e, list): e = [name for at, name in e if u >= at][-1]
    c.expression(e, f)
    blink_phase = (t + i * .37) % 3.4
    blink = .12 if blink_phase < .085 else (1.35 if e in ('surprised', 'scared') else 1.0)
    for eye in c.eyes: eye.scale.z = blink; kf(eye, f, 'scale')

def counter_digits(spec, loc, size, frames):
    lo, hi = spec
    for v in range(hi, lo - 1, -1):
        o = world.text(f'00:{v:02d}', loc, size, mat('ff3a2a', emit=5))
        for f in range(1, frames + 1):
            shown = hi - int((f - 1) / max(1, frames) * (hi - lo + 1))
            o.hide_render = shown != v; kf(o, f, 'hide_render')

def build(shot, frames, variant=None):
    stage.reset()
    location=shot.get('ticket_set','town')
    T = world.Town(flooded=variant == 'flood', fireworks='wide' if 'wide_fireworks' in shot.get('fx', []) else 'fireworks' in shot.get('fx', []), statue_revealed=shot.get('revealed', False), night=shot.get('night', True)) if location=='town' else None
    if location=='party':ticket_world.party()
    elif location=='estate':ticket_world.estate()
    elif location=='interior':ticket_world.interior(shot.get('final_phone',False))
    elif location!='town':raise ValueError('Unknown ticket location '+location)
    gate=ticket_world.gold_gate() if shot.get('gate') else []
    if shot.get('message'):ticket_world.message_card(shot)
    laid_phone=ticket_world.final_phone() if shot.get('final_phone') else None
    if shot.get('bench'):ticket_world.bench(shot.get('bench_at',(0,0,0)),shot.get('bench_angle',0))
    if shot.get('party_window'):
        for x in (-2.6,2.6):box((x,1.1,2.0),(.20,.22,4.0),mat('493748'),bevel=.035)
        for z in (.17,3.85):box((0,1.1,z),(5.4,.22,.18),mat('493748'),bevel=.03)
    fx = shot.get('fx', []); secs = frames / FPS
    if 'disaster' in fx: T.disaster()
    if 'wave' in fx:
        y0, y1, z0, z1 = shot.get('wave', (34, 16, 7, 12)); T.water(y0, y1, z0, z1, curl=True, dur=secs)
    if 'gold' in fx:
        T.fireworks(gold=True)
    if 'digits' in fx: counter_digits(shot['digits'], tuple(shot.get('digits_at', (0, 10.1, 8.75))), shot.get('digits_size', .62), frames)
    actors = list(shot.get('actors', []))
    r = random.Random(shot.get('crowd_seed', 8))
    for k in range(shot.get('crowd', 0)):      # crowd stands at fixed spots ringing the square
        x = (-1) ** k * r.uniform(2.3, 6.0); y = r.uniform(2.0, 9.0)
        if x > 2.8 and 3.4 < y < 6.8: x = -x
        if shot.get('crowd_positions'): x,y=shot['crowd_positions'][k]
        actors.append(dict(who='res', id=20 + k, at=(x, y, 0), face=math.atan2(-x, y - 10) * .5, act=shot.get('crowd_act', 'idle'),
                           expr=shot.get('crowd_expr', 'happy'), glow_paper=k % 2 == 0 and shot.get('papers', False), ghost=k % 2 == 0 and 'ghosts' in fx))
    people = []
    drops = []
    prints=[]; last_contacts={}
    if "cat_at" in shot: cast.cat(shot["cat_at"])
    for track in shot.get("tracks",[]): prints.extend(footprints.tracks(track,frames))
    for i, a in enumerate(actors):
        c = make_actor(a, i); people.append((c, a))
        if 'ticket' in a:ticket_world.ticket(c,a)
        if a.get('jacket_reveal'):
            coat=box((0,0,1.58),(.85,.64,.72),cloth('6a5746'),c.body,.09);coat.name='dusty jacket';a['_coat']=coat
        if a.get('paper') or a.get('glow_paper'):
            held = paper(c)
            if a.get('drop_paper'):
                free = box((0, 0, 0), (.28, .02, .36), mat('fff2b0', emit=2.0), bevel=.004)
                drops.append((c, held, free, a))
        if a.get('act') in ('write', 'write_to_slot') or a.get('pencil'):
            # Pencil is attached to the actual hand, not a floating prop.
            pencil = cyl((-.025, -.095, -.49), .018, .27, mat('efb630', .6), c.elbows[0])
            pencil.rotation_euler.x = 1.3
        if a.get('ghost'):
            g = pane((.75, .92, 1))
            for o in c.root.children_recursive:
                if o.type in ('MESH', 'CURVE'): o.data.materials.clear(); o.data.materials.append(g)
    fade = []
    # Copy materials onto the hands only: continuous transparency, never global skin changes or flicker.
    key_transfer=ticket_world.key_prop() if shot.get('key_transfer') else None
    if key_transfer:key_transfer.name='key handover'
    for c, a in people:
        if not a.get('fade_hands'): continue
        for el in c.elbows:
            for o in el.children:
                if o.type != 'MESH' or o.location.z >= -.4 or not o.data.materials: continue
                material = o.data.materials[0].copy()
                material.use_nodes = True
                o.data.materials[0] = material
                nt = material.node_tree
                output = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
                source = output.inputs['Surface'].links[0].from_socket
                mix = nt.nodes.new('ShaderNodeMixShader')
                transparent = nt.nodes.new('ShaderNodeBsdfTransparent')
                nt.links.new(source, mix.inputs[1])
                nt.links.new(transparent.outputs[0], mix.inputs[2])
                nt.links.new(mix.outputs[0], output.inputs['Surface'])
                fade.append(mix.inputs[0])
    falling = next((c for c, a in people if a['who'] == 'niko' and a.get('act') == 'fall'), None)
    if T:
        rope_end = T.rope.data.splines[0].bezier_points[-1]
        rope_rest = rope_end.co.copy()
        rope_end.radius = .88
    props = []
    if 'umbrella' in fx:
        rng = random.Random(12)
        for n, x in enumerate((-.62, .62)):
            g = empty('umb', (x * .85, -.2, 2.45)); g.rotation_euler.y = .35 if n == 0 else -.25
            cyl((0, 0, -.55), .022, 1.3, mat('6a4424', .5), g)
            strand([(0, 0, -.55), (0, -.02, -.68), (.1, -.02, -.68), (.13, -.02, -.6)], .022, mat('6a4424', .5), g)
            m = mat('c23b3b' if n == 0 else '3aa0d8', .45, .2, 30); seg = 10
            rim = [(.72 * math.cos(k * math.tau / seg), .72 * math.sin(k * math.tau / seg), .52) for k in range(seg)]
            for k in range(seg):
                if n == 0 and k in (2, 3, 7): continue          # torn panels
                me = bpy.data.meshes.new('u'); me.from_pydata([(0, 0, .82), rim[k], rim[(k + 1) % seg]], [], [(0, 1, 2)]); me.materials.append(m)
                cast.link(bpy.data.objects.new('u', me), g)
            for k in range(seg): strand([(0, 0, .82), rim[k]], .009, mat('2a2a30', .3), g)
            props.append(('dissolve', g, n))
            for k in range(70):
                sp = ball((0, 0, 0), .001, mat('ffd25a', emit=12))
                props.append(('spark', sp, (x + rng.uniform(-.7, .7), -.2 + rng.uniform(-.4, .4), 2.9 + rng.uniform(-.4, .5), rng.uniform(0, 1), n)))
    if 'gears' in fx:
        brass = mat('c8923a', .28, .3, 40); dark = mat('6a4a20', .4)
        def ring(c, r, t, m, parent=None, y=0):
            return strand([(c[0] + r * math.cos(k * math.tau / 24), y, c[1] + r * math.sin(k * math.tau / 24)) for k in range(25)], t, m, parent)
        for x, z, r, speed in ((-.95, 2.5, .55, .7), (.8, 2.75, .7, -.45), (.95, 1.35, .38, 1.1), (-1.05, 1.2, .3, -1.3), (.1, 3.2, .42, .9)):
            g = empty('gear', (x, 10.4, z)); ring((0, 0), r, .06, brass, g); ring((0, 0), r * .3, .05, dark, g)
            for k in range(int(r * 30)):
                a = k * math.tau / int(r * 30); box((math.cos(a) * (r + .08), 0, math.sin(a) * (r + .08)), (.1, .09, .1), brass, g, .02, (0, -a, 0))
            for k in range(5):
                a = k * math.tau / 5; box((math.cos(a) * r * .62, 0, math.sin(a) * r * .62), (r * .75, .05, .07), brass, g, .012, (0, -a, 0))
            props.append(('spin', g, speed))
        box((0, 10.27, 1.45), (.95, .1, 1.0), brass, bevel=.07); box((0, 10.19, 1.68), (.56, .05, .085), mat('050302'), bevel=.01)
        for x in (-.4, .4):
            for z in (1.05, 1.88): ball((x, 10.2, z), .035, dark)
        for x in (-.62, .62): cyl((x, 10.3, 0), .07, 3.4, brass)
        stage.area((-1.4, 8.8, 2.8), 14, .8, (1, .72, .35), (0, 10.3, 1.6))
    if 'redwindow' in fx:
        iron = mat('5a1a16', .35, .3, 30); cz = 2.15; R = 1.75
        for r, t in ((R, .13), (R * .8, .05)):
            strand([(r * math.cos(k * math.tau / 32), 10.1, cz + r * math.sin(k * math.tau / 32)) for k in range(33)], t, iron, None)
        for k in range(32):
            a = k * math.tau / 32; box((R * .9 * math.cos(a), 10.1, cz + R * .9 * math.sin(a)), (R * .2, .05, .05), iron, rot=(0, -a, 0))
        me = bpy.data.meshes.new('pane'); me.from_pydata([(R * math.cos(k * math.tau / 32), 0, R * math.sin(k * math.tau / 32)) for k in range(32)], [], [tuple(range(32))])
        me.materials.append(pane((1.0, .22, .2))); cast.link(bpy.data.objects.new('pane', me)).location = (0, 10.34, cz)
        ghost = mat('ffc0c8', emit=1.5); rr = random.Random(4)
        for i in range(6):     # the fading town seen in the glass
            x = -1.2 + i * .48; h = rr.uniform(.45, .8); z = 1.1
            for dx in (-.2, .2): strand([(x + dx, 10.25, z), (x + dx, 10.25, z + h)], .012, ghost, None)
            strand([(x - .25, 10.25, z + h), (x, 10.25, z + h + .28), (x + .25, 10.25, z + h)], .014, ghost, None)
            for dz in (.18, .45): box((x, 10.26, z + dz), (.11, .02, .13), ghost)
        for i in range(7):
            x = -1.1 + i * .36 + rr.uniform(-.06, .06); ball((x, 10.22, .98), .07, ghost); box((x, 10.22, .76), (.13, .03, .28), ghost, bevel=.02)
        stage.area((0, 8.6, 3.2), 110, 1.0, (1, .12, .08), (0, 10, 2))
    if 'wishes' in fx:      # two glowing wishes collide inside the clock
        for n, col in enumerate(('ff5a3a', '7fe8ff')):
            g = empty('wish', (0, 9.9, 1.3)); box((0, 0, 0), (.22, .02, .3), mat(col, emit=8), g); props.append(('collide', g, n))
        props.append(('flash', ball((0, 9.85, 1.3), .001, mat('fff4d0', emit=5)), 0))
    if 'workers' in fx:     # crack in the dam, then planks bolted across it
        pts = [(-.6, 11.0), (.1, 9.6), (-.4, 8.4), (.55, 7.1), (.1, 5.9), (.7, 4.4), (.35, 3.0), (.8, 1.6)]
        for j, m in enumerate((strand([(x, 39.92, z) for x, z in pts], .11, mat('100c10', 1), None),
                               strand([(.55, 39.93, 7.1), (1.6, 39.93, 6.4), (2.1, 39.93, 5.2)], .06, mat('100c10', 1), None),
                               strand([(-.4, 39.93, 8.4), (-1.5, 39.93, 7.8), (-1.9, 39.93, 6.7)], .05, mat('100c10', 1), None))):
            props.append(('patch', m, j))
        for n in range(0 if 'crackonly' in fx else 9): props.append(('plank', box((.1, 39.8, 1.8 + n * 1.05), (1.9, .12, .42), mat('e0a040', .6, emit=.3)), n))
        for x in (-4.2, 3.6):    # scaffold, cones, toolbox
            for dx in (0, 1.2): box((x + dx, 39.3, 2.6), (.09, .09, 5.2), mat('55585f', .4), bevel=0)
            for z in (1.7, 3.4, 5.1): box((x + .6, 39.3, z), (1.5, .7, .08), mat('8a6a44', .8), bevel=0)
        for x in (-2.0, 1.9): box((x, 36.0, .3), (.34, .34, .6), mat('ff5a10', .5), bevel=.02, taper=.15)
        box((1.2, 34.6, .25), (.9, .5, .5), mat('a82a22', .4), bevel=.06)
    cam = stage.camera((0, -8, 3), (0, 5, 2), shot['cam'].get('lens', 45))
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = FPS
    cam.data.clip_end = 400
    C = shot['cam']; aim = empty('aim')
    inserts=ticket_world.insert_tickets(shot) if shot.get('ticket_insert') else []
    for j,g in enumerate(inserts):
        spacing, scale = (.42,.57) if len(inserts)>2 else (.65,.80)
        g.parent=cam;g.location=((j-(len(inserts)-1)/2)*spacing,-.48,-3.0);g.rotation_euler.x=-math.pi/2;g.scale=(scale,)*3
    cam.constraints.new('TRACK_TO').target = aim; cam.constraints[0].track_axis = 'TRACK_NEGATIVE_Z'; cam.constraints[0].up_axis = 'UP_Y'
    if C.get('fstop'):
        cam.data.dof.use_dof = True; cam.data.dof.focus_object = aim; cam.data.dof.aperture_fstop = C['fstop']
    for f in range(1, frames + 1):
        t = (f - 1) / FPS; u = (f - 1) / max(1, frames - 1)
        world_t = t + float(shot.get('world_start', 0))
        if T:T.update(f, world_t, clock_speed=shot.get('clock_speed', 1.0))
        if laid_phone:
            q=ease(u/.4);laid_phone.location.z=1.55-.42*q;laid_phone.rotation_euler.x=-math.pi/2*q;kf(laid_phone,f,'location','rotation_euler')
        for j,door in enumerate(gate):
            door.rotation_euler.z=(-1 if j==0 else 1)*1.48*ease((u-.15)/.65)
            if shot.get('gate_open'):door.rotation_euler.z=(-1 if j==0 else 1)*1.48
            kf(door,f,'rotation_euler')
        for i, (c, a) in enumerate(people):
            pose(c, a, f, world_t, u, i)
            if a.get('_coat'):
                coat=a['_coat'];q=ease((u-.30)/.45);coat.location.x=1.2*q;coat.location.z=1.58-.85*q;coat.rotation_euler.y=1.1*q;coat.hide_render=q>.98;kf(coat,f,'location','rotation_euler','hide_render')
            if a.get('footprint') and a.get('act') in ('walk','run'):
                stride=.54 if a['act']=='walk' else .70
                d=math.dist(a['at'],c.root.location)/c.root.scale.x
                step=int((d+1e-7)/stride)
                if step!=last_contacts.get(i):
                    last_contacts[i]=step
                    prints.append(footprints.contact(c,step%2,f,a['footprint']))
        if key_transfer:
            def grip(role,idx):
                c=next(c for c,a in people if a.get('handoff')==role)
                return (c.root.matrix_basis @ c.body.matrix_basis @ c.shoulders[idx].matrix_basis @ c.elbows[idx].matrix_basis) @ Vector((0,-.09,-.49))
            source=grip('give',0);dest=grip('receive',1)
            transfer=ease((u-.43)/.10)
            key_transfer.location=source.lerp(dest,transfer)
            key_transfer.rotation_euler.y=.15-.30*transfer
            kf(key_transfer,f,'location','rotation_euler')
        if shot.get('track'):
            target=next(c for c,a in people if a['who']==shot['track'])
            pos=target.root.location
            cam.location=tuple(pos[j]+C['from'][j] for j in range(3))
            aim.location=tuple(pos[j]+C['look'][j] for j in range(3))
        else:
            cam.location = lerp(C['from'], C.get('to', C['from']), ease(u))
            aim.location = lerp(C['look'], C.get('look_to', C['look']), ease(u))
        kf(cam, f, 'location'); kf(aim, f, 'location')
        for c, held, free, a in drops:
            release = .68
            chain = c.root.matrix_basis @ c.body.matrix_basis @ c.shoulders[1].matrix_basis @ c.elbows[1].matrix_basis
            hand = chain @ held.location
            if u <= release or "release_point" not in a:
                a["release_point"] = tuple(hand)
            k = ease((u-release)/.25)
            free.location = lerp(a["release_point"], (0, 10.65, 1.75), k)
            free.rotation_euler.y = k * 1.3
            free.hide_render = u < release or k >= 1
            kf(free, f, 'location', 'rotation_euler', 'hide_render')
            for child in held.children:
                child.hide_render = u >= release
                kf(child, f, 'hide_render')
        for opacity in fade:
            opacity.default_value = ease((u - .12) / .73)
            opacity.keyframe_insert(data_path='default_value', frame=f)
        if falling:
            # The cord follows the actual rigged hand through the trip and pull.
            chain = falling.root.matrix_basis @ falling.body.matrix_basis @ falling.shoulders[1].matrix_basis @ falling.elbows[1].matrix_basis
            hand = chain @ Vector((0, -.055, -.49))
            rope_end.co = rope_rest.lerp(hand, ease((u - .22) / .33))
            rope_end.keyframe_insert(data_path='co', frame=f)
        if 'bell' in fx: T.bell.rotation_euler.y = .5 * math.sin(t * 9) * ease((u - .5) * 4); kf(T.bell, f, 'rotation_euler')
        if 'unveil' in fx:
            k = ease((u - .15) / .55); T.cover.location.z = -0 + 5.0 * k; T.cover.location.x = 4.6 + 3.5 * k; T.cover.rotation_euler.y = 1.1 * k
            kf(T.cover, f, 'location', 'rotation_euler')
        for kind, o, n in props:
            if kind == 'dissolve':
                s = 1 - ease((u - .45 - n * .12) / .4); o.scale = (max(.001, s),) * 3; o.rotation_euler.z = t * 3 * (1 - s); kf(o, f, 'scale', 'rotation_euler')
            elif kind == 'spark':
                x, y, z, ph, side = n; k = max(0, min(1, (u - .3 - side * .12 - ph * .2) / .45))
                size = max(.001, .028 * math.sin(math.pi * k)); o.scale = (size,) * 3; o.location = (x * (1 + .4 * k), y, z + 1.1 * k); kf(o, f, 'scale', 'location')
            elif kind == 'spin':
                o.rotation_euler.y = t * n; kf(o, f, 'rotation_euler')
            elif kind == 'collide':
                k = ease(u / .55); side = -1 if n == 0 else 1
                o.location = (side * .9 * (1 - k), 9.9, 1.3 + .25 * math.sin(k * math.pi)); o.rotation_euler.y = side * k * 6
                o.hide_render = u > .62; kf(o, f, 'location', 'rotation_euler'); 
                for ch in o.children: ch.hide_render = u > .62; kf(ch, f, 'hide_render')
            elif kind == 'flash':
                s = .001 if u < .55 else max(.001, math.sin(min(1, (u - .55) / .4) * math.pi) * .23); o.scale = (s, s, s); kf(o, f, 'scale')
            elif kind == 'patch':
                o.hide_render = u > .9; kf(o, f, 'hide_render')
            elif kind == 'plank':
                o.hide_render = u < .45 + n * .05; kf(o, f, 'hide_render')
    return {'town': T, 'people': people, 'fade': fade, 'drops': drops, 'camera': cam, 'footprints': prints, 'key_transfer':key_transfer}

def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    story = json.load(open(args[0])); durs = json.load(open(args[1])); out = os.path.abspath(args[2]); os.makedirs(out, exist_ok=True)
    require_free_space(out)
    W, H, S = int(os.environ.get('OWIW_W', 540)), int(os.environ.get('OWIW_H', 960)), int(os.environ.get('OWIW_SAMPLES', 12))
    only = os.environ.get('OWIW_SHOTS'); only = only and [int(x) for x in only.split(',')]
    if len(story['shots']) != len(durs): raise ValueError('Shot and duration counts do not match')
    for i, (shot, secs) in enumerate(zip(story['shots'], durs)):
        if only and i not in only: continue
        frames = max(1, round(secs * FPS))
        variants = [('', None), ('_b', 'flood')] if shot.get('split') else [('', None)]
        for suffix, v in variants:
            build(shot, frames, v); stage.render_settings(W, H, S); sc = bpy.context.scene
            want = [f for f in range(1, frames + 1) if not valid_png(f'{out}/s{i:02d}{suffix}_{f:04d}.png', W, H)]
            if '--stills' in args: want = [max(1, int(frames * shot.get('still', .7)))]
            if '--preview-frames' in args:
                limit=int(args[args.index('--preview-frames')+1])
                if not 1 <= limit <= frames: raise ValueError('invalid preview frame limit')
                want=[f for f in want if f <= limit]
            if '--stills' not in args and '--preview-frames' not in args:
                print('OWIW_FRAME_COUNT '+str(frames-len(want)),flush=True)
            for f in want:
                require_free_space(out)
                sc.frame_set(f); name = f'{out}/s{i:02d}{suffix}_{f:04d}.png'
                sc.render.filepath = name + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, name)
                if '--stills' not in args and '--preview-frames' not in args: print('OWIW_FRAME_COUNT 1',flush=True)
        label = 'PREVIEW FRAMES DONE' if '--preview-frames' in args else ('STILL DONE' if '--stills' in args else 'SHOT DONE')
        print(label, i, flush=True)

if __name__ == '__main__': main()
