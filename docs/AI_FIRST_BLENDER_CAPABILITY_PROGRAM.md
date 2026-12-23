# AI-First 3D Studio — Blender Capability Program

## Product contract

The studio is a mobile-first, prompt-first creative application. The primary workflow is: describe the desired result in ordinary language; the system interprets the brief, creates a structured production plan, builds or generates assets, assembles a scene, validates the result against the brief, previews it, and exports it. Users must not be required to write scripts, configure node graphs, manually model geometry, or fill out screenplay forms for ordinary creation.

This program uses Blender 5.3's official manual and release scope as a capability benchmark. It does not claim to embed Blender itself or to reproduce Blender's internal implementation. Each capability must be implemented by an appropriate browser engine, native-compatible library, model integration, or supported external rendering service, with an explicit device-compatibility and licensing review.

## Capability registry

Every capability below must have an implementation status, owner subsystem, test, and documented limitations before it is advertised as available.

### A. Scene, object, and project foundation
- Scene graph, objects, transforms, origins, parenting, collections, visibility, layers/view layers, cameras, lights, world environments.
- Project lifecycle: create, open, save, autosave, recovery, version history, asset references, dependency validation, import/export.
- Outliner-like scene inventory, search, selection, grouping, naming, duplicate, hide/lock, undo/redo.
- File and asset browser, reusable asset libraries, metadata, tags, thumbnails, dependency packing.
- Import/export adapters for supported interchange formats; validate formats per device and library.

### B. Modeling and geometry
- Mesh primitives and direct mesh construction; vertices, edges, faces, normals, topology inspection.
- Edit operations: extrude, inset, bevel, loop cut, bridge, merge, dissolve, subdivide, remesh, decimate, smooth, boolean, mirror, array, solidify, weld.
- Curves, paths, text, surfaces, volumes, metaballs, point clouds, Gaussian splats.
- Procedural geometry and node-graph-equivalent generation, parameterized assets, instancing, scattering, geometry validation.
- Sculpting, retopology, remeshing, mesh cleanup, symmetry, multiresolution.
- AI prompt-to-geometry, reference-guided generation, image/video-to-3D where a suitable model is available.
- UV unwrap, UV packing, texture painting, vertex painting, baking, normals and displacement.
- Materials, physically based shading, procedural textures, shader graphs, transparency, transmission, subsurface, anisotropy, emission.

### C. Rigging and animation
- Armatures, bones, skinning, weights, constraints, drivers, inverse kinematics, control rigs.
- Keyframes, interpolation, curves, timeline, markers, action library, nonlinear animation, retiming, motion paths.
- Shape keys, facial rigs, visemes, lip-sync, expression animation, body motion, retargeting.
- Camera animation, vehicle animation, coaster train animation, environment animation.
- AI motion generation and prompt-directed animation with preview, revision, and deterministic timing controls.

### D. Physics and simulation
- Rigid bodies, collision shapes, constraints, destruction/fracture.
- Cloth, soft body, hair/curves, particles, fluid and liquid, smoke, fire, gas, wind, forces, turbulence.
- Dynamic paint, collision detection, ground contact, vehicle suspension, wheel rotation, coaster train/track interaction.
- Simulation caching, playback controls, quality/performance tiers, reproducible simulation tests.

### E. Rendering and look development
- Interactive viewport preview, material preview, final render, render queue, frame sequences.
- Real-time raster rendering and physically based path tracing where device/server capability allows.
- Lighting rigs, shadows, reflections, global illumination approximations, environment/HDR lighting.
- Camera focal length, lens, depth of field, exposure, motion blur, panoramic/fisheye views.
- Render passes/layers, denoising, resolution/frame rate/format settings, color management.
- Stylized rendering, outlines, toon looks, compositing effects, masks, chromatic aberration, bloom, film grain, vignette.

### F. Compositing and VFX
- Layered compositing graph and simple AI-managed effect stacks.
- Color correction, grading, keying, masking, tracking, stabilization, depth effects, blur, glow, lens effects.
- Multi-pass compositing, alpha handling, image sequence support, scene integration.
- AI-directed VFX generation and placement with user-editable prompt revisions.

### G. Motion tracking and 2D tools
- Camera/object tracking, solve quality checks, stabilization, tracking markers.
- Rotoscoping/masking, planar masks, motion graphics, 2D drawing/Grease-Pencil-like animation.
- 2D/3D integration, titles, annotations, overlays, motion paths.

### H. Video and audio production
- Multitrack video/audio timeline, trim, split, ripple edit, reorder, transitions, overlays.
- Audio waveform, gain, fades, sync, mixing, dialogue, Foley, ambience, music, loudness checks.
- Shot assembly, scene continuity, captions/subtitles, title cards, credits, color grade.
- Render/export to device-supported formats, local iPhone export/share sheet, resumable render jobs where supported.
- Movie creation from one natural-language brief: story, cast, locations, assets, shots, animation, dialogue, sound, edit and export are generated internally. No mandatory screenplay syntax or script writing.

### I. AI orchestration and quality assurance
- Natural-language intent parsing into a structured brief and explicit acceptance criteria.
- Asset and scene planning, generation routing, dependency management, progress reporting.
- Brief-to-result verification: required objects, counts, dimensions, materials, camera coverage, animation and audio checks.
- Automated visual inspection and repair loops; detect missing objects, malformed geometry, clipping, bad camera framing, broken animation, silent/missing audio.
- Revision by ordinary-language instructions; preserve unchanged parts of the project.
- Never label a feature complete until the implementation and acceptance test pass.

## Core acceptance scenarios

1. **Monster truck:** a prompt for a named body style, custom creature bodywork, specified wheel count, tire details, paint, decals and environment yields a recognizable truck with verified parts, not generic boxes.
2. **Lowrider:** produces a recognizable lowrider silhouette, detailed body, wheels, trim, paint and requested stance; no unrelated primitive substitution.
3. **Cemetery:** produces a coherent cemetery scene with requested graves, paths, trees, lighting and atmosphere; no unrelated snowman-like geometry.
4. **Roller coaster:** creates a complete track, supports, train, station and environment; verifies requested inversion count and track continuity; train traverses the track; front-seat camera follows the train; recorded video visibly contains the ride.
5. **Movie:** one ordinary-language prompt creates a coherent production plan and then actual available scenes/assets/animation/dialogue/audio/edit, clearly identifying any unavailable generation step rather than silently substituting a storyboard.
6. **iPhone export:** preview, save project, and export a playable output through iOS-supported browser APIs; gracefully explain any browser limitation.

## Mobile-first constraints
- The main creation surface is one large, accessible prompt box and a small number of clear actions.
- Advanced controls are optional, contextual, and AI-operated by default.
- No required code editor, scripting, node graph authoring, desktop-only workflow, account creation, paid credits, or user-managed API keys for the core local workflow.
- Heavy neural generation and high-quality rendering must be measured on actual iPhone Safari hardware. If a task cannot run locally, the product must disclose the required compute and avoid pretending it ran on-device.
- Preserve user work and provide clear recovery/export paths.

## Delivery gates

- Gate 0: architecture inventory, dependency/license review, baseline build and test commands.
- Gate 1: unified project/scene data model, prompt interpreter, generation task pipeline, progress/error reporting, save/recovery.
- Gate 2: deterministic geometry builders and validation for core assets; replace keyword-only placeholder output.
- Gate 3: coaster simulation, ride camera, and recorded ride acceptance scenario.
- Gate 4: rendering/material/lighting pipeline and quality presets.
- Gate 5: animation/rigging/physics subsystem.
- Gate 6: one-prompt movie production and multitrack editor.
- Gate 7: compositing, tracking, 2D tools, advanced asset systems and remaining Blender capability coverage.
- Gate 8: iPhone Safari performance, memory, thermal, export, accessibility and regression testing.

A gate is not complete because documentation or UI exists. It is complete only when its implementation, automated tests, and device limitations are recorded.
