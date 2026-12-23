"""Engine inventory and honest capability routing for Foundry.

Detection only proves that an executable exists on the API host. It does not
prove a license, plugin, compatible version, or a working production adapter.
"""
from __future__ import annotations

import os
import platform
import shutil
from dataclasses import asdict, dataclass
from typing import Optional


@dataclass(frozen=True)
class Engine:
    id: str
    label: str
    family: str
    license: str
    role: str
    executables: tuple[str, ...]
    environment_keys: tuple[str, ...]
    capabilities: tuple[str, ...]
    integration: str
    notes: str


ENGINE_CATALOG = (
    Engine("blender", "Blender", "open-source", "GPL-3.0-or-later", "generalist DCC",
           ("blender",), ("BLENDER_EXECUTABLE",),
           ("modeling", "sculpting", "geometry_nodes", "materials", "rigging", "animation", "simulation", "rendering", "compositing", "python_automation"),
           "partial_adapter", "Background Python adapter currently builds bounded primitive assemblies; full sculpt/animation workflows remain future work."),
    Engine("unreal", "Unreal Engine", "source-available/commercial", "Epic EULA; terms vary by use",
           "real-time engine and in-engine modeling",
           ("UnrealEditor", "UnrealEditor-Cmd", "UE5Editor", "UE4Editor"),
           ("UNREAL_EDITOR_EXECUTABLE",),
           ("realtime_rendering", "modeling_mode", "geometry_scripting", "nanite", "virtual_production", "usd_stage", "cinematics"),
           "planned_adapter", "Epic's Modeling Mode and Geometry Scripting are real modeling tools; host detection is not an Unreal project integration."),
    Engine("houdini", "Houdini", "commercial", "commercial-license", "procedural VFX",
           ("houdini", "hython", "houdini.exe"), ("HOUDINI_EXECUTABLE", "HYTHON_EXECUTABLE"),
           ("procedural_nodes", "vfx", "particles", "fluids", "destruction", "simulation", "terrain", "procedural_modeling"),
           "planned_adapter", "Requires a compatible Houdini installation and applicable license; Hython/HAPI adapter is not yet implemented."),
    Engine("maya", "Autodesk Maya", "commercial", "commercial-license", "animation and character DCC",
           ("maya", "mayapy", "maya.exe"), ("MAYA_EXECUTABLE", "MAYAPY_EXECUTABLE"),
           ("character_rigging", "animation", "simulation", "modeling", "python_automation"),
           "planned_adapter", "Requires compatible installation and license; Maya batch adapter is not yet implemented."),
    Engine("3dsmax", "Autodesk 3ds Max", "commercial", "commercial-license", "modeling and visualization",
           ("3dsmax", "3dsmax.exe"), ("THREEDS_MAX_EXECUTABLE",),
           ("hard_surface_modeling", "architectural_visualization", "rendering", "scripting"),
           "planned_adapter", "Requires compatible Windows installation and license."),
    Engine("cinema4d", "Cinema 4D", "commercial", "commercial-license", "motion graphics and DCC",
           ("Cinema 4D", "c4d", "Commandline"), ("CINEMA4D_EXECUTABLE",),
           ("motion_graphics", "procedural_modeling", "animation", "rendering"),
           "planned_adapter", "Requires compatible installation and license."),
    Engine("zbrush", "ZBrush", "commercial", "commercial-license", "digital sculpting",
           ("ZBrush", "ZBrush.exe"), ("ZBRUSH_EXECUTABLE",),
           ("digital_sculpting", "high_poly_detail", "surface_detail", "mesh_export"),
           "planned_adapter", "Desktop sculpting application; automation availability varies by version."),
    Engine("substance_painter", "Substance 3D Painter", "commercial", "commercial-license", "3D texture painting",
           ("Adobe Substance 3D Painter", "substance3d_painter", "Substance3DPainter.exe"), ("SUBSTANCE_PAINTER_EXECUTABLE",),
           ("texture_painting", "pbr_materials", "texture_baking", "uv_texturing"),
           "planned_adapter", "Requires a compatible installation and license; no Painter automation adapter yet."),
    Engine("substance_designer", "Substance 3D Designer", "commercial", "commercial-license", "procedural materials",
           ("Adobe Substance 3D Designer", "Substance3DDesigner.exe"), ("SUBSTANCE_DESIGNER_EXECUTABLE",),
           ("procedural_materials", "texture_graphs", "pbr_materials"),
           "planned_adapter", "Requires a compatible installation and license."),
    Engine("marvelous_designer", "Marvelous Designer", "commercial", "commercial-license", "cloth and garment simulation",
           ("MarvelousDesigner", "MarvelousDesigner.exe"), ("MARVELOUS_DESIGNER_EXECUTABLE",),
           ("cloth_simulation", "garment_design", "fabric_patterns"),
           "planned_adapter", "Requires compatible installation and license."),
    Engine("rizomuv", "RizomUV", "commercial", "commercial-license", "UV authoring",
           ("RizomUV", "RizomUV.exe"), ("RIZOMUV_EXECUTABLE",),
           ("uv_unwrap", "uv_layout", "uv_packing"),
           "planned_adapter", "Requires compatible installation and license."),
    Engine("topogun", "TopoGun", "commercial", "commercial-license", "retopology",
           ("TopoGun", "TopoGun.exe"), ("TOPOGUN_EXECUTABLE",),
           ("retopology", "quad_remeshing", "bake_cages"),
           "planned_adapter", "Requires compatible installation and license."),
    Engine("speedtree", "SpeedTree", "commercial", "commercial-license", "vegetation authoring",
           ("SpeedTree Modeler", "SpeedTree.exe"), ("SPEEDTREE_EXECUTABLE",),
           ("procedural_vegetation", "trees", "foliage"),
           "planned_adapter", "Requires compatible installation and license."),
    Engine("realityscan", "RealityScan", "commercial", "commercial-license", "photogrammetry",
           ("RealityScan", "RealityScan.exe"), ("REALITYSCAN_EXECUTABLE",),
           ("photogrammetry", "image_reconstruction", "real_world_scanning"),
           "planned_adapter", "Photogrammetry application; requires compatible installation and applicable terms."),
    Engine("arnold", "Arnold Renderer", "commercial", "commercial-license", "offline rendering",
           ("kick", "arnold.exe"), ("ARNOLD_EXECUTABLE",),
           ("path_tracing", "offline_rendering", "production_rendering"),
           "planned_adapter", "Renderer executable detection does not configure a DCC plugin or license."),
    Engine("renderman", "RenderMan", "commercial", "commercial-license", "production rendering",
           ("prman", "renderman"), ("RENDERMAN_EXECUTABLE",),
           ("path_tracing", "offline_rendering", "production_rendering"),
           "planned_adapter", "Requires compatible installation, renderer configuration and applicable license."),
    Engine("redshift", "Redshift", "commercial", "commercial-license", "GPU rendering",
           ("redshiftCmdLine", "redshift"), ("REDSHIFT_EXECUTABLE",),
           ("gpu_rendering", "offline_rendering", "production_rendering"),
           "planned_adapter", "Requires compatible installation, GPU support and applicable license."),
    Engine("marmoset", "Marmoset Toolbag", "commercial", "commercial-license", "look development and baking",
           ("Toolbag", "Toolbag.exe"), ("MARMOSET_EXECUTABLE",),
           ("lookdev", "texture_baking", "presentation_rendering"),
           "planned_adapter", "Requires compatible installation and license."),
    Engine("freecad", "FreeCAD", "open-source", "LGPL-2.0-or-later", "parametric CAD",
           ("FreeCADCmd", "freecadcmd", "FreeCAD", "freecad"), ("FREECAD_EXECUTABLE",),
           ("parametric_cad", "constraints", "assemblies", "technical_drawings", "step_export"),
           "partial_adapter", "Bounded primitive-to-STEP adapter exists; not a general mechanical CAD agent."),
    Engine("openscad", "OpenSCAD", "open-source", "GPL-2.0-or-later", "scripted solid CAD",
           ("openscad",), ("OPENSCAD_EXECUTABLE",),
           ("scripted_cad", "constructive_solid_geometry", "parametric_parts", "stl_export"),
           "partial_adapter", "Bounded primitive-to-STL adapter exists; arbitrary CAD generation is not implemented."),
    Engine("meshlab", "MeshLab", "open-source", "GPL-3.0-or-later", "mesh processing",
           ("meshlabserver", "meshlab"), ("MESHLAB_EXECUTABLE",),
           ("mesh_cleanup", "simplification", "repair", "conversion"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("assimp", "Assimp", "open-source", "BSD-3-Clause", "3D asset import and conversion",
           ("assimp",), ("ASSIMP_EXECUTABLE",),
           ("asset_import", "asset_conversion", "mesh_formats"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("gltf_transform", "glTF Transform", "open-source", "MIT", "glTF optimization",
           ("gltf-transform",), ("GLTF_TRANSFORM_EXECUTABLE",),
           ("gltf_optimization", "mesh_compression", "texture_compression", "gltf_validation"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("openusd", "OpenUSD tools", "open-source", "Apache-2.0", "USD scene interchange",
           ("usdcat", "usdzip", "usdrecord", "usdchecker"), ("USD_TOOL_EXECUTABLE",),
           ("usd_interchange", "scene_validation", "scene_packaging"),
           "planned_adapter", "USD command-line tools are detected independently; no scene pipeline adapter yet."),
    Engine("openimageio", "OpenImageIO", "open-source", "BSD-3-Clause", "texture and image processing",
           ("oiiotool",), ("OIIO_TOOL_EXECUTABLE",),
           ("texture_processing", "image_conversion", "image_validation"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("ffmpeg", "FFmpeg", "open-source", "LGPL/GPL depending on build", "media pipeline",
           ("ffmpeg", "ffprobe"), ("FFMPEG_EXECUTABLE",),
           ("video_encoding", "audio_processing", "preview_rendering"),
           "partial_adapter", "Installed in the container and used for media tooling; not a full render-worker pipeline."),
    Engine("imagemagick", "ImageMagick", "open-source", "ImageMagick License", "image conversion",
           ("magick", "convert"), ("IMAGEMAGICK_EXECUTABLE",),
           ("image_conversion", "thumbnail_generation", "batch_image_processing"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("inkscape", "Inkscape", "open-source", "GPL-2.0-or-later", "vector graphics",
           ("inkscape",), ("INKSCAPE_EXECUTABLE",),
           ("vector_art", "svg_import", "svg_export"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("gimp", "GIMP", "open-source", "GPL-3.0-or-later", "image editing",
           ("gimp", "gimp-console"), ("GIMP_EXECUTABLE",),
           ("image_editing", "texture_painting", "batch_image_processing"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("krita", "Krita", "open-source", "GPL-3.0-or-later", "digital painting",
           ("krita",), ("KRITA_EXECUTABLE",),
           ("digital_painting", "texture_authoring", "concept_art"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("povray", "POV-Ray", "open-source", "AGPL-3.0", "scene rendering",
           ("povray",), ("POVRAY_EXECUTABLE",),
           ("ray_tracing", "scene_rendering", "procedural_rendering"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("instant_meshes", "Instant Meshes", "open-source", "BSD-3-Clause", "retopology",
           ("InstantMeshes", "instant-meshes"), ("INSTANT_MESHES_EXECUTABLE",),
           ("retopology", "quad_remeshing", "mesh_cleanup"),
           "planned_adapter", "Executable detection only; no job adapter."),
    Engine("autoremesher", "AutoRemesher", "open-source", "MIT", "automatic quad retopology",
           ("autoremesher", "AutoRemesher"), ("AUTOREMESHER_EXECUTABLE",),
           ("retopology", "quad_remeshing", "high_poly_cleanup", "animation_topology"),
           "planned_adapter", "Open-source quad remesher; executable detection only until a safe job adapter is implemented."),
    Engine("material_maker", "Material Maker", "open-source", "MIT (verify bundled dependencies)", "procedural PBR materials",
           ("material-maker", "MaterialMaker"), ("MATERIAL_MAKER_EXECUTABLE",),
           ("procedural_materials", "pbr_materials", "texture_graphs", "texture_authoring"),
           "planned_adapter", "Node-based PBR material authoring; executable detection only until a job adapter is implemented."),
    Engine("makehuman", "MakeHuman", "open-source", "AGPL-3.0 (core assets CC0; verify add-ons)", "human base-mesh generation",
           ("makehuman", "MakeHuman"), ("MAKEHUMAN_EXECUTABLE",),
           ("human_base_meshes", "character_prototyping", "anatomical_proportions"),
           "planned_adapter", "Creates human base meshes; not a substitute for detailed sculpting, clothing or final rigging."),
    Engine("orcaslicer", "OrcaSlicer", "open-source", "AGPL-3.0 (optional vendor plugins may differ)", "3D printing preparation",
           ("orca-slicer", "OrcaSlicer"), ("ORCASLICER_EXECUTABLE",),
           ("3d_print_slicing", "support_generation", "print_calibration", "gcode_export"),
           "planned_adapter", "Optional print-preparation tool only; it does not model or sculpt geometry."),
)


# Foundry is free-software-only. Paid/proprietary catalog entries are not active.
ENGINES = tuple(engine for engine in ENGINE_CATALOG if engine.family == "open-source")


def _resolve(engine: Engine) -> Optional[str]:
    for key in engine.environment_keys:
        candidate = os.environ.get(key)
        if candidate and os.path.isfile(candidate):
            return candidate
    for name in engine.executables:
        found = shutil.which(name)
        if found:
            return found
    return None


def discover_engines():
    system = platform.system().lower()
    results = []
    for engine in ENGINES:
        executable = _resolve(engine)
        results.append({
            **asdict(engine),
            "executables": list(engine.executables),
            "environment_keys": list(engine.environment_keys),
            "capabilities": list(engine.capabilities),
            "detected_executable": executable,
            "status": "available" if executable else "not_installed",
            "integration_status": engine.integration,
            "license_check": "not_verified" if executable and engine.family != "open-source" else
                             ("not_applicable" if engine.family == "open-source" else "not_detected"),
            "host_platform": system,
        })
    return {
        "schema_version": "1.2",
        "discovery": "host_executable_detection_only",
        "host_platform": system,
        "engines": results,
        "policy": {
            "never_claim_missing_engines_are_installed": True,
            "free_software_only": True,
            "excluded_families": ["commercial", "source-available/commercial"],
            "only_free_software_engines_are_discovered_or_recommended": True,
            "no_automatic_download_or_license_bypass": True,
            "proprietary_software_is_not_part_of_foundry": True,
            "integration_status_is_separate_from_installation_status": True,
            "shared_exchange_formats": ["USD", "glTF", "GLB", "FBX", "OBJ", "STL", "PLY", "STEP"],
        },
    }


def recommend_engine(requested_capabilities):
    """Return installed engines that cover the most requested capabilities."""
    requested = set(requested_capabilities or [])
    candidates = []
    for item in discover_engines()["engines"]:
        if item["status"] != "available":
            continue
        covered = sorted(requested.intersection(item["capabilities"]))
        if covered:
            candidates.append({
                "engine_id": item["id"],
                "label": item["label"],
                "covered_capabilities": covered,
                "coverage_count": len(covered),
                "integration_status": item["integration_status"],
            })
    return sorted(candidates, key=lambda item: (-item["coverage_count"], item["label"]))


def production_stack():
    """Describe the intended multi-application stack without implying it is installed."""
    stages = [
        {"stage": "ai_geometry", "purpose": "Generate initial geometry from text or reference images",
         "preferred": ["deployed_neural_generator"], "integration_status": "not_deployed"},
        {"stage": "sculpt_and_model", "purpose": "Refine anatomy, silhouettes, hard surfaces and fine geometry",
         "preferred": ["blender"], "integration_status": "partial"},
        {"stage": "procedural_and_vfx", "purpose": "Procedural assets, terrain, fluids, destruction and effects",
         "preferred": ["blender"], "integration_status": "planned"},
        {"stage": "cloth_and_vegetation", "purpose": "Garments, fabric simulation, trees and foliage",
         "preferred": ["blender"], "integration_status": "planned"},
        {"stage": "character_base_meshes", "purpose": "Generate editable human base meshes before detailed sculpting and rigging",
         "preferred": ["makehuman", "blender"], "integration_status": "planned"},
        {"stage": "uv_and_materials", "purpose": "UV layout, PBR texturing and material authoring",
         "preferred": ["blender", "material_maker", "gimp", "krita"], "integration_status": "planned"},
        {"stage": "retopology_and_validation", "purpose": "Clean topology, mesh repair, optimization and validation",
         "preferred": ["autoremesher", "instant_meshes", "meshlab", "gltf_transform"], "integration_status": "planned"},
        {"stage": "3d_print_preparation", "purpose": "Optional slicing, support generation and printer-ready G-code",
         "preferred": ["orcaslicer"], "integration_status": "planned"},
        {"stage": "scene_interchange", "purpose": "Preserve scene hierarchy, variants, materials and animation between tools",
         "preferred": ["openusd", "gltf_transform", "assimp"], "integration_status": "planned"},
        {"stage": "real_time_and_cinematics", "purpose": "Real-time scenes, virtual production and cinematic presentation",
         "preferred": ["blender"], "integration_status": "planned"},
        {"stage": "offline_rendering", "purpose": "High-end final-frame rendering",
         "preferred": ["blender", "povray"], "integration_status": "planned"},
    ]
    return {
        "schema_version": "1.0",
        "status": "roadmap_with_partial_adapters",
        "principle": "Route each asset through suitable specialist tools; do not require every application for every asset.",
        "interchange_strategy": ["OpenUSD for complex scenes and shot interchange", "glTF/GLB for portable real-time assets", "FBX where character/animation compatibility requires it", "OBJ/PLY/STL/STEP for geometry and CAD handoff"],
        "stages": stages,
        "software_policy": "Free and open-source software only. Proprietary and paid engines are excluded from the active registry and production stack.",
    }
