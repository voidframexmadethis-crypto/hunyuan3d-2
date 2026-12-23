# 3D Model Foundry — Engine bridge

## What this adds

The engine bridge is a host-side discovery and routing layer. It identifies which supported desktop engines are actually installed on the machine running the API, reports their capabilities, and recommends detected engines for a requested task.

It does **not** download desktop applications, install operating systems packages, grant licenses, or make an iPhone browser a substitute for a workstation. The browser remains the control surface; the API host runs heavy desktop and AI workloads. The standalone `engine_app.py` service runs without PyTorch, TRELLIS weights or a CUDA GPU.

## Supported engine families

| Engine | Role | Licensing |
|---|---|---|
| Blender | General 3D, sculpting, nodes, rigging, animation, simulation, rendering and compositing | Open source |
| FreeCAD | Parametric CAD, constraints, assemblies, STEP workflows | Open source |
| OpenSCAD | Scripted parametric solids and CSG | Open source |
| MeshLab | Mesh cleanup, repair, simplification and conversion | Open source |
| Assimp | Model import and format conversion | Open source |
| glTF Transform | GLB/glTF optimization and compression | Open source |
| OpenUSD tools | USD scene inspection, validation and packaging | Open source |
| OpenImageIO | Texture and image processing | Open source |
| FFmpeg | Video/audio encoding for previews and renders | Open source; codec build terms vary |
| ImageMagick | Image conversion and batch processing | Open source |
| Inkscape | SVG/vector asset pipeline | Open source |
| GIMP / Krita | Raster editing, painting and texture authoring | Open source |
| POV-Ray | Scripted ray-traced rendering | Open source |
| Instant Meshes | Automatic quad remeshing / retopology | Open source |
| Paid/proprietary applications | Not part of Foundry's supported engine set | Excluded by the free-software-only policy |

The active registry contains free/open-source tools only. Paid, proprietary, subscription-only and trial-restricted applications are excluded from discovery, recommendations, installation and production routing.

## Run the full TRELLIS studio and GPU API on one origin

From `trellis-backend`, install the TRELLIS runtime and its dependencies on a compatible CUDA host, then run `uvicorn app:app --host 0.0.0.0 --port 7860`. The GPU app serves the studio at `/`, exposes `/engines`, and handles `/generate/text` and `/generate/image` on the same origin. The browser image-upload flow therefore posts directly to the active service without a separate browser-side API URL. This deployment requires the full TRELLIS CUDA environment and model weights; it is not a static-only deployment.

## Start the standalone engine bridge

From the `trellis-backend` directory, install the small API requirements and run:

```bash
pip install -r requirements.txt
uvicorn engine_app:app --host 0.0.0.0 --port 7861
```

This starts the Foundry studio and engine bridge on the same origin, so the studio's Engine Status control can query `/engines` without a separate browser endpoint setting. It runs independently of the TRELLIS GPU service. It detects only supported free-software tools installed on that API host; it does not install desktop applications or download model weights.

## API

- `GET /engines` — detect installed free-software engines and report integration status.
- `GET /engines/licenses` — return the free-only policy and license/redistribution notes.
- `POST /engines/recommend` — recommend only detected engines for requested capability IDs.
- `POST /engines/blender/generate` — build a bounded, validated primitive assembly in an installed Blender background process and return a GLB.
- `POST /engines/openscad/generate` — compile a bounded cube/sphere/cylinder assembly with installed OpenSCAD and return an STL.
- `POST /engines/freecad/generate` — create bounded box/cylinder/sphere solids in FreeCAD and return a STEP CAD file.
- `POST /generate/image` — accept one to four PNG/JPEG/WebP reference views and generate a textured GLB using `microsoft/TRELLIS-image-large`.
- `GET /health` — existing TRELLIS inference readiness.

Example recommendation request:

```json
{"capabilities":["sculpting","rendering","geometry_nodes"]}
```

## Host detection

The bridge checks executable names on the API host's PATH and optional executable environment variables:

- `BLENDER_EXECUTABLE`
- `FREECAD_EXECUTABLE`
- `OPENSCAD_EXECUTABLE`
- `MESHLAB_EXECUTABLE`

No paths or license secrets are written back to the browser. Paid/proprietary applications are not detected or integrated.

## Implemented adapter

Blender now has a first declarative batch adapter. The API accepts up to 80 allow-listed primitive objects (cube, UV sphere, cylinder, cone and torus), bounded transforms and PBR base material values. It creates a temporary JSON job description, invokes Blender in background mode with factory startup, exports a GLB, enforces a 180-second timeout, and never accepts arbitrary Python or shell commands from the browser. This is an initial engine execution proof, not a complete Blender feature set or an AI model generator.

## Text-to-game-asset pipeline

- `POST /pipeline/plan` — classify a prompt and report whether TRELLIS and Blender are available on this host.
- `POST /pipeline/generate/text` — run TRELLIS text-to-3D, then import its GLB into Blender for transform application, normal recalculation, bounded decimation toward a 30,000-face target, grounding/centering and GLB export.

The combined route is available only in the GPU `app.py` service, not the standalone CPU `engine_app.py` container. It requires a working TRELLIS CUDA runtime **and** a detected Blender executable on that same GPU host. The returned GLB is optimized for downstream game use, but this adapter does not rig characters, create collision meshes, generate LOD sets, or guarantee engine-specific material compatibility. A live end-to-end model generation still requires deployment on a compatible NVIDIA GPU host.

## Image-to-3D pipeline

The TRELLIS API now includes an image-conditioned generation endpoint based on the official `TrellisImageTo3DPipeline`. It validates one to four uploaded reference views, their file types, byte sizes and pixel dimensions, uses TRELLIS multi-view inference when multiple angles are supplied, and generates a textured GLB, and serializes GPU jobs. Text and image pipelines are switched one at a time to avoid trying to keep both large model families resident in VRAM. This endpoint requires a deployed CUDA-capable GPU service; the browser upload control alone does not make image generation available on a static-only host.

## Free-software-only binary discovery inventory

The active read-only registry detects only free/open-source tools, including Blender, FreeCAD, OpenSCAD, MeshLab, Assimp, glTF Transform, OpenUSD utilities, OpenImageIO, FFmpeg, ImageMagick, Inkscape, GIMP, Krita, POV-Ray and Instant Meshes. Detection means only that an executable is on the API host PATH. It does not prove an adapter exists. Per-engine license obligations and packaging caveats are documented in `license_manifest.json` and exposed at `/engines/licenses`.

## Implemented OpenSCAD adapter

OpenSCAD now has a second structured adapter. It accepts only cube, sphere and cylinder primitives with bounded dimensions, positions and hex colors, compiles a generated SCAD file through the detected executable, applies a 120-second timeout and returns an STL. User input is never treated as raw SCAD source.

## Implemented FreeCAD adapter

FreeCAD now has a macro-based parametric solid adapter. It accepts bounded box, cylinder and sphere primitives, creates a FreeCAD Part compound, and exports a STEP file through the detected headless executable. It is a first CAD handoff path; sketches, constraints, feature trees and assemblies remain future work.

## Next adapter stages

1. MeshLab: run validated mesh cleanup filters.
4. Keep the active engine set free/open-source only; do not add proprietary applications to the production registry.

The next stage must use structured job specifications, isolated working directories, timeouts, output validation and resource limits. Never expose an arbitrary shell or Python execution endpoint to the public browser.

## Tests

Run from this directory:

```bash
cd trellis-backend && python -m unittest discover -s tests -v
```
