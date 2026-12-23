"""TRELLIS text-to-3D API for 3D Model Foundry.

Run this process on a Linux host with a supported NVIDIA CUDA GPU.
The iPhone browser calls this API; it does not run the model locally.
"""
import os
import tempfile
import threading
from pathlib import Path

import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from trellis.pipelines import TrellisTextTo3DPipeline
from trellis.utils import postprocessing_utils
from engine_runtime import discover_engines, recommend_engine

os.environ.setdefault("SPCONV_ALGO", "native")

MODEL_ID = os.getenv("TRELLIS_MODEL_ID", "microsoft/TRELLIS-text-xlarge")
OUTPUT_DIR = Path(os.getenv("TRELLIS_OUTPUT_DIR", "/tmp/trellis-outputs"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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
_generation_lock = threading.Lock()


class TextGenerationRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=1200)
    seed: int = Field(default=1, ge=0, le=2147483647)
    texture_size: int = Field(default=1024, ge=512, le=2048)
    simplify: float = Field(default=0.95, ge=0.5, le=1.0)


@app.on_event("startup")
def load_model():
    global _pipeline
    if not torch.cuda.is_available():
        raise RuntimeError("TRELLIS requires a CUDA-capable NVIDIA GPU. CPU mode is not supported.")
    _pipeline = TrellisTextTo3DPipeline.from_pretrained(MODEL_ID)
    _pipeline.cuda()


@app.get("/health")
def health():
    return {
        "status": "ready" if _pipeline is not None else "loading",
        "engine": "Microsoft TRELLIS",
        "model": MODEL_ID,
        "cuda": torch.cuda.is_available(),
    }


@app.post("/generate/text")
def generate_text(request: TextGenerationRequest):
    if _pipeline is None:
        raise HTTPException(status_code=503, detail="TRELLIS model is still loading.")
    if not torch.cuda.is_available():
        raise HTTPException(status_code=503, detail="A CUDA GPU is required.")

    # TRELLIS generation is GPU-intensive; serialize jobs to avoid overlapping VRAM use.
    if not _generation_lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="The GPU is busy. Please try again shortly.")

    try:
        outputs = _pipeline.run(request.prompt, seed=request.seed)
        glb = postprocessing_utils.to_glb(
            outputs["gaussian"][0],
            outputs["mesh"][0],
            simplify=request.simplify,
            texture_size=request.texture_size,
        )
        output_path = OUTPUT_DIR / f"foundry-{os.getpid()}-{request.seed}.glb"
        glb.export(str(output_path))
        return FileResponse(
            path=str(output_path),
            media_type="model/gltf-binary",
            filename="foundry-model.glb",
            headers={"X-Foundry-Engine": "Microsoft-TRELLIS"},
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"TRELLIS generation failed: {type(exc).__name__}: {exc}")
    finally:
        _generation_lock.release()


@app.get("/engines")
def engines():
    """Return engines detected on this API host; never imply they are bundled."""
    result = discover_engines()
    result["trellis_inference"] = {
        "status": "ready" if _pipeline is not None else "not_ready",
        "model": MODEL_ID,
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
