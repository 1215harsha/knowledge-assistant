[Live Knowledge Assistant](https://knowledge-assistant-1215harsha.vercel.app) — The live/ directory contains the deployed extractive question-answering app. It ranks passages from 14 system design notes and quotes them with references. The Python project below is a separate implementation requiring its own model configuration.

# Knowledge Assistant

**System design answers with evidence you can inspect.**

A full-stack retrieval-augmented generation project: React provides a research workspace, FastAPI retrieves passages from a small system design library, and an OpenRouter model generates answers with numbered references. The interface separates cited passages from other retrieved context so users can examine the evidence.

## What this demonstrates

- An ingestion pipeline with configurable chunking and local FAISS indexing.
- Semantic retrieval using `all-MiniLM-L6-v2`, with a configurable distance cutoff.
- A typed API with validation, rate limiting, readiness checks, timeouts, and sanitized client errors.
- Numbered passage references, inspectable excerpts, and out-of-domain refusal behavior.
- A responsive React workspace with accessible controls, recoverable requests, and safe text rendering.
- Automated API tests and a transparent, reproducible smoke evaluation.

## Architecture

```mermaid
flowchart LR
  D[UTF-8 documents] --> I[Split and embed]
  I --> F[Local FAISS index]
  U[React workspace] --> A[FastAPI /ask]
  A --> F
  F --> R[Filter retrieved passages]
  R --> L[OpenRouter model]
  L --> E[Answer and numbered evidence]
  E --> U
```

## Local setup

Use **Python 3.11** and **Node.js 22.12+**. Start in this backend repository. Commands below use PowerShell; adjust virtual environment activation for your shell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Set `OPENROUTER_API_KEY` in `.env`. The default model identifier is `openrouter/free`; availability depends on the provider, so set `LLM_MODEL` to a model your account can access if needed. Do not commit credentials.

```powershell
python ingest.py
python app.py
```

The first ingestion downloads the embedding model and requires internet access. Rebuild the index after changing documents, embedding settings, or chunk sizes. Generate your own index: FAISS's LangChain loader uses pickle, so only load indexes you generated from trusted material.

In the frontend repository, from its `my-app` directory:

```powershell
npm ci
Copy-Item .env.example .env
npm run dev
```

Open **http://localhost:5173**. API documentation is at **http://127.0.0.1:8000/docs**. The API key stays on the server.

## API

| Route | Purpose |
| --- | --- |
| `GET /health` | Returns 200 when initialized, otherwise 503 |
| `GET /library` | Lists text document names and titles |
| `POST /ask` | Answers one independent question, up to 1,000 characters |

Request:

```json
{"question": "Explain ACID properties"}
```

Illustrative response (timing and retrieval distances vary):

```json
{
  "answer": "ACID includes atomicity, consistency, isolation, and durability [1].",
  "sources": ["ACID_Properties.txt"],
  "citations": [{"id": 1, "source": "ACID_Properties.txt", "excerpt": "ACID Properties: Atomicity, Consistency, Isolation, Durability.", "distance": 0.42}],
  "retrieved_context": [{"id": 1, "source": "ACID_Properties.txt", "excerpt": "ACID Properties: Atomicity, Consistency, Isolation, Durability.", "distance": 0.42}],
  "latency_ms": 1250
}
```

`sources` contains only filenames referenced by valid numbered citations in the answer. `retrieved_context` contains all passages that passed the distance cutoff. Refusals return empty citations and sources. A reference means the model referenced a passage; it does not prove the passage supports the claim. Distances are squared L2 distances, not confidence percentages.

## Verification

```powershell
python -m unittest discover -s tests -v
```

Tests use fake retrieval/model clients and never require an API key, model download, or paid call. They cover evidence, refusals, validation, readiness, provider failures, and rate limits. GitHub Actions runs these checks for pushes and pull requests.

To evaluate against a running real backend:

```powershell
python eval.py
```

The evaluation uses 15 hand-written keyword/refusal cases, spaces requests to respect the default rate limit, records API errors, and reports citation presence separately. **This is a smoke-test pass rate, not factual accuracy.** Manually review citation support and answer quality. The checked-in live report from **December 9, 2026** records **14/15 (93.3%) keyword/refusal checks**, **zero API errors**, and **100% citation presence on answered in-domain cases**. The horizontal-scaling case missed the literal keyword `capacity` while describing the concept; this illustrates a limitation of exact keyword scoring. All three out-of-domain questions were refused. These results do not measure factual accuracy or citation correctness. Model/retrieval settings and a dataset checksum are recorded for reproducibility.

## Deployment

Frontend: build with `npm run build` and serve `dist/` on a static host. Set `VITE_API_URL` to the HTTPS backend origin before building.

Backend: use the included Python 3.11 Dockerfile or run `uvicorn app:app --host 0.0.0.0 --port 8000`. Configure `CORS_ORIGINS` as a JSON array containing the deployed frontend origin. Supply `OPENROUTER_API_KEY` through the host's secret manager. Allow time and memory for the embedding model; the Docker build downloads it and generates the index.

The rate limiter is in memory per process. For a multi-worker public deployment, use shared rate-limit storage and configure trusted proxy handling for your host. There is no authentication or upload endpoint in this version.

## Project map

```text
app.py                  Typed routes and lifecycle
config.py               Environment-backed shared settings
rag.py                  Evidence selection and citation mapping
ingest.py               Text loading, splitting, embeddings, indexing
retriever.py            Configured retriever for experiments
data/                   Small system design note collection
tests/                  Offline regression tests
eval.py / eval_cases.json  Live smoke evaluation
Dockerfile              Backend container build
```

## Scope and tradeoffs

This is a learning and portfolio application over a small, curated text collection. Some notes are brief or simplified. It does not perform fact checking, support conversational memory, guarantee prompt-injection resistance, or verify citation entailment. The distance threshold is a heuristic that should be calibrated for a larger corpus. There is no claimed production traffic, benchmark accuracy, or deployment uptime.

## Portfolio presentation

Present the frontend and backend as **one full-stack project**. Include a screenshot or short recording, both repository links, and a working demo URL once deployed. Do not claim a deployment or benchmark that has not been verified.

Suggested resume bullet:

> Built a full-stack document Q&A assistant using React, FastAPI, LangChain, and FAISS, with semantic retrieval, inspectable source excerpts, API rate limiting, and automated regression tests.

