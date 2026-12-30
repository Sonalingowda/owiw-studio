"""Combine verified part exports without presenting a partial result as the final movie."""
import json,os,subprocess,tempfile
from pathlib import Path
from export_video import verify_mp4

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']

def combine(parts,output):
    parts=[Path(p).resolve() for p in parts];output=Path(output).resolve()
    if not parts or output in parts:raise ValueError('Invalid input/output')
    streams=[next(s for s in probe(p) if s['codec_type']=='video') for p in parts]
    w,h=streams[0]['width'],streams[0]['height'];n,d=map(int,streams[0]['avg_frame_rate'].split('/'))
    if n%d:raise ValueError('Expected integral fps')
    fps=n//d;counts=[int(s['nb_frames']) for s in streams]
    for p,c in zip(parts,counts):verify_mp4(p,w,h,fps,c)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='concat-',dir=output.parent) as td:
        # Video stream copy preserves all actual frames; rebuild audio to avoid AAC padding between parts.
        tmp=Path(td); listing=tmp/'list.txt'
        for i,p in enumerate(parts): (tmp/f'p{i}.mp4').symlink_to(p)
        listing.write_text(''.join(f"file 'p{i}.mp4'\n" for i in range(len(parts))))
        cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing)]
        for p in parts:cmd+=['-i',str(p)]
        filters=';'.join(f'[{i+1}:a]atrim=duration={c/fps:.9f},asetpts=PTS-STARTPTS[a{i}]' for i,c in enumerate(counts))
        filters+=';'+''.join(f'[a{i}]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=0:a=1[a]'
        dest=tmp/'combined.mp4'
        subprocess.run(cmd+['-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(dest)],check=True)
        verify_mp4(dest,w,h,fps,sum(counts));os.replace(dest,output)
    return output

if __name__=='__main__':
    import sys
    combine(sys.argv[1:-1],sys.argv[-1])
