# AI Animation Studio

A code-first 3D animation pipeline. Python orchestrates the job, Blender Python (`bpy`) builds and animates the 3D scene, and FFmpeg validates and exports the final MP4. The core rendering path does not use text-to-image or image-to-video generation.

## Cloud rendering on GitHub Actions

The **Render cinematic Blender animation** workflow runs on a GitHub-hosted Linux runner:

1. Installs the pinned Blender 5.3.0 release and FFmpeg.
2. Sets up Python 3.12 for the orchestration layer.
3. Python records the story brief, launches Blender, checks every rendered frame, and invokes FFmpeg.
4. The workflow validates the MP4 duration and uploads the MP4 artifact.

To start a render, open **Actions → Render cinematic Blender animation → Run workflow**. A push to `blender/**` or this workflow file also starts a render. Runs are queued rather than cancelling one another.

## Project layout

- `tools/run_pipeline.py` — Python orchestration, render validation, and MP4 export.
- `blender/create_demo.py` — procedural 3D scene, materials, lighting, camera, and animation using Blender's Python API.
- `.github/workflows/blender-demo.yml` — cloud installation and execution workflow.

## Current capability and next development stages

The current scene is a procedural underwater fish animation used to validate the pipeline. Python currently records the supplied story brief as a shot-plan manifest and coordinates the Blender/FFmpeg steps; the Blender demo itself is still a fixed test scene, not yet an automatic story-to-film generator.

The next stages are a real screenplay/shot planner, reusable photorealistic character rigs and environments, character acting and facial animation, dialogue/audio and lip-sync, and multi-shot editing. These will be added incrementally and tested in GitHub Actions. No external image-generation service is required for the 3D scene construction.

## Local run

Install Blender 5.3.0, FFmpeg, and Python 3.12, then run:

```bash
python tools/run_pipeline.py --blender-bin blender --output-dir output --story "A fish explores a realistic underwater world."
```

The final deliverable is `output/animation.mp4`. Intermediate PNG frames and `story_plan.json` are retained in the workflow workspace for validation and debugging, but only the MP4 is uploaded as the final artifact.


## Story planner foundation (2027-01-01)
A deterministic, renderer-neutral planner now turns a story brief into scene beats with camera placeholders, environment hints, narration text, and explicit readiness flags. Unit tests cover empty input, Pashto/English sentence splitting, environment hints, and non-render-ready status. This is the first milestone only: characters, generated assets, rigging, acting, lip-sync, and final timeline assembly remain unimplemented.


## Character and rig blueprint foundation (2027-01-01)
Added `tools/character_blueprint.py` and unit tests. It defines reusable realistic-human proportion presets, a parent-validated humanoid skeleton hierarchy, facial control requirements, deformation test requirements, and natural-motion requirements. It is a renderer-neutral specification only: it does **not** create a mesh, skin weights, a Blender armature, or animation yet. The blueprint deliberately marks those deliverables as incomplete so downstream stages cannot mistake a specification for a finished character.

Run without rendering:
```bash
python tools/character_blueprint.py --name "Traveler" --preset realistic_adult --output output/character_blueprint.json
python -m unittest discover -s tests -v
```


## Procedural Blender character blockout (2027-01-01)
Added `blender/build_character.py`. When deliberately run in Blender, it creates a saved .blend asset containing a smooth-shaded humanoid proxy mannequin and a named 24-bone armature. Body sections are rigidly parented to corresponding bones so basic posing can be inspected. The validation workflow now runs this asset-generation smoke test into the runner's temporary directory and checks that the .blend file exists. This is **asset generation, not rendering**; the model is a proportioned blockout, not a photorealistic finished human. It still needs anatomical topology, proper skin weights, hands/fingers, detailed face, hair, clothing, facial rig, deformation QA and animation controls.

The Blender smoke test is intentionally executed only by manually starting the validation workflow. It does not create an MP4 or publish a video artifact.
