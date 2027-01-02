"""Small local OWIW Studio UI backed by Town Story Engine.

Run: python studio_ui.py --port 8767
The service is loopback-only, uses one render worker, local Kokoro, and the
vendored renderer. It never calls a paid API or starts concurrent Blender jobs.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from script.parser import parse_text
from script.validator import validate_story

ROOT = Path(__file__).resolve().parent
JOBS = ROOT / "work" / "studio_jobs"
PYTHON = sys.executable

HTML = """<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'>
<title>OWIW Studio</title><style>body{font:16px system-ui;max-width:800px;margin:2rem auto;padding:0 1rem;background:#10131b;color:#f4f4f4}textarea{width:100%;height:280px;background:#1b2130;color:#fff;padding:1rem;border:1px solid #46506a}button{padding:.7rem 1.2rem;margin:.6rem .3rem 0 0}pre{white-space:pre-wrap;background:#1b2130;padding:1rem}a{color:#8fc9ff}</style>
<h1>OWIW Studio</h1><p>Local Town Story Engine • 9:16 proxy • Kokoro am_puck</p>
<textarea id=s placeholder='Paste one OWIW shot per paragraph...'></textarea><br><button onclick=generate()>Generate Video</button><button onclick=loadExample()>Load Part 1</button><pre id=status>Idle</pre><script>
async function loadExample(){let r=await fetch('/api/example');document.querySelector('#s').value=await r.text()}
async function generate(){let r=await fetch('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({script:document.querySelector('#s').value})});let j=await r.json();if(!r.ok){status.textContent=JSON.stringify(j,null,2);return} poll(j.id)}
async function poll(id){let r=await fetch('/api/jobs/'+id),j=await r.json();status.textContent=JSON.stringify(j,null,2);if(j.state==='running'||j.state==='queued')setTimeout(()=>poll(id),3000);else if(j.state==='completed')status.innerHTML+=`\\n\\n<a href='/api/jobs/${id}/output'>Download MP4</a>`}
const status=document.querySelector('#status');</script>"""


class Manager:
    def __init__(self):
        self.lock = threading.RLock()
        self.jobs: dict[str, dict] = {}
        self.running = False

    def submit(self, script: str) -> dict:
        if not isinstance(script, str) or not script.strip() or len(script) > 512 * 1024:
            raise ValueError("script must be non-empty and at most 512 KiB")
        story = parse_text(script, title="OWIW Studio draft")
        errors = validate_story(story, script)
        if errors:
            raise ValueError("; ".join(errors))
        with self.lock:
            if self.running:
                raise RuntimeError("A render is already active; retry after it completes")
            jid = uuid.uuid4().hex
            folder = JOBS / jid
            folder.mkdir(parents=True, exist_ok=False)
            (folder / "script.txt").write_text(script, encoding="utf8")
            (folder / "story.json").write_text(json.dumps(story, indent=2), encoding="utf8")
            job = {"id": jid, "state": "queued", "stage": "queued", "message": "Queued", "output": None}
            self.jobs[jid] = job
            self.running = True
            threading.Thread(target=self._run, args=(job, folder), daemon=True).start()
            return dict(job)

    def _set(self, job, **values):
        with self.lock:
            job.update(values)
            (JOBS / job["id"] / "job.json").write_text(json.dumps(job, indent=2), encoding="utf8")

    def _run(self, job, folder):
        env = dict(os.environ, OWIW_WORK_ROOT=str(folder / "audio"), OWIW_BLENDER=os.environ.get("OWIW_BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender"))
        clip = ROOT / "vendor" / "town-story-engine" / "bounce" / "clips" / ("studio_" + job["id"])
        try:
            self._set(job, state="running", stage="narration", message="Generating local Kokoro narration")
            subprocess.run([PYTHON, str(ROOT / "build.py"), str(folder / "story.json"), "--audio-only"], cwd=ROOT, env=env, check=True)
            # build.py names the audio folder after the story JSON stem.
            audio_dir = folder / "audio" / "story"
            self._set(job, stage="scenes", message="Converting script to Town Story Engine plan")
            subprocess.run([PYTHON, str(ROOT / "town_story_adapter.py"), str(folder / "story.json"), str(audio_dir), clip.name], cwd=ROOT, check=True)
            self._set(job, stage="render", message="Rendering one Blender process at a time")
            subprocess.run([PYTHON, str(clip / "../../tools/story_render.py"), str(clip), "--res", "540x960", "--samples", "8", "--jobs", "1", "--grade", "none"], cwd=ROOT / "vendor" / "town-story-engine", env=env, check=True)
            out = folder / "out.mp4"
            shutil.copy2(clip / "out.mp4", out)
            self._set(job, state="completed", stage="export", message="Proxy MP4 ready; inspect before 1080 render", output=str(out))
        except Exception as exc:
            self._set(job, state="failed", stage="error", message=str(exc))
        finally:
            with self.lock:
                self.running = False

    def get(self, jid):
        with self.lock:
            if jid not in self.jobs:
                p = JOBS / jid / "job.json"
                if p.exists(): self.jobs[jid] = json.loads(p.read_text())
            if jid not in self.jobs: raise KeyError(jid)
            return dict(self.jobs[jid])


class Handler(BaseHTTPRequestHandler):
    manager: Manager
    @property
    def manager(self):
        return self.server.manager

    def _json(self, obj, code=200):
        raw = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        if self.path == "/":
            raw = HTML.encode(); self.send_response(200); self.send_header("Content-Type", "text/html"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
        if self.path == "/api/example":
            raw = (ROOT / "inbox" / "town_chooses_2027_part1.txt").read_bytes(); self.send_response(200); self.send_header("Content-Type", "text/plain"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
        parts = self.path.strip("/").split("/")
        try:
            if len(parts) == 4 and parts[:2] == ["api", "jobs"] and parts[3] == "output":
                jid = parts[2]; p = Path(self.manager.get(jid)["output"]); data = p.read_bytes(); self.send_response(200); self.send_header("Content-Type", "video/mp4"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
            if len(parts) == 3 and parts[:2] == ["api", "jobs"]: return self._json(self.manager.get(parts[2]))
            if parts == ["api", "jobs"]: return self._json({"jobs": list(self.manager.jobs.values())})
            return self._json({"error": "not found"}, 404)
        except (KeyError, FileNotFoundError): return self._json({"error": "not found"}, 404)
    def do_POST(self):
        if self.path.endswith("/retry"):
            try:
                jid = self.path.strip("/").split("/")[2]
                old = self.manager.get(jid)
                if old["state"] != "failed": raise RuntimeError("Only failed jobs can be retried")
                script = (JOBS / jid / "script.txt").read_text(encoding="utf8")
                return self._json(self.manager.submit(script), 202)
            except (KeyError, FileNotFoundError) as e: return self._json({"error": str(e)}, 404)
            except RuntimeError as e: return self._json({"error": str(e)}, 409)
        if self.path != "/api/jobs": return self._json({"error": "not found"}, 404)
        try:
            n = int(self.headers.get("Content-Length", 0)); data = json.loads(self.rfile.read(n)); return self._json(self.manager.submit(data.get("script")), 202)
        except ValueError as e: return self._json({"error": str(e)}, 400)
        except RuntimeError as e: return self._json({"error": str(e)}, 409)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8767); a = ap.parse_args()
    JOBS.mkdir(parents=True, exist_ok=True); m = Manager(); s = ThreadingHTTPServer(("127.0.0.1", a.port), Handler); s.manager = m
    print(f"OWIW Studio: http://127.0.0.1:{a.port}", flush=True); s.serve_forever()


if __name__ == "__main__": main()
