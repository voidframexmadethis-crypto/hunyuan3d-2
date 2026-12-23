# Procedural 3D Studio

A lightweight, browser-based Three.js procedural modeling studio focused on a large interactive viewport and a project prompt.

## Current studio

- Single-page prompt and project-name interface with a large 3D preview.
- Procedural Three.js construction for supported categories, including vehicles, monster trucks, lowriders, dragons, city scenes, swords and props.
- Prompt-aware color palettes, separate component materials and fine geometric details.
- Progressive preview formation and optional preview-only motion for supported models.
- Portable structured 3D model document and standalone HTML viewer exports.
- Runs as a static browser application; no Meshy integration, hosted model-generation service, Python inference server, or Hunyuan3D runtime is used.

## Foundry Coaster Lab

Open `coaster-studio.html` from the main Foundry interface using **Coaster Builder**. The mobile-first Three.js module currently includes:

- Prompt-led coaster layout selection with hyper, looping, launch, corkscrew/zero-G-roll and family layout families.
- Procedural twin rails, cross ties, supports, station, park ground, trees, fences and lights.
- A custom train generated for every coaster, with configurable car count, seats, train style, paint and restraint appearance.
- Orbit inspection, ride playback and a front-seat ride camera.
- Original browser-synthesized chain-lift/anti-rollback, wheel, launch, brake and station-audio previews, with optional browser recording where supported.
- Ride project JSON, sampled track-centerline CSV and complete generated-scene GLB exports.
- A UC2/UC3 interchange handoff manifest. This is not a native game save or a verified direct import adapter.

The ride physics check is an early geometry diagnostic only. It is not a certified G-force, clearance, structural or passenger-safety analysis. Coaster geometry, custom inversion profiles, train articulation, scenery variety, audio authoring and export adapters remain active development areas. Native UC2/UC3 compatibility must be validated against each game's real importer before it is advertised as supported.

## Important capability boundary

This is a deterministic procedural modeling engine, not a neural text-to-3D model. It creates geometry from the studio's own Three.js construction rules. Prompt interpretation is limited to the categories, details and options implemented in the browser code. A portable model document can be supplied to a compatible coding agent to extend or refine, but this repository does not automatically connect to an external AI coding service.

Procedural models can be richly colored and detailed, but fidelity depends on the construction rules implemented for each model family. The studio should not claim arbitrary professional-grade photorealistic generation until those capabilities are actually implemented and tested.

## Quality roadmap

See [Production-Quality 3D Creation Blueprint](MODEL_QUALITY_BLUEPRINT.md) for the model construction, materials, fine-detail, animation, mobile-performance and release-testing requirements.

## Run

Serve the repository root as a static website. Open `index.html` in a modern browser with internet access for the Three.js CDN modules.

## Exports

- `.3dmodel.json`: project metadata, prompt, Three.js scene and reconstruction instructions.
- Standalone HTML viewer: embeds the constructed scene for independent preview.

Preview-only animations are intentionally separate from exported static model geometry.

## TRELLIS GPU inference backend

A real Microsoft TRELLIS text-to-3D API implementation now lives in [trellis-backend](trellis-backend/README.md). It loads the official `microsoft/TRELLIS-text-xlarge` checkpoint on a CUDA GPU and exposes a GLB-producing text generation endpoint. The iPhone browser is intended to be the client; inference runs remotely.

**Deployment boundary:** the backend source is present, but it is not yet deployed or connected to the browser studio. A compatible remote NVIDIA GPU host must install the official TRELLIS runtime, download model weights, and run the API before real AI generation can work. The current browser-side procedural builders remain available until that connection is completed. Do not describe the studio as having live TRELLIS generation yet.


## Multi-engine professional modeling pipeline

See [MULTI_ENGINE_PRODUCTION_STACK.md](MULTI_ENGINE_PRODUCTION_STACK.md) for the expanded Blender, Unreal Engine, Houdini, ZBrush, Maya, Substance, cloth, UV, retopology, photogrammetry, interchange and rendering roadmap. The engine registry distinguishes executable detection from actual adapter integration and license verification. The current adapters remain partial; specialist integrations are not yet deployed.

## Feature-film production pipeline

The Foundry Film Studio planning API is documented in [FILM_STUDIO_PIPELINE.md](FILM_STUDIO_PIPELINE.md). It creates shot-based production manifests for projects up to three hours, with sequential frame ranges and resumable render chunks.

The standalone engine bridge exposes:
- `GET /film/capabilities` — reports detected DCC tools and whether render workers are configured.
- `POST /film/projects` — creates a feature-film production manifest.
- `GET /film/projects/{project_id}` — retrieves the manifest and frame queue.

The planner does not render frames. Actual film production requires a deployed worker with Blender and any selected licensed DCC software, OpenUSD tools, storage, and sufficient compute. See [FILM_STUDIO_PIPELINE.md](FILM_STUDIO_PIPELINE.md) for the current deployment boundary.
