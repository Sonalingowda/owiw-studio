"""Optional slow integration test. Real HTTP server, real Blender render, real MP4 range."""
import base64,http.server,json,pathlib,sys,tempfile,threading,time,urllib.request,wave,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import local_studio as studio
def main():
 with tempfile.TemporaryDirectory() as td:
  studio.JOBS=pathlib.Path(td)/'jobs';server=http.server.ThreadingHTTPServer(('127.0.0.1',0),studio.Handler);studio.PORT=server.server_address[1]
  threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{studio.PORT}'
  def api(path,body=None,headers=None):
   h=headers or {}
   if body is not None:h['Content-Type']='application/json'
   with urllib.request.urlopen(urllib.request.Request(url+path,data=json.dumps(body).encode() if body is not None else None,headers=h),timeout=20) as r:return r.status,r.read()
  try:
   assert b'OWIW Studio' in api('/')[1]
   assert json.loads(api('/api/status')[1])['blender']
   assert len(json.loads(api('/api/story/part1')[1])['story']['shots'])==6
   d=json.loads((ROOT/'stories/wasted_hours.json').read_text());d['shots']=d['shots'][:1]
   sec=json.loads((ROOT/'assets/narration/wasted_hours.timing.json').read_text())[0]
   src=ROOT/'assets/narration/wasted_hours.wav';ex=pathlib.Path(td)/'sample.wav'
   with wave.open(str(src),'rb') as w:
    with wave.open(str(ex),'wb') as out:out.setparams(w.getparams());out.writeframes(w.readframes(round(sec*w.getframerate())))
   payload={'story':d,'timing':[sec],'audio_b64':base64.b64encode(ex.read_bytes()).decode(),'fps':12,'quality':'draft'}
   code,res=api('/api/render',payload);assert code==202
   job=json.loads(res)['id'];deadline=time.monotonic()+180
   while time.monotonic()<deadline:
    state=json.loads(api('/api/job/'+job)[1])
    if state['state']!='running':break
    time.sleep(1)
   assert state['state']=='complete',state
   assert state['frames']==35,state
   code,part=api('/api/video/'+job,headers={'Range':'bytes=0-99'});assert code==206 and len(part)==100
   video=pathlib.Path(td)/'output.mp4';video.write_bytes(api('/api/video/'+job)[1]);subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
   print('PASS local HTTP render, status, 35 frames, byte-range MP4, decode')
  finally:
   server.shutdown();server.server_close()
if __name__=='__main__':main()
