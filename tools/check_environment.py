#!/usr/bin/env python3
"""Fail-fast verification for the cloud animation toolchain."""
from __future__ import annotations

import importlib
import shutil
import subprocess
import sys

MODULES = ("numpy", "scipy", "PIL", "pydantic", "yaml", "soundfile", "pydub", "opentimelineio")
missing = []
for name in MODULES:
    try:
        module = importlib.import_module(name)
        print(f"PYTHON_OK {name} {getattr(module, '__version__', 'available')}")
    except Exception as exc:
        missing.append((name, str(exc)))
        print(f"PYTHON_MISSING {name}: {exc}", file=sys.stderr)

for executable in ("blender", "ffmpeg", "ffprobe", "sox", "rubberband"):
    path = shutil.which(executable)
    if path:
        print(f"TOOL_OK {executable} {path}")
    elif executable in ("blender", "ffmpeg", "ffprobe"):
        missing.append((executable, "required executable not found"))
        print(f"TOOL_MISSING {executable}", file=sys.stderr)
    else:
        print(f"TOOL_OPTIONAL_MISSING {executable}")

if missing:
    raise SystemExit(f"Environment verification failed: {missing}")
print("ANIMATION_ENVIRONMENT_READY")
