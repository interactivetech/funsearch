# OR3 Sample Scaling and Runtime Estimates

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Basis

These estimates are based on the measured OR3 run:

- Run directory: `runs/20260521_153251_vllm_or3`
- Total samples: `50`
- Samples per prompt: `4`
- First timestamp: `2026-05-21T19:32:51.957559+00:00`
- Last timestamp: `2026-05-21T19:34:53.097230+00:00`
- Approximate wall-clock runtime: `121.1s`

Derived estimate:

- Approximate wall-clock time per sample: `2.42s`
- Approximate runtime scales roughly linearly with `FUNSEARCH_MAX_SAMPLES`

Caveats:

- This assumes the same vLLM deployment, prompt shape, and OR3 evaluator behavior.
- Actual runtime will vary with queueing, candidate validity rate, retries, and server load.
- Larger runs can drift away from linear scaling if the server gets saturated.

## Recommended 10x Command

Your current OR3 run used `FUNSEARCH_MAX_SAMPLES=50`.

To 10x that, run:

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=500 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

Then compile the latest run into markdown:

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

Estimated runtime for `500` samples: about `20.2 minutes`.

## Runtime Table

| target samples | scale vs current | estimated runtime | experiment command | compile command |
| --- | ---: | --- | --- | --- |
| `50` | `1x` | `~2.0 min` | `FUNSEARCH_MAX_SAMPLES=50 .venv/bin/python funsearch_bin_packing_local_llm.py` | `RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && .venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && .venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && .venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3` |
| `100` | `2x` | `~4.0 min` | `FUNSEARCH_MAX_SAMPLES=100 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |
| `250` | `5x` | `~10.1 min` | `FUNSEARCH_MAX_SAMPLES=250 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |
| `500` | `10x` | `~20.2 min` | `FUNSEARCH_MAX_SAMPLES=500 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |
| `1000` | `20x` | `~40.4 min` | `FUNSEARCH_MAX_SAMPLES=1000 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |
| `5000` | `100x` | `~3.37 hr` | `FUNSEARCH_MAX_SAMPLES=5000 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |
| `10000` | `200x` | `~6.73 hr` | `FUNSEARCH_MAX_SAMPLES=10000 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |
| `100000` | `2000x` | `~67.3 hr` | `FUNSEARCH_MAX_SAMPLES=100000 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |
| `1000000` | `20000x` | `~673 hr` (`~28.0 days`) | `FUNSEARCH_MAX_SAMPLES=1000000 .venv/bin/python funsearch_bin_packing_local_llm.py` | same compile command |

## Full Commands

### 100 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=100 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

### 250 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=250 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

### 500 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=500 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

### 1000 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=1000 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

### 5000 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=5000 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

### 10000 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=10000 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

### 100000 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=100000 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

### 1000000 samples

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=or3 \
FUNSEARCH_MAX_SAMPLES=1000000 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

```bash
RUN_DIR="$(ls -td runs/*_vllm_or3 | head -n 1)" && \
.venv/bin/python analyze_funsearch_run.py "$RUN_DIR" && \
.venv/bin/python validate_binpacking_run.py "$RUN_DIR" --experiment or3 && \
.venv/bin/python evaluate_heuristic_baselines.py "$RUN_DIR" --experiment or3
```

## Interpretation

For the current setup, the most sensible next jump is `500` samples, not `1000`, `10000`, or larger.

Reason:

- `500` samples is the clean 10x step from the current `50`
- it is still short enough to run in about `20` minutes
- it is large enough to test whether the current setup is stuck at Best Fit or can move beyond it

The larger tiers are useful as planning references, not as recommended immediate runs:

- `5000` samples is already a multi-hour run
- `10000` samples is effectively an overnight run
- `100000` samples is multi-day
- `1000000` samples is roughly month-scale at the current observed throughput

If `500` samples still only match `-212.0`, the next move should be prompt/search changes rather than more raw scaling.
