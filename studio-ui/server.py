#!/usr/bin/env python3
"""Independent localhost OWIW UI gateway. No rendering, no fake jobs, no third-party deps."""
from __future__ import annotations
import argparse, hashlib, http.server, json, mimetypes, os, pathlib, re, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent
PRESET_IDS = ('niko', 'owiw-town', 'owiw-cinematic', 'niko-approved')
VOICE_SHA = '0cfd0a7906b6b4fbe717d154442574cb1e4fbf9c4d7ea621224f236cbef0e086'
ID = r'[A-Za-z0-9_-]{1,80}'
JSON_LIMIT = 512 * 1024
ASSETS = {'/assets/cast.png': 'dist/reference/locked-cast.png', '/assets/town.png': 'dist/reference/town.png', '/assets/style.png': 'dist/reference/niko-memory-shop.png'}
STATIC = {'/': 'index.html', '/index.html': 'index.html', '/studio.css': 'studio.css', '/studio.mjs': 'studio.mjs', '/model.mjs': 'model.mjs'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl): return None
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

def valid_engine(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != 'http' or p.hostname not in ('127.0.0.1','localhost','::1') or p.username or p.password or p.query or p.fragment or p.path not in ('','/') or not p.port:
        raise ValueError('OWIW_ENGINE_URL must be a loopback HTTP origin with a port')
    return url.rstrip('/')

def approved_voice(path):
    try:
        with path.open('rb') as f:
            h=hashlib.sha256()
            for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
            return h.hexdigest()==VOICE_SHA
    except OSError: return False

def request_json(base, path, method='GET', payload=None, timeout=5):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(base+path, data=data, method=method, headers={'Accept':'application/json','Content-Type':'application/json'})
    try:
        with OPENER.open(req,timeout=timeout) as response:
            body=response.read(JSON_LIMIT+1)
            if len(body)>JSON_LIMIT: raise ValueError('Engine response too large')
            return response.status,json.loads(body)
    except urllib.error.HTTPError as e:
        try: body=json.loads(e.read(JSON_LIMIT))
        except Exception: body={'error':f'Engine returned HTTP {e.code}'}
        return e.code,body

def caps_ready(c):
    return isinstance(c,dict) and c.get('api_version') == 1 and c.get('ready') is True and isinstance(c.get('features'),dict) and c['features'].get('generate') is True and isinstance(c.get('preset_ids'),list) and all(x in c['preset_ids'] for x in PRESET_IDS)

def validate_request(p):
    if not isinstance(p,dict): raise ValueError('Expected a JSON object')
    if not isinstance(p.get('script'),str) or not 1<=len(p['script'].strip())<=80000: raise ValueError('Script must contain 1–80,000 characters')
    if p.get('episode_mode') not in ('single','two_part'): raise ValueError('Invalid episode mode')
    if p.get('presets') != dict(zip(('character','town','visual_style','narrator'),PRESET_IDS)): raise ValueError('Approved presets must remain locked')
    if not isinstance(p.get('request_id'),str) or not re.fullmatch(ID,p['request_id']): raise ValueError('Invalid request ID')
    s=p.get('settings',{})
    if not isinstance(s,dict) or set(s)-{'duration_seconds','aspect_ratio','narration_speed','narration_delivery'}: raise ValueError('Invalid settings')
    d=s.get('duration_seconds',60)
    if type(d) is not int or not 10<=d<=180: raise ValueError('Duration must be 10–180 seconds per part')
    if s.get('aspect_ratio','9:16') not in ('9:16','16:9','1:1'): raise ValueError('Invalid aspect ratio')
    speed=s.get('narration_speed',1.0)
    if type(speed) not in (float,int) or not .85<=speed<=1.15: raise ValueError('Invalid narration speed')
    if s.get('narration_delivery','storytelling') not in ('storytelling','calm','dramatic'): raise ValueError('Invalid delivery')
    return p

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,fmt,*args): super().log_message(fmt,*args)
    @property
    def base(self): return self.server.engine
    def allowed(self):
        port=self.server.server_port
        return self.headers.get('Host') in (f'127.0.0.1:{port}',f'localhost:{port}') and self.headers.get('Origin') in (None,f'http://127.0.0.1:{port}',f'http://localhost:{port}')
    def send_json(self,obj,code=200):
        b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
    def local_file(self,path,ctype):
        if not path.is_file(): return self.send_json({'error':'Asset not available locally'},404)
        size=path.stat().st_size;self.send_response(200);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(size));self.send_header('Cache-Control','no-store');self.end_headers()
        with path.open('rb') as f:
            while (chunk:=f.read(65536)): self.wfile.write(chunk)
    def capabilities(self):
        ready_audio=approved_voice(self.server.voice)
        try:
            code,c=request_json(self.base,'/api/v1/capabilities',timeout=2)
            if code==200 and isinstance(c,dict) and c.get('api_version')==1:
                return self.send_json({'connection':'compatible','ready':caps_ready(c),'engine':c,'voice_preview':ready_audio})
            if code==404:
                legacy_code,legacy=request_json(self.base,'/api/status',timeout=2)
                if legacy_code==200 and isinstance(legacy,dict): return self.send_json({'connection':'legacy','ready':False,'message':'Local scene renderer found. Script-to-video API is not implemented yet.','voice_preview':ready_audio})
            return self.send_json({'connection':'incompatible','ready':False,'message':'Engine has no compatible OWIW v1 API.','voice_preview':ready_audio})
        except (OSError,ValueError,urllib.error.URLError):
            return self.send_json({'connection':'offline','ready':False,'message':'Start the local generation engine to connect.','voice_preview':ready_audio})
    def proxy(self,path,method='GET',payload=None):
        code,data=request_json(self.base,path,method,payload,timeout=12);self.send_json(data,code)
    def media(self,path,download):
        headers={'Accept':'video/mp4'}
        if r:=self.headers.get('Range'):
            if not re.fullmatch(r'bytes=(?:\d+-\d*|-\d+)',r): return self.send_json({'error':'Invalid byte range'},416)
            headers['Range']=r
        try:
            with OPENER.open(urllib.request.Request(self.base+path,headers=headers),timeout=20) as res:
                if res.headers.get_content_type()!='video/mp4' or res.status not in (200,206): return self.send_json({'error':'Engine did not return a playable MP4'},502)
                self.send_response(res.status);self.send_header('Content-Type','video/mp4')
                for h in ('Content-Length','Content-Range','Accept-Ranges'):
                    if res.headers.get(h): self.send_header(h,res.headers[h])
                self.send_header('Cache-Control','no-store')
                if download: self.send_header('Content-Disposition',f'attachment; filename="owiw-{path.rsplit("/",1)[-1]}.mp4"')
                self.end_headers()
                while (chunk:=res.read(65536)): self.wfile.write(chunk)
        except urllib.error.HTTPError as e: self.send_json({'error':f'Video unavailable (HTTP {e.code})'},e.code)
    def do_GET(self):
        if not self.allowed():return self.send_json({'error':'Local requests only'},403)
        u=urllib.parse.urlsplit(self.path);path=u.path
        try:
            if path in STATIC:
                f=ROOT/'public'/STATIC[path];return self.local_file(f,'text/javascript; charset=utf-8' if f.suffix=='.mjs' else mimetypes.guess_type(f)[0] or 'text/plain')
            if path in ASSETS:return self.local_file(self.server.assets/ASSETS[path],'image/png')
            if path=='/assets/niko.wav':
                if not approved_voice(self.server.voice):return self.send_json({'error':'Approved voice preview not imported'},404)
                return self.local_file(self.server.voice,'audio/wav')
            if path=='/api/v1/capabilities':return self.capabilities()
            if path=='/api/v1/jobs' or re.fullmatch(fr'/api/v1/jobs/{ID}',path):return self.proxy(path)
            if re.fullmatch(fr'/api/v1/jobs/{ID}/outputs/{ID}',path):return self.media(path,u.query=='download=1')
            return self.send_json({'error':'Not found'},404)
        except (BrokenPipeError,ConnectionResetError):return
        except (OSError,ValueError,urllib.error.URLError):return self.send_json({'error':'Engine connection unavailable. Reconnect and check status.'},503)
    def do_POST(self):
        if not self.allowed():return self.send_json({'error':'Local requests only'},403)
        path=urllib.parse.urlsplit(self.path).path
        if path!='/api/v1/jobs' and not re.fullmatch(fr'/api/v1/jobs/{ID}/(?:retry|resume)',path):return self.send_json({'error':'Not found'},404)
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=JSON_LIMIT:raise ValueError('Invalid request size')
            payload=json.loads(self.rfile.read(n))
            if path=='/api/v1/jobs':
                validate_request(payload)
                code,c=request_json(self.base,'/api/v1/capabilities',timeout=2)
                if code!=200 or not caps_ready(c):return self.send_json({'error':'Compatible script-to-video engine is not ready. No job was started.'},503)
                f=c['features'];s=payload.get('settings',{})
                if not isinstance(f.get('episode_modes'),list) or payload['episode_mode'] not in f['episode_modes']:raise ValueError('Episode mode not supported by engine')
                if not isinstance(f.get('aspect_ratios'),list) or s.get('aspect_ratio','9:16') not in f['aspect_ratios']:raise ValueError('Aspect ratio not supported by engine')
                if s.get('narration_speed',1.0)!=1.0 and f.get('narration_speed') is not True:raise ValueError('Engine does not support narration speed')
                if s.get('narration_delivery','storytelling')!='storytelling' and f.get('narration_delivery') is not True:raise ValueError('Engine does not support delivery control')
            else:
                if not isinstance(payload,dict) or not re.fullmatch(ID,str(payload.get('request_id',''))):raise ValueError('Invalid request ID')
                jobpath,action=path.rsplit('/',1);code,current=request_json(self.base,jobpath,timeout=3)
                allowed=(current.get('state')=='failed' and current.get('retryable') is True) if action=='retry' else (current.get('state') in ('failed','cancelled') and current.get('resumable') is True)
                if code!=200 or not allowed:return self.send_json({'error':'Engine has not enabled this recovery action.'},409)
            return self.proxy(path,'POST',payload)
        except (ValueError,TypeError,KeyError):return self.send_json({'error':'Invalid request or unsupported engine settings.'},400)
        except (OSError,urllib.error.URLError):return self.send_json({'error':'Connection lost. Check history before retrying; job acceptance may be unknown.'},503)

def make_server(port=8767,engine='http://127.0.0.1:8766',assets=REPO,voice=None):
    base=valid_engine(engine)
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),Handler)
    if urllib.parse.urlsplit(base).port==s.server_port: s.server_close();raise ValueError('UI and engine ports must differ')
    s.engine=base;s.assets=pathlib.Path(assets);s.voice=pathlib.Path(voice or s.assets/'owiw-free/assets/narration/wasted_hours.wav');return s

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=int,default=int(os.environ.get('OWIW_UI_PORT','8767')));p.add_argument('--engine',default=os.environ.get('OWIW_ENGINE_URL','http://127.0.0.1:8766'));p.add_argument('--assets',type=pathlib.Path,default=REPO);p.add_argument('--voice-preview',type=pathlib.Path,default=None);a=p.parse_args();s=make_server(a.port,a.engine,a.assets,a.voice_preview);print(f'OWIW Studio UI: http://127.0.0.1:{s.server_port}',flush=True);s.serve_forever()

