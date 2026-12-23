"""Foundry AI Director: honest, capability-aware routing for 3D asset jobs.

This module creates an execution plan; it never marks a planned integration as run.
Only adapters with a concrete route are executable today.
"""
from __future__ import annotations

from typing import Any

GAME_FORMATS = {"glb", "gltf", "fbx", "obj", "stl"}
KEYWORDS = {
    "vehicle": ("car", "truck", "vehicle", "monster truck", "boat", "motorcycle"),
    "character": ("character", "person", "human", "creature", "monster", "animal"),
    "environment": ("building", "house", "castle", "tree", "rock", "environment", "map"),
    "prop": ("weapon", "tool", "chair", "table", "prop", "machine", "gear"),
}


def classify_asset(prompt: str, asset_type: str | None = None) -> str:
    if asset_type in {"vehicle", "character", "environment", "prop", "unknown"}:
        return asset_type
    lowered = prompt.lower()
    for category, terms in KEYWORDS.items():
        if any(term in lowered for term in terms):
            return category
    return "unknown"


def build_pipeline_plan(
    prompt: str,
    engines: dict[str, Any],
    *,
    ai_ready: bool = False,
    requested_format: str = "glb",
    asset_type: str | None = None,
) -> dict[str, Any]:
    """Return a truthful stage plan using host detection and adapter metadata."""
    clean_prompt = " ".join(prompt.split())
    if not 3 <= len(clean_prompt) <= 1200:
        raise ValueError("Prompt must contain between 3 and 1200 characters.")
    fmt = requested_format.lower().lstrip(".")
    if fmt not in GAME_FORMATS:
        raise ValueError("Requested format must be GLB, glTF, FBX, OBJ, or STL.")

    detected = {item.get("id"): item for item in engines.get("engines", [])}
    category = classify_asset(clean_prompt, asset_type)
    blender = detected.get("blender", {})
    blender_detected = blender.get("status") == "available" and bool(blender.get("detected_executable"))
    stages = [
        {
            "id": "interpret",
            "name": "AI Director — asset brief",
            "engine": "foundry_director",
            "status": "ready",
            "integration": "native",
            "purpose": "Classify the request and prepare a shared asset job.",
        },
        {
            "id": "ai_geometry",
            "name": "AI geometry generation",
            "engine": "trellis",
            "status": "ready" if ai_ready else "blocked",
            "integration": "live_inference" if ai_ready else "gpu_service_required",
            "purpose": "Generate the initial 3D shape from the text prompt.",
        },
        {
            "id": "blender_refine",
            "name": "Blender mesh finishing",
            "engine": "blender",
            "status": "available" if blender_detected else "not_available",
            "integration": "mesh_finishing_adapter" if blender_detected else "host_executable_missing",
            "purpose": "Import the generated GLB, apply transforms, recalculate normals, reduce mesh density toward the game target, ground and center the asset, then export GLB.",
        },
        {
            "id": "game_export",
            "name": "Game-ready asset export",
            "engine": "glb_export",
            "status": "available" if fmt in {"glb", "gltf"} else "planned",
            "integration": "trellis_glb" if fmt in {"glb", "gltf"} else "format_adapter_required",
            "purpose": f"Deliver the requested {fmt.upper()} asset format.",
        },
    ]
    return {
        "director": "Foundry AI Director",
        "software_policy": "free-software-only",
        "prompt": clean_prompt,
        "asset_type": category,
        "target": {"format": fmt, "use": "game_asset"},
        "execution_mode": "executable_pipeline" if ai_ready and blender_detected and fmt in {"glb", "gltf"} else "plan_only",
        "can_generate_ai_geometry_now": bool(ai_ready),
        "can_generate_game_asset_now": bool(ai_ready and blender_detected and fmt in {"glb", "gltf"}),
        "can_finish_with_blender": bool(blender_detected),
        "stages": stages,
        "warnings": [
            "This endpoint plans the job; it does not execute or fabricate completed stages. Use the returned route to start the actual pipeline.",
            "Blender finishing is bounded mesh optimization and normalization, not hand-authored sculpting or automatic rigging.",
            "AI geometry requires the separate TRELLIS service with a compatible CUDA GPU and loaded model.",
        ],
        "next_executable_route": "/pipeline/generate/text" if ai_ready and blender_detected and fmt in {"glb", "gltf"} else None,
    }
