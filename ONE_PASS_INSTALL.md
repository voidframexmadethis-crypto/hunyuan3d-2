# Foundry free-software-only installation

Foundry's Linux server image installs its free-software production toolchain in one Docker build. The install is repeat-safe and runs before the API starts; there is no per-tool setup wizard.

## Included in the current server image

- Blender — procedural modeling, scripting and rendering
- OpenSCAD — scripted solid CAD
- FreeCAD — parametric CAD and STEP workflows
- MeshLab — mesh inspection and processing
- Assimp — 3D asset import/conversion
- OpenImageIO tools — image and texture processing
- ImageMagick — image conversion
- FFmpeg — audio/video processing (exact package build licensing must be audited)
- POV-Ray — command-line scene rendering

The source installer is `scripts/install-foundry.sh`. The Docker image invokes it automatically during image build.

## Free-only policy

Paid, proprietary, subscription-only, and trial-restricted applications are excluded from the active engine registry, recommendation system, production stack, and installer. This includes Houdini, Maya, 3ds Max, Cinema 4D, ZBrush, Substance, Marvelous Designer, RizomUV, TopoGun, SpeedTree, Arnold, RenderMan, Redshift, Marmoset, and Unreal Engine (source-available under separate Epic terms, not an open-source engine).

The complete policy and per-engine license notes are in `trellis-backend/license_manifest.json`, exposed by `/engines/licenses`. Free software can still carry obligations: GPL/AGPL source and notice requirements, LGPL component conditions, and third-party dependency licenses. Foundry must preserve those obligations when redistributing binaries or images.

The manifest is deliberately conservative. In particular, the exact FFmpeg Debian build and linked libraries must be audited before claiming the binary is LGPL-only or redistributing it as such. Third-party plugins, fonts, brushes, textures, models, and asset libraries have separate terms.

## Important deployment distinction

This installs tools into the Linux API container, not onto an iPhone. The iPhone remains the studio control and review client. The container must be built and deployed on a compatible server before those installed tools are available to the live studio. This package does not install a GPU inference model or download neural model weights; live AI text-to-3D still requires a compatible GPU deployment and model setup.

## Build and verification

The CI workflow runs shell syntax validation, backend tests, browser syntax checks, and a Docker build. A successful Docker build verifies package resolution and image construction; it does not prove every optional executable is exposed under the same command name on every Linux distribution, nor that every specialist adapter is production-ready.
