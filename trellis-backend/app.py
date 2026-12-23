"""TRELLIS text-to-3D API for 3D Model Foundry.

Run this process on a Linux host with a supported NVIDIA CUDA GPU.
The iPhone browser calls this API; it does not run the model locally.
"""
import os
import io
import uuid
import subprocess
import tempfile
import threading
from typing import Annotated, Literal
from pathlib import Path

import torch
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, Field
from PIL import Image
from trellis.pipelines import TrellisTextTo3DPipeline, TrellisImageTo3DPipeline
from trellis.utils import postprocessing_utils
from engine_runtime import discover_engines, recommend_engine
from pipeline_orchestrator import build_pipeline_plan
from blender_adapter import generate_primitive_assembly, finish_generated_glb
from openscad_adapter import generate_scad_assembly
from freecad_adapter import generate_freecad_assembly

os.environ.setdefault("SPCONV_ALGO", "native")

MODEL_ID = os.getenv("TRELLIS_MODEL_ID", "microsoft/TRELLIS-text-xlarge")
IMAGE_MODEL_ID = os.getenv("TRELLIS_IMAGE_MODEL_ID", "microsoft/TRELLIS-image-large")
OUTPUT_DIR = Path(os.getenv("TRELLIS_OUTPUT_DIR", "/tmp/trellis-outputs"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
STUDIO_HTML = Path(__file__).resolve().parent.parent / "index.html"

app = FastAPI(title="3D Model Foundry — TRELLIS API", version="0.1.0")
allowed_origins = [item.strip() for item in os.getenv("ALLOWED_ORIGINS", "*").split(",") if item.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

_pipeline = None
_pipeline_error = None
_image_pipeline = None
_image_pipeline_error = None
_generation_lock = threading.Lock()


class TextGenerationRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=1200)
    seed: int = Field(default=1, ge=0, le=2147483647)
    texture_size: int = Field(default=1024, ge=512, le=2048)
    simplify: float = Field(default=0.95, ge=0.5, le=1.0)


@app.on_event("startup")
def load_model():
    global _pipeline, _pipeline_error
    # The engine bridge must remain usable on CPU-only hosts. TRELLIS is optional
    # and reports its own unavailable state when no compatible GPU is present.
    if not torch.cuda.is_available():
        _pipeline_error = "TRELLIS requires a CUDA-capable NVIDIA GPU; other installed engines remain available."
        return
    try:
        _pipeline = TrellisTextTo3DPipeline.from_pretrained(MODEL_ID)
        _pipeline.cuda()
        _pipeline_error = None
    except Exception as exc:
        _pipeline = None
        _pipeline_error = f"TRELLIS failed to initialize: {type(exc).__name__}: {exc}"


@app.get("/", response_class=HTMLResponse)
def studio_home():
    if not STUDIO_HTML.is_file():
        raise HTTPException(status_code=503, detail="Foundry studio page is missing from this deployment.")
    return HTMLResponse(STUDIO_HTML.read_text(encoding="utf-8"))


class PipelinePlanRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=1200)
    asset_type: Literal["vehicle", "character", "environment", "prop", "unknown"] | None = None
    output_format: Literal["glb", "gltf", "fbx", "obj", "stl"] = "glb"


@app.post("/pipeline/plan")
def pipeline_plan(request: PipelinePlanRequest):
    """Plan the job against the live GPU/model and detected free-software tools."""
    try:
        return build_pipeline_plan(
            request.prompt,
            discover_engines(),
            ai_ready=bool(torch.cuda.is_available() and _pipeline is not None),
            requested_format=request.output_format,
            asset_type=request.asset_type,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@app.get("/health")
def health():
    active = "image" if _image_pipeline is not None else "text" if _pipeline is not None else "none"
    return {"status": "ready" if active != "none" else "unavailable", "detail": _image_pipeline_error or _pipeline_error, "engine": "Microsoft TRELLIS", "model": IMAGE_MODEL_ID if active == "image" else MODEL_ID, "active_pipeline": active, "image_to_3d_model": IMAGE_MODEL_ID, "cuda": torch.cuda.is_available()}


def _activate_text_pipeline():
    global _pipeline, _pipeline_error, _image_pipeline
    if _pipeline is not None: return
    if _image_pipeline is not None:
        _image_pipeline = None
        torch.cuda.empty_cache()
    try:
        _pipeline = TrellisTextTo3DPipeline.from_pretrained(MODEL_ID)
        _pipeline.cuda()
        _pipeline_error = None
    except Exception as exc:
        _pipeline = None
        _pipeline_error = f"TRELLIS text pipeline failed: {type(exc).__name__}: {exc}"
        raise HTTPException(status_code=503, detail=_pipeline_error)


def _activate_image_pipeline():
    global _pipeline, _image_pipeline, _image_pipeline_error
    if _image_pipeline is not None: return
    if _pipeline is not None:
        _pipeline = None
        torch.cuda.empty_cache()
    try:
        _image_pipeline = TrellisImageTo3DPipeline.from_pretrained(IMAGE_MODEL_ID)
        _image_pipeline.cuda()
        _image_pipeline_error = None
    except Exception as exc:
        _image_pipeline = None
        _image_pipeline_error = f"TRELLIS image pipeline failed: {type(exc).__name__}: {exc}"
        raise HTTPException(status_code=503, detail=_image_pipeline_error)


@app.post("/generate/text")
def generate_text(request: TextGenerationRequest):
    if not torch.cuda.is_available():
        raise HTTPException(status_code=503, detail="A CUDA GPU is required.")
    if not _generation_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="The GPU is busy. Please try again shortly.")
    try:
        _activate_text_pipeline()
        outputs = _pipeline.run(request.prompt, seed=request.seed)
        glb = postprocessing_utils.to_glb(outputs["gaussian"][0], outputs["mesh"][0], simplify=request.simplify, texture_size=request.texture_size)
        output_path = OUTPUT_DIR / f"foundry-{os.getpid()}-{request.seed}.glb"
        glb.export(str(output_path))
        return FileResponse(path=str(output_path), media_type="model/gltf-binary", filename="foundry-model.glb", headers={"X-Foundry-Engine": "Microsoft-TRELLIS"})
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"TRELLIS generation failed: {type(exc).__name__}: {exc}")
    finally:
        _generation_lock.release()


@app.post("/pipeline/generate/text")
def generate_game_asset(request: TextGenerationRequest):
    """Generate with TRELLIS, then finish the actual mesh with Blender before returning it."""
    if not torch.cuda.is_available():
        raise HTTPException(status_code=503, detail="A CUDA GPU is required for AI geometry generation.")
    if not _generation_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="The GPU is busy. Please try again shortly.")
    raw_path = OUTPUT_DIR / f"foundry-raw-{uuid.uuid4().hex}.glb"
    finished_path = None
    try:
        _activate_text_pipeline()
        outputs = _pipeline.run(request.prompt, seed=request.seed)
        glb = postprocessing_utils.to_glb(
            outputs["gaussian"][0], outputs["mesh"][0],
            simplify=request.simplify, texture_size=request.texture_size,
        )
        glb.export(str(raw_path))
        blender = next((item for item in discover_engines().get("engines", [])
                        if item.get("id") == "blender"
                        and item.get("status") == "available"
                        and item.get("detected_executable")), None)
        if not blender:
            raise HTTPException(
                status_code=503,
                detail="TRELLIS generated the raw model, but Blender is not installed on this GPU host. The game-asset finishing stage cannot run.",
            )
        finished_path = finish_generated_glb(
            raw_path, blender["detected_executable"], OUTPUT_DIR, target_faces=30000,
        )
        raw_path.unlink(missing_ok=True)
        return FileResponse(
            path=str(finished_path),
            media_type="model/gltf-binary",
            filename="foundry-game-ready.glb",
            headers={
                "X-Foundry-Pipeline": "TRELLIS+Blender",
                "X-Foundry-Geometry": "AI-generated",
                "X-Foundry-Finishing": "decimated-normalized-grounded",
                "X-Foundry-Target-Faces": "30000",
            },
            background=BackgroundTask(finished_path.unlink, missing_ok=True),
        )
    except HTTPException:
        raw_path.unlink(missing_ok=True)
        if finished_path:
            finished_path.unlink(missing_ok=True)
        raise
    except subprocess.TimeoutExpired:
        raw_path.unlink(missing_ok=True)
        if finished_path:
            finished_path.unlink(missing_ok=True)
        raise HTTPException(status_code=504, detail="Blender game-asset finishing timed out.")
    except Exception as exc:
        raw_path.unlink(missing_ok=True)
        if finished_path:
            finished_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Foundry asset pipeline failed: {type(exc).__name__}: {exc}")
    finally:
        _generation_lock.release()


@app.post("/generate/image")
async def generate_image(images: list[UploadFile] = File(...), seed: int = Form(default=1, ge=0, le=2147483647), texture_size: int = Form(default=1024, ge=512, le=2048), simplify: float = Form(default=0.95, ge=0.5, le=1.0)):
    """Generate a textured GLB from one to four reference views using TRELLIS."""
    if not torch.cuda.is_available(): raise HTTPException(status_code=503, detail="Image-to-3D generation requires a CUDA-capable NVIDIA GPU.")
    if not 1 <= len(images) <= 4: raise HTTPException(status_code=400, detail="Upload between one and four reference images.")
    references = []
    total_bytes = 0
    for upload in images:
        if upload.content_type not in {"image/png", "image/jpeg", "image/webp"}: raise HTTPException(status_code=415, detail="Upload PNG, JPEG, or WebP reference images.")
        raw = await upload.read()
        total_bytes += len(raw)
        if not raw or len(raw) > 12 * 1024 * 1024 or total_bytes > 24 * 1024 * 1024: raise HTTPException(status_code=413, detail="Each reference image must be 12 MB or smaller; total upload limit is 24 MB.")
        try:
            reference = Image.open(io.BytesIO(raw))
            reference.verify()
            reference = Image.open(io.BytesIO(raw)).convert("RGBA")
            if reference.width * reference.height > 24000000: raise HTTPException(status_code=413, detail="A reference image has excessive pixel dimensions.")
            references.append(reference)
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(status_code=400, detail="One of the uploaded files is not a supported image.")
    if not _generation_lock.acquire(blocking=False): raise HTTPException(status_code=429, detail="The GPU is busy. Please try again shortly.")
    output_path = OUTPUT_DIR / f"foundry-image-{uuid.uuid4().hex}.glb"
    try:
        _activate_image_pipeline()
        outputs = _image_pipeline.run(references[0], seed=seed) if len(references) == 1 else _image_pipeline.run_multi_image(references, seed=seed)
        glb = postprocessing_utils.to_glb(outputs["gaussian"][0], outputs["mesh"][0], simplify=simplify, texture_size=texture_size)
        glb.export(str(output_path))
        return FileResponse(path=str(output_path), media_type="model/gltf-binary", filename="foundry-image-model.glb", headers={"X-Foundry-Engine": "Microsoft-TRELLIS-Image"}, background=BackgroundTask(output_path.unlink, missing_ok=True))
    except HTTPException:
        raise
    except Exception as exc:
        output_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"TRELLIS image generation failed: {type(exc).__name__}: {exc}")
    finally:
        _generation_lock.release()


@app.get("/engines")
def engines():
    """Return engines detected on this API host; never imply they are bundled."""
    result = discover_engines()
    result["trellis_inference"] = {
        "status": "ready" if (_pipeline is not None or _image_pipeline is not None) else "not_ready",
        "active_pipeline": "image" if _image_pipeline is not None else "text" if _pipeline is not None else "none",
        "model": IMAGE_MODEL_ID if _image_pipeline is not None else MODEL_ID,
        "image_to_3d_model": IMAGE_MODEL_ID,
        "image_to_3d_supported": True,
        "cuda": torch.cuda.is_available(),
    }
    return result


class EngineRecommendationRequest(BaseModel):
    capabilities: list[str] = Field(default_factory=list, max_length=32)


@app.post("/engines/recommend")
def engine_recommendation(request: EngineRecommendationRequest):
    """Recommend only engines whose executables were detected on this host."""
    return {
        "requested_capabilities": request.capabilities,
        "recommendations": recommend_engine(request.capabilities),
        "note": "No engine is installed or licensed by this endpoint.",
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
    """Build a validated primitive assembly with an installed Blender runtime."""
    engine = next((item for item in discover_engines()["engines"]
                   if item["id"] == "blender" and item["status"] == "available"), None)
    if not engine or not engine["detected_executable"]:
        raise HTTPException(status_code=503, detail="Blender is not installed on the API host.")
    spec = {
        "project_name": request.project_name,
        "objects": [item.model_dump() for item in request.objects],
    }
    try:
        output_path = generate_primitive_assembly(spec, engine["detected_executable"], OUTPUT_DIR)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Blender generation timed out.")
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return FileResponse(
        path=str(output_path),
        media_type="model/gltf-binary",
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
    """Build a bounded solid assembly using an installed OpenSCAD executable."""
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
        path=str(output_path),
        media_type="model/stl",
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
