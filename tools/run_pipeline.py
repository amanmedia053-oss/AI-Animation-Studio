#!/usr/bin/env python3
"""Python orchestration layer for the Blender -> FFmpeg animation pipeline."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the code-first 3D animation pipeline.")
    parser.add_argument("--blender-bin", default="blender")
    parser.add_argument("--output-dir", default="output")
    parser.add_argument(
        "--story",
        default="A realistic silver-blue fish swims naturally through a cinematic underwater world.",
        help="Story brief recorded with this render.",
    )
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--frames", type=int, default=240)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parents[1]
    output = (root / args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)

    blender = shutil.which(args.blender_bin)
    if not blender:
        raise SystemExit(f"Blender executable not found: {args.blender_bin}")

    # Python owns the job: record the brief, launch Blender, validate frames,
    # and ask FFmpeg to produce the final MP4.
    plan = {
        "story": args.story,
        "pipeline": ["Python orchestration", "Blender Python (bpy)", "FFmpeg"],
        "fps": args.fps,
        "frames": args.frames,
        "duration_seconds": round(args.frames / args.fps, 3),
        "shots": [{"shot": 1, "start_frame": 1, "end_frame": args.frames, "description": args.story}],
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "planned",
    }
    plan_path = output / "story_plan.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    env = os.environ.copy()
    env.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
    env.setdefault("MESA_LOADER_DRIVER_OVERRIDE", "llvmpipe")
    env.setdefault("EGL_PLATFORM", "surfaceless")

    command = [
        blender, "--background", "--factory-startup", "--threads", "2",
        "--python", str(root / "blender" / "create_demo.py"),
        "--", "--output-dir", str(output),
    ]
    print("Python pipeline: launching Blender", flush=True)
    subprocess.run(command, cwd=root, env=env, check=True)

    expected = [output / f"frame_{frame:04d}.png" for frame in range(1, args.frames + 1)]
    missing = [str(path) for path in expected if not path.is_file() or path.stat().st_size == 0]
    if missing:
        raise SystemExit(f"Blender render incomplete; {len(missing)} frame(s) missing. First: {missing[:5]}")

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise SystemExit("FFmpeg and ffprobe must be installed on the runner.")

    video = output / "animation.mp4"
    encode = [
        ffmpeg, "-hide_banner", "-y", "-framerate", str(args.fps),
        "-start_number", "1", "-i", str(output / "frame_%04d.png"),
        "-frames:v", str(args.frames), "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video),
    ]
    subprocess.run(encode, cwd=root, check=True)

    duration_text = subprocess.check_output(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
        text=True,
    ).strip()
    duration = float(duration_text)
    expected_duration = args.frames / args.fps
    if not video.is_file() or video.stat().st_size == 0 or abs(duration - expected_duration) > 0.2:
        raise SystemExit(f"MP4 validation failed: duration={duration:.3f}s, expected={expected_duration:.3f}s")

    plan["status"] = "completed"
    plan["video"] = str(video.relative_to(root))
    plan["verified_duration_seconds"] = round(duration, 3)
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"PIPELINE_SUCCESS video={video} duration={duration:.2f}s size={video.stat().st_size}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        print(f"Pipeline command failed with exit code {exc.returncode}: {exc.cmd}", file=sys.stderr)
        raise
