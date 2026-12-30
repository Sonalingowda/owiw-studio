"""Restore the original baked-in caption band and exact cut frames after smoothing.
Use only on already-captioned legacy clips. New productions interpolate before
burning captions instead. All audio packets are copied; output timing checked by caller.
"""
import argparse, subprocess
from pathlib import Path
from polish_video import probe, audio_hash

def protect(original,polished,output,cuts=()):
    # 540x960 source, 1080x1920 output; 640..752 is the original subtitle band.
    # Only use the source full frame at a few exact cut frames, otherwise preserve
    # optical-flow motion outside the static subtitle band.
    base=next(s for s in probe(original)['streams'] if s['codec_type']=='video')
    smooth=next(s for s in probe(polished)['streams'] if s['codec_type']=='video')
    if (base['width'],base['height'],smooth['width'],smooth['height'])!=(540,960,1080,1920):
        raise ValueError('Expected OWIW 540x960 captioned source and 1080x1920 polished clip')
    if base['nb_frames']!=smooth['nb_frames']: raise ValueError('Frame counts differ')
    cutexpr='+'.join(f'between(n,{max(0,round(t*24)-2)},{round(t*24)+2})' for t in cuts) or '0'
    graph=("[1:v]split=2[caption][src];"
           "[caption]crop=540:112:0:640,nlmeans=s=3:p=3:r=5,scale=1080:224:flags=lanczos[band];"
           "[src]scale=360:640:flags=lanczos,hqdn3d=3:3:3:3,scale=1080:1920:flags=lanczos[cut];"
           f"[0:v][cut]overlay=0:0:enable='{cutexpr}'[protected];"
           "[protected][band]overlay=0:1280,settb=expr=1/24,setpts=N[v]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(polished),'-i',str(original),'-filter_complex_threads','2','-filter_complex',graph,'-map','[v]','-map','1:a:0','-r','24','-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-crf','17','-threads','3','-c:a','copy','-movflags','+faststart',str(output)],check=True)
    result=next(s for s in probe(output)['streams'] if s['codec_type']=='video')
    if result['nb_frames']!=base['nb_frames'] or abs(float(result['duration'])-float(base['duration']))>.005:
        raise RuntimeError('Protected output does not match source video timing')
    if audio_hash(original)!=audio_hash(output): raise RuntimeError('Original audio packets changed')
    subprocess.run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'],check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('polished',type=Path);p.add_argument('output',type=Path);p.add_argument('--cuts',nargs='*',type=float,default=[]);a=p.parse_args();protect(a.original,a.polished,a.output,a.cuts)
