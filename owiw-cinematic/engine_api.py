"""OWIW v1 local engine service. Approved episode and constrained new scene programs are supported.
No paid backend, no unbounded prompt compiler, no placeholder video. One worker at a time.
"""
from __future__ import annotations
import argparse,copy,datetime,fcntl,hashlib,http.server,json,os,re,shutil,signal,subprocess,sys,threading,uuid
from pathlib import Path
from urllib.parse import urlsplit
from scene_compiler import compile_script,CATALOG,EXAMPLE
from pipeline_utils import require_free_space, configure_local_onnx

ROOT=Path(__file__).resolve().parent
PRESETS=dict(character='niko',town='owiw-town',visual_style='owiw-cinematic',narrator='niko-approved')
STAGES=('script','scenes','narration','animation','editing','export')
ID=re.compile(r'[A-Za-z0-9_-]{1,80}')
TITLE='THE TOWN THAT CHOOSES WHO ENTERS 2027'
FILES=[ROOT/'stories'/f'town_chooses_2027_part{i}.json' for i in (1,2)]
LEGACY_FILES=[ROOT/'stories'/f'erases_part{i}.json' for i in (1,2)]
LIMIT=512*1024

def canonical(files=None,title=None):
    files=FILES if files is None else files
    title=TITLE if title is None else title
    return title+'\n\n'+'\n\n'.join(f'PART {i}\n'+'\n'.join(s['say'] for s in json.loads(p.read_text())['shots'] if s['say']) for i,p in enumerate(files,1))
def normalize(s):return re.sub(r'\s+',' ',s.strip()).casefold()
def preflight():
    try:
        from make import MODEL_SHA256, sha256_file
        import onnxruntime
        configure_local_onnx(onnxruntime)
        import numpy,soundfile,PIL,kokoro_onnx
        root=Path(os.environ.get('OWIW_MODEL_DIR',ROOT/'models'))
        for name,digest in MODEL_SHA256.items():
            if sha256_file(root/name)!=digest:raise ValueError('Approved narration model checksum mismatch')
        if not all(shutil.which(x) for x in ('ffmpeg','ffprobe')):raise ValueError('FFmpeg/ffprobe unavailable')
        if not shutil.which(os.environ.get('OWIW_BLENDER','blender')):raise ValueError('Set OWIW_BLENDER to a local Blender executable')
        if not all(p.is_file() for p in FILES):raise ValueError('Approved story data unavailable')
        return None
    except (OSError,ImportError,ValueError) as e:return str(e)

def plan(payload):
    if not isinstance(payload,dict) or not isinstance(payload.get('request_id'),str) or not ID.fullmatch(payload['request_id']):raise ValueError('Invalid request_id')
    script=payload.get('script')
    if not isinstance(script,str) or not 1<=len(script)<=80000:raise ValueError('Invalid script')
    mode=payload.get('episode_mode')
    if mode not in ('single','two_part') or payload.get('presets')!=PRESETS:raise ValueError('Use supported episode format and locked approved presets.')
    settings=payload.get('settings',{})
    if not isinstance(settings,dict) or set(settings)!={'duration_seconds','aspect_ratio','narration_speed','narration_delivery'}:raise ValueError('Invalid settings')
    if settings['aspect_ratio']!='9:16' or settings['narration_speed']!=1.0 or settings['narration_delivery']!='storytelling':raise ValueError('Use 9:16, original pace and storytelling delivery.')
    duration=settings['duration_seconds']
    if normalize(script)==normalize(canonical()):
        if mode!='two_part' or duration!=60:raise ValueError('Approved episode requires two parts and the 60-second target.')
        return [json.loads(p.read_text()) for p in FILES]
    if all(p.is_file() for p in LEGACY_FILES) and normalize(script)==normalize(canonical(LEGACY_FILES,'The Town That Erases Its Past')):
        if mode!='two_part' or duration!=60:raise ValueError('Approved episode requires two parts and the 60-second target.')
        return [json.loads(p.read_text()) for p in LEGACY_FILES]
    return compile_script(script,mode,duration)

def validate(payload):
    plan(payload)
    return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()

def atomic(path,value):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2));os.replace(tmp,path)

def metadata(path,part):
    from export_video import verify_mp4
    from combine import probe
    s=next(s for s in probe(path) if s['codec_type']=='video')
    n,d=map(int,s['avg_frame_rate'].split('/'))
    if n%d:raise ValueError('Non-integer frame rate')
    verify_mp4(path,s['width'],s['height'],n//d,int(s['nb_frames']))
    return dict(id=part,part=part,status='ready',width=s['width'],height=s['height'],duration_seconds=float(s['duration']))

class Engine:
    def __init__(self,root,*,check=preflight):
        self.root=Path(root).resolve();self.root.mkdir(parents=True,exist_ok=True)
        self.lock=threading.RLock();self.process=None;self.worker=None;self.stopping=False
        self.lease=(self.root/'.lock').open('a+')
        fcntl.flock(self.lease,fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.error=check();self.jobs={}
        for path in self.root.glob('*/job.json'):
            j=json.loads(path.read_text())
            if j['state'] in ('running','queued'):
                j.update(state='failed',error='Engine stopped before completion. Resume uses validated frame checkpoints.',retryable=True,resumable=True)
                for stage in j['stages']:
                    if stage['state']=='running':stage['state']='failed'
                atomic(path,j)
            self.jobs[j['id']]=j
    def capabilities(self):
        return dict(api_version=1,ready=self.error is None,preset_ids=list(PRESETS.values()),features=dict(generate=self.error is None,episode_modes=['single','two_part'],aspect_ratios=['9:16'],narration_speed=False,narration_delivery=False,script_mode='supported_beats_v1',duration_seconds=[10,30,60,90,120],visual_catalog=list(CATALOG),render_profile={'width':int(os.environ.get('OWIW_W','1080')),'height':int(os.environ.get('OWIW_H','1920')),'fps':int(os.environ.get('OWIW_FPS','30'))}),approved_script=canonical(),example_script=EXAMPLE,message=self.error or 'Approved episode or supported Narration/Visual beats. General prompts are not yet supported. Actual length follows narration; rendering can take hours.')
    def public(self,j):return copy.deepcopy({k:v for k,v in j.items() if k not in ('request_id','fingerprint','recoveries')})
    def get(self,id):
        with self.lock:return self.public(self.jobs[id])
    def list(self):
        with self.lock:return [self.public(j) for j in reversed(list(self.jobs.values()))]
    def save(self,j):atomic(self.root/j['id']/'job.json',j)
    def busy(self):return any(j['state'] in ('running','queued') for j in self.jobs.values())
    def submit(self,payload):
        programs=plan(payload);fingerprint=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
        with self.lock:
            for j in self.jobs.values():
                if j['request_id']==payload['request_id']:
                    if j['fingerprint']!=fingerprint:raise ValueError('Request ID already used for different input')
                    return self.public(j)
            if self.error:raise RuntimeError(self.error)
            if self.busy() or self.stopping:raise RuntimeError('A generation job is already active or engine is stopping')
            id=uuid.uuid4().hex;folder=self.root/id;folder.mkdir()
            for i,program in enumerate(programs,1):atomic(folder/f'erases_part{i}.json',program)
            j=dict(id=id,title=programs[0]['title'],episode_mode=payload['episode_mode'],part_count=len(programs),created_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),state='queued',stages=[dict(id=s,state='pending') for s in STAGES],outputs=[],message='Queued for local rendering',retryable=False,resumable=False,request_id=payload['request_id'],fingerprint=fingerprint,recoveries=[])
            self.jobs[id]=j;self.save(j);self.start(j);return self.public(j)
    def recover(self,id,action,rid):
        if not isinstance(rid,str) or not ID.fullmatch(rid):raise ValueError('Invalid request ID')
        with self.lock:
            j=self.jobs[id]
            if rid in j['recoveries']:return self.public(j)
            if self.error or self.busy() or self.stopping:raise RuntimeError('Engine unavailable or busy')
            if j['state']!='failed' or not j['resumable']:raise RuntimeError('Job cannot be recovered')
            if action=='retry':
                shutil.rmtree(self.root/id/'work',ignore_errors=True)
                j['outputs']=[]
            j.update(state='queued',error='',message='Resuming checked frames' if action=='resume' else 'Retrying from clean output directory',retryable=False,resumable=False,stages=[dict(id=s,state='pending') for s in STAGES])
            j['recoveries'].append(rid);self.save(j);self.start(j);return self.public(j)
    def start(self,j):
        self.worker=threading.Thread(target=self.run,args=(j,),daemon=True);self.worker.start()
    def stage(self,j,id,state,**values):
        with self.lock:
            next(s for s in j['stages'] if s['id']==id).update(state=state,**values);self.save(j)
    def update(self,j,**values):
        with self.lock:j.update(**values);self.save(j)
    def execute(self,j,cmd,env,log,part):
        stage=None;count=total=0;parts=j.get('part_count',2)
        with self.lock:
            if self.stopping:raise RuntimeError('Engine stopped')
            self.process=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1,start_new_session=True)
            proc=self.process
        try:
            for line in proc.stdout:
                log.write(line);log.flush()
                if line.startswith('NARRATION '):
                    m=re.match(r'NARRATION (\d+)/(\d+)',line)
                    if m:self.stage(j,'narration','running',completed=int(m[1]),total=int(m[2]),unit='lines',message=f'Part {part} of {parts}')
                elif line.startswith('OWIW_EVENT '):
                    event=json.loads(line[11:]);stage=event['stage'];count=event['completed'];total=event['total']
                    self.stage(j,stage,'completed' if part==parts and count==total else 'running',completed=count,total=total,unit='lines' if stage=='narration' else 'frames',message=f'Part {part} of {parts}')
                    if stage=='editing':self.stage(j,'animation','completed' if part==parts else 'running',message=f'Part {part} rendered')
                elif line.startswith(('OWIW_FRAME_COUNT ','OWIW_EDIT_COUNT ')):
                    count+=int(line.split()[1]);self.stage(j,stage,'running',completed=min(count,total),total=total,unit='frames',message=f'Part {part} of {parts}')
            if proc.wait():raise RuntimeError(f'Part {part} build failed. See local worker.log; resume preserves validated frames.')
        finally:
            with self.lock:self.process=None
    def run(self,j):
        folder=self.root/j['id'];work=folder/'work';work.mkdir(exist_ok=True);parts=j.get('part_count',2)
        env=dict(os.environ,OWIW_WORK_ROOT=str(work))
        for key,value in {'OWIW_W':'1080','OWIW_H':'1920','OWIW_FPS':'30','OWIW_SAMPLES':'128',
                          'OWIW_NIKO_AVATAR':'block-v2','OWIW_CINEMATIC_GLOW':'1'}.items():
            env.setdefault(key,value)
        env['OWIW_EXPORT_W']=env['OWIW_W'];env['OWIW_EXPORT_H']=env['OWIW_H']
        # Explicitly remove developer-only selection flags; never publish a partial shot as an episode.
        env.pop('OWIW_SHOTS',None)
        try:
            require_free_space(work)
            self.update(j,state='running',message='Validating approved script and saved scene programs')
            self.stage(j,'script','completed');self.stage(j,'scenes','completed')
            with (folder/'worker.log').open('a') as log:
                for i in range(1,parts+1):
                    p=folder/f'erases_part{i}.json'
                    part_id='single' if parts==1 else f'part{i}'
                    # Resume already completed, verified parts without rerendering.
                    if any(x['id']==part_id and x['status']=='ready' for x in j['outputs']):
                        try:
                            metadata(work/f'erases_part{i}.mp4',part_id)
                        except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, KeyError, StopIteration):
                            with self.lock:
                                j['outputs']=[x for x in j['outputs'] if x['id']!=part_id]
                                self.save(j)
                        else:
                            continue
                    require_free_space(work)
                    self.update(j,message=f'Producing part {i} of {parts}. Render time depends on hardware.')
                    self.stage(j,'narration','running',message=f'Part {i} of {parts}')
                    self.execute(j,[sys.executable,str(ROOT/'build.py'),str(p)],env,log,i)
                    out=metadata(work/f'erases_part{i}.mp4','single' if parts==1 else f'part{i}')
                    with self.lock:j['outputs']=[x for x in j['outputs'] if x['id']!=out['id']]+[out];self.save(j)
                for stage in ('narration','animation','editing'):self.stage(j,stage,'completed')
                if parts==2:
                    self.stage(j,'export','running',message='Combining and validating both MP4s')
                    self.execute(j,[sys.executable,str(ROOT/'combine.py'),str(work/'erases_part1.mp4'),str(work/'erases_part2.mp4'),str(work/'erases_combined.mp4')],env,log,2)
                    out=metadata(work/'erases_combined.mp4','combined')
                    with self.lock:j['outputs']=[x for x in j['outputs'] if x['id']!='combined']+[out];self.save(j)
                self.stage(j,'export','completed',message='Verified exported MP4')
                self.update(j,state='completed',progress_percent=100,message='All requested videos verified.')
        except Exception as e:
            with self.lock:
                for s in j['stages']:
                    if s['state']=='running':s['state']='failed'
                self.update(j,state='failed',error=str(e),retryable=True,resumable=True)
    def close(self):
        with self.lock:
            self.stopping=True
            if self.process and self.process.poll() is None:os.killpg(self.process.pid,signal.SIGTERM)
        if self.worker:self.worker.join()
        self.lease.close()

class Handler(http.server.BaseHTTPRequestHandler):
    @property
    def engine(self):return self.server.engine
    def allowed(self):
        port=self.server.server_port
        return self.headers.get('Host') in (f'127.0.0.1:{port}',f'localhost:{port}') and self.headers.get('Origin') in (None,f'http://127.0.0.1:{port}',f'http://localhost:{port}')
    def send_json(self,obj,code=200):
        raw=json.dumps(obj).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
    def media(self,id,part):
        j=self.engine.get(id)
        if not any(o['id']==part and o['status']=='ready' for o in j['outputs']):raise KeyError(part)
        names={'single':'erases_part1.mp4','part1':'erases_part1.mp4','part2':'erases_part2.mp4','combined':'erases_combined.mp4'}
        p=self.engine.root/id/'work'/names[part]
        with p.open('rb') as f:
            size=p.stat().st_size;start,end=0,size-1
            if r:=self.headers.get('Range'):
                m=re.fullmatch(r'bytes=(\d*)-(\d*)',r)
                if not m or not any(m.groups()):return self.send_json({'error':'Invalid range'},416)
                a,b=m.groups()
                if a:start=int(a);end=min(end,int(b)) if b else end
                else:start=max(0,size-int(b))
                if not 0<=start<=end<size:
                    self.send_response(416);self.send_header('Content-Range',f'bytes */{size}');self.send_header('Content-Length','0');self.end_headers();return
            self.send_response(206 if r else 200);self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(end-start+1))
            if r:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
            self.end_headers();f.seek(start);remaining=end-start+1
            while remaining:
                b=f.read(min(65536,remaining))
                if not b:break
                self.wfile.write(b);remaining-=len(b)
    def do_GET(self):
        if not self.allowed():return self.send_json({'error':'Loopback only'},403)
        path=urlsplit(self.path).path
        try:
            if path=='/api/v1/capabilities':return self.send_json(self.engine.capabilities())
            if path=='/api/v1/jobs':return self.send_json({'jobs':self.engine.list()})
            if m:=re.fullmatch(r'/api/v1/jobs/([A-Za-z0-9_-]{1,80})(?:/outputs/([A-Za-z0-9_-]{1,80}))?',path):
                return self.media(*m.groups()) if m[2] else self.send_json(self.engine.get(m[1]))
            return self.send_json({'error':'Not found'},404)
        except (KeyError,FileNotFoundError):return self.send_json({'error':'Not found'},404)
        except (BrokenPipeError,ConnectionResetError):pass
    def do_POST(self):
        if not self.allowed():return self.send_json({'error':'Loopback only'},403)
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=LIMIT:raise ValueError('Invalid request size')
            p=json.loads(self.rfile.read(n));path=urlsplit(self.path).path
            if path=='/api/v1/jobs':return self.send_json(self.engine.submit(p),202)
            if m:=re.fullmatch(r'/api/v1/jobs/([A-Za-z0-9_-]{1,80})/(retry|resume)',path):return self.send_json(self.engine.recover(*m.groups(),p.get('request_id')),202)
            return self.send_json({'error':'Not found'},404)
        except (ValueError,TypeError,AttributeError) as e:return self.send_json({'error':str(e)},400)
        except KeyError:return self.send_json({'error':'Not found'},404)
        except RuntimeError as e:return self.send_json({'error':str(e)},409)

def server(engine,port=8766):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),Handler);s.engine=engine;return s

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=int,default=8766);p.add_argument('--jobs',type=Path,default=ROOT/'work'/'jobs');a=p.parse_args()
    engine=Engine(a.jobs);s=server(engine,a.port)
    def stop(*_):raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stop)
    print(f'OWIW engine http://127.0.0.1:{s.server_port}: {engine.capabilities()["message"]}',flush=True)
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close();engine.close()
