"""Standalone multi-engine API for 3D Model Foundry.

This app intentionally has no TRELLIS, PyTorch, CUDA, or model-weight imports.
It can run on a CPU host and dispatch jobs to desktop engines installed there.
"""
import os
import subprocess
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field
from starlette.background import BackgroundTask

from engine_runtime import discover_engines, recommend_engine
from blender_adapter import generate_primitive_assembly
from openscad_adapter import generate_scad_assembly
from freecad_adapter import generate_freecad_assembly


OUTPUT_DIR = Path(os.getenv("FOUNDRY_OUTPUT_DIR", "/tmp/foundry-engine-jobs"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="3D Model Foundry — Engine Bridge", version="1.0.0")
origins = [value.strip() for value in os.getenv("ALLOWED_ORIGINS", "*").split(",") if value.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


STUDIO_HTML = Path(__file__).resolve().parent.parent / "index.html"


@app.get("/", response_class=HTMLResponse)
def studio_home():
    if not STUDIO_HTML.is_file():
        raise HTTPException(status_code=503, detail="Foundry studio page is missing from this deployment.")
    return HTMLResponse(STUDIO_HTML.read_text(encoding="utf-8"))


@app.get("/health")
def health():
    return {"status": "ready", "service": "foundry-engine-bridge", "gpu_required": False}


@app.get("/engines")
def engines():
    return discover_engines()


class EngineRecommendationRequest(BaseModel):
    capabilities: list[str] = Field(default_factory=list, max_length=32)


@app.post("/engines/recommend")
def engine_recommendation(request: EngineRecommendationRequest):
    return {
        "requested_capabilities": request.capabilities,
        "recommendations": recommend_engine(request.capabilities),
    }


class BlenderPrimitive(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    type: Literal["cube", "uv_sphere", "cylinder", "cone", "torus"]
    location: tuple[Annotated[float, Field(ge=-10000, le=10000)],
                    Annotated[float, Field(ge=-10000, le=10000)],
                    Annotated[float, Field(ge=-10000, le=10000)]] = (0, 0, 0)
    scale: tuple[Annotated[float, Field(gt=0, le=1000)],
                 Annotated[float, Field(gt=0, le=1000)],
                 Annotated[float, Field(gt=0, le=1000)]] = (1, 1, 1)
    color: str = Field(default="#8ba7c7", pattern=r"^#[0-9a-fA-F]{6}$")
    metalness: float = Field(default=0.15, ge=0, le=1)
    roughness: float = Field(default=0.5, ge=0.02, le=1)


class BlenderAssemblyRequest(BaseModel):
    project_name: str = Field(default="Foundry Assembly", min_length=1, max_length=100)
    objects: list[BlenderPrimitive] = Field(min_length=1, max_length=80)


@app.post("/engines/blender/generate")
def blender_generate(request: BlenderAssemblyRequest):
    engine = next((item for item in discover_engines()["engines"]
                   if item["id"] == "blender" and item["status"] == "available"), None)
    if not engine or not engine["detected_executable"]:
        raise HTTPException(status_code=503, detail="Blender is not installed on the API host.")
    spec = {"project_name": request.project_name,
            "objects": [item.model_dump() for item in request.objects]}
    try:
        output_path = generate_primitive_assembly(spec, engine["detected_executable"], OUTPUT_DIR)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Blender generation timed out.")
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return FileResponse(
        path=str(output_path), media_type="model/gltf-binary",
        filename="foundry-blender-assembly.glb",
        headers={"X-Foundry-Engine": "Blender"},
        background=BackgroundTask(output_path.unlink, missing_ok=True),
    )


class OpenScadPrimitive(BaseModel):
    type: Literal["cube", "sphere", "cylinder"]
    location: tuple[Annotated[float, Field(ge=-10000, le=10000)],
                    Annotated[float, Field(ge=-10000, le=10000)],
                    Annotated[float, Field(ge=-10000, le=10000)]] = (0, 0, 0)
    dimensions: tuple[Annotated[float, Field(gt=0, le=1000)],
                      Annotated[float, Field(gt=0, le=1000)],
                      Annotated[float, Field(gt=0, le=1000)]] = (1, 1, 1)
    color: str = Field(default="#8ba7c7", pattern=r"^#[0-9a-fA-F]{6}$")


class OpenScadAssemblyRequest(BaseModel):
    objects: list[OpenScadPrimitive] = Field(min_length=1, max_length=80)


@app.post("/engines/openscad/generate")
def openscad_generate(request: OpenScadAssemblyRequest):
    engine = next((item for item in discover_engines()["engines"]
                   if item["id"] == "openscad" and item["status"] == "available"), None)
    if not engine or not engine["detected_executable"]:
        raise HTTPException(status_code=503, detail="OpenSCAD is not installed on the API host.")
    spec = {"objects": [item.model_dump() for item in request.objects]}
    try:
        output_path = generate_scad_assembly(spec, engine["detected_executable"], OUTPUT_DIR)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="OpenSCAD generation timed out.")
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return FileResponse(
        path=str(output_path), media_type="model/stl",
        filename="foundry-openscad-assembly.stl",
        headers={"X-Foundry-Engine": "OpenSCAD"},
        background=BackgroundTask(output_path.unlink, missing_ok=True),
    )


class FreeCADPrimitive(BaseModel):
    type: Literal["box", "cylinder", "sphere"]
    location: tuple[Annotated[float, Field(ge=-10000, le=10000)],
                    Annotated[float, Field(ge=-10000, le=10000)],
                    Annotated[float, Field(ge=-10000, le=10000)]] = (0, 0, 0)
    dimensions: tuple[Annotated[float, Field(gt=0, le=1000)],
                      Annotated[float, Field(gt=0, le=1000)],
                      Annotated[float, Field(gt=0, le=1000)]] = (1, 1, 1)


class FreeCADAssemblyRequest(BaseModel):
    project_name: str = Field(default="Foundry CAD Assembly", min_length=1, max_length=100)
    objects: list[FreeCADPrimitive] = Field(min_length=1, max_length=80)


@app.post("/engines/freecad/generate")
def freecad_generate(request: FreeCADAssemblyRequest):
    """Build bounded parametric solids and export a STEP file with FreeCAD."""
    engine = next((item for item in discover_engines()["engines"]
                   if item["id"] == "freecad" and item["status"] == "available"), None)
    if not engine or not engine["detected_executable"]:
        raise HTTPException(status_code=503, detail="FreeCAD is not installed on the API host.")
    spec = {"project_name": request.project_name,
            "objects": [item.model_dump() for item in request.objects]}
    try:
        output_path = generate_freecad_assembly(spec, engine["detected_executable"], OUTPUT_DIR)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="FreeCAD generation timed out.")
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return FileResponse(
        path=str(output_path), media_type="application/step",
        filename="foundry-freecad-assembly.step",
        headers={"X-Foundry-Engine": "FreeCAD"},
        background=BackgroundTask(output_path.unlink, missing_ok=True),
    )
