"""Storage-bounded final export: validate and encode each shot before removing raw PNGs."""
from pathlib import Path
import json, subprocess, os, tempfile, shutil
from pipeline_utils import require_free_space, valid_png
from export_video import verify_mp4

def verify_shot(path,w,h,fps,n):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    streams=data['streams']
    if len(streams)!=1 or streams[0]['codec_type']!='video':raise ValueError('Expected one video-only stream')
    v=streams[0];a,b=map(int,v['avg_frame_rate'].split('/'))
    if (v['width'],v['height'])!=(w,h) or a/b!=fps or int(v['nb_frames'])!=n:
        raise ValueError('Shot video verification failed')

def encode_shot(shot,i,count,span,frames,dest,fps,size):
    from build import compose_frame
    w,h=size;frames=Path(frames);dest=Path(dest)
    dest.parent.mkdir(parents=True,exist_ok=True)
    variants=['','_b'] if shot.get('split') else ['']
    paths=[frames/f's{i:02d}{v}_{k+1:04d}.png' for k in range(count) for v in variants]
    for p in paths:
        if not valid_png(p,w,h):raise ValueError(f'Missing/corrupt/wrong size frame: {p}')
    require_free_space(dest.parent)
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='encode-') as td:
        temp=Path(td)/'shot.mp4'
        cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0',
             '-vf','eq=contrast=1.04:saturation=1.10','-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p',
             '-video_track_timescale','90000','-movflags','+faststart',str(temp)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            try:
                for k in range(count):
                    proc.stdin.write(compose_frame(shot,i,k,count,*span,str(frames),fps=fps).tobytes())
                proc.stdin.close()
                if proc.wait():raise RuntimeError('Shot encoding failed')
            except BaseException:
                if proc.poll() is None:proc.kill()
                raise
        verify_shot(temp,w,h,fps,count)
        os.replace(temp,dest)
    # Only delete explicitly enumerated, verified source frames for this shot.
    for p in paths:p.unlink()
    print(f'VERIFIED SHOT {i}: {count} real frames; raw PNGs released',flush=True)

def join_shots(segments,counts,audio,dest,fps,size):
    w,h=size;dest=Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
    if not segments or len(segments)!=len(counts):raise ValueError('Invalid segment list')
    for p,n in zip(segments,counts):verify_shot(p,w,h,fps,n)
    require_free_space(dest.parent)
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='join-') as td:
        t=Path(td)
        # Private relative names avoid concat syntax issues in paths or user's folder names.
        names=[]
        for i,p in enumerate(segments):
            name=f'shot{i:03}.mp4';(t/name).symlink_to(Path(p).resolve());names.append(f"file '{name}'")
        listing=t/'segments.txt';listing.write_text('\n'.join(names)+'\n')
        tmp=t/'episode.mp4';n=sum(counts)
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),'-i',str(audio),
                        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ar','48000','-b:a','192k',
                        '-af','alimiter=limit=0.84:level=false:latency=1','-t',f'{n/fps:.9f}','-movflags','+faststart',str(tmp)],check=True)
        verify_mp4(tmp,w,h,fps,n)
        os.replace(tmp,dest)
    print(f'VERIFIED {dest}: {n} real frames, {fps}fps, {w}x{h}',flush=True)

def render_segmented(story,durs,spans,cmd,path,timing,frames,audio,out,fps,size):
    counts=[round(d*fps) for d in durs]
    frames=Path(frames);frames.mkdir(parents=True,exist_ok=True)
    segments=frames/'segments';segments.mkdir(exist_ok=True)
    paths=[]
    for i,count in enumerate(counts):
        dest=segments/f'shot{i:03}.mp4';paths.append(dest)
        if dest.exists():
            try:verify_shot(dest,*size,fps,count)
            except (ValueError,KeyError,subprocess.CalledProcessError):dest.unlink()
            else:
                variants=['','_b'] if story['shots'][i].get('split') else ['']
                for k in range(count):
                    for v in variants:(frames/f's{i:02d}{v}_{k+1:04d}.png').unlink(missing_ok=True)
                print('OWIW_FRAME_COUNT '+str(count*(2 if story['shots'][i].get('split') else 1)),flush=True)
                continue
        require_free_space(frames)
        env=dict(os.environ,OWIW_SHOTS=str(i))
        subprocess.run(cmd+[path,timing,str(frames)],env=env,check=True)
        encode_shot(story['shots'][i],i,count,spans[i],frames,dest,fps,size)
    print('OWIW_EVENT '+json.dumps({'stage':'editing','completed':0,'total':sum(counts)}),flush=True)
    join_shots(paths,counts,audio,out,fps,size)
    print('OWIW_EDIT_COUNT '+str(sum(counts)),flush=True)
    # Keep encoded segments until final MP4 validates, then release this render cache.
    shutil.rmtree(frames)
