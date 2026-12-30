#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from script.validator import validate_file

parser = argparse.ArgumentParser(description="Validate an OWIW plain-text script")
parser.add_argument("script")
args = parser.parse_args()
story, errors = validate_file(args.script)
if errors:
    for error in errors:
        print(f"ERROR: {error}")
    raise SystemExit(1)
print(f"OK: {len(story['shots'])} shots; estimated {sum(s['seconds'] for s in story['shots']):.2f}s")
