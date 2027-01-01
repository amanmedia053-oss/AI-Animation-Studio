#!/usr/bin/env python3
"""Convert a story brief into a validated, renderer-neutral scene plan.

This is a deterministic planning foundation, not an LLM screenplay writer.
It deliberately does not invoke Blender or render media.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"

def split_beats(story: str) -> list[str]:
    beats = [part.strip() for part in re.split(r"(?<=[.!?؟۔])\s+|\n+", story.strip()) if part.strip()]
    return beats or [story.strip()]

def infer_environment(text: str) -> str:
    rules = [
        (("sea", "ocean", "underwater", "سمندر", "بحر"), "underwater_world"),
        (("forest", "wood", "jungle", "ځنګل"), "forest"),
        (("city", "street", "town", "ښار", "کوڅه"), "city_street"),
        (("house", "room", "home", "کور", "کوټه"), "interior_home"),
        (("mountain", "hill", "غر", "غرونه"), "mountain_landscape"),
        (("desert", "صحرا", "دښته"), "desert"),
    ]
    lowered = text.casefold()
    for words, environment in rules:
        if any(word in lowered for word in words):
            return environment
    return "story_defined_environment"

def infer_camera(index: int) -> str:
    return ("wide_establishing", "medium_character", "close_up_detail", "tracking")[(index - 1) % 4]

def build_plan(story: str, title: str = "Untitled story", language: str = "auto") -> dict[str, Any]:
    if not story or not story.strip():
        raise ValueError("Story brief must not be empty.")
    beats = split_beats(story)
    scenes = []
    for index, beat in enumerate(beats, 1):
        scenes.append({
            "scene_id": f"scene_{index:03d}",
            "beat_index": index,
            "summary": beat,
            "environment_key": infer_environment(beat),
            "characters": [],
            "props": [],
            "actions": [{"actor": "unassigned", "description": beat, "motion_quality": "natural"}],
            "camera": {"shot_type": infer_camera(index), "movement": "motivated_smooth"},
            "lighting": {"style": "cinematic", "key": "environment_appropriate"},
            "dialogue": [],
            "narration": beat,
            "duration_seconds": 5.0,
            "assets_required": [],
            "status": "needs_asset_and_character_assignment",
        })
    return {
        "schema_version": SCHEMA_VERSION,
        "title": title,
        "source_language": language,
        "story_brief": story.strip(),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "planning_mode": "deterministic_foundation",
        "scene_count": len(scenes),
        "scenes": scenes,
        "validation": {
            "renderer_neutral": True,
            "requires_character_assignment": True,
            "requires_asset_generation": True,
            "ready_to_render": False,
        },
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Build a renderer-neutral scene plan without rendering.")
    parser.add_argument("--story", required=True)
    parser.add_argument("--title", default="Untitled story")
    parser.add_argument("--language", default="auto")
    parser.add_argument("--output", default="output/story_plan.json")
    args = parser.parse_args()
    plan = build_plan(args.story, args.title, args.language)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"STORY_PLAN_OK scenes={plan['scene_count']} render_ready=false output={target}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
