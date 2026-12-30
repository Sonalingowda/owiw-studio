"""Actual new-script generation through the loopback UI; small QA render only."""
import json, os, sys, tempfile, threading, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine_api as api
from live_smoke import call
import importlib.util

def main():
    os.environ.update(OWIW_FPS='2',OWIW_W='90',OWIW_H='160',OWIW_SAMPLES='2',
                      OWIW_DENOISE='0',OWIW_FAST_CPU='1',OWIW_THREADS='4')
    with tempfile.TemporaryDirectory(prefix='owiw-script-api-') as td:
        root=Path(td);engine=api.Engine(root/'jobs')
        assert not engine.error,engine.error
        server=api.server(engine,0)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        spec=importlib.util.spec_from_file_location('studio_gateway',Path(os.environ['OWIW_UI_DIR'])/'server.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        gateway=module.make_server(0,f'http://127.0.0.1:{server.server_port}',assets=root)
        threading.Thread(target=gateway.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{gateway.server_port}'
        try:
            cap=json.loads(call(base,'/api/v1/capabilities')[2])
            assert cap['ready'] and 'single' in cap['engine']['features']['episode_modes']
            script='Title: A New Night\nNarration: Tonight I walked through the town square and looked around.\nVisual: Niko walking through the square\nNarration: The clock was glowing brightly above us.\nVisual: Clock tower close-up'
            req=dict(script=script,request_id='new-script-smoke',episode_mode='single',presets=api.PRESETS,
                     settings=dict(duration_seconds=10,aspect_ratio='9:16',narration_speed=1.0,narration_delivery='storytelling'))
            j=json.loads(call(base,'/api/v1/jobs',req)[2]);id=j['id']
            for _ in range(180):
                j=json.loads(call(base,'/api/v1/jobs/'+id)[2])
                if j['state'] in ('failed','completed'):break
                time.sleep(2)
            if j['state']!='completed':
                print((root/'jobs'/id/'worker.log').read_text()[-4000:]);raise RuntimeError(str(j))
            assert len(j['outputs'])==1 and j['outputs'][0]['id']=='single'
            code,h,data=call(base,f'/api/v1/jobs/{id}/outputs/single',headers={'Range':'bytes=0-31'})
            assert code==206 and data[4:8]==b'ftyp'
            print('PASS real new script -> UI gateway -> scene compiler -> approved narration -> Blender -> MP4 -> range',flush=True)
        finally:
            gateway.shutdown();gateway.server_close();server.shutdown();server.server_close();engine.close()

if __name__=='__main__':main()
