# AI Animation Studio

A code-first 3D animation studio. Scenes, characters, props, lighting, camera motion and animation are created procedurally with Blender Python (`bpy`) — **not generated from still images**.

## Current demo

The first procedural demo creates a small animated fish, river, meadow and hills entirely from Blender code. It is a technical proof of concept, not yet a full story-to-film system.

## Render on Kaggle

Rendering is designed to run in Kaggle, while GitHub stores and validates the source code.

1. Open the notebook in `kaggle/AI_Animation_Studio_Kaggle.ipynb` in this repository.
2. Import it into Kaggle (or use **New Notebook → File → Import Notebook**).
3. In Notebook settings, switch **Internet** on. GPU is optional for this initial EEVEE demo.
4. Run all cells from top to bottom.
5. The notebook clones the latest `main` branch, installs Blender/FFmpeg, renders PNG frames, creates `preview.gif` and `preview.mp4`, displays the previews, and bundles the outputs into a ZIP file.

The ZIP contains the rendered PNG frames, GIF, MP4 and the editable `.blend` project. Download it from the final notebook cell or from Kaggle's output panel.

## GitHub Actions

GitHub Actions now performs lightweight source/notebook validation only. It no longer runs the slow Blender render. Use Kaggle for rendering and previewing the frames.

## Run locally

Install Blender and FFmpeg, then run:

```bash
blender --background --python blender/create_demo.py -- --output-dir output
ffmpeg -y -framerate 24 -i output/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/preview.mp4
```

## Planned pipeline

1. Story text → structured screenplay and shot list
2. Storyboard data → camera and scene plan
3. Procedural assets → reusable character rigs, sets and props
4. Blender animation → blocking, motion, facial animation and lighting
5. Dialogue/audio → voice tracks and timing
6. FFmpeg → final edit and MP4 export

No image-to-video or text-to-image generation is part of the core rendering path. Blender constructs the actual 3D world from code. AI may later assist with story breakdown and dialogue.

## Current limitations

The current scene is only a short fish-and-river demo. Arbitrary story parsing, detailed character modeling, reusable rigs, lip-sync, voice generation and multi-shot editing are not implemented yet.
