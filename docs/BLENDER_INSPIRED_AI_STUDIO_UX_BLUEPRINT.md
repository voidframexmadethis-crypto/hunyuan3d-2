# Blender-Inspired AI-First Studio — UX and Workspace Blueprint

## Purpose

Build a browser-based, iPhone-first 3D production studio whose visual language and professional workflow are inspired by Blender, while replacing manual authoring with AI-directed creation. This is an original interface and implementation plan; it does not copy Blender source code, branding, icons, or claim to embed Blender.

**Product rule:** the user describes an outcome in ordinary language. AI plans and performs the work. Professional controls remain available as optional inspection and correction tools, never as mandatory setup for normal creation.

## 1. What makes Blender feel like a real production application

Blender is not just a dark theme. Its identity comes from a persistent application shell and task-specific workspaces built from specialized editors.

The default Layout workspace combines:
- **3D Viewport:** the main visual work surface.
- **Outliner:** a hierarchical inventory of scene objects and collections.
- **Properties Editor:** contextual object, material, modifier, world, render, and scene settings.
- **Timeline:** playback, frame position, and animation timing.

Workspaces are task-oriented. Blender's documented set includes Layout, Modeling, Sculpting, UV Editing, Texture Paint, Shading, Animation, Rendering, Compositing, Geometry Nodes, and Scripting; additional workflows cover video editing and motion tracking. Editors have their own headers and contextual tools. The important design lesson is that the same project is viewed through different specialized arrangements, not through a long page of unrelated cards.

Official reference: https://docs.blender.org/manual/en/latest/interface/window_system/workspaces.html

## 2. Proposed 3D Studio application shell

### Persistent top application bar
- Studio mark and project name.
- Project state: saved / saving / unsaved / recovery available.
- Undo and redo.
- AI activity indicator and task progress.
- Preview, render, and export actions.
- On iPhone, compact overflow for secondary actions; no tiny desktop-only controls.

### Workspace strip
Use compact, horizontally scrollable tabs on mobile and a full strip on wider screens:
1. Layout
2. Model
3. Sculpt
4. Materials
5. Rig & Animate
6. Simulate
7. Camera & Light
8. Render
9. Movie Edit
10. Composite
11. Audio
12. Assets

Tabs must switch the actual workspace composition and active tool context. They must not merely jump to distant page anchors.

### Layout workspace (default)
Desktop/tablet composition:
- Center/left: large 3D viewport.
- Right upper: Outliner / scene hierarchy.
- Right lower: contextual Properties / AI inspector.
- Bottom: Timeline / playback / keyframes.

iPhone composition:
- Main viewport takes priority.
- Outliner, properties, and timeline become accessible as large, clearly labeled drawers or switchable panels.
- Avoid squeezing four tiny editors into a phone screen.
- Preserve the same project state and terminology across device sizes.

### Editor anatomy
Every editor should have:
- A compact header with its name and context.
- A clear content area.
- Optional AI action entry point ("Ask AI to…").
- Optional advanced controls, hidden until requested.
- Consistent selection and active-object state shared across editors.

## 3. AI-only creation interaction

The primary creation surface is one natural-language command field available from every workspace. Example: "Create a realistic blue monster truck with a snake-inspired body, six oversized tires, chrome suspension, and a desert test track."

AI pipeline:
1. Interpret intent and extract explicit requirements.
2. Create a structured brief and measurable acceptance checks.
3. Plan assets, geometry, materials, animation, camera, sound, and dependencies.
4. Generate or build the required components using the appropriate available engine/model.
5. Assemble them into the shared scene/project.
6. Validate the result against the brief (required objects, counts, proportions, topology, material assignment, animation, camera coverage, audio).
7. Repair failed checks where possible.
8. Present a preview and a plain-language change summary.
9. Allow revisions such as "make the tires wider" without rebuilding unrelated parts.

The AI should expose progress in human terms: Planning → Creating geometry → Materials → Assembly → Validation → Ready to preview. Do not display fake progress or mark a stage complete before its work succeeds.

## 4. Workspace responsibilities

| Workspace | Professional capability | AI-first default |
|---|---|---|
| Layout | Scene viewport, Outliner, properties, timeline | "Create / change this scene" |
| Model | Meshes, curves, modifiers, topology, retopology | Prompt-to-model and repair |
| Sculpt | Sculpt brushes, remesh, multiresolution | Describe shape changes; AI sculpts |
| Materials | PBR materials, textures, shader graph inspection | Describe surface/look; AI builds material |
| Rig & Animate | Armatures, weights, constraints, keyframes, facial shapes | Describe motion/performance; AI rigs and animates |
| Simulate | Rigid bodies, cloth, fluids, particles, forces | Describe physical event; AI configures and runs simulation |
| Camera & Light | Cameras, lenses, exposure, lighting rigs | Describe shot and mood; AI frames and lights |
| Render | Preview/final render, passes, resolution, color management | Choose quality intent; AI selects safe settings |
| Movie Edit | Multitrack clips, transitions, titles, captions | One-prompt scene generation and AI-assisted edit |
| Composite | Layers, masks, tracking, color correction, effects | Describe final look; AI builds effect stack |
| Audio | Dialogue, Foley, ambience, music, mix | Describe sound; AI generates/arranges supported audio |
| Assets | Asset browser, collections, metadata, imports/exports | Search, organize, reuse, and validate assets |

## 5. Visual design language

- Neutral charcoal editor surfaces with subtle panel separation.
- Compact, high-contrast headers and restrained orange active-state accents.
- Thin borders and squared/low-radius controls rather than oversized rounded cards.
- A clear viewport grid, axis/orientation indicator, camera controls, selection outline, and unobtrusive status line.
- Hierarchical scene rows with object-type icons, visibility/lock controls, and search.
- Contextual properties organized into readable sections.
- Timeline with ruler, playhead, tracks, keyframes, and transport controls.
- Consistent spacing and typography; no decorative gradients that compete with the viewport.
- Accessible touch targets, readable labels, and large controls on iPhone.

Visual inspiration is structural, not a pixel-for-pixel clone. Use original icons and styling.

## 6. Truthful implementation boundaries

A Blender-like interface does not provide Blender's engines. Every visible capability must be connected to a real implementation:
- Browser scene graph and rendering engine for interactive viewport.
- Geometry algorithms or a compatible model for actual mesh generation.
- Rigging/animation and simulation engines for motion and physics.
- Material and lighting pipeline for appearance.
- Video/audio timeline and encoders for editing/export.
- Neural inference only where a model, runtime, license, memory budget, and device support are verified.

No placeholder button may imply that a capability is complete. A storyboard is not a rendered movie; a static coaster mesh is not a ride simulation; a camera orbit is not a train-follow camera; synthetic sound is not a field recording; a prompt parser is not a neural model.

For every capability, record: status (working / experimental / planned), engine or model, device compatibility, test, and known limitation.

## 7. Implementation sequence

### UX foundation
- Replace anchor-only workspace links with real workspace switching.
- Build reusable editor panels and a shared responsive workspace layout.
- Implement a genuine Outliner backed by the scene graph.
- Implement contextual Properties backed by selected object/project data.
- Implement a functional timeline/playback surface backed by animation state.
- Add accessible mobile drawers for editor panels.

### Shared project model
- Establish a single scene/project data model for objects, collections, materials, cameras, lights, animation, simulations, media, and asset references.
- Keep selection, visibility, naming, undo/redo, save, recovery, and export consistent across workspaces.

### AI production pipeline
- Replace keyword-only routing with structured intent interpretation and acceptance criteria.
- Route each requested task to a real local or hosted engine/model only when available and compatible.
- Preserve existing scene components during revisions.
- Validate generated output before calling it complete.

### Production systems
- Geometry and material generation.
- Rigging, animation, and facial/lip-sync.
- Physics and coaster ride simulation with train-follow camera.
- Rendering and compositing.
- Multitrack movie/audio editing and iPhone export.

### Quality gates
- Test on real iPhone Safari, not just desktop emulation.
- Measure memory, thermal load, performance, storage, and export reliability.
- Test screen-reader labels, touch target size, zoom, and high-contrast readability.
- Verify every acceptance scenario in docs/AI_FIRST_BLENDER_CAPABILITY_PROGRAM.md before advertising it as working.

## 8. Current repository baseline (verified during this investigation)

The current application is a single-page browser studio in `index.html`, with a dark Blender-inspired CSS skin and a horizontal workspace strip. The strip currently links to page anchors; it is not yet a set of true editor layouts. The main scene workspace is a viewport plus a control column, rather than Blender's viewport/Outliner/Properties/Timeline editor composition.

The repository already contains procedural scene/coaster construction, movie planning and viewport recording, local procedural audio, an experimental neural dialogue path, and local project storage. The README explicitly identifies important gaps: full AI model generation, true film rendering/assembly, lip-sync, full compositing/editing, and verified iPhone neural inference are not complete.

This baseline is a snapshot, not a claim that these features have passed device testing. Re-fetch the current branch and rerun tests before each implementation change.

## 9. Acceptance criteria for the Blender-inspired interface

- Workspace tabs change actual editor layouts, not just scroll position.
- Layout presents viewport, Outliner, Properties, and Timeline as coordinated editors on wide screens.
- iPhone presents the same editors through readable, accessible drawers/panels without shrinking the viewport to unusable size.
- Selecting an object in the Outliner updates the viewport selection and Properties.
- AI changes to an object update the same shared scene state and appear in the Outliner/Properties.
- Timeline playback reflects real animation state.
- Every capability shows honest status and cannot be mistaken for a completed engine when it is only a placeholder.
- One natural-language prompt remains the primary workflow; manual node graphs, scripts, and modeling operations are never required for ordinary creation.
