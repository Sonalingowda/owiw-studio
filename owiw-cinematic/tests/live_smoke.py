"""Opt-in real Blender+Kokoro+FFmpeg local API smoke; abbreviated fixture, never a production episode."""
import json,os,sys,tempfile,threading,time,urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import engine_api as api
def call(base,path,data=None,headers={}):
    req=urllib.request.Request(base+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json',**headers})
    with urllib.request.urlopen(req,timeout=15) as r:return r.status,r.headers,r.read()
def main():
    with tempfile.TemporaryDirectory(prefix='owiw-real-smoke-') as td:
        root=Path(td);source=[]
        for i in (1,2):
            story=json.loads(api.FILES[i-1].read_text());shot=story['shots'][9 if i==1 else 2].copy();shot['say']='Niko ran to cancel his wish.' if i==1 else 'Then the clock showed him something.';shot['seconds']=2
            story['shots']=[shot];p=root/f'erases_part{i}.json';p.write_text(json.dumps(story));source.append(p)
        api.FILES=source
        os.environ.update(OWIW_FPS='2',OWIW_W='144',OWIW_H='256',OWIW_EXPORT_W='144',OWIW_EXPORT_H='256',OWIW_SAMPLES='2',OWIW_DENOISE='0',OWIW_THREADS='6')
        engine=api.Engine(root/'jobs');assert not engine.error,engine.error
        s=api.server(engine,0);t=threading.Thread(target=s.serve_forever,daemon=True);t.start();base=f'http://127.0.0.1:{s.server_port}'
        gateway=None
        if gui:=os.environ.get('OWIW_UI_DIR'):
            import importlib.util
            spec=importlib.util.spec_from_file_location('studio_gateway',Path(gui)/'server.py')
            mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
            gateway=mod.make_server(0,base,assets=root)
            threading.Thread(target=gateway.serve_forever,daemon=True).start()
            base=f'http://127.0.0.1:{gateway.server_port}'
        try:
            cap=json.loads(call(base,'/api/v1/capabilities')[2]);assert cap['ready'];cap=cap['engine'] if gateway else cap
            payload=dict(request_id='real-smoke',script=cap['approved_script'],episode_mode='two_part',presets=api.PRESETS,settings=dict(duration_seconds=60,aspect_ratio='9:16',narration_speed=1.0,narration_delivery='storytelling'))
            j=json.loads(call(base,'/api/v1/jobs',payload)[2]);id=j['id'];assert json.loads(call(base,'/api/v1/jobs',payload)[2])['id']==id
            deadline=time.monotonic()+300;last=''
            while time.monotonic()<deadline:
                j=json.loads(call(base,'/api/v1/jobs/'+id)[2]);state=json.dumps(j['stages'])
                if state!=last: print(j['state'],state,flush=True);last=state
                if j['state']=='failed':
                    log=root/'jobs'/id/'worker.log'
                    if log.is_file():print(log.read_text()[-4000:],flush=True)
                    raise RuntimeError(j['error'])
                if j['state']=='completed':break
                time.sleep(2)
            assert j['state']=='completed',j
            assert {o['id'] for o in j['outputs']}=={'part1','part2','combined'}
            code,h,b=call(base,f'/api/v1/jobs/{id}/outputs/combined',headers={'Range':'bytes=0-31'});assert code==206 and len(b)==32 and b[4:8]==b'ftyp'
            if os.environ.get('OWIW_KEEP_FRAMES')=='0':
                assert not list((root/'jobs'/id/'work').glob('*/frames_*')), 'Verified part frames were not cleaned'
            print('PASS REAL API -> Blender+Kokoro+FFmpeg -> checked combined MP4 -> byte range',flush=True)
        finally:
            if gateway:gateway.shutdown();gateway.server_close()
            s.shutdown();s.server_close();engine.close()
if __name__=='__main__':main()
