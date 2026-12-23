# Production-Quality 3D Creation Blueprint

## Mission

Build an original, self-owned procedural 3D creation engine with the visual ambition of major feature-animation and cinematic VFX production: distinctive silhouettes, carefully designed forms, rich materials, fine surface detail, expressive characters, convincing environments, and purposeful motion.

This is a quality target and engineering plan, not a claim that the current procedural engine already matches a major studio pipeline. Do not copy protected franchise characters, logos, signature designs, or recognizable assets. Create original designs from user prompts.

## Core product experience

Keep the interface deliberately simple:
- Project name and prompt remain together on the same page.
- The large 3D viewport remains the main event.
- The viewport begins with the small dark egg and reveals the model through a rapid, readable, piece-by-piece formation.
- Keep the two creation modes: **3D Models** and **Skins Only**.
- Avoid bringing back movie editors, coaster tools, or unrelated generator panels.

A missing project name must display **Untitled**. Never silently invent a project name or mix separate projects together.

## The model quality stack

### 1. Shape and silhouette before decoration

Every category needs its own construction recipe and proportions. Establish the recognizable outer silhouette first, then build secondary forms, tertiary details, and surface finish. A monster truck must not be a generic car with oversized wheels; a dragon must have coherent anatomy; a city must be a connected environment rather than a pile of unrelated boxes.

Use reusable component libraries, parameterized geometry, curves, lathe/extrusion/sweep geometry, bevelled edges, and custom BufferGeometry where it improves the result. Avoid relying on a handful of primitive boxes and spheres as the final form.

### 2. Layered, full-color materials

Use a deliberate multi-material palette for each asset, not one color applied to the entire model. Support physically based material properties:
- Base color, metalness, roughness, opacity and transmission where appropriate.
- Clear coat and reflective finishes for automotive paint.
- Distinct glass, rubber, chrome, painted metal, fabric, leather, skin, scales, stone, wood, concrete and foliage materials.
- Material variation, edge wear, dirt, dust, scratches, seams and surface patterns when requested.
- Prompt-aware color choices, including multiple named colors and explicit placement (for example, red body, black roof, gold trim).

Prefer procedural canvas or generated geometry textures that work in a browser without a remote generation service. Use texture atlases and shared materials when practical.

### 3. Fine detail that belongs to the object

Details must be structurally attached and correctly scaled. Examples:
- Vehicles: body panels, wheel arches, tires with tread, rims and spokes, hubs, lug nuts, grille, lamps, mirrors, handles, trim, seats, dashboard, steering wheel, exhaust, suspension and hydraulics.
- Creatures and characters: coherent anatomy, eyes, eyelids, mouth, teeth, claws, horns, scales, feathers, fur-like surface treatment, skin variation, clothing layers and accessories.
- Buildings and cities: varied architecture, roofs, facade depth, window frames, sills, doors, balconies, signage, street furniture, roads, curbs, lamps, trees and terrain.
- Props and equipment: primary form, functional subassemblies, fasteners, grips, seams, insets, labels and material-specific finish.

Do not add random detail merely to increase polygon count. Every detail should support function, scale, material, anatomy or visual identity.

### 4. Lighting and presentation

Use a balanced studio-lighting setup with key, fill and rim illumination, environment reflections where available, contact shadows, tone mapping and sensible exposure. Offer a neutral inspection lighting option so colors and geometry remain readable. Avoid a permanently black scene or crushed shadows.

### 5. Character and creature readiness

Design characters as coherent assets with proportions, facial features, layered materials and separate parts. Where animation is supported, use a hierarchy suitable for rigging: root, body, head, limbs, joints, eyes, jaw, wings or tail. A static procedural mesh should not be advertised as a fully rigged character.

### 6. Animation as a separate preview layer

Preview motion can demonstrate intended behavior: wheel rotation, suspension travel, lowrider hydraulics, monster-truck bounce, wing flaps, tail motion, blinking, jaw movement or environmental movement.

Keep preview animation separate from the base asset. The default model document and static exports must not accidentally bake preview poses into the model. If rigged animation export is added later, expose it as an explicit, separately validated export option.

## Prompt interpretation

Parse prompts into a structured specification before building:
- project name, asset category and subcategory;
- intended use and scale;
- silhouette, proportions and component list;
- colors assigned to specific components;
- material and surface finish per component;
- requested small details and accessories;
- pose or preview behavior;
- quality and performance budget.

Preserve the user's actual requested details. If a feature is not supported, do not pretend it was generated; record it as an unsupported request in the model document so a coding agent can implement it.

## Skins Only mode

Skins Only must modify appearance without silently rebuilding the base geometry. It should support material palettes, color placement, patterns, decals, roughness/metalness, wear and texture variants. Keep the base mesh and component identity stable. If no base model exists, clearly explain that a model is needed first.

## Performance and mobile

The studio must remain usable on iPhone Safari:
- Use instancing for repeated details and shared materials where possible.
- Dispose of replaced geometries, materials and textures.
- Avoid unbounded geometry creation during egg formation.
- Use sensible polygon budgets, adaptive detail and optional level of detail.
- Keep the render loop efficient; pause or reduce rendering when the page is hidden.
- Show a clear recovery message if WebGL is unavailable or the device runs out of memory.
- Keep touch orbit, zoom and pan responsive and prevent accidental page scrolling inside the viewport.

High detail means purposeful detail, not unlimited polygons. Quality must scale gracefully to the device.

## Portable model document contract

The primary export is a readable, versioned JSON document containing:
- schema version and project name (or Untitled);
- original prompt and parsed structured specification;
- model category and component inventory;
- geometry and material definitions or a portable Three.js scene;
- coordinate system, units and origin/pivot conventions;
- supported features, unsupported requests and known limitations;
- preview animation metadata kept separate from the static base model;
- reconstruction instructions and required runtime dependencies.

The document must be self-contained enough for a compatible coding agent to understand what was requested and how the scene was constructed. Do not claim an external AI service is connected unless an actual integration exists and has been tested.

## Quality gates before deployment

A release is not ready because the page loads or JavaScript parses. Test all of the following:
1. Lowrider: distinct paint zones, chrome, believable wheels, cabin detail and visible hydraulic components.
2. Monster truck: coherent chassis, oversized detailed tires, tread, rims, suspension and body proportions.
3. Dragon: coherent body, head, limbs, wings, tail, claws, scales and layered color.
4. City: connected roads, varied buildings, readable windows, street-level details and lighting.
5. Skins Only: changes materials and textures without replacing the underlying geometry.
6. Egg formation: every component appears in stages without flashing, disappearing or leaving broken transforms.
7. Viewport: inspect, orbit, zoom, reset and touch controls work on iPhone and desktop.
8. Exports: JSON parses, the portable HTML viewer opens, and copied Three.js code reconstructs the static scene in a compatible Three.js project.
9. Performance: no runaway memory growth after repeated generation and replacement.
10. Honest capability reporting: never label a procedural placeholder as a photorealistic or AI-generated asset.

## Delivery principle

Build quality category by category. First make a few supported categories genuinely excellent, then expand the library. Prefer a smaller set of dependable, detailed model families over claiming that every possible prompt can already produce a finished cinematic asset.


## Extensible creation coverage and code handoff

The studio should be designed as an extensible procedural asset system rather than a closed list of prompt keywords. Use a prompt-to-specification pipeline and a registry of category builders, reusable geometry operations, component libraries, material recipes, texture generators, and composition rules. Unknown prompts should be decomposed into recognizable parts and assembled from reusable primitives and custom geometry; unsupported requirements must be listed honestly rather than silently omitted. Expand coverage through validated category packs (vehicles, characters, creatures, architecture, interiors, nature, furniture, tools, props, machines, weapons where lawful, terrain, and abstract forms). “Anything” is a long-term extensibility goal, not a promise that every arbitrary prompt is already solved.

Provide three distinct handoff options: (1) the structured model document, (2) a portable HTML viewer project, and (3) **Copy Three.js Code**, which copies runnable JavaScript source containing the serialized static scene and loader instructions. Copy must include the current generated model, preserve component materials and transforms, and exclude preview-only animation. Clearly state the Three.js runtime dependency; copied code is not a universal interchange format for every game engine.

## Visual fidelity architecture

Use physically based materials, environment lighting/reflections, high-quality shadow maps, tone mapping, antialiasing, and adaptive render quality. Build a model-specific geometry pipeline: silhouette, primary masses, secondary forms, component separation, fine details, UV/texture strategy, and level-of-detail variants. Distinguish studio showcase quality from optimized game-ready output. Validate appearance in the target runtime; a better studio preview alone does not prove identical appearance in another game engine.


## Implemented foundation — current build

The current studio now uses a `BUILDER_REGISTRY` in the browser application. Each entry declares a category ID, display label, prompt matcher, and builder function. The generation pipeline resolves the prompt to a registry entry and calls that builder, with a generic fallback only when no supported category matches.

Current registered procedural families:
- Vehicles (including existing lowrider and monster-truck variants)
- Creatures (existing dragon/creature builder)
- Cities
- Architecture (houses, cabins, towers, offices and related structures)
- Characters (basic humanoid and robot/astronaut variants)
- Furniture (chairs, tables/desks and cabinets)
- Plants (trees, flowers and potted plants)
- Machines and industrial equipment
- Hand tools (including wrench and hammer variants)
- Bladed fantasy props (existing sword builder)

This is an initial procedural coverage layer, not proof of universal prompt understanding or cinematic/AAA output. The current builders still need visual inspection, category-specific refinement, mobile performance testing, and export validation before the studio can be called production-ready. In particular, the current character builder is a static procedural assembly, not a rigged animation-ready character.
