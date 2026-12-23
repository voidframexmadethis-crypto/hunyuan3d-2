# Foundry Film Studio — production pipeline

This repository now has a shot-based feature-film manifest builder. It lays out scenes, shots, frame ranges, render profiles and resumable frame chunks for productions up to three hours.

## Intended production stack

- **Blender** — open-source generalist DCC, Python automation, animation, simulation, compositing and Cycles/Eevee rendering.
- **Houdini** — optional licensed procedural/VFX worker for effects, destruction, particles, fluids and environments. Houdini is not silently replaced by a browser simulation.
- **Maya** — optional licensed character animation/rigging worker.
- **OpenUSD** — scene and shot interchange between DCC tools; USD packages are the hand-off format, not a replacement for renderers.
- **OpenEXR** — high-dynamic-range rendered frame sequences.
- **FFmpeg** — final picture/audio assembly and delivery encoding.

## API integration

- `POST /film/projects` — validate a film outline and create a persistent JSON production manifest.
- `GET /film/projects/{project_id}` — retrieve the manifest and render queue.
- `GET /film/capabilities` — report detected DCC executables and the current honest deployment state.

The manifest uses sequential shot frame ranges and 24-frame chunks. This allows a future worker to resume at the first unfinished chunk instead of restarting a whole feature. It does not claim that queued chunks have rendered.

## Important deployment boundary

The current repo can host the browser studio and the CPU-side API source. A real production render deployment still requires a reachable server with Blender installed, any desired Houdini/Maya licenses and plugins, OpenUSD tooling, storage, and suitable CPU/GPU capacity. The current API host has not been provisioned or verified to contain those applications. Do not expose render endpoints publicly without authentication, quotas and job isolation.

## Local checks

From `trellis-backend`:

```bash
python -m unittest discover -s tests -v
```
