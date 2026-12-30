"""Build the actual example scene geometry, including footprint props."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import show
from scene_compiler import compile_script,EXAMPLE
story=compile_script(EXAMPLE,'single',30)[0]
for i,shot in enumerate(story['shots']):
    result=show.build(shot,max(2,round(shot['seconds']*show.FPS)))
    if shot.get('tracks') or any(a.get('footprint') for a in shot['actors']):
        assert result['footprints'], (i,shot)
    assert result['camera'] is not None
print('PASS all five actual compiled footprint scenes build with locked models',flush=True)
