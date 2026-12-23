# Coaster Mixer Feature-Parity Program for 3D Studio

Status: implementation contract and staged delivery plan. This document does not claim that the listed capabilities are already implemented.

## Goal

Bring the complete user-facing feature set and core workflows documented by the Coaster Mixer Blender add-on into the browser-based 3D Studio, redesigned as an AI-first, iPhone-friendly experience. Reimplement the concepts against this application's own scene, geometry, animation, and simulation architecture. Do not copy GPL source code into this repository unless the project explicitly chooses and complies with the GPL-3.0-or-later obligations. The upstream project is https://github.com/mle-gall/coasterMixer.

"Feature parity" means functional equivalents, not a visual imitation of Blender's panels. Each feature must have a real data model, user operation, deterministic evaluation, persistence, and tests.

## Upstream feature inventory

### Track authoring and route graph
- Native track pieces represented as connected curve segments.
- Open routes, closed circuits, disconnected figures, and later connection into a route.
- Extend either endpoint and preserve existing evaluated geometry.
- Forward and reversed route pieces.
- Branching switches and route alternatives.
- Route traversal and continuity validation.
- Track design profiles and compatibility checks.
- Attach authored track to a ride/coaster root and configure station/run setup.
- Preserve authored data on track pieces; keep scene-level state separate.

### Track design nodes and influence layers
- Location, Bearing, Bank, Radius, and Force design nodes.
- Node influence before/after distances, falloff, strength, enable/disable and modifier order.
- Local influence layers and overlap grouping.
- Add, delete, select, multi-select, cycle, reorder, and move nodes.
- Move nodes in world/local coordinates and slide them by distance along the evaluated track.
- Bearing rotation and direction-of-travel controls.
- Deterministic sequential layer evaluation.
- Preserve node identity, selection, force references, order, and legacy data on save/load.
- Capture incoming vertical G, lateral G, and roll into editable curves.
- Separate force and roll curves; edit, recapture, and preserve edits until explicit recapture.
- Smooth Bézier/F-curve interpolation, endpoint preservation, error-bounded key reduction.
- Provisional entry speed, unit-aware speed entry (m/s and km/h), and force readouts.
- Wireframe tube previews with bi-, tri-, and quadri-tube guides, gauge, backbone height, and optional side colors.

### Hardware, blocks, sensors, and control logic
- Transport/lift zones, friction brakes, magnetic trim brakes, and other actuator spans.
- Physical hardware spans remain distinct from controller/occupancy spans.
- Block sections and occupancy boundaries.
- Sequential block programs and block sequencing.
- Sensors and named animation-channel triggers.
- Node-based control graphs with execution, numeric, and actuator-reference sockets.
- Reusable nested control groups with per-instance numeric/actuator inputs.
- Templates that create editable groups.
- Group editing, extraction, nesting, single-user conversion, and input binding.
- Execution-state inspection and deterministic timeline scrubbing, including backwards.
- Hardware presets, per-block overlays/colors, and visual active-state feedback.
- Controller completion versus physical train-tail clearance.
- Explicitly document upstream limitations: one-train simulation; multi-train reservations, switch locking/scheduling, external Block Logic import/export and branching/recursive control groups are not upstream-complete features.

### Train followers, camera, and ride simulation
- Place followers at accurate arc-length offsets along multi-piece/reversed routes.
- Multiple followers per train, train-car spacing, and train alignment.
- Continuous Z-up and minimum-twist orientation frames through vertical elements.
- Ride camera attached to any train car, with XYZ seat offsets.
- Deterministic camera shake driven by speed and G forces.
- Deterministic physics preview from a timeline.
- Bake the exact preview trajectory to animation keyframes.
- Rolling resistance and aerodynamic drag.
- Timeline playback and scrubbing must produce repeatable positions and camera results.

## Browser studio architecture required

1. **Route graph model:** stable IDs for track pieces, endpoints, direction, connections, switches, route traversal, and station root.
2. **Track evaluation engine:** arc-length parameterization, adaptive sampling, continuous orientation frames, curvature/banking, profile sweeps, and deterministic caches.
3. **Design modifier stack:** typed nodes, influence ranges, falloff, strength, enable state, stable order, and undoable edits.
4. **Hardware model:** independent physical actuator spans and control/occupancy regions.
5. **Control-graph runtime:** typed sockets, sequential execution, nested reusable groups, per-instance state, sensors, and named animation channels.
6. **Ride simulation:** deterministic time-step/trajectory evaluation, train followers, drag/resistance, lift/launch/brake behavior, and explicit simulation limitations.
7. **Camera system:** train-car mounts, seat offsets, continuous orientation, speed/G-driven shake, and recording.
8. **Scene integration:** generated track hardware, trains, stations, supports, terrain, materials, lights, and editable object hierarchy.
9. **Persistence:** versioned project schema, backward-compatible migrations, IndexedDB autosave, import/export, and recovery.
10. **Mobile-first UI:** large touch targets, readable controls, accessible labels, collapsible panels, and viewport-first interaction.

## Delivery stages and acceptance tests

### Stage 1 — Route graph and robust track evaluation
- Build connected multi-piece routes with reversed segments and closed loops.
- Compute distance along the complete route, not per-curve approximations.
- Produce stable tangent/up/side frames through vertical loops and twists.
- Sweep selectable track profiles and generate guide previews.
- Validate continuity at every connection.
Acceptance: a route can be traversed forward and backward without position/orientation jumps; distance offsets match measured route length within documented tolerance; frame orientation remains finite and continuous through vertical elements.

### Stage 2 — Track design modifier stack
- Add Location, Bearing, Bank, Radius and Force-equivalent nodes.
- Implement influence/falloff/strength/order and editable force/roll curves.
- Add node selection, multi-select, move, slide, reorder, disable and recapture.
Acceptance: modifier evaluation is deterministic; edits outside influence zones do not move unaffected track; save/reload preserves node identity and order; recapture is explicit and undoable.

### Stage 3 — Hardware and block/control graph
- Add lift/transport, friction brake, magnetic trim, sensors, blocks, occupancy boundaries and visual overlays.
- Add typed control graph and reusable nested groups.
- Separate hardware activation from block occupancy and train-tail clearance.
Acceptance: deterministic controller execution on timeline scrubbing; actuator references resolve correctly; a controller cannot release physical occupancy before the train tail clears.

### Stage 4 — Train followers, ride physics and camera
- Build multiple train-car followers at accurate route distances.
- Add continuous orientation and deterministic ride trajectory.
- Add drag, rolling resistance, lifts, brakes and speed readouts.
- Add car-mounted camera, seat offsets and deterministic shake.
- Bake the same preview trajectory to keyframes.
Acceptance: scrubbing and playback produce the same train/camera transform; front-seat camera remains aligned through inversions; recording visibly contains the moving ride.

### Stage 5 — Full coaster scene and Blender-style production workflow
- Build detailed rail assemblies, ties, connectors, support structures, stations, train details, park environment, materials and lighting.
- Integrate route, train, camera and hardware objects into the scene hierarchy.
- Add timeline, outliner, properties, geometry, simulation, animation and render workspaces.
Acceptance: generated coaster is editable by component; changing one component does not rebuild unrelated scene objects; mobile viewport remains responsive.

### Stage 6 — AI authoring and natural-language editing
- Convert a prompt into a structured coaster brief.
- Generate track graph, design nodes, hardware, blocks, train, scenery, materials and cameras.
- Support targeted edits to existing objects without destroying unrelated work.
- Explain unsupported or unsafe requests rather than silently approximating them.
Acceptance: the same prompt and seed produce reproducible structure; targeted edit changes only intended objects; every claimed feature is backed by a real test.

## Explicit non-goals and truthfulness
- This is a creative virtual coaster tool, not certified amusement-ride engineering or structural safety software.
- Visual support placement is not proof of real-world structural adequacy.
- Multi-train dispatch, switch interlocking, block reservation and scheduling must not be advertised until implemented and tested.
- Do not label procedural geometry as neural AI inference.
- Do not claim a feature is complete based only on a UI control or static preview.
- The upstream add-on is evolving; maintain a dated feature audit and revisit its release notes before each parity milestone.

## Upstream references
- https://github.com/mle-gall/coasterMixer
- https://github.com/mle-gall/coasterMixer/wiki/Track-Design
- https://github.com/mle-gall/coasterMixer/wiki/Feature-Rundown
- https://github.com/mle-gall/coasterMixer/wiki/Usage-Guide
- https://github.com/mle-gall/coasterMixer/blob/main/CHANGELOG.md
