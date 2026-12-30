"""Render a story against an existing narrator WAV and shot-duration JSON.
No model download or speech synthesis. Requires Blender and FFmpeg on PATH.
Use --resume only with the same story, durations, and render settings.
"""
import argparse, json, math, os, pathlib, subprocess, tempfile, wave, re

ROOT = pathlib.Path(__file__).resolve().parent
FPS = int(os.environ.get('OWIW_FPS', '24'))

def stamp(s):
    centis = round(s * 100)
    return f'{centis//360000}:{centis//6000%60:02}:{centis//100%60:02}.{centis%100:02}'

def groups(text):
    words = text.split()
    return [' '.join(words[i:i+3]) for i in range(0, len(words), 3)]

def highlight(text):
    # Select one key term per phrase; other words retain the readable white style.
    pattern=r"\b(weird|forever|midnight|clock|wish|disappearing|wave|dam|crack|flood|hero|2026|2027|mistake)\b"
    return re.sub(pattern,lambda m:r'{\c&H0000FFFF&}'+m.group()+r'{\c}',text,count=1,flags=re.I)
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('story', type=pathlib.Path)
    p.add_argument('timing', type=pathlib.Path)
    p.add_argument('audio', type=pathlib.Path)
    p.add_argument('frames', type=pathlib.Path)
    p.add_argument('output', type=pathlib.Path)
    p.add_argument('--resume', action='store_true')
    p.add_argument('--encode-only', action='store_true')
    p.add_argument('--captions', type=pathlib.Path, help='Optional exact phrase timing JSON')
    p.add_argument('--output-size', choices=['540:960','720:1280','1080:1920'], default='540:960')
    p.add_argument('--interpolate', action='store_true', help='Motion interpolate low-fps source before burning captions; not native animation')
    p.add_argument('--audio-cues', type=pathlib.Path, help='Optional JSON list of local licensed SFX files')
    p.add_argument('--stills', action='store_true')
    args = p.parse_args()
    story = json.loads(args.story.read_text()); shots = story['shots']
    durations = json.loads(args.timing.read_text())
    if not durations or len(shots) != len(durations) or not all(math.isfinite(d) and d > 0 and abs(round(d*FPS)-d*FPS)<.001 for d in durations):
        raise ValueError('Timing must contain one positive duration per shot, aligned to target frame rate')
    with wave.open(str(args.audio), 'rb') as w:
        audio_duration=w.getnframes()/w.getframerate()
    if abs(audio_duration-sum(durations)) > 1/FPS: raise ValueError('Audio and shot durations disagree')
    args.frames.mkdir(parents=True, exist_ok=True)
    if not args.encode_only:
        cmd=['blender','-b','--python-exit-code','1','--python',str(ROOT/'episode.py'),'--',str(args.story.resolve()),str(args.timing.resolve()),str(args.frames.resolve())]
        if args.resume: cmd.append('--resume')
        if args.stills: cmd.append('--stills')
        subprocess.run(cmd, check=True)
        if args.stills: return
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='owiw-encode-') as td:
        temp=pathlib.Path(td)
        idx=0; start=0.; events=[]
        for i,(shot,duration) in enumerate(zip(shots,durations)):
            count=round(duration*FPS)
            for k in range(1,count+1):
                frame=args.frames/f's{i:02d}_{k:04d}.png'
                if not frame.is_file() or frame.stat().st_size == 0: raise FileNotFoundError(frame)
                (temp/f'{idx:05d}.png').symlink_to(frame.resolve()); idx+=1
            parts=groups(shot['say']); total=sum(map(len,parts))
            lead=float(shot.get('narration',{}).get('pause_before',.15)); tail=float(shot.get('narration',{}).get('pause_after',.9 if i==len(shots)-1 else .35))
            length=max(.1,duration-lead-tail); at=start+lead
            for part in parts:
                end=min(start+duration,at+length*len(part)/total)
                safe=part.replace('\\','').replace('{','').replace('}','')
                events.append(f'Dialogue: 0,{stamp(at)},{stamp(end)},Default,,0,0,0,,{highlight(safe)}')
                at=end
            start+=duration
        if args.captions:
            events=[]; prev=0
            for cue in json.loads(args.captions.read_text()):
                a,b=float(cue['start']),float(cue['end'])
                if not prev<=a<b<=sum(durations)+.001: raise ValueError('Invalid caption timing')
                safe=cue['text'].replace(chr(92),'').replace('{','').replace('}','').replace(chr(10),' ')
                events.append(f'Dialogue: 0,{stamp(a)},{stamp(b)},Default,,0,0,0,,{highlight(safe)}')
                prev=b
        hold=min(3,max(.2,float(story.get('end_hold',.6))))
        if story.get('end_text'):
            end=sum(durations); safe=str(story['end_text']).replace(chr(92),'').replace('{','').replace('}','')
            events.append(f'Dialogue: 1,{stamp(end-hold)},{stamp(end)},End,,0,0,0,,{safe}')
        (temp/'captions.ass').write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,34,&H00FFFFFF,&H0000FFFF,&H00000000,&H70000000,-1,0,0,0,100,100,0,0,1,3,1,2,36,36,225,1
Style: End,DejaVu Sans,36,&H00FFDD99,&H0000FFFF,&H00000000,&H70000000,-1,0,0,0,100,100,0,0,1,3,1,5,44,44,70,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(events)+'\n',encoding='utf8')
        cmd=['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','%05d.png','-i',str(args.audio.resolve())]
        if args.audio_cues:
            cues=json.loads(args.audio_cues.read_text())
            filters=[]
            for i,cue in enumerate(cues,2):
                path=(args.audio_cues.parent/cue['file']).resolve()
                at=float(cue['at']); gain=float(cue.get('gain_db',-20))
                if not path.is_file() or not 0<=at<sum(durations) or not -60<=gain<=0 or not cue.get('license'): raise ValueError('Invalid local sound cue')
                cmd.extend(['-i',str(path)])
                filters.append(f'[{i}:a]aresample=24000,adelay={round(at*1000)}:all=1,volume={gain}dB[s{i}]')
            if cues:
                mix='[1:a]'+''.join(f'[s{i}]' for i in range(2,len(cues)+2))
                filters.append(mix+f'amix=inputs={len(cues)+1}:duration=first:normalize=0,alimiter=limit=0.95[a]')
                cmd.extend(['-filter_complex',';'.join(filters),'-map','0:v','-map','[a]'])
        black=f",drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='gte(t,{sum(durations)-hold:.4f})'" if story.get('black_cut') else ''
        denoise=os.environ.get('OWIW_DENOISE','1.8:1.8:3:3')
        motion=''
        if args.interpolate and FPS<24:
            motion=(',minterpolate=fps=24:mi_mode=mci:mc_mode=obmc:me_mode=bidir:'
                    'me=ds:search_param=8:scd=fdiff:scd_threshold=5,'
                    f'tpad=stop_mode=clone:stop_duration=0.3,settb=expr=1/24,setpts=N,trim=duration={sum(durations):.9f}')
        cmd.extend(['-vf',f'hqdn3d={denoise}{motion},scale={args.output_size}:flags=lanczos{black},subtitles=captions.ass,fps=24','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(args.output.resolve())])
        subprocess.run(cmd,cwd=temp,check=True)
    print(f'Rendered {idx} native frames, {sum(durations):.3f} s: {args.output}')

if __name__=='__main__': main()

