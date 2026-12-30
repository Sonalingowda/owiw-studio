"""Encode a genuine silent festival motion QA clip, never an episode export."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
from pipeline_utils import valid_png

def encode(frames, output):
    frames, output = Path(frames), Path(output)
    width, height, fps, count = 270, 480, 24, 48
    paths = [frames / f's00_{i:04d}.png' for i in range(1,count+1)]
    if not all(valid_png(p,width,height) for p in paths):
        raise ValueError('All 48 original 270x480 frames must exist and be valid')
    if len({hashlib.sha256(p.read_bytes()).digest() for p in paths}) != count:
        raise ValueError('Duplicate rendered input frame')
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=output.with_suffix('.part.mp4')
    try:
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(fps),'-start_number','1',
                        '-i',str(frames/'s00_%04d.png'),'-frames:v',str(count),'-vf','nlmeans=s=12:p=5:r=11',
                        '-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(temp)],check=True)
        data=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(temp)]))
        streams=data['streams']; assert len(streams)==1 and streams[0]['codec_type']=='video'
        v=streams[0]
        assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(width,height,'24/1',count)
        assert abs(float(v['duration'])-2)<.001
        os.replace(temp,output)
    finally:
        temp.unlink(missing_ok=True)
    print(f'VERIFIED: {count} unique original PNGs, {fps} fps, {width}x{height}, 2 seconds, silent motion QA',flush=True)
if __name__=='__main__':
    encode(sys.argv[1],sys.argv[2])
