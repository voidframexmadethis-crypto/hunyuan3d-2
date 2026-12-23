# One-pass Foundry installation

Foundry's Linux server image installs its redistributable, headless production toolchain in one Docker build. The install is repeat-safe and runs before the API starts; there is no per-tool setup wizard.

## Included in the server image

- Blender — procedural modeling, scripting and rendering
- OpenSCAD — scripted solid CAD
- FreeCAD — parametric CAD and STEP workflows
- MeshLab — mesh inspection and processing
- Assimp — 3D asset import/conversion
- OpenImageIO tools — image and texture processing
- ImageMagick — image conversion
- FFmpeg — audio/video processing
- POV-Ray — command-line scene rendering

The source installer is `scripts/install-foundry.sh`. The Docker image invokes it automatically during image build. The engine registry remains the source of truth for whether a particular executable is detected and whether a working adapter exists.

## Not bundled

Unreal Engine, Houdini, Maya, 3ds Max, Cinema 4D, ZBrush, Substance, Marvelous Designer, RizomUV, TopoGun, SpeedTree, RealityScan, Arnold, RenderMan, Redshift and Marmoset are proprietary or separately licensed products. Foundry does not redistribute their installers, bypass licensing, or claim they are installed. Their adapters and project integrations must be implemented and tested individually; detection alone is not integration.

## Important deployment distinction

This installs tools into the Linux API container, not onto an iPhone. The iPhone remains the studio control and review client. The container must be built and deployed on a compatible server before those installed tools are available to the live studio. This package does not install a GPU inference model or download neural model weights; live AI text-to-3D still requires a compatible GPU deployment and model setup.

## Build and verification

The CI workflow runs shell syntax validation, backend tests, browser syntax checks, and a Docker build. A successful Docker build verifies package resolution and image construction; it does not prove every optional executable is exposed under the same command name on every Linux distribution, nor does it prove every DCC adapter is production-ready.
