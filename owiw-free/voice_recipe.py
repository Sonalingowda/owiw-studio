"""Offline narration using the exact recovered recipe from the user's approved preview.

Models are deliberately not distributed; install optional requirements and place the two
official model files under --models. Verification reproduces the first approved line
and compares high-pass waveform correlation against the locally imported sample.
"""
import argparse, hashlib, json, os, pathlib, subprocess
ROOT=pathlib.Path(__file__).resolve().parent
VOICE='am_puck'; SPEED=.92; PITCH=1.10
MODEL_FILES={
 'kokoro-v1.0.int8.onnx':'6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb',
 'voices-v1.0.bin':'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'}
def load_model(models):
    from kokoro_onnx import Kokoro
    import onnxruntime as ort
    for n,digest in MODEL_FILES.items():
        p=models/n
        if not p.is_file():raise ValueError(f'Missing approved model: {p}')
        with p.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=digest:raise ValueError(f'Different approved model: {p}')
    opts=ort.SessionOptions();opts.intra_op_num_threads=max(1,int(os.environ.get('OWIW_VOICE_THREADS','2')));opts.inter_op_num_threads=1
    sess=ort.InferenceSession(str(models/'kokoro-v1.0.int8.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
    return Kokoro.from_session(sess,str(models/'voices-v1.0.bin'))
def synthesize(k,text,out):
    import soundfile as sf
    import tempfile
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        raw=pathlib.Path(td)/'raw.wav';a,sr=k.create(text,voice=VOICE,speed=SPEED,lang='en-us')
        sf.write(raw,a,sr)
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',f'asetrate={int(sr*PITCH)},aresample={sr},atempo={1/PITCH}',str(out)],check=True)
    return sf.info(out).duration
def verify(k,reference,out):
    import soundfile as sf
    import numpy as np
    text=json.loads((ROOT/'stories/wasted_hours.json').read_text())['shots'][0]['say']
    synthesize(k,text,out)
    a,sr=sf.read(out);b,rs=sf.read(reference)
    if sr!=rs or a.ndim!=1 or b.ndim!=1:raise ValueError('Reference WAV sample format mismatch')
    x=np.diff(a);y=np.diff(b[:round(2.9166667*sr)])
    n=1<<(len(x)+len(y)-1).bit_length()
    r=np.fft.irfft(np.fft.rfft(y,n)*np.conj(np.fft.rfft(x,n)),n)
    end=len(y)-len(x)+1
    if end<=0:raise ValueError('Reproduced take exceeds reference shot')
    lag=int(np.argmax(r[:end]));z=y[lag:lag+len(x)]
    corr=float(np.dot(z,x)/np.sqrt(np.dot(z,z)*np.dot(x,x)))
    if not np.isfinite(corr) or corr<.98:raise ValueError(f'Voice verification failed: correlation {corr:.5f}')
    return {'correlation':corr,'lag_seconds':lag/sr,'recipe':{'voice':VOICE,'speed':SPEED,'pitch_ratio':PITCH}}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('story',type=pathlib.Path);p.add_argument('--models',type=pathlib.Path,required=True);p.add_argument('--reference',type=pathlib.Path,default=ROOT/'assets/narration/wasted_hours.wav');p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True);k=load_model(a.models)
    result=verify(k,a.reference,a.output/'verification.wav');print(json.dumps(result),flush=True)
    story=json.loads(a.story.read_text());times=[]
    for i,shot in enumerate(story['shots'],1):
        seconds=synthesize(k,shot['say'],a.output/f'take{i}.wav');times.append(seconds);print(i,seconds,flush=True)
    (a.output/'durations.json').write_text(json.dumps(times));(a.output/'verification.json').write_text(json.dumps(result))
if __name__=='__main__':main()
