"""Render a story against an existing narrator WAV and shot-duration JSON.
No model download or speech synthesis. Requires Blender and FFmpeg on PATH.
Use --resume only with the same story, durations, and render settings.
"""
import argparse, json, math, os, pathlib, subprocess, tempfile, wave

ROOT = pathlib.Path(__file__).resolve().parent
FPS = 12

def stamp(s):
    centis = round(s * 100)
    return f'{centis//360000}:{centis//6000%60:02}:{centis//100%60:02}.{centis%100:02}'

def groups(text):
    words = text.split()
    return [' '.join(words[i:i+3]) for i in range(0, len(words), 3)]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('story', type=pathlib.Path)
    p.add_argument('timing', type=pathlib.Path)
    p.add_argument('audio', type=pathlib.Path)
    p.add_argument('frames', type=pathlib.Path)
    p.add_argument('output', type=pathlib.Path)
    p.add_argument('--resume', action='store_true')
    p.add_argument('--encode-only', action='store_true')
    args = p.parse_args()
    story = json.loads(args.story.read_text()); shots = story['shots']
    durations = json.loads(args.timing.read_text())
    if not durations or len(shots) != len(durations) or not all(math.isfinite(d) and d > 0 and abs(round(d*FPS)-d*FPS)<.001 for d in durations):
        raise ValueError('Timing must contain one positive duration per shot, aligned to 12 fps')
    with wave.open(str(args.audio), 'rb') as w:
        audio_duration=w.getnframes()/w.getframerate()
    if abs(audio_duration-sum(durations)) > 1/FPS: raise ValueError('Audio and shot durations disagree')
    args.frames.mkdir(parents=True, exist_ok=True)
    if not args.encode_only:
        cmd=['blender','-b','--python-exit-code','1','--python',str(ROOT/'episode.py'),'--',str(args.story.resolve()),str(args.timing.resolve()),str(args.frames.resolve())]
        if args.resume: cmd.append('--resume')
        subprocess.run(cmd, check=True)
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
            lead=.15; tail=.9 if i==len(shots)-1 else .35
            length=max(.1,duration-lead-tail); at=start+lead
            for part in parts:
                end=min(start+duration,at+length*len(part)/total)
                safe=part.replace('\\','').replace('{','').replace('}','')
                events.append(f'Dialogue: 0,{stamp(at)},{stamp(end)},Default,,0,0,0,,{safe}')
                at=end
            start+=duration
        (temp/'captions.ass').write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,34,&H00FFFFFF,&H0000FFFF,&H00000000,&H70000000,-1,0,0,0,100,100,0,0,1,3,1,2,36,36,225,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(events)+'\n',encoding='utf8')
        subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i','%05d.png','-i',str(args.audio.resolve()),'-vf','nlmeans=s=6:p=5:r=9,hqdn3d=1.8:1.8:3:3,scale=540:960:flags=lanczos,subtitles=captions.ass,fps=24','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(args.output.resolve())],cwd=temp,check=True)
    print(f'Rendered {idx} native frames, {sum(durations):.3f} s: {args.output}')

if __name__=='__main__': main()
