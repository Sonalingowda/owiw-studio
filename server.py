#!/usr/bin/env python3
"""OWIW Studio local server: localhost only, no paid services."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, os, shutil, subprocess, tempfile, urllib.request, urllib.error, wave, io, sys, base64
from voice_engine import make_production, status as voice_status
ROOT = Path(__file__).resolve().parent
MODEL = os.environ.get("OWIW_MODEL", "qwen2.5:3b")
RATE = 24000
def run(args, **kw):
    return subprocess.run(args, check=True, timeout=180, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)
def ollama_status():
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags",timeout=2) as res:
            d=json.load(res)
        return {"available":True,"models":[x["name"] for x in d.get("models",[])]}
    except Exception:return {"available":False,"models":[]}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT/"dist"),**kw)
    def output(self,obj,status=200,ctype="application/json"):
        data=json.dumps(obj).encode() if ctype=="application/json" else obj
        self.send_response(status);self.send_header("Content-Type",ctype);self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=="/api/status":
            self.output({"local":True,"ffmpeg":bool(shutil.which("ffmpeg")),"narrator":"Flite aligned captions or optional Kokoro neural voice","voice_engine":voice_status(),"ollama":ollama_status(),"model":MODEL})
        else:super().do_GET()
    def do_POST(self):
        origin=self.headers.get("Origin")
        if origin not in (None,"http://127.0.0.1:8765","http://localhost:8765") or self.headers.get("Host") not in ("127.0.0.1:8765","localhost:8765"):
            self.output({"error":"Only local studio requests are allowed"},403);return
        try:
            length=int(self.headers.get("Content-Length",0))
            if length<1 or length>(150_000_000 if self.path=="/api/transcode" else 200_000):raise ValueError("Invalid request length")
            data=self.rfile.read(length)
            if self.path=="/api/generate":
                prompt=json.loads(data)["prompt"]
                if not isinstance(prompt,str) or len(prompt)>80000:raise ValueError("Invalid prompt")
                request=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=json.dumps({"model":MODEL,"prompt":prompt,"stream":False,"format":"json","options":{"temperature":0.75,"num_ctx":8192}}).encode(),headers={"Content-Type":"application/json"})
                try:
                    with urllib.request.urlopen(request,timeout=300) as res:result=json.load(res)
                    self.output({"story":json.loads(result["response"])})
                except Exception as e:self.output({"error":"Ollama generation failed. Start Ollama and run ollama pull "+MODEL+". "+str(e)},503)
            elif self.path=="/api/production":
                payload=json.loads(data)
                audio,timing=make_production(payload["shots"],payload.get("engine","flite"))
                self.output({"audio":base64.b64encode(audio).decode("ascii"),"timing":timing})
            elif self.path=="/api/voice":
                audio,_=make_production(json.loads(data))
                self.output(audio,ctype="audio/wav")
            elif self.path=="/api/transcode":
                with tempfile.TemporaryDirectory(prefix="owiw-video-") as td:
                    inp=Path(td)/"capture.webm";out=Path(td)/"output.mp4";inp.write_bytes(data)
                    run(["ffmpeg","-v","error","-i",str(inp),"-map","0:v:0","-map","0:a?","-c:v","libx264","-preset","fast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(out)])
                    self.output(out.read_bytes(),ctype="video/mp4")
            else:self.output({"error":"Unknown endpoint"},404)
        except Exception as e:self.output({"error":str(e)[:400]},400)
if __name__=="__main__":
    print("OWIW Studio at http://127.0.0.1:8765 — keep this terminal open")
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
