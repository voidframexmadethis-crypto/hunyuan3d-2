"""Feature-film production planning and resumable frame manifests.

This module prepares shot-based projects for real DCC render workers. It does
not pretend to render frames: workers must be installed and registered before
a queued frame chunk can be executed.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import uuid
from pathlib import Path
from typing import Any

ALLOWED_FPS = {24, 25, 30, 48, 50, 60}
MAX_DURATION_SECONDS = 3 * 60 * 60
MAX_SCENES = 500
MAX_SHOTS = 5000
MAX_SHOT_SECONDS = 1800
CHUNK_FRAMES = 24


def _safe_id(value: str) -> str:
    if not re.fullmatch(r"[a-f0-9]{32}", value):
        raise ValueError("Invalid film project ID")
    return value


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".film-", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def create_film_manifest(spec: dict[str, Any], storage_dir: Path) -> dict[str, Any]:
    title = str(spec.get("title", "")).strip()
    fps = spec.get("fps", 24)
    scenes = spec.get("scenes")
    if not title or len(title) > 160:
        raise ValueError("Film title must contain 1–160 characters")
    if isinstance(fps, bool) or fps not in ALLOWED_FPS:
        raise ValueError(f"FPS must be one of {sorted(ALLOWED_FPS)}")
    if not isinstance(scenes, list) or not scenes or len(scenes) > MAX_SCENES:
        raise ValueError(f"Provide 1–{MAX_SCENES} scenes")

    shot_count = sum(len(scene.get("shots", [])) for scene in scenes
                     if isinstance(scene, dict) and isinstance(scene.get("shots", []), list))
    if shot_count < 1 or shot_count > MAX_SHOTS:
        raise ValueError(f"Provide 1–{MAX_SHOTS} shots across all scenes")

    cursor = 1
    total_seconds = 0
    normalized_scenes = []
    chunks = []
    for scene_index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise ValueError("Each scene must be an object")
        scene_title = str(scene.get("title", f"Scene {scene_index}")).strip()
        shots = scene.get("shots")
        if not isinstance(shots, list) or not shots:
            raise ValueError(f"{scene_title}: add at least one shot")
        normalized_shots = []
        for shot_index, shot in enumerate(shots, start=1):
            if not isinstance(shot, dict):
                raise ValueError("Each shot must be an object")
            description = str(shot.get("description", "")).strip()
            seconds = shot.get("duration_seconds", 5)
            engine = str(shot.get("engine", "blender")).lower()
            quality = str(shot.get("quality", "preview")).lower()
            if not description or len(description) > 4000:
                raise ValueError("Every shot needs a description of 1–4000 characters")
            if isinstance(seconds, bool) or not isinstance(seconds, int) or not 1 <= seconds <= MAX_SHOT_SECONDS:
                raise ValueError(f"Shot duration must be 1–{MAX_SHOT_SECONDS} whole seconds")
            if engine not in {"blender", "houdini", "maya", "unreal", "external"}:
                raise ValueError("Unsupported DCC engine selection")
            if quality not in {"preview", "final"}:
                raise ValueError("Quality must be preview or final")
            frame_count = seconds * fps
            start_frame = cursor
            end_frame = cursor + frame_count - 1
            shot_id = f"s{scene_index:03d}-h{shot_index:03d}"
            normalized = {
                "id": shot_id, "description": description, "duration_seconds": seconds,
                "engine": engine, "quality": quality,
                "start_frame": start_frame, "end_frame": end_frame,
                "frame_count": frame_count, "status": "planned",
            }
            normalized_shots.append(normalized)
            for first in range(start_frame, end_frame + 1, CHUNK_FRAMES):
                last = min(first + CHUNK_FRAMES - 1, end_frame)
                chunks.append({
                    "id": f"{shot_id}-f{first:08d}-{last:08d}",
                    "shot_id": shot_id, "start_frame": first, "end_frame": last,
                    "frame_count": last - first + 1, "status": "queued",
                    "attempts": 0, "worker_id": None,
                })
            cursor = end_frame + 1
            total_seconds += seconds
            if total_seconds > MAX_DURATION_SECONDS:
                raise ValueError("Feature-film runtime cannot exceed 3 hours")
        normalized_scenes.append({"id": f"scene-{scene_index:03d}",
                                  "title": scene_title, "shots": normalized_shots})

    project_id = uuid.uuid4().hex
    manifest = {
        "schema_version": 1, "project_id": project_id, "title": title,
        "fps": fps, "duration_seconds": total_seconds,
        "total_frames": cursor - 1, "resolution": spec.get("resolution", "1920x1080"),
        "render_pipeline": ["OpenUSD scene package", "DCC scene assembly",
                            "shot render", "OpenEXR frame sequence",
                            "edit and audio conform", "FFmpeg master encode"],
        "status": "planned", "scenes": normalized_scenes,
        "render_queue": {"chunk_frames": CHUNK_FRAMES, "total_chunks": len(chunks),
                         "completed_chunks": 0, "chunks": chunks},
        "capability_note": (
            "This is a production manifest only. Rendering requires a configured worker "
            "with the selected DCC application, plugins, assets, and suitable compute."
        ),
    }
    storage_dir.mkdir(parents=True, exist_ok=True)
    _atomic_json(storage_dir / f"{project_id}.json", manifest)
    return manifest


def read_film_manifest(project_id: str, storage_dir: Path) -> dict[str, Any]:
    project_id = _safe_id(project_id)
    path = storage_dir / f"{project_id}.json"
    if not path.is_file():
        raise FileNotFoundError("Film project not found")
    return json.loads(path.read_text(encoding="utf-8"))
