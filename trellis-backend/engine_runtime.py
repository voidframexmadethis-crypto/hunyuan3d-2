"""Read-only discovery and routing metadata for 3D Model Foundry engines.

This module does not install third-party applications or claim that a missing
runtime is available. It detects executables on the host where the API runs.
"""
from __future__ import annotations

import os
import shutil
import platform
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


ENGINES = (
    Engine("blender", "Blender", "open-source", "GPL-3.0-or-later", "generalist DCC",
           ("blender",), ("BLENDER_EXECUTABLE",),
           ("modeling", "sculpting", "geometry_nodes", "materials", "rigging", "animation", "simulation", "rendering", "compositing", "python_automation"),
           "background_python", "Primary general-purpose production engine; use bpy in background mode."),
    Engine("freecad", "FreeCAD", "open-source", "LGPL-2.0-or-later", "parametric CAD",
           ("FreeCADCmd", "freecadcmd", "FreeCAD", "freecad"), ("FREECAD_EXECUTABLE",),
           ("parametric_cad", "constraints", "assemblies", "technical_drawings", "step_export"),
           "headless_python", "Precision engineering and CAD; separate from artistic mesh modeling."),
    Engine("openscad", "OpenSCAD", "open-source", "GPL-2.0-or-later", "scripted solid CAD",
           ("openscad",), ("OPENSCAD_EXECUTABLE",),
           ("scripted_cad", "constructive_solid_geometry", "parametric_parts", "stl_export"),
           "command_line", "Text-defined parametric solids and reproducible mechanical parts."),
    Engine("meshlab", "MeshLab", "open-source", "GPL-3.0-or-later", "mesh processing",
           ("meshlabserver", "meshlab"), ("MESHLAB_EXECUTABLE",),
           ("mesh_cleanup", "simplification", "repair", "conversion"),
           "command_line", "Mesh inspection, cleanup, simplification and conversion."),

    Engine("assimp", "Assimp", "open-source", "BSD-3-Clause", "3D asset import and conversion",
           ("assimp",), ("ASSIMP_EXECUTABLE",),
           ("asset_import", "asset_conversion", "mesh_formats"),
           "command_line", "Open-source model import and format conversion utility."),
    Engine("gltf_transform", "glTF Transform", "open-source", "MIT", "glTF optimization",
           ("gltf-transform",), ("GLTF_TRANSFORM_EXECUTABLE",),
           ("gltf_optimization", "mesh_compression", "texture_compression", "gltf_validation"),
           "command_line", "glTF/GLB optimization, compression and validation."),
    Engine("openusd", "OpenUSD tools", "open-source", "Apache-2.0", "USD scene interchange",
           ("usdcat", "usdzip", "usdrecord", "usdchecker"), ("USD_TOOL_EXECUTABLE",),
           ("usd_interchange", "scene_validation", "scene_packaging"),
           "command_line", "OpenUSD command-line utilities; each executable is detected independently by PATH lookup."),
    Engine("openimageio", "OpenImageIO", "open-source", "BSD-3-Clause", "texture and image processing",
           ("oiiotool",), ("OIIO_TOOL_EXECUTABLE",),
           ("texture_processing", "image_conversion", "image_validation"),
           "command_line", "Batch texture and image processing for material pipelines."),
    Engine("ffmpeg", "FFmpeg", "open-source", "LGPL-2.1-or-later / GPL-2.0-or-later builds", "media pipeline",
           ("ffmpeg", "ffprobe"), ("FFMPEG_EXECUTABLE",),
           ("video_encoding", "audio_processing", "preview_rendering"),
           "command_line", "Video/audio encoding and metadata inspection; build licensing depends on enabled codecs."),
    Engine("imagemagick", "ImageMagick", "open-source", "ImageMagick License", "image conversion",
           ("magick", "convert"), ("IMAGEMAGICK_EXECUTABLE",),
           ("image_conversion", "thumbnail_generation", "batch_image_processing"),
           "command_line", "Image conversion and batch processing utility."),
    Engine("inkscape", "Inkscape", "open-source", "GPL-2.0-or-later", "vector graphics",
           ("inkscape",), ("INKSCAPE_EXECUTABLE",),
           ("vector_art", "svg_import", "svg_export"),
           "command_line", "Vector illustration and SVG asset pipeline."),
    Engine("gimp", "GIMP", "open-source", "GPL-3.0-or-later", "image editing",
           ("gimp", "gimp-console"), ("GIMP_EXECUTABLE",),
           ("image_editing", "texture_painting", "batch_image_processing"),
           "command_line", "Raster image editing and texture preparation."),
    Engine("krita", "Krita", "open-source", "GPL-3.0-or-later", "digital painting",
           ("krita",), ("KRITA_EXECUTABLE",),
           ("digital_painting", "texture_authoring", "concept_art"),
           "command_line", "Digital painting and hand-authored texture assets."),
    Engine("povray", "POV-Ray", "open-source", "AGPL-3.0", "scene rendering",
           ("povray",), ("POVRAY_EXECUTABLE",),
           ("ray_tracing", "scene_rendering", "procedural_rendering"),
           "command_line", "Script-driven ray-traced scene renderer."),
    Engine("instant_meshes", "Instant Meshes", "open-source", "BSD-3-Clause", "retopology",
           ("InstantMeshes", "instant-meshes"), ("INSTANT_MESHES_EXECUTABLE",),
           ("retopology", "quad_remeshing", "mesh_cleanup"),
           "command_line", "Automatic quad-dominant remeshing and retopology utility."),
    Engine("houdini", "Houdini", "commercial", "commercial-license", "procedural VFX",
           ("houdini", "hython", "houdini.exe"), ("HOUDINI_EXECUTABLE", "HYTHON_EXECUTABLE"),
           ("procedural_nodes", "vfx", "particles", "fluids", "destruction", "simulation", "terrain"),
           "hython_or_hapi", "Requires a compatible Houdini installation and applicable license."),
    Engine("maya", "Autodesk Maya", "commercial", "commercial-license", "animation and character DCC",
           ("maya", "mayapy", "maya.exe"), ("MAYA_EXECUTABLE", "MAYAPY_EXECUTABLE"),
           ("character_rigging", "animation", "simulation", "modeling", "python_automation"),
           "mayapy_or_batch", "Requires a compatible Maya installation and applicable license."),
    Engine("3dsmax", "Autodesk 3ds Max", "commercial", "commercial-license", "modeling and visualization",
           ("3dsmax", "3dsmax.exe"), ("THREEDS_MAX_EXECUTABLE",),
           ("hard_surface_modeling", "architectural_visualization", "rendering", "scripting"),
           "maxscript_or_python", "Windows-oriented runtime; requires a compatible installation and license."),
    Engine("cinema4d", "Cinema 4D", "commercial", "commercial-license", "motion graphics and DCC",
           ("Cinema 4D", "c4d", "Commandline"), ("CINEMA4D_EXECUTABLE",),
           ("motion_graphics", "procedural_modeling", "animation", "rendering"),
           "commandline_or_sdk", "Requires a compatible Cinema 4D installation and applicable license."),
    Engine("zbrush", "ZBrush", "commercial", "commercial-license", "digital sculpting",
           ("ZBrush", "ZBrush.exe"), ("ZBRUSH_EXECUTABLE",),
           ("digital_sculpting", "high_poly_detail", "surface_detail", "mesh_export"),
           "file_exchange", "Desktop sculpting application; automation availability varies by version."),
)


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
        state = "available" if executable else "not_installed"
        results.append({
            **asdict(engine),
            "executables": list(engine.executables),
            "environment_keys": list(engine.environment_keys),
            "capabilities": list(engine.capabilities),
            "detected_executable": executable,
            "status": state,
            "license_check": "not_verified" if executable and engine.family == "commercial" else
                             ("not_applicable" if engine.family == "open-source" else "not_detected"),
            "host_platform": system,
        })
    return {
        "schema_version": "1.0",
        "discovery": "host_executable_detection_only",
        "host_platform": system,
        "engines": results,
        "policy": {
            "never_claim_missing_engines_are_installed": True,
            "commercial_engines_require_user_supplied_valid_license": True,
            "no_automatic_download_or_license_bypass": True,
            "shared_exchange_formats": ["glTF", "GLB", "OBJ", "STL", "PLY", "STEP (CAD engines)"],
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
            candidates.append({"engine_id": item["id"], "label": item["label"],
                               "covered_capabilities": covered, "coverage_count": len(covered)})
    return sorted(candidates, key=lambda item: (-item["coverage_count"], item["label"]))
