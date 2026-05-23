# Tiny Baselines

This repository can run a tiny FunSearch-style online bin-packing loop with either a deterministic dummy backend or an OpenAI-compatible vLLM endpoint. The repo virtualenv should not install local model-serving packages.

Use only the repo-local Python 3.12 virtualenv:

```bash
.venv/bin/python --version
```

Expected:

```text
Python 3.12.1
```

## Minimal Dependencies

Install only the packages needed by the dummy baseline:

```bash
.venv/bin/pip install numpy scipy absl-py requests
```

Do not install `transformers`, `bitsandbytes`, `torch`, `tensorboard`, `tensorboardX`, `numba`, or `vLLM` for this baseline.

## Dummy Run

```bash
FUNSEARCH_LLM_BACKEND=dummy \
FUNSEARCH_EXPERIMENT=tiny \
FUNSEARCH_MAX_SAMPLES=2 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

Expected behavior:

- Uses `.venv` Python 3.12.1.
- Does not contact any LLM server.
- Evaluates the initial seed `priority` function.
- Evaluates one deterministic dummy candidate.
- Prints numeric scores.
- Exits cleanly when `FUNSEARCH_MAX_SAMPLES` is reached.

Example scores from the tiny dataset:

```text
Score        : -3.5
Score        : -2.0
```

## vLLM Backend

Current deployed endpoint defaults:

- Base URL: `http://192.168.1.171:8000/v1`
- Model: `Qwen/Qwen3.6-35B-A3B-FP8`
- API key: `local-token`
- Mode: `chat`

Do not install `vLLM`, `torch`, `transformers`, `bitsandbytes`, `tensorboard`, `tensorboardX`, or `numba` into this repo venv. The repo only uses `requests` to call the remote OpenAI-compatible server.

Optional environment variables:

- `FUNSEARCH_LLM_BACKEND`: `dummy`, `vllm`, `openai`, or legacy `local`
- `FUNSEARCH_LLM_BASE_URL`: defaults to `http://192.168.1.171:8000/v1`
- `FUNSEARCH_LLM_API_KEY`: defaults to `local-token`
- `FUNSEARCH_LLM_MODEL`: defaults to `Qwen/Qwen3.6-35B-A3B-FP8`
- `FUNSEARCH_LLM_MODE`: `chat` or `completions`, defaults to `chat`
- `FUNSEARCH_LLM_TEMPERATURE`: defaults to `0.8`
- `FUNSEARCH_LLM_MAX_TOKENS`: defaults to `512`
- `FUNSEARCH_LLM_TIMEOUT_SECONDS`: defaults to `120`
- `FUNSEARCH_LLM_MAX_RETRIES`: defaults to `2`

Probe the backend before running FunSearch:

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
.venv/bin/python probe_llm_backend.py
```

Run tiny FunSearch with vLLM:

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=tiny \
FUNSEARCH_MAX_SAMPLES=2 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

If the endpoint is unreachable or rejects the request, the client raises a bounded error that names the endpoint, HTTP status or request exception, and a response body preview. If an Authorization header is rejected with HTTP 401 or 403, the client retries once without the header.

## Final Baseline Flow

A. Probe the backend:

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
.venv/bin/python probe_llm_backend.py
```

B. Run a small experiment:

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=tiny \
FUNSEARCH_MAX_SAMPLES=10 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

Each run creates a directory like:

```text
runs/<timestamp>_<backend>_<experiment>/
```

Set `FUNSEARCH_RUN_DIR=<path>` to choose a specific output directory. The run directory contains `config.json`, `samples.jsonl`, and, after the first successful score, `best_program.py` and `best_sample.json`.

C. Analyze a run:

```bash
.venv/bin/python analyze_funsearch_run.py runs/<run_dir>
```

This writes:

```text
runs/<run_dir>/report.md
```

## OR3 Baseline Parity

Reproduce the Google DeepMind OR3 notebook baselines without using the notebook:

```bash
.venv/bin/python evaluate_heuristic_baselines.py --experiment or3
```

Expected OR3 reference points:

- `best_fit`: average bins about `212.0`, score about `-212.0`
- `deepmind_or3_threshold`: average bins about `207.45`, score about `-207.45`

The command writes:

```text
heuristic_baselines.json
heuristic_baselines.md
```

Do not run OR3 FunSearch experiments until this parity check passes. If `best_fit` is not approximately `212.0`, the local evaluator does not yet match the DeepMind notebook semantics.

After OR3 parity passes, the first OR3 search command is:

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=50 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```
## Train/Validation Discovery Check

After a run completes, generate the standard report:

```bash
.venv/bin/python analyze_funsearch_run.py runs/<run_dir>


---

# End-to-end commands

## 0. Confirm environment

```bash
cd /Users/mendeza/Documents/2026_research_projects/funsearch

.venv/bin/python --version
