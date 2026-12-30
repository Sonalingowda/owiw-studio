"""Check/encode the original Blender frames for a multi-shot silent motion review."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from pipeline_utils import valid_png


def collect_frames(directory, shot_counts, width, height):
    directory = Path(directory)
    paths = [directory / f's{shot:02d}_{frame:04d}.png'
             for shot, count in enumerate(shot_counts)
             for frame in range(1, count + 1)]
    seen = set()
    for path in paths:
        if not valid_png(path, width, height):
            raise ValueError(f'Missing, incomplete or wrong-size frame: {path}')
        digest = hashlib.sha256(path.read_bytes()).digest()
        if digest in seen:
            raise ValueError(f'Duplicate input frame in motion review: {path}')
        seen.add(digest)
    return paths


def encode(directory, output, shot_counts=(48, 48), width=270, height=480, fps=24):
    if not shot_counts or any(count < 1 for count in shot_counts) or fps < 1:
        raise ValueError('Positive frame counts and frame rate required')
    if width < 2 or height < 2 or width % 2 or height % 2:
        raise ValueError('Positive even dimensions required for yuv420p')
    paths = collect_frames(directory, shot_counts, width, height)
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='owiw-cut-', dir=output.parent) as temp:
        temp = Path(temp)
        for i, path in enumerate(paths, 1):
            (temp / f'f{i:06d}.png').symlink_to(path.resolve())
        video = temp / 'review.mp4'
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                        '-framerate', str(fps), '-start_number', '1',
                        '-i', str(temp / 'f%06d.png'), '-frames:v', str(len(paths)),
                        '-vf', 'nlmeans=s=12:p=5:r=11', '-c:v', 'libx264',
                        '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-movflags', '+faststart', '-an', str(video)], check=True)
        streams = json.loads(subprocess.check_output(
            ['ffprobe', '-v', 'error', '-count_frames', '-show_streams',
             '-of', 'json', str(video)]))['streams']
        if len(streams) != 1 or streams[0]['codec_type'] != 'video':
            raise RuntimeError('Expected single silent video stream')
        v = streams[0]
        expected = (width, height, f'{fps}/1', len(paths))
        actual = (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_read_frames']))
        if expected != actual or abs(float(v['duration']) - len(paths)/fps) > .001:
            raise RuntimeError(f'Unexpected media properties: {actual}, expected {expected}')
        os.replace(video, output)
    print(f'VERIFIED {len(paths)} unique source frames, {fps} fps, {width}x{height}, '
          f'{len(paths)/fps:.3f}s, {len(shot_counts)} shots; silent review', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frames')
    parser.add_argument('output')
    parser.add_argument('--counts', nargs='+', type=int, default=[48, 48])
    parser.add_argument('--width', type=int, default=270)
    parser.add_argument('--height', type=int, default=480)
    parser.add_argument('--fps', type=int, default=24)
    args = parser.parse_args()
    encode(args.frames, args.output, args.counts, args.width, args.height, args.fps)
