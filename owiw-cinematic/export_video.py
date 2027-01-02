"""Streaming movie export: genuine PNG frames only, bounded memory, atomic checked MP4.
The preview command uses an explicit frame window and the original approved narration mix.
"""
import argparse, json, os, subprocess, tempfile, math
from pathlib import Path
import soundfile as sf
from pipeline_utils import valid_png

def loudnorm_filter(audio_path):
    """Measure and return a two-pass EBU R128 loudnorm filter for the mix."""
    try:
        samples, _ = sf.read(audio_path, always_2d=False)
        if len(samples) and float(abs(samples).max()) < 1e-12:
            return 'anull'
    except (OSError, RuntimeError, ValueError):
        pass
    cmd = ['ffmpeg', '-hide_banner', '-nostats', '-i', str(audio_path),
           '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json',
           '-f', 'null', '-']
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            check=True, text=True)
    text = result.stderr
    end = text.rfind('}')
    start = text.rfind('{', 0, end + 1)
    if start < 0 or end < start:
        raise RuntimeError('ffmpeg loudnorm measurement missing JSON')
    measured = json.loads(text[start:end + 1])
    fields = ('input_i', 'input_tp', 'input_lra', 'input_thresh', 'target_offset')
    if any(name not in measured for name in fields):
        raise RuntimeError('ffmpeg loudnorm measurement incomplete')
    # A silent test/preview track has no finite integrated loudness. Passing
    # -inf back into loudnorm makes FFmpeg reject the filter configuration;
    # retain the target loudness in a safe one-pass fallback instead.
    try:
        if any(not math.isfinite(float(measured[name])) for name in fields):
            return 'loudnorm=I=-14:TP=-1:LRA=11:print_format=summary'
    except (TypeError, ValueError):
        return 'loudnorm=I=-14:TP=-1:LRA=11:print_format=summary'
    return ('loudnorm=I=-14:TP=-1:LRA=11:linear=true:'
            f"measured_I={measured['input_i']}:"
            f"measured_TP={measured['input_tp']}:"
            f"measured_LRA={measured['input_lra']}:"
            f"measured_thresh={measured['input_thresh']}:"
            f"offset={measured['target_offset']}:print_format=summary")

def shot_plan(durs, fps, shot=None, first=1, last=None):
    if not isinstance(fps,int) or not 1<=fps<=60: raise ValueError('fps must be 1..60')
    if not durs or any(not math.isfinite(d) or d<=0 for d in durs): raise ValueError('invalid duration list')
    counts=[round(d*fps) for d in durs]
    if min(counts)<1: raise ValueError('shot is shorter than a frame')
    if shot is None:
        if first!=1 or last is not None: raise ValueError('frame range requires a selected shot')
        return [(i,0,n,n) for i,n in enumerate(counts)]
    if not 0<=shot<len(counts): raise ValueError('shot index out of range')
    end=counts[shot] if last is None else last
    if not 1<=first<=end<=counts[shot]: raise ValueError('frame range out of shot bounds')
    return [(shot,first-1,end,counts[shot])]

def verify_mp4(path,width,height,fps,frames):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
    v=next(s for s in data['streams'] if s['codec_type']=='video')
    a=next(s for s in data['streams'] if s['codec_type']=='audio')
    numerator,denominator=map(int,v['avg_frame_rate'].split('/'))
    if (v['width'],v['height'])!=(width,height) or numerator/denominator!=fps: raise ValueError('wrong export size or fps')
    if int(v['nb_frames'])!=frames: raise ValueError(f"frame count mismatch: {v['nb_frames']} vs {frames}")
    if abs(float(v['duration'])-frames/fps)>1/fps: raise ValueError('video duration mismatch')
    if abs(float(a['duration'])-frames/fps)>max(.08,1/fps): raise ValueError('audio duration mismatch')
    return data

def stream_export(story,durs,spans,frames,audio,out,fps,*,output_size,source_size,shot=None,first=1,last=None,preview=False):
    from build import compose_frame
    if len(story['shots'])!=len(durs) or len(spans)!=len(durs): raise ValueError('timeline mismatch')
    fw,fh=source_size; w,h=output_size
    if min(fw,fh,w,h)<2 or w%2 or h%2 or fw*h!=fh*w: raise ValueError('valid matching aspect ratios required; even export size')
    if not preview and (shot is not None or first!=1 or last is not None): raise ValueError('only explicitly labeled previews may export partial sequences')
    if not preview and not all(abs(d*fps-round(d*fps))<1e-5 for d in durs): raise ValueError('production timing must be quantized to actual render fps')
    plan=shot_plan(durs,fps,shot,first,last)
    frames=Path(frames); out=Path(out)
    if preview and 'preview' not in out.stem.lower(): raise ValueError('partial or QA outputs must include preview in the filename')
    expected=sum(end-start for _,start,end,_ in plan)
    # Never substitute missing frames or report a partial video as a complete movie.
    for i,start,end,_ in plan:
        variants=['','_b'] if story['shots'][i].get('split') else ['']
        for k in range(start,end):
            for suffix in variants:
                p=frames/f's{i:02d}{suffix}_{k+1:04d}.png'
                if not valid_png(p,fw,fh): raise ValueError(f'Missing/corrupt/wrong size frame: {p}')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='owiw-export-',dir=out.parent) as tmp:
        temp=Path(tmp)
        # Slice actual approved mix for previews, with sub-frame original offset.
        # Full exports use the source file unchanged.
        audio_path=Path(audio).resolve()
        if preview:
            import numpy as np
            samples,sr=sf.read(audio_path)
            clips=[]
            for i,start,end,_ in plan:
                begin=round((sum(durs[:i])+start/fps)*sr)
                length=round((end-start)/fps*sr)
                segment=samples[begin:begin+length]
                if len(segment)<length:
                    segment=np.pad(segment,((0,length-len(segment)),)+((0,0),)*(segment.ndim-1))
                clips.append(segment)
            audio_path=temp/'selected.wav'; sf.write(audio_path,np.concatenate(clips),sr)
        temporary=temp/'encoded.mp4'; log=temp/'ffmpeg.log'
        # A modest spatial denoise is optional for noisy CPU QA; no fake upscaling claim.
        prefix='hqdn3d=1.5:1.5:3:3,' if preview else ''
        grade=f'{prefix}scale={w}:{h}:flags=lanczos,eq=contrast=1.04:saturation=1.10'
        # No temporary edited PNG tree: only one composed frame per iteration.
        audio_filter = loudnorm_filter(audio_path)
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{fw}x{fh}',
             '-r',str(fps),'-i','pipe:0','-i',str(audio_path),'-map','0:v','-map','1:a',
             '-vf',grade,'-r',str(fps),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p',
             '-af',audio_filter,'-ar','48000','-c:a','aac','-b:a','192k',
             '-t',f'{expected/fps:.9f}','-movflags','+faststart',str(temporary)]
        with open(log,'wb') as err:
            proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=err)
            try:
                for i,start,end,count in plan:
                    for k in range(start,end):
                        image=compose_frame(story['shots'][i],i,k,count,*spans[i],str(frames),fps=fps)
                        proc.stdin.write(image.tobytes())
                    print(f'EDITED SHOT {i}: frames {start+1}–{end}',flush=True)
                    print('OWIW_EDIT_COUNT '+str(end-start),flush=True)
                proc.stdin.close()
                if proc.wait()!=0: raise RuntimeError('FFmpeg failed')
            except BaseException:
                if proc.stdin and not proc.stdin.closed:
                    try: proc.stdin.close()
                    except BrokenPipeError: pass
                if proc.poll() is None: proc.terminate(); proc.wait()
                print(log.read_text(errors='replace'))
                raise
        verify_mp4(temporary,w,h,fps,expected)
        os.replace(temporary,out)
    print(f'VERIFIED {out}: {expected} real frames, {fps}fps, {w}x{h}',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Export an explicitly labeled actual-frame motion preview')
    p.add_argument('story');p.add_argument('narration');p.add_argument('audio');p.add_argument('frames');p.add_argument('out')
    p.add_argument('--fps',type=int,required=True);p.add_argument('--size',nargs=2,type=int,required=True)
    p.add_argument('--shot',type=int,required=True);p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int)
    args=p.parse_args()
    story=json.loads(Path(args.story).read_text());n=json.loads(Path(args.narration).read_text())
    stream_export(story,n['durations'],n['speech_spans'],args.frames,args.audio,args.out,args.fps,
                  output_size=tuple(args.size),source_size=tuple(args.size),shot=args.shot,first=args.first,last=args.last,preview=True)
