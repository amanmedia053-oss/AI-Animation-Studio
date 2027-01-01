#!/usr/bin/env python3
"""Create validated, renderer-neutral 3D character and rig blueprints.

This module describes production requirements; it does not claim to generate
meshes, skin weights, or a finished Blender rig yet. It never renders.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"

# Parent relationships form a reusable humanoid skeleton specification.
HUMANOID_BONES = [
    ("root", None, "root"),
    ("pelvis", "root", "body"),
    ("spine_01", "pelvis", "body"),
    ("spine_02", "spine_01", "body"),
    ("chest", "spine_02", "body"),
    ("neck", "chest", "head"),
    ("head", "neck", "head"),
    ("jaw", "head", "face"),
    ("eye.L", "head", "face"), ("eye.R", "head", "face"),
    ("shoulder.L", "chest", "arm"), ("upper_arm.L", "shoulder.L", "arm"),
    ("forearm.L", "upper_arm.L", "arm"), ("hand.L", "forearm.L", "hand"),
    ("shoulder.R", "chest", "arm"), ("upper_arm.R", "shoulder.R", "arm"),
    ("forearm.R", "upper_arm.R", "arm"), ("hand.R", "forearm.R", "hand"),
    ("thigh.L", "pelvis", "leg"), ("shin.L", "thigh.L", "leg"),
    ("foot.L", "shin.L", "foot"), ("toe.L", "foot.L", "foot"),
    ("thigh.R", "pelvis", "leg"), ("shin.R", "thigh.R", "leg"),
    ("foot.R", "shin.R", "foot"), ("toe.R", "foot.R", "foot"),
]

PROPORTION_PRESETS = {
    "realistic_adult": {
        "unit": "head_heights",
        "total_height": 7.5,
        "shoulder_width": 2.0,
        "pelvis_width": 1.35,
        "torso_length": 2.6,
        "arm_span": 7.3,
        "leg_length": 3.8,
        "stylization": 0.0,
    },
    "realistic_child": {
        "unit": "head_heights",
        "total_height": 5.5,
        "shoulder_width": 1.65,
        "pelvis_width": 1.45,
        "torso_length": 2.1,
        "arm_span": 5.4,
        "leg_length": 2.5,
        "stylization": 0.0,
    },
}

def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    if not slug:
        raise ValueError("Character name must contain letters or numbers.")
    return slug[:48]

def build_character_blueprint(
    name: str,
    age_style: str = "realistic_adult",
    description: str = "",
    language: str = "auto",
) -> dict[str, Any]:
    if age_style not in PROPORTION_PRESETS:
        raise ValueError(f"Unsupported proportion preset: {age_style}")
    if not name or not name.strip():
        raise ValueError("Character name is required.")

    bones = [
        {"name": bone, "parent": parent, "role": role}
        for bone, parent, role in HUMANOID_BONES
    ]
    bone_names = {bone["name"] for bone in bones}
    for bone in bones:
        if bone["parent"] is not None and bone["parent"] not in bone_names:
            raise ValueError(f"Invalid parent for bone {bone['name']}")

    return {
        "schema_version": SCHEMA_VERSION,
        "character_id": slugify(name),
        "display_name": name.strip(),
        "description": description.strip(),
        "source_language": language,
        "visual_target": "photorealistic_human",
        "proportions": dict(PROPORTION_PRESETS[age_style]),
        "anatomy_requirements": {
            "anatomical_symmetry": True,
            "separate_fingers": True,
            "deformable_shoulders_and_hips": True,
            "natural_joint_limits": True,
            "skin_material": "physically_based_subsurface_scattering",
            "eyes": "separate_wet_cornea_and_iris",
            "hair": "strand_or_groom_based",
            "clothing": "separate_simulation_ready_meshes",
        },
        "rig": {
            "rig_type": "humanoid_biped",
            "skeleton": bones,
            "required_control_groups": [
                "root", "body", "head", "face", "left_arm", "right_arm",
                "left_hand", "right_hand", "left_leg", "right_leg",
            ],
            "facial_controls": [
                "jaw_open", "mouth_close", "lip_round", "lip_wide",
                "brow_raise.L", "brow_raise.R", "blink.L", "blink.R",
                "eye_look_x", "eye_look_y",
            ],
            "deformation_tests_required": [
                "shoulder_raise", "elbow_bend", "wrist_twist",
                "hip_flex", "knee_bend", "ankle_flex", "spine_twist",
            ],
            "skin_weights_status": "not_generated",
            "blender_rig_status": "specification_only",
        },
        "animation_requirements": {
            "motion_style": "natural_biomechanical",
            "root_motion": True,
            "foot_contact_and_planting": True,
            "weight_shift": True,
            "secondary_motion": ["head_follow_through", "cloth", "hair"],
            "facial_acting": True,
            "lip_sync_ready": True,
            "motion_capture_optional": True,
        },
        "asset_status": {
            "mesh_generated": False,
            "materials_generated": False,
            "rig_generated": False,
            "ready_for_animation": False,
        },
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Create a character/rig specification only; no rendering.")
    parser.add_argument("--name", required=True)
    parser.add_argument("--preset", choices=sorted(PROPORTION_PRESETS), default="realistic_adult")
    parser.add_argument("--description", default="")
    parser.add_argument("--language", default="auto")
    parser.add_argument("--output", default="output/character_blueprint.json")
    args = parser.parse_args()
    blueprint = build_character_blueprint(args.name, args.preset, args.description, args.language)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"CHARACTER_BLUEPRINT_OK bones={len(blueprint['rig']['skeleton'])} rig_generated=false output={target}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
