"""Scene-based Blender director. Usage: blender -b --python episode.py -- story.json timing.json frames [--stills] [--resume]."""
import bpy, sys, os, json, math, subprocess, tempfile, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast, stage, sets, acting, newyear
from cast import box, mat, empty
from mathutils import Vector

FPS=int(os.environ.get('OWIW_FPS','24'))
DEFAULT_BLOCKING = {
    'street': {'niko':(0,0,0,0)},
    'shop': {'niko':(-.66,-.10,0,.60),'null':(.67,.85,0,-.58)},
    'home': {'niko':(-.62,0,0,.38),'grandpa':(.66,.35,0,-.38)},
}
CAMERAS={
 'wide':((0,-8.2,2.7),(0,.3,1.6),48),
 'medium':((-.38,-6.5,2.25),(0,.2,1.7),52),
 'establish':((3,-11,6),(0,3,1.2),38),
 'low':((0,-5,.65),(0,.3,2.1),42),
 'tracking':((1.5,-7.2,2.2),(0,0,1.45),55),
 'over_shoulder':((-.95,-3.6,2.35),(.45,.6,1.85),45),
}
def phone(parent=None):
    g=empty('phone',(0,0,0),parent)
    box((0,0,0),(.22,.05,.38),mat('15161b',.2),g,.025)
    box((0,-.029,0),(.18,.008,.32),mat('6fe0ff',emit=2.5),g,.004)
    return g

def block(shot,name,i):
    p=shot.get('blocking',{}).get(name,DEFAULT_BLOCKING.get(shot['set'],{}).get(name,(-.65+i*1.3,0,0,0)))
    return p[:3],p[3]

def build(shot,frames,offset=0):
    if shot.get('action') in newyear.ACTIONS: return newyear.build(shot,frames,FPS,offset)
    stage.reset(); update=sets.SETS[shot['set']]()
    names=list(shot['cast']); people={}
    for i,n in enumerate(names):
        loc,facing=block(shot,n,i)
        c=cast.Character(n,loc,facing); c.expression(shot['cast'][n]); people[n]=c
    if shot['set']=='shop':
        sets.counter()
        stage.area((1.3,-1.7,3.0),440,.8,(.72,.86,1),(.66,.85,2.0)).name='rim_shop_front'
    extras=[]
    if shot['set']=='street':
        for spec in shot.get('residents',[]):
            n=spec['character']
            if n in people: continue
            c=cast.Character(n,(spec['x'],spec['start_y'],0),0 if spec['end_y']<spec['start_y'] else math.pi)
            c.expression('neutral'); extras.append((c,spec))
    lead=people[names[0]]; other=people.get('null') or people.get('grandpa')
    action=shot.get('action','stand')
    prop=shot.get('prop')
    held=phone() if prop=='phone' else None
    jar=None
    if shot['set']=='shop' and (action=='trade' or prop=='clock'):
        import random
        jar,wisp=sets.jar((.34,-.03,1.085),'4fe3f0',random.Random(31))
    # Reuse the same world coordinates for the same set; only framing changes.
    kind=shot.get('camera','medium')
    if kind=='close':
        x,y,_=lead.root.location
        pos,tgt,lens=(x+.45,y-4.1,2.35),(x,y,2.08*lead.root.scale.x),68
    elif kind=='detail':
        pos,tgt,lens=(.1,-3.45,2.1),(.20,.18,1.40),64
    else: pos,tgt,lens=CAMERAS.get(kind,CAMERAS['medium'])
    cam=stage.camera(pos,tgt,lens)
    sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,frames; sc.render.fps=FPS
    if shot.get('depth_of_field',False):
        cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(pos)-Vector(tgt)).length
        cam.data.dof.aperture_fstop=5.6
    duration=frames/FPS
    for f in range(1,frames+1):
        t=(f-1)/FPS; u=t/max(duration-1/FPS,.001)
        update(f,offset+t)
        for c,spec in extras:
            # Fixed path per street shot. Walk towards camera without repeating identical poses.
            if spec['end_y']<spec['start_y']:
                acting.gait(c,t,duration,spec['start_y'],spec['end_y'])
                acting.key(c.root,f,'location','rotation_euler'); acting.key(c.body,f,'location')
                for j in c.hips+c.knees+c.ankles+c.shoulders+c.elbows: acting.key(j,f,'rotation_euler')
        if jar:
            wisp.rotation_euler.z=(offset+t)*2.2; acting.key(wisp,f,'rotation_euler')
        for n,c in people.items():
            emotion=shot['cast'][n]
            for beat in shot.get('reactions',[]):
                if beat['character']==n and u>=beat['at']: emotion=beat['expression']
            c.expression(emotion,f)
            # Gaze follows partner or object, not a repetitive head wobble.
            if other is not None and c is not other:
                target=other.root.location+Vector((0,0,2.2))
            elif other is not None:
                target=lead.root.location+Vector((0,0,2.2))
            else: target=c.root.location+Vector((0,-3,2.2))
            acting.gaze(c,target,.60 if len(people)>1 else .15)
            phase=(t+sum(map(ord,n))*.037)%3.1
            blink=.12 if phase<.085 else (1.35 if emotion in ('surprised','scared') and n!='null' else 1)
            for eye in c.eyes:
                eye.scale.z=blink; acting.key(eye,f,'scale')
            acting.key(c.head,f,'rotation_euler')
        if action in ('walk','run'):
            acting.gait(lead,t,duration,shot.get('path',[1.8,-1.2])[0],shot.get('path',[1.8,-1.2])[1],action=='run')
            acting.key(lead.root,f,'location','rotation_euler'); acting.key(lead.body,f,'location')
            for joint in lead.hips+lead.knees+lead.ankles+lead.shoulders+lead.elbows: acting.key(joint,f,'rotation_euler')
        elif action in ('trade','hold','show') and other is not None:
            # Stage a visible, timed handover. Merchant presents, Niko receives.
            merchant=other
            reach=acting.pulse(u,.06,.31,.74,.98)
            take=acting.ramp(u,.13,.48)
            gift=Vector((.18,.12,1.53))
            for c,i,w in ((merchant,0,reach if action=='trade' else 0),(lead,1,take)):
                bpy.context.view_layer.update()
                rest=c.root.matrix_world @ Vector(((-1 if i==0 else 1)*.47,-.08,.98))
                target=rest.lerp(gift,w)
                acting.arm(c,i,target)
                acting.key(c.shoulders[i],f,'rotation_quaternion'); acting.key(c.elbows[i],f,'rotation_quaternion')
            bpy.context.view_layer.update()
            if held:
                if shot['set']=='shop': loc=acting.hand(merchant,0).lerp(acting.hand(lead,1),acting.ramp(u,.47,.58))
                else: loc=acting.hand(lead,1)
                held.location=loc+Vector((0,-.015,.06)); acting.key(held,f,'location')
            if jar:
                acting.gaze(lead,jar.location+Vector((0,0,.22)),.8)
                acting.key(lead.head,f,'rotation_euler')
        elif held:
            # Preserve the approved drop and reaction. Start with phone attached to actual hand.
            lead.shoulders[1].rotation_euler.x=-.45; lead.elbows[1].rotation_euler.x=-1.25
            acting.key(lead.shoulders[1],f,'rotation_euler'); acting.key(lead.elbows[1],f,'rotation_euler')
            bpy.context.view_layer.update()
            initial=acting.hand(lead,1)+Vector((0,-.04,.05))
            q=max(0,t-.5) if action=='drop' else 0
            held.location=initial+Vector((0,0,-min(initial.z-.07,4.9*q*q)))
            held.rotation_euler=(min(1.45,q*5),0,min(.6,q))
            acting.key(held,f,'location','rotation_euler')
            if action=='drop':
                lead.head.rotation_euler.x=.22*min(1,u*3); lead.head.rotation_euler.z+=.035*math.sin(t*22)*min(1,u*3)
                acting.key(lead.head,f,'rotation_euler')
        # Only camera moves requested by the shot are applied.
        motion=shot.get('camera_move','dolly' if kind=='close' else 'locked')
        cp=Vector(pos); focus=Vector(tgt)
        if motion=='dolly': cp=cp.lerp(focus,.12*acting.ease(u))
        elif motion=='track':
            dy=lead.root.location.y; cp.y+=dy; focus.y+=dy
        elif motion=='slide': cp.x+=.75*(acting.ease(u)-.5)
        cam.location=cp; cam.rotation_euler=(focus-cp).to_track_quat('-Z','Y').to_euler()
        acting.key(cam,f,'location','rotation_euler')
    # per-frame keys use linear interpolation, avoiding overshoot/flicker
    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action,'fcurves',[]):
                for pt in fc.keyframe_points:
                    if fc.data_path!='hide_render': pt.interpolation='LINEAR'
    return sc

def render_one(shot,frames,offset,path,stills,resume):
    sc=build(shot,frames,offset)
    stage.render_settings(int(os.environ.get('OWIW_W',540)),int(os.environ.get('OWIW_H',960)),int(os.environ.get('OWIW_SAMPLES',16)))
    sc.render.use_overwrite=not resume
    if stills:
        sc.frame_set(max(1,int(frames*.65)));sc.render.filepath=path;bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath=path;bpy.ops.render.render(animation=True)

def render_comparison(shot,frames,offset,out,i,stills,resume):
    """Actual split screen: render an identical camera in normal and flooded timelines."""
    final=pathlib.Path(out)
    if resume and not stills and all((final/f's{i:02d}_{k:04d}.png').exists() for k in range(1,frames+1)):return
    with tempfile.TemporaryDirectory(prefix='owiw-alternate-') as td:
        p=pathlib.Path(td)
        a=dict(shot,action='alternate_safe')
        for label,story in (('safe',a),('flood',shot)):
            render_one(story,frames,offset,str(p/(label+'.png' if stills else label+'_')),stills,False)
        overlay='[0:v]crop=iw/2:ih:iw/4:0[l];[1:v]crop=iw/2:ih:iw/4:0[r];[l][r]hstack=inputs=2'
        cmd=['ffmpeg','-v','error','-y']
        if stills:
            cmd+=['-i',str(p/'safe.png'),'-i',str(p/'flood.png'),'-filter_complex',overlay,'-frames:v','1',str(final/f'still{i:02d}.png')]
        else:
            for label in ('safe','flood'):cmd+=['-framerate',str(FPS),'-start_number','1','-i',str(p/(label+'_%04d.png'))]
            cmd+=['-filter_complex',overlay,'-frames:v',str(frames),'-start_number','1',str(final/f's{i:02d}_%04d.png')]
        subprocess.run(cmd,check=True)

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    story=json.load(open(args[0]));timing=json.load(open(args[1]));out=os.path.abspath(args[2]);os.makedirs(out,exist_ok=True)
    if len(story['shots'])!=len(timing):raise ValueError('shot count differs from timing')
    offset=0.
    for i,(shot,secs) in enumerate(zip(story['shots'],timing)):
        frames=round(secs*FPS);stills='--stills' in args;resume='--resume' in args
        if shot.get('action')=='alternate_flood':
            render_comparison(shot,frames,offset,out,i,stills,resume)
        else:
            render_one(shot,frames,offset,f'{out}/still{i:02d}.png' if stills else f'{out}/s{i:02d}_',stills,resume)
        offset+=secs
        print('SHOT DONE',i,flush=True)

if __name__=='__main__':main()
