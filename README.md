# AI Animation Studio

A code-first 3D animation studio. Scenes, characters, props, lighting, camera motion and animation are created procedurally with Blender Python (`bpy`) — not generated from still images.

## Render directly on GitHub Actions

GitHub Actions installs Blender and FFmpeg, renders the scene on the hosted runner, converts the PNG frames into MP4 and GIF previews, and uploads all outputs as an artifact.

1. Open the **Actions** tab.
2. Select **Render procedural Blender animation**.
3. Press **Run workflow**, or push a change under `blender/`.
4. Open the completed run and download the `animation-preview` artifact.

The artifact contains:
- `preview.mp4` — rendered animation
- `preview.gif` — animated preview
- `frame_*.png` — individual rendered frames
- `first_scene.blend` — editable Blender project

## Current demo

The current procedural test scene contains an animated fish, river, meadow and hills. It is a technical proof of concept, not yet a complete story-to-film system.

The GitHub-hosted runner is CPU-based for this workflow. To keep rendering reliable in a headless environment, the demo uses Blender Workbench rendering at 640×360. This is a preview renderer; it is not a Pixar-quality production renderer.

## Run locally

Install Blender and FFmpeg, then run:

```bash
blender --background --threads 2 --python blender/create_demo.py -- --output-dir output
ffmpeg -y -framerate 24 -i output/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/preview.mp4
```

## Planned pipeline

1. Story text → screenplay and shot list
2. Storyboard data → camera and scene plan
3. Procedural assets → reusable character rigs, sets and props
4. Blender animation → character motion, facial animation and lighting
5. Dialogue/audio → voice tracks and timing
6. FFmpeg → final edit and MP4 export

No image-to-video or text-to-image generation is part of the core rendering path. Blender constructs the 3D world from code. Story parsing, reusable rigs, lip-sync, voice generation and multi-shot editing are future development stages.
