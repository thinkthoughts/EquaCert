#!/usr/bin/env python3
"""Compare every checked-out Lake package with lake-manifest.json. usage: lake_pins.py LEAN_DIR"""
import json, subprocess, sys
from pathlib import Path
r = Path(sys.argv[1]); bad = 0
for p in json.load(open(r / "lake-manifest.json"))["packages"]:
    d = r / ".lake/packages" / p["name"].strip("«»")
    got = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() if d.is_dir() else "absent"
    ok = got == p["rev"]; bad += not ok
    print("ok " if ok else "BAD", p["name"], got)
sys.exit(bad > 0)
