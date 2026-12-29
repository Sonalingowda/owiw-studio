from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
dist=root/'dist'
def pack(out, entries):
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        for path, name in entries:
            if path.is_file():
                z.write(path,name)
with_native=[(p,p.name) for p in (root/'native-video').glob('*') if p.is_file()]+[(p,'canon/'+p.name) for p in (dist/'reference').glob('*.png')]
pack(dist/'OWIW-Native-Video.zip',with_native)
files=[root/'README.md',root/'server.py',root/'voice_engine.py',root/'Start OWIW.command',root/'scripts/package.py']
files+=list((root/'native-video').glob('*.py'))+list((root/'native-video').glob('*.md'))
files += [p for p in dist.rglob('*') if p.is_file() and p.suffix!='.zip' and p.suffix!='.mp4']
pack(dist/'OWIW-Studio.zip',[(p,p.relative_to(root).as_posix()) for p in files])
print('Created both download packs.')
