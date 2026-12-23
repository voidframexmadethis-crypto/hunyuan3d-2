# 3D Model Foundry — Engine bridge

## What this adds

The engine bridge is a host-side discovery and routing layer. It identifies which supported desktop engines are actually installed on the machine running the API, reports their capabilities, and recommends detected engines for a requested task.

It does **not** download desktop applications, install operating systems packages, grant licenses, or make an iPhone browser a substitute for a workstation. The browser remains the control surface; the API host runs heavy desktop and AI workloads.

## Supported engine families

| Engine | Role | Licensing |
|---|---|---|
| Blender | General 3D, sculpting, nodes, rigging, animation, simulation, rendering and compositing | Open source |
| FreeCAD | Parametric CAD, constraints, assemblies, STEP workflows | Open source |
| OpenSCAD | Scripted parametric solids and CSG | Open source |
| MeshLab | Mesh cleanup, repair, simplification and conversion | Open source |
| Houdini | Procedural VFX, particles, fluids and destruction | Commercial / edition-specific |
| Maya | Character rigging, animation and production workflows | Commercial |
| 3ds Max | Hard-surface modeling and architectural visualization | Commercial |
| Cinema 4D | Motion graphics, procedural modeling and rendering | Commercial |
| ZBrush | High-resolution digital sculpting | Commercial |

The registry is intentionally explicit: listing an engine means the bridge knows how to identify and route toward it, not that the software is bundled or installed.

## API

- `GET /engines` — detect installed engines and report license-check state.
- `POST /engines/recommend` — recommend only detected engines for requested capability IDs.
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
- `HOUDINI_EXECUTABLE` / `HYTHON_EXECUTABLE`
- `MAYA_EXECUTABLE` / `MAYAPY_EXECUTABLE`
- `THREEDS_MAX_EXECUTABLE`
- `CINEMA4D_EXECUTABLE`
- `ZBRUSH_EXECUTABLE`

No paths or license secrets are written back to the browser. Commercial license validity is never inferred from executable presence.

## Next adapter stages

1. Blender: generate a trusted Python job package, run Blender in background mode, and return GLB/USD renders.
2. FreeCAD: create parametric document jobs and export STEP/STL.
3. OpenSCAD: compile controlled source jobs into STL/3MF.
4. MeshLab: run validated mesh cleanup filters.
5. Houdini/Maya/3ds Max/Cinema 4D/ZBrush: enable only after a compatible runtime and license are confirmed.

The next stage must use structured job specifications, isolated working directories, timeouts, output validation and resource limits. Never expose an arbitrary shell or Python execution endpoint to the public browser.

## Tests

Run from this directory:

```bash
cd trellis-backend && python -m unittest discover -s tests -v
```
