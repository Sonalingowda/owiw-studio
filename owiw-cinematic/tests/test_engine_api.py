import copy,json,tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine_api import Engine,canonical,validate,PRESETS

def payload():
    return dict(request_id='example',script=canonical(),episode_mode='two_part',presets=PRESETS.copy(),settings=dict(duration_seconds=60,aspect_ratio='9:16',narration_speed=1.,narration_delivery='storytelling'))

class StateOnly(Engine):
    """Unit-test state transitions; this class deliberately never invokes a renderer."""
    def start(self,j):pass

class EngineTests(unittest.TestCase):
    def test_script_only_and_locked_settings(self):
        p=payload();validate(p)
        for k,v in [('script','uncompiled arbitrary prompt'),('episode_mode','single'),('presets',{}),('settings',{})]:
            other=copy.deepcopy(p);other[k]=v
            with self.assertRaises(ValueError):validate(other)
    def test_durable_idempotency_resume_and_clean_retry(self):
        with tempfile.TemporaryDirectory() as td:
            e=StateOnly(td,check=lambda:None)
            j=e.submit(payload());id=j['id'];self.assertEqual(e.submit(payload())['id'],id)
            other=payload();other['request_id']='new'
            with self.assertRaises(RuntimeError):e.submit(other)
            work=Path(td)/id/'work';work.mkdir();(work/'checkpoint').touch()
            e.close()
            e=StateOnly(td,check=lambda:None);self.assertEqual(e.get(id)['state'],'failed')
            self.assertTrue(e.get(id)['resumable']);e.recover(id,'resume','resume1')
            self.assertTrue((work/'checkpoint').exists());self.assertEqual(e.recover(id,'resume','resume1')['state'],'queued')
            e.close();e=StateOnly(td,check=lambda:None);e.recover(id,'retry','retry1');self.assertFalse(work.exists());e.close()
    def test_not_ready_does_not_accept(self):
        with tempfile.TemporaryDirectory() as td:
            e=StateOnly(td,check=lambda:'missing asset')
            self.assertFalse(e.capabilities()['ready'])
            with self.assertRaises(RuntimeError):e.submit(payload())
            self.assertEqual(e.list(),[]);e.close()
if __name__=='__main__':unittest.main()
