"""Offline finishing for already-captioned draft MP4s. No audio synthesis.

Source sampled at original native frame rate, spatial denoise, scene-aware motion
interpolation and Lanczos upscale. Not a substitute for high-quality native 3D.
Original AAC packets copied unchanged. Segments must start on known shot cuts.
"""
from pathlib import Path
import argparse, concurrent.futures, json, subprocess, tempfile, math

def run(args):
    return subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def probe(path):
    return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]).stdout)

def boundaries(duration,cuts,fps=24):
    end=round(duration*fps)
    return sorted({0,end,*[round(x*fps) for x in cuts if 0<x<duration]})

def audio_hash(path):
    return run(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).stdout.strip()

def polish(source, output, cuts=(), workers=3, width=1080, native_fps=12, threads=2):
    source=Path(source).resolve();output=Path(output).resolve();output.parent.mkdir(parents=True,exist_ok=True)
    meta=probe(source);video=next(s for s in meta['streams'] if s['codec_type']=='video');duration=float(video['duration']); fps=24
    edges=boundaries(duration,cuts,fps)
    # Smaller working view matches draft geometry; the full-HD container is upscale.
    # Scene detector substitutes frames instead of interpolating across abrupt cuts.
    # tpad makes the last frames available despite interpolation's look-ahead.
    filt=(f'fps={native_fps},scale=360:640:flags=lanczos,nlmeans=s=5.5:p=3:r=5,'
          'hqdn3d=2:2:3:3,minterpolate=fps=24:mi_mode=mci:mc_mode=obmc:me_mode=bidir:'
          'me=ds:mb_size=16:search_param=8:vsbmc=0:scd=fdiff:scd_threshold=5,'
          'tpad=stop_mode=clone:stop_duration=0.3,'
          f'scale={width}:{width*16//9}:flags=lanczos,unsharp=5:5:0.18:5:5:0,settb=expr=1/24,setpts=N')
    with tempfile.TemporaryDirectory(prefix='owiw-polish-') as temp:
        temp=Path(temp)
        def segment(item):
            idx,(a,b)=item; dest=temp/f'{idx:03}.mp4'; length=b-a
            run(['ffmpeg','-v','error','-y','-threads',str(threads),'-ss',f'{a/fps:.9f}','-i',str(source),'-an','-filter_threads','1','-vf',filt,'-frames:v',str(length),'-r','24','-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-crf','18','-threads',str(threads),'-pix_fmt','yuv420p',str(dest)])
            got=int(next(s for s in probe(dest)['streams'] if s['codec_type']=='video')['nb_frames'])
            if got!=length: raise RuntimeError(f'Segment {idx}: {got} != {length}')
            print(f'{source.name}: {idx+1}/{len(edges)-1} segment done ({length} frames)',flush=True)
            return dest
        # Trim the input to each segment plus interpolation look-ahead; fixed output
        # count also prevents audio drift. End boundary is preserved exactly.
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            paths=list(pool.map(segment,enumerate(zip(edges,edges[1:]))))
        listing=temp/'concat.txt'; listing.write_text(''.join(f"file '{p.as_posix()}'\nduration {(b-a)/fps:.9f}\n" for p,(a,b) in zip(paths,zip(edges,edges[1:]))))
        run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-i',str(source),'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',str(output)])
    out=probe(output);v=next(s for s in out['streams'] if s['codec_type']=='video')
    assert int(v['nb_frames'])==edges[-1],(v['nb_frames'],edges[-1])
    if abs(float(v['duration'])-edges[-1]/fps)>=.012:
        # FFmpeg versions can leave a terminal timestamp gap after tpad.
        # Reset display timestamps from decoded frame indices, never retime audio.
        corrected=output.with_name(output.stem+'.cfr.tmp.mp4')
        run(['ffmpeg','-v','error','-y','-i',str(output),'-vf','settb=expr=1/24,setpts=N','-r','24','-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-crf','17','-c:a','copy','-movflags','+faststart',str(corrected)])
        corrected.replace(output);v=next(s for s in probe(output)['streams'] if s['codec_type']=='video')
    assert int(v['nb_frames'])==edges[-1],(v['nb_frames'],edges[-1])
    assert abs(float(v['duration'])-edges[-1]/fps)<.012,(v['duration'],edges[-1]/fps)
    assert audio_hash(source)==audio_hash(output),'Audio packets changed'
    run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'])
    print(f'VERIFIED: {output} {v["width"]}x{v["height"]} {v["nb_frames"]} frames, unchanged audio',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--cuts',type=float,nargs='*',default=[]);p.add_argument('--workers',type=int,default=3);p.add_argument('--width',type=int,choices=[540,720,1080],default=1080);p.add_argument('--native-fps',type=int,choices=[12,24],default=12);p.add_argument('--threads',type=int,default=2);a=p.parse_args();polish(a.source,a.output,a.cuts,a.workers,a.width,a.native_fps,a.threads)
