"""Local-only OWIW Studio: one real render job at a time, with approval-locked audio."""
import base64,http.server,json,os,pathlib,signal,subprocess,sys,threading,uuid,urllib.request,shutil
from production import validate,validate_structure
ROOT=pathlib.Path(__file__).resolve().parent
JOBS=ROOT/'work'/'jobs'
LOCK=threading.RLock()
JOBS_STATE={}
HOST='127.0.0.1';PORT=int(os.environ.get('OWIW_PORT','8766'))
MAX_REQUEST=25*1024*1024
def tail(p,limit=4000):
    if not p.exists():return ''
    with p.open('rb') as f:
        f.seek(max(0,p.stat().st_size-limit));return f.read().decode(errors='replace')
def status(item):
    proc=item['process'];rc=proc.poll()
    state='running' if rc is None else ('cancelled' if item.get('cancelled') else ('complete' if rc==0 and item['out'].is_file() else 'failed'))
    frames=len(list((item['dir']/'frames').glob('s*_*.png')))
    return {'id':item['id'],'state':state,'frames':frames,'expected_frames':item['expected_frames'],'log':tail(item['dir']/'render.log'),'video':f"/api/video/{item['id']}" if state=='complete' else None}
def start_job(payload):
    story=payload['story'];timing=payload['timing'];fps=int(payload.get('fps',24));quality=payload.get('quality','draft')
    if fps not in (12,24) or quality not in ('draft','preview','final'):raise ValueError('Invalid render settings')
    if not shutil.which('blender') or not shutil.which('ffmpeg'):raise ValueError('Blender and FFmpeg must be on PATH')
    with LOCK:
        if any(x['process'].poll() is None for x in JOBS_STATE.values()):raise ValueError('One render is already running')
        id=uuid.uuid4().hex;directory=JOBS/id;directory.mkdir(parents=True,exist_ok=False)
        try:
            if payload.get('sample_audio'):
                ref=json.loads((ROOT/'stories/wasted_hours.json').read_text())
                if [x['say'] for x in story['shots']] != [x['say'] for x in ref['shots']]:raise ValueError('Sample narration does not match this story. Upload the approved narrator WAV for the new story.')
                wav=ROOT/'assets/narration/wasted_hours.wav'
                if not wav.exists():raise ValueError('Import the approved narration asset first')
            else:
                if not payload.get('audio_b64'):raise ValueError('Approved narration WAV required; no substitute voice will be used')
                wav=directory/'niko.wav';wav.write_bytes(base64.b64decode(payload['audio_b64'],validate=True))
            report=validate(story,timing,wav,fps)
            (directory/'story.json').write_text(json.dumps(story,ensure_ascii=False))
            (directory/'timing.json').write_text(json.dumps(timing))
            out=directory/'episode.mp4'
            cmd=[sys.executable,str(ROOT/'production.py'),'render',str(directory/'story.json'),'--timing',str(directory/'timing.json'),'--audio',str(wav),'--fps',str(fps),'--quality',quality,'--frames',str(directory/'frames'),'--output',str(out)]
            with (directory/'render.log').open('wb') as log:proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,start_new_session=True)
            item={'id':id,'dir':directory,'process':proc,'out':out,'expected_frames':report['native_frames']}
            JOBS_STATE[id]=item;return status(item)
        except Exception:
            shutil.rmtree(directory,ignore_errors=True);raise
def plan(prompt):
    if not isinstance(prompt,str) or not 1<=len(prompt)<=8000:raise ValueError('Invalid prompt')
    # Optional local Ollama, no API keys. External model setup is deliberately not automatic.
    model=os.environ.get('OWIW_MODEL','qwen2.5:3b')
    req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=json.dumps({'model':model,'prompt':(ROOT/'STORY_PROMPT.md').read_text()+'\nUser idea: '+prompt,'format':'json','stream':False}).encode(),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=100) as res: s=json.loads(json.load(res)['response'])
    except Exception as e:raise ValueError('Local Ollama is not ready; paste structured scene JSON instead. '+str(e)[:120]) from e
    validate_structure(s)
    return s
class Handler(http.server.BaseHTTPRequestHandler):
    def json(self,data,code=200):
        b=json.dumps(data).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
    def allowed(self):
        host=self.headers.get('Host');origin=self.headers.get('Origin')
        return host in (f'127.0.0.1:{PORT}',f'localhost:{PORT}') and origin in (None,f'http://127.0.0.1:{PORT}',f'http://localhost:{PORT}')
    def do_GET(self):
        if not self.allowed():self.json({'error':'Local requests only'},403);return
        try:
            if self.path=='/':
                b=(ROOT/'studio.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
            elif self.path=='/api/status':self.json({'blender':bool(shutil.which('blender')),'ffmpeg':bool(shutil.which('ffmpeg')),'sample_audio':(ROOT/'assets/narration/wasted_hours.wav').exists()})
            elif self.path in ('/api/story/sample','/api/story/part1','/api/story/part2'):
                if self.path.endswith('sample'):s=ROOT/'stories/wasted_hours.json';t=ROOT/'assets/narration/wasted_hours.timing.json'
                else:s=ROOT/'stories/town_erases_past'/f'{self.path.rsplit("/",1)[1]}.json';t=s.with_suffix('.timing.json')
                self.json({'story':json.loads(s.read_text()),'timing':json.loads(t.read_text()) if t.exists() else None})
            elif self.path.startswith('/api/job/'):
                id=self.path.rsplit('/',1)[1]
                with LOCK: self.json(status(JOBS_STATE[id]))
            elif self.path.startswith('/api/video/'):
                id=self.path.rsplit('/',1)[1]
                with LOCK:
                    item=JOBS_STATE[id]
                    if status(item)['state']!='complete':raise ValueError('Video not ready')
                    f=item['out']
                size=f.stat().st_size;start=0;end=size-1;code=200
                r=self.headers.get('Range')
                if r and r.startswith('bytes=') and ',' not in r:
                    a,b=r[6:].split('-',1)
                    if not a:start=max(0,size-int(b))
                    else:start=int(a);end=min(end,int(b)) if b else end
                    if not 0<=start<=end<size:raise ValueError('Invalid byte range')
                    code=206
                self.send_response(code);self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(end-start+1))
                if code==206:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
                self.end_headers()
                with f.open('rb') as file:
                    file.seek(start);left=end-start+1
                    while left:
                        b=file.read(min(left,65536));self.wfile.write(b);left-=len(b)
            else:self.json({'error':'Unknown route'},404)
        except (KeyError,ValueError,OSError) as e:self.json({'error':str(e)[:300]},400)
    def do_POST(self):
        if not self.allowed():self.json({'error':'Local requests only'},403);return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=MAX_REQUEST:raise ValueError('Request too large or empty')
            body=json.loads(self.rfile.read(n))
            if self.path=='/api/render':self.json(start_job(body),202)
            elif self.path=='/api/plan':self.json({'story':plan(body['prompt'])})
            elif self.path=='/api/cancel':
                with LOCK:
                    item=JOBS_STATE[body['id']];p=item['process']
                    if p.poll() is None:
                        item['cancelled']=True
                        if os.name=='posix':os.killpg(p.pid,signal.SIGTERM)
                        else:p.terminate()
                    self.json(status(item))
            else:self.json({'error':'Unknown route'},404)
        except (KeyError,ValueError,OSError,TypeError) as e:self.json({'error':str(e)[:300]},400)
def main():
    print(f'OWIW local studio: http://{HOST}:{PORT}',flush=True);http.server.ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
if __name__=='__main__':main()
