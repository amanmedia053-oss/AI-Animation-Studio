#!/usr/bin/env python3
"""Build a procedural humanoid blockout and skeleton in Blender.

This is an asset-generation smoke-test stage, not a photorealistic character.
It creates a proportioned mannequin made from smooth anatomical proxy forms,
a named humanoid armature, and a saved .blend file. It never renders.
Run:
  blender --background --factory-startup --python blender/build_character.py -- --output /tmp/character_blockout.blend
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

def arguments():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="output/character_blockout.blend")
    parser.add_argument("--name", default="Studio Character")
    parser.add_argument("--preset", choices=("realistic_adult", "realistic_child"), default="realistic_adult")
    return parser.parse_args(argv)

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.armatures, bpy.data.materials):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

def make_material(name, color, roughness=0.72):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def add_ellipsoid(name, location, scale, material, segments=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj

def add_bone(arm, name, head, tail, parent=None, connected=False):
    bone = arm.edit_bones.new(name)
    bone.head = Vector(head)
    bone.tail = Vector(tail)
    if parent:
        bone.parent = arm.edit_bones[parent]
        bone.use_connect = connected
    return bone

def build_armature():
    data = bpy.data.armatures.new("Humanoid_Skeleton")
    rig = bpy.data.objects.new("Humanoid_Rig", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    add_bone(data, "root", (0, 0, 0.08), (0, 0, 0.25))
    add_bone(data, "pelvis", (0, 0, 0.92), (0, 0, 1.18), "root")
    add_bone(data, "spine_01", (0, 0, 1.18), (0, 0, 1.48), "pelvis", True)
    add_bone(data, "spine_02", (0, 0, 1.48), (0, 0, 1.78), "spine_01", True)
    add_bone(data, "chest", (0, 0, 1.78), (0, 0, 2.02), "spine_02", True)
    add_bone(data, "neck", (0, 0, 2.02), (0, 0, 2.22), "chest", True)
    add_bone(data, "head", (0, 0, 2.22), (0, 0, 2.58), "neck", True)
    add_bone(data, "jaw", (0, -0.045, 2.28), (0, -0.13, 2.23), "head")
    for side, sign in (("L", 1), ("R", -1)):
        x = sign
        add_bone(data, f"shoulder.{side}", (0.19*x, 0, 1.94), (0.34*x, 0, 1.91), "chest")
        add_bone(data, f"upper_arm.{side}", (0.34*x, 0, 1.91), (0.66*x, 0, 1.53), f"shoulder.{side}", True)
        add_bone(data, f"forearm.{side}", (0.66*x, 0, 1.53), (0.91*x, 0, 1.18), f"upper_arm.{side}", True)
        add_bone(data, f"hand.{side}", (0.91*x, 0, 1.18), (1.02*x, 0, 1.06), f"forearm.{side}", True)
        add_bone(data, f"thigh.{side}", (0.16*x, 0, 1.02), (0.18*x, 0, 0.57), "pelvis")
        add_bone(data, f"shin.{side}", (0.18*x, 0, 0.57), (0.18*x, 0, 0.13), f"thigh.{side}", True)
        add_bone(data, f"foot.{side}", (0.18*x, 0, 0.13), (0.18*x, -0.22, 0.08), f"shin.{side}", True)
        add_bone(data, f"toe.{side}", (0.18*x, -0.22, 0.08), (0.18*x, -0.34, 0.07), f"foot.{side}", True)

    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    rig.display_type = "WIRE"
    return rig

def attach_rigid_to_bone(obj, rig, bone_name):
    world = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    obj.matrix_world = world

def build_character(name, preset):
    clear_scene()
    scale = 1.0 if preset == "realistic_adult" else 0.78
    skin = make_material("Skin_Proxy", (0.48, 0.29, 0.20))
    cloth = make_material("Clothing_Proxy", (0.12, 0.20, 0.28))
    eye = make_material("Eye_Proxy", (0.025, 0.02, 0.018), 0.25)
    parts = []
    def part(label, loc, size, mat, bone):
        obj = add_ellipsoid(f"{name}_{label}", tuple(v*scale for v in loc), tuple(v*scale for v in size), mat)
        parts.append((obj, bone))
        return obj

    # Torso and pelvis are separate so the spine can articulate.
    part("Pelvis", (0, 0, 1.02), (0.34, 0.22, 0.23), cloth, "pelvis")
    part("Lower_Torso", (0, 0, 1.36), (0.31, 0.20, 0.34), cloth, "spine_01")
    part("Chest", (0, 0, 1.77), (0.43, 0.25, 0.37), cloth, "chest")
    part("Neck", (0, 0, 2.12), (0.12, 0.12, 0.17), skin, "neck")
    part("Head", (0, 0, 2.39), (0.23, 0.22, 0.29), skin, "head")
    part("Eye_L", (0.085, -0.197, 2.43), (0.035, 0.018, 0.025), eye, "head")
    part("Eye_R", (-0.085, -0.197, 2.43), (0.035, 0.018, 0.025), eye, "head")

    for side, sign in (("L", 1), ("R", -1)):
        part(f"UpperArm_{side}", (0.49*sign, 0, 1.72), (0.15, 0.15, 0.27), cloth, f"upper_arm.{side}")
        part(f"Forearm_{side}", (0.78*sign, 0, 1.36), (0.12, 0.12, 0.25), skin, f"forearm.{side}")
        part(f"Hand_{side}", (0.96*sign, -0.005, 1.14), (0.09, 0.055, 0.13), skin, f"hand.{side}")
        part(f"Thigh_{side}", (0.17*sign, 0, 0.79), (0.18, 0.19, 0.29), cloth, f"thigh.{side}")
        part(f"Shin_{side}", (0.18*sign, 0, 0.35), (0.12, 0.13, 0.27), cloth, f"shin.{side}")
        part(f"Foot_{side}", (0.18*sign, -0.13, 0.10), (0.13, 0.25, 0.09), skin, f"foot.{side}")

    rig = build_armature()
    for obj, bone in parts:
        attach_rigid_to_bone(obj, rig, bone)

    # Scene metadata documents the deliberately limited blockout quality.
    rig["asset_stage"] = "procedural_blockout"
    rig["photorealistic"] = False
    rig["skin_weights"] = "rigid_segment_parenting"
    rig["next_required"] = "anatomical_meshes_skinning_face_hair_clothing_and_deformation_tests"
    return rig

def main():
    args = arguments()
    rig = build_character(args.name, args.preset)
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    mesh_count = sum(1 for obj in bpy.data.objects if obj.type == "MESH")
    bone_count = len(rig.data.bones)
    if mesh_count < 15 or bone_count < 20:
        raise RuntimeError(f"Character asset incomplete: meshes={mesh_count}, bones={bone_count}")
    print(f"CHARACTER_BLOCKOUT_OK meshes={mesh_count} bones={bone_count} render_performed=false file={output}")

if __name__ == "__main__":
    main()
