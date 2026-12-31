# AI Animation Studio

A code-first 3D animation studio. Scenes, characters, props, lighting, camera motion and animation are created procedurally with Blender Python (`bpy`) — **not generated from still images**.

## First milestone

This repository contains a procedural 3D scene generator and a GitHub Actions workflow that installs Blender and FFmpeg, renders a short MP4 preview, and uploads the editable `.blend` project and video as workflow artifacts.

## Run locally

Install Blender (with its bundled Python) and FFmpeg, then run:

```bash
blender --background --python blender/create_demo.py -- --output-dir output
```

The script creates:
- `output/first_scene.blend` — editable Blender project
- `output/preview.mp4` — rendered animation

## GitHub Actions

Open **Actions → Build procedural Blender animation → Run workflow**. When it finishes, download the `animation-preview` artifact.

GitHub-hosted runners are CPU-limited. This workflow is a small proof of concept, not a cloud Pixar renderer. Longer films and high-quality renders should run on a suitable workstation or GPU render machine.

## Planned pipeline

1. Story text → structured screenplay and shot list
2. Storyboard data → camera and scene plan
3. Procedural assets → reusable character rigs, sets and props
4. Blender animation → blocking, motion, facial animation and lighting
5. Dialogue/audio → voice tracks and timing
6. FFmpeg → final edit and MP4 export

No image-to-video or text-to-image generation is part of the core rendering path. AI may later assist with story breakdown and dialogue, while Blender constructs the actual 3D world.

## Current status

The current demo is the first technical foundation. It creates a simple animated 3D fish and environment entirely from code. It does not yet generate a full film from arbitrary stories. Character modeling, reusable rigs, lip-sync, story parsing and multi-shot editing will be added in stages.
