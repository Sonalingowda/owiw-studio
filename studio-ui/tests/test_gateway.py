"""Test-only contract fixture. Never invoked by production UI; no render claims."""
import http.server,json,pathlib,sys,threading,tempfile,unittest,urllib.request,urllib.error,hashlib
from unittest.mock import patch
from html.parser import HTMLParser
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]));import server
class Fixture(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        if self.path=='/api/v1/capabilities':
            if self.server.legacy:return self.sendj({'error':'unknown'},404)
            return self.sendj({'api_version':1,'ready':self.server.ready,'preset_ids':list(server.PRESET_IDS),'features':{'generate':True,'episode_modes':['single','two_part'],'aspect_ratios':['9:16'],'narration_speed':False,'narration_delivery':False}})
        if self.path=='/api/status':return self.sendj({'blender':True,'ffmpeg':True})
        if self.path=='/api/v1/jobs':return self.sendj({'jobs':[self.server.job] if self.server.job else []})
        if self.path=='/api/v1/jobs/job1':return self.sendj(self.server.job or {'error':'no such job'},200 if self.server.job else 404)
        if self.path=='/api/v1/jobs/job1/outputs/part1':
            if not self.server.job or self.server.job['state']!='completed':return self.sendj({'error':'not ready'},409)
            # Test byte payload, not a generated video. Range transport tested only.
            data=b'0123456789';r=self.headers.get('Range');code=206 if r else 200;b=data[2:5] if r else data
            self.send_response(code);self.send_header('Content-Type','video/mp4');self.send_header('Content-Length',str(len(b)));self.send_header('Accept-Ranges','bytes')
            if r:self.send_header('Content-Range','bytes 2-4/10')
            self.end_headers();self.wfile.write(b);return
        self.sendj({'error':'not found'},404)
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.calls.append((self.path,body))
        if self.path=='/api/v1/jobs':self.server.job={'id':'job1','state':'queued','title':'Test-only job','episode_mode':body['episode_mode'],'stages':[],'outputs':[]};return self.sendj(self.server.job,202)
        if self.path.endswith('/retry') or self.path.endswith('/resume'):self.server.job.update(state='queued',retryable=False,resumable=False);return self.sendj(self.server.job,202)
        self.sendj({'error':'not found'},404)
    def sendj(self,obj,code=200):
        b=json.dumps(obj).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.engine=http.server.ThreadingHTTPServer(('127.0.0.1',0),Fixture);self.engine.legacy=False;self.engine.ready=True;self.engine.job=None;self.engine.calls=[]
        threading.Thread(target=self.engine.serve_forever,daemon=True).start();self.tmp=tempfile.TemporaryDirectory();self.ui=server.make_server(0,f'http://127.0.0.1:{self.engine.server_port}',assets=self.tmp.name);threading.Thread(target=self.ui.serve_forever,daemon=True).start();self.url=f'http://127.0.0.1:{self.ui.server_port}'
    def tearDown(self):
        for s in [self.ui,self.engine]:s.shutdown();s.server_close()
        self.tmp.cleanup()
    def request(self,path,payload=None,headers=None):
        req=urllib.request.Request(self.url+path,data=json.dumps(payload).encode() if payload is not None else None,headers=headers or {})
        try:
            with urllib.request.urlopen(req,timeout=10) as r:return r.status,r.headers,r.read()
        except urllib.error.HTTPError as e:return e.code,e.headers,e.read()
    def obj(self,path,payload=None,headers=None):
        code,_,b=self.request(path,payload,headers);return code,json.loads(b)
    def payload(self):return {'request_id':'req1','script':'This is a test-only script.','episode_mode':'two_part','presets':dict(zip(('character','town','visual_style','narrator'),server.PRESET_IDS)),'settings':{'duration_seconds':60,'aspect_ratio':'9:16','narration_speed':1,'narration_delivery':'storytelling'}}
    def test_page_and_asset_routes(self):
        code,_,b=self.request('/');self.assertEqual(code,200);self.assertIn(b'Generate Video',b);self.assertIn(b'Only real exported videos',b)
        self.assertEqual(self.request('/studio.mjs')[0],200);self.assertEqual(self.request('/assets/niko.wav')[0],404);self.assertEqual(self.request('/../server.py')[0],404)
    def test_capability_and_legacy_no_fake_jobs(self):
        self.assertTrue(self.obj('/api/v1/capabilities')[1]['ready']);self.engine.legacy=True
        c=self.obj('/api/v1/capabilities')[1];self.assertEqual(c['connection'],'legacy');self.assertFalse(c['ready']);self.assertEqual(self.obj('/api/v1/jobs',self.payload())[0],503);self.assertEqual(self.engine.calls,[])
    def test_not_ready_and_locked_presets(self):
        self.engine.ready=False;self.assertEqual(self.obj('/api/v1/jobs',self.payload())[0],503);self.engine.ready=True;p=self.payload();p['presets']['narrator']='other';self.assertEqual(self.obj('/api/v1/jobs',p)[0],400);self.assertEqual(self.engine.calls,[])
    def test_unsupported_speed(self):
        p=self.payload();p['settings']['narration_speed']=1.1;self.assertEqual(self.obj('/api/v1/jobs',p)[0],400);self.assertEqual(self.engine.calls,[])
    def test_create_actual_status_history_and_range(self):
        p=self.payload();code,j=self.obj('/api/v1/jobs',p);self.assertEqual(code,202);self.assertEqual(j['state'],'queued');self.assertEqual(self.engine.calls[-1][1],p)
        self.engine.job.update(state='running',stages=[{'id':'animation','state':'running','completed':10,'total':30,'unit':'frames'}]);self.assertEqual(self.obj('/api/v1/jobs/job1')[1]['stages'][0]['completed'],10)
        self.assertEqual(self.obj('/api/v1/jobs')[1]['jobs'][0]['state'],'running');self.assertEqual(self.request('/api/v1/jobs/job1/outputs/part1')[0],409)
        self.engine.job.update(state='completed',outputs=[{'id':'part1','part':'part1','status':'ready'}]);code,h,b=self.request('/api/v1/jobs/job1/outputs/part1?download=1',headers={'Range':'bytes=2-4'});self.assertEqual((code,b),(206,b'234'));self.assertEqual(h['Content-Range'],'bytes 2-4/10');self.assertIn('attachment',h['Content-Disposition'])
    def test_recovery_gated_by_engine(self):
        self.obj('/api/v1/jobs',self.payload());self.assertEqual(self.obj('/api/v1/jobs/job1/retry',{'request_id':'r1'})[0],409);self.engine.job.update(state='failed',retryable=True,resumable=True);self.assertEqual(self.obj('/api/v1/jobs/job1/retry',{'request_id':'r1'})[0],202);self.engine.job.update(state='cancelled',resumable=True);self.assertEqual(self.obj('/api/v1/jobs/job1/resume',{'request_id':'r2'})[0],202)
    def test_local_only_and_proxy_allowlist(self):
        self.assertEqual(self.request('/',headers={'Origin':'https://bad.invalid'})[0],403);self.assertEqual(self.request('/api/v1/anything')[0],404);self.assertEqual(self.request('/api/v1/jobs/job1/outputs/x',headers={'Range':'bytes=1-2,3-4'})[0],416)
    def test_voice_hash_gate(self):
        voice=pathlib.Path(self.tmp.name)/'test.wav';voice.write_bytes(b'not approved');self.ui.voice=voice;self.assertFalse(self.obj('/api/v1/capabilities')[1]['voice_preview']);self.assertEqual(self.request('/assets/niko.wav')[0],404)
        # Test the gate by pinning this temporary fixture hash only within the test.
        with patch.object(server,'VOICE_SHA',hashlib.sha256(voice.read_bytes()).hexdigest()):self.assertTrue(self.obj('/api/v1/capabilities')[1]['voice_preview']);self.assertEqual(self.request('/assets/niko.wav')[2],voice.read_bytes())
    def test_offline_engine(self):
        # Shut down only a short-lived spare origin; no external requests.
        spare=http.server.HTTPServer(('127.0.0.1',0),Fixture);port=spare.server_port;spare.server_close();self.ui.engine=f'http://127.0.0.1:{port}';c=self.obj('/api/v1/capabilities')[1];self.assertEqual(c['connection'],'offline');self.assertFalse(c['ready'])
if __name__=='__main__':unittest.main()

