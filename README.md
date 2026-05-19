# Multi-Input Content Ingestion Platform

Production-structured ingestion platform that accepts Reddit links, images, and videos, then normalizes all outputs to the strict `format.json` schema.

## Core Guarantees

- Final API output is JSON only.
- Schema shape, field order, and key names remain faithful to `format.json`.
- Missing data is represented as `null` (or empty arrays where schema indicates arrays).
- No hallucinated metadata.
- Deterministic normalization pipeline shared across all modalities.

## Architecture

- **App container**
  - FastAPI APIs (`/api/ingest/*`, `/api/jobs/{job_id}`)
  - Reddit extraction and orchestration
  - Schema mapping + validation
  - In-process job queue
- **Vision container**
  - Granite Vision extraction for image/video
  - Frame sampling for videos
  - Backend switch:
    - Hugging Face (`transformers>=4.49`)
    - vLLM (`vllm==0.6.6`, optional)
- **Frontend (Next.js)**
  - Link input, image upload, video upload
  - Batch submission
  - Job polling
  - JSON preview and download

## API Endpoints

- `POST /api/ingest/link`
- `POST /api/ingest/image`
- `POST /api/ingest/video`
- `POST /api/ingest/batch`
- `GET /api/jobs/{job_id}`

## Run Locally (Python Services)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
```

### Start Vision worker

```bash
uvicorn vision.main:app --host 0.0.0.0 --port 9001
```

### Start App API

```bash
set VISION_SERVICE_URL=http://localhost:9001
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Start Frontend

```bash
cd frontend
npm install
npm run dev
```

## Docker Compose

```bash
docker compose up --build
```

Services:
- API: `http://localhost:8000`
- Vision: `http://localhost:9001`
- Frontend: `http://localhost:3000`

## Granite Vision Generation Paths

### Hugging Face path

- Dependencies: `transformers>=4.49`, `torch`, `huggingface_hub`
- Model: `ibm-granite/granite-vision-3.3-2b`
- Implementation file: `vision/backends/granite_hf.py`

### vLLM path (optional)

- Dependencies: `vllm==0.6.6`, `torch`, `torchvision`, `torchaudio`, `Pillow`
- Implementation file: `vision/backends/granite_vllm.py`
- Enable with env: `VISION_BACKEND=vllm`

## Test Harness

Integration tests:

```bash
pytest tests/integration -q
```

Example payloads:
- `examples/link_request.json`
- `examples/batch_request.json`
- `examples/normalized_response_example.json`

## Legacy CLI

The original Reddit-only CLI remains available:

```bash
python run_ingestion.py --format format.json --links links.md --output-dir output --merged-output output/merged.json
```

