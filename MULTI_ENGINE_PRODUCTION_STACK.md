# Foundry Multi-Engine Production Stack

## Goal
Foundry is a mobile-friendly control surface for a real multi-application production pipeline. The iPhone browser is the controller and review surface; heavyweight generation, simulation, sculpting and rendering run on appropriately provisioned compute hosts.

Executable detection is not proof that an adapter, plugin, license, GPU or production workflow is operational.

## Engine families

| Stage | Candidate tools | Current state |
|---|---|---|
| AI geometry | Deployed neural text/image-to-3D generator | Not deployed or connected to the browser studio |
| Generalist modeling | Blender | Partial adapter: bounded primitive assembly |
| Parametric CAD | FreeCAD, OpenSCAD | Partial adapters: bounded primitive-to-STEP/STL |
| Procedural modeling and VFX | Houdini | Registry and detection only; adapter planned |
| Character modeling and animation | Maya | Registry and detection only; adapter planned |
| Digital sculpting | ZBrush | Registry and detection only; adapter planned |
| Real-time modeling and cinematics | Unreal Engine | Registry and detection only; project/Geometry Scripting adapter planned |
| Hard-surface and visualization | 3ds Max | Registry and detection only; adapter planned |
| Motion graphics | Cinema 4D | Registry and detection only; adapter planned |
| Texturing and materials | Substance 3D Painter, Substance 3D Designer | Registry and detection only; adapters planned |
| Clothing and fabric | Marvelous Designer | Registry and detection only; adapter planned |
| UV layout | RizomUV | Registry and detection only; adapter planned |
| Retopology | TopoGun, Instant Meshes | Instant Meshes detection only; processing adapter planned |
| Vegetation | SpeedTree | Registry and detection only; adapter planned |
| Photogrammetry | RealityScan | Registry and detection only; adapter planned |
| Scene interchange | OpenUSD, Assimp, glTF Transform | Registry and detection only; pipeline adapter planned |
| Image/texture processing | OpenImageIO, GIMP, Krita, ImageMagick, Inkscape | Registry and detection only; adapters planned |
| Rendering | Blender, Arnold, RenderMan, Redshift, POV-Ray | Blender available in container image; other renderer adapters planned |
| Media encoding | FFmpeg | Installed in container image; not a full distributed render pipeline |

## Epic Games / Unreal Engine

Unreal Engine is included as a production destination and an in-engine modeling environment, not incorrectly described as Epic's only modeling application. Its Modeling Mode supports mesh creation/editing, sculpt/deform tools, UV workflows, material assignment, collision editing and baking. Geometry Scripting provides programmable mesh creation and processing. USD Stage is an important interchange path for scenes assembled across Unreal, Maya, Houdini and Blender.

Planned Unreal integration:
1. Detect a configured Unreal Editor/commandlet executable.
2. Verify project path, engine version and required plugins before dispatch.
3. Import/export supported interchange packages.
4. Use Geometry Scripting/Editor Python utilities for supported mesh operations.
5. Report unavailable plugins, unsupported engine versions and failed jobs without pretending an asset was imported.

## Shared interchange contract

- OpenUSD: complex scenes, hierarchy, variants, animation and shot-level interchange.
- glTF/GLB: portable real-time asset delivery and browser preview.
- FBX: use when character/animation interoperability requires it.
- OBJ/PLY/STL: geometry handoff and scanning/printing workflows.
- STEP: CAD exchange for supported mechanical workflows.

Every handoff should preserve units, coordinate conventions, object names, hierarchy, material assignments and provenance where the format supports them. Lossy conversions must be reported.

## Required job lifecycle

1. Validate the requested operation and input files.
2. Check executable, compatible version, plugins, license status and required hardware.
3. Create an isolated job directory and manifest.
4. Dispatch only to a real adapter registered for that operation.
5. Capture logs, output artifacts, warnings and execution metadata.
6. Validate outputs before exposing downloads.
7. Keep original input assets and make retries safe.
8. Report not_installed, license_unverified, adapter_missing, unsupported_operation, queued, running, failed, or completed distinctly.

## AI geometry quality gates

A neural model is a starting geometry generator, not a guarantee of production-ready topology. Each asset must pass checks appropriate to its use:
- silhouette and proportions match the prompt/reference;
- mesh is non-empty and structurally valid;
- normals, scale, origin and coordinate system are consistent;
- material and texture references resolve;
- topology is suitable for the next stage or explicitly marked as raw/high-poly;
- game-ready output has validated UVs, LODs, collision and performance budgets;
- animation-ready characters have appropriate topology, deformation regions and rigging status;
- unsupported details are reported, not silently claimed.

The system should support real-world subject categories and realistic visual references. For regulated or dangerous objects, keep generation to safe nonfunctional cinematic props rather than functional engineering.

## Current implementation boundary

The registry and /engines/production-stack endpoint describe the expanded production stack. They do not install desktop applications or provide all adapters. Blender, FreeCAD and OpenSCAD adapters remain bounded implementations; most specialist integrations are planned. The current Docker image installs Blender and FFmpeg only. No Unreal Engine, Houdini, Maya, ZBrush, Substance, Marvelous Designer, commercial renderer, GPU neural model or render farm is bundled or live-connected.

## Next engineering milestones

1. Adapter contract and job runner with per-engine capability declarations and artifact validation.
2. OpenUSD/glTF interchange and validation service.
3. Unreal Engine project/commandlet integration.
4. Blender advanced mesh pipeline beyond primitive assembly.
5. Houdini Hython/HAPI and Maya batch integrations where valid installations are available.
6. Specialist sculpt, cloth, UV, texturing, retopology, scanning and renderer adapters.
7. Deployed GPU inference service connected to the iPhone studio.
8. End-to-end asset tests using real output files, not only registry/unit tests.
