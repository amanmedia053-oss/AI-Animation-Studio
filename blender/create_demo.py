"""Create a fully procedural 3D animation using Blender Python.

Usage:
  blender --background --python blender/create_demo.py -- --output-dir output
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector


def arguments():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="output")
    return parser.parse_args(argv)


def material(name, color, roughness=0.7):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.roughness = roughness
    return mat


def assign(obj, mat):
    obj.data.materials.append(mat)
    return obj


def uv_sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    return assign(obj, mat)


def animate_location(obj, keyframes):
    for frame, location in keyframes:
        obj.location = location
        obj.keyframe_insert(data_path="location", frame=frame)


def build_scene(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    blue = material("River blue", (0.035, 0.28, 0.48), 0.25)
    green = material("Meadow green", (0.12, 0.34, 0.12))
    orange = material("Friendly fish orange", (1.0, 0.24, 0.035), 0.35)
    white = material("Eye white", (0.95, 0.95, 0.9), 0.25)
    black = material("Pupil", (0.012, 0.018, 0.025), 0.2)

    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.8))
    ground = bpy.context.object
    ground.name = "Procedural meadow"
    assign(ground, green)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.55))
    river = bpy.context.object
    river.name = "River"
    river.dimensions = (18, 3.8, 0.35)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = river.modifiers.new("Soft river banks", "BEVEL")
    bevel.width = 0.6
    bevel.segments = 8
    river.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    assign(river, blue)

    for i, (x, y, sx, sy, sz) in enumerate([
        (-7, 4, 4, 3, 2.8), (-2, 5, 3, 2.5, 2.2),
        (4, 5, 4, 3, 3.0), (8, 3.8, 3, 2.5, 2.0),
        (-8, -4, 3.5, 3, 2.0), (7, -4, 4, 3, 2.2),
    ]):
        uv_sphere("Hill_%02d" % i, (x, y, -0.5), (sx, sy, sz), green)

    body = uv_sphere("Fish_Body", (0, 0, 0), (1.15, 0.48, 0.55), orange)
    body.rotation_euler[1] = math.radians(90)

    mesh = bpy.data.meshes.new("Fish_TailMesh")
    mesh.from_pydata(
        [(0.85, 0, 0), (1.65, 0, 0.62), (1.65, 0, -0.62)],
        [], [(0, 1, 2)]
    )
    mesh.materials.append(orange)
    tail = bpy.data.objects.new("Fish_Tail", mesh)
    bpy.context.collection.objects.link(tail)
    tail.modifiers.new("Tail thickness", "SOLIDIFY").thickness = 0.12

    eye = uv_sphere("Fish_Eye", (-0.55, -0.42, 0.2), (0.16, 0.09, 0.16), white)
    pupil = uv_sphere("Fish_Pupil", (-0.58, -0.50, 0.2), (0.07, 0.045, 0.08), black)
    for part in (tail, eye, pupil):
        part.parent = body
        part.matrix_parent_inverse = body.matrix_world.inverted()

    bpy.ops.object.camera_add(location=(7, -11, 7))
    camera = bpy.context.object
    camera.name = "Cinematic Camera"
    direction = Vector((0, 0, 0)) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 48
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(1, -4, 9))
    key = bpy.context.object
    key.name = "Large softbox"
    key.data.energy = 1600
    key.data.shape = "DISK"
    key.data.size = 8
    key.rotation_euler = (math.radians(20), 0, math.radians(15))

    animate_location(body, [
        (1, (-5.0, -0.1, 0.0)),
        (120, (-1.5, 0.15, 0.25)),
        (240, (2.5, -0.1, 0.0)),
    ])
    animate_location(camera, [
        (1, (7, -11, 7)),
        (240, (5.5, -10, 6.5)),
    ])

    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 240
    scene.render.fps = 24
    scene.render.resolution_x = 640
    scene.render.resolution_y = 360
    scene.render.resolution_percentage = 100
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.studio_light = "paint.sl"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "WORLD"
    scene.display.shading.curvature_ridge_factor = 1.2
    scene.display.shading.curvature_valley_factor = 1.0
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = os.path.abspath(os.path.join(output_dir, "frame_"))

    bpy.ops.wm.save_as_mainfile(
        filepath=os.path.abspath(os.path.join(output_dir, "first_scene.blend"))
    )
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    build_scene(arguments().output_dir)
