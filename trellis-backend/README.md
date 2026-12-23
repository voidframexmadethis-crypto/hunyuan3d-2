# TRELLIS GPU backend

This folder contains the real inference API for 3D Model Foundry. The iPhone is the client; this service runs Microsoft's TRELLIS model on a remote Linux/NVIDIA GPU host and returns a textured GLB.

## API

- `GET /health` — readiness and model status.
- `POST /generate/text` — JSON body: `{"prompt":"...","seed":1,"texture_size":1024,"simplify":0.95}`; response: downloadable `model/gltf-binary` GLB.

The service loads `microsoft/TRELLIS-text-xlarge` by default. Set `TRELLIS_MODEL_ID` to choose another official TRELLIS text checkpoint.

## Runtime requirements

This is not an iPhone-local model. TRELLIS is tested on Linux with an NVIDIA GPU with at least 16 GB VRAM, CUDA, and its native compiled dependencies. Follow the official upstream setup instructions before starting this API:

https://github.com/microsoft/TRELLIS

Install the small API layer after the TRELLIS environment is installed:

```bash
pip install -r trellis-backend/requirements.txt
uvicorn trellis-backend.app:app --host 0.0.0.0 --port 7860
```

If the folder import syntax is not accepted by the chosen Python launcher, run from this folder with the repository root on `PYTHONPATH`:

```bash
cd trellis-backend
PYTHONPATH=.. uvicorn app:app --host 0.0.0.0 --port 7860
```

Set `ALLOWED_ORIGINS` to the exact published Foundry website origin before exposing the service. The default wildcard is for local smoke tests only. Do not expose an unauthenticated GPU endpoint to the public internet; add provider-side access control/rate limiting before production deployment.

## Current status

The inference API code is committed in this repository, but it is not a running GPU service yet. A GPU host must build the TRELLIS environment, download the model weights, and run this API before the iPhone studio can generate real models. No GPU host or paid/free compute has been provisioned by this code commit.
