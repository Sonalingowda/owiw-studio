"""Portable checkpoint for locally generated episode narration.

An explicit import verifies story, recipe, timing and file integrity. The metadata
is not a biometric voice-identification or provenance proof.
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import soundfile as sf
from make import sha256_file, MODEL_SHA256


def story_digest(story):
    return hashlib.sha256(json.dumps(story, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode()).hexdigest()


def write_metadata(path, story, durations, spans, *, voice, pitch, fps, rate):
    path = Path(path)
    meta = dict(version=1, story_sha256=story_digest(story),
                audio_sha256=sha256_file(path / 'audio.wav'),
                model_sha256=MODEL_SHA256, voice=voice, pitch_ratio=pitch,
                fps=fps, sample_rate=rate, durations=durations, speech_spans=spans,
                captions='estimated')
    (path / 'narration.json').write_text(json.dumps(meta), encoding='utf-8')
    return meta


def read_bundle(path, story, *, voice, pitch, fps, rate):
    path = Path(path)
    meta = json.loads((path / 'narration.json').read_text(encoding='utf-8'))
    expected = dict(version=1, story_sha256=story_digest(story),
                    model_sha256=MODEL_SHA256, voice=voice, pitch_ratio=pitch,
                    fps=fps, sample_rate=rate)
    for key, value in expected.items():
        if meta.get(key) != value:
            raise ValueError(f'Narration bundle mismatch: {key}')
    wav = path / 'audio.wav'
    if meta.get('audio_sha256') != sha256_file(wav):
        raise ValueError('Narration bundle audio checksum mismatch')
    durations, spans = meta['durations'], meta['speech_spans']
    if len(durations) != len(story['shots']) or len(spans) != len(durations):
        raise ValueError('Narration bundle shot count mismatch')
    for shot, duration, span in zip(story['shots'], durations, spans):
        if not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
            raise ValueError('Invalid narration duration')
        if abs(duration * fps - round(duration * fps)) > 1e-5:
            raise ValueError('Narration bundle timing does not match frame rate')
        if not isinstance(span, list) or len(span) != 2 or not all(
                isinstance(n, (int, float)) and math.isfinite(n) and n >= 0 for n in span):
            raise ValueError('Invalid narration speech span')
        lead, length = span
        if lead + length > duration + 1e-6 or (bool(shot['say'].strip()) != (length > 0)):
            raise ValueError('Speech span does not match shot')
    info = sf.info(wav)
    if info.format != 'WAV' or info.samplerate != rate or info.channels != 1:
        raise ValueError('Narration bundle must be mono WAV at specified sample rate')
    expected_samples = sum(round(d * rate) for d in durations)
    if abs(info.frames - expected_samples) > 1:
        raise ValueError('Narration bundle audio duration mismatch')
    audio, _ = sf.read(wav)
    if not np.isfinite(audio).all() or (any(s['say'].strip() for s in story['shots']) and not np.any(audio)):
        raise ValueError('Narration bundle audio is nonfinite or silent')
    return meta
