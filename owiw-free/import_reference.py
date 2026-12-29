"""Import the original approved audio and timing from your existing owiw-free ZIP."""
import argparse, hashlib, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('zip',type=pathlib.Path);a=p.parse_args()
 out=ROOT/'assets/narration';out.mkdir(parents=True,exist_ok=True)
 expected={'audio.wav':'wasted_hours.wav','timing.json':'wasted_hours.timing.json'}
 with zipfile.ZipFile(a.zip) as z:
  for old,new in expected.items():
   key=next((n for n in z.namelist() if n.endswith('/work/wasted_hours/'+old)),None)
   if not key: raise ValueError(f'Missing {old} in approved ZIP')
   data=z.read(key); digest=hashlib.sha256(data).hexdigest()
   from reference_hashes import HASHES
   if digest!=HASHES[new]: raise ValueError(f'Audio/timing is not the approved revision: {new}')
   f=out/new
   if f.exists() and f.read_bytes()!=data: raise ValueError(f'Refusing to replace {f}')
   f.write_bytes(data); print(f'{f} {digest}')
if __name__=='__main__': main()
