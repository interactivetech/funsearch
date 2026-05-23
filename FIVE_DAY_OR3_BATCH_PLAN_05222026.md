# Five-Day OR3 Batch Plan

Date: 2026-05-22

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Goal

Provide concrete commands to scale up the current `3 x 2500` OR3 experiment to a batch that will run for about five days while you are away.

## Timing Basis

Measured batch:

- batch: `3 x 2500`
- total wall time: about `17,825` seconds
- total wall time: about `4.95` hours

Derived estimate:

- about `5.94` seconds per sample per replicate batch unit of `2500`
- equivalently about `2.38` seconds per individual sample

This is only an estimate. Actual runtime may shift with:

- vLLM server load
- candidate validity rate
- retry behavior
- thermal throttling or machine sleep issues

## Recommended Five-Day Run

The cleanest target is:

- `3` replicates
- `60000` samples per replicate

Why:

- this is almost exactly `24x` the `2500`-sample run size
- `24 x 4.95 hours` is about `118.8` hours
- that is about `4.95` days

## Main Command

Run this before leaving:

```bash
.venv/bin/python run_hard_replicates.py \
  --experiment or3 \
  --replicates 3 \
  --max-samples 60000 \
  --base-url http://192.168.1.171:8000/v1 \
  --api-key local-token \
  --model Qwen/Qwen3.6-35B-A3B-FP8 \
  --mode chat
```

Estimated runtime:

- about `118.8` hours
- about `4.95` days

## Slight Variants

If you want slightly shorter or longer runs:

| plan | command sample count | estimated total runtime | estimated duration |
| --- | ---: | ---: | --- |
| shorter | `55000` | `108.9` hours | `4.54` days |
| target | `60000` | `118.8` hours | `4.95` days |
| longer | `65000` | `128.7` hours | `5.36` days |

### Shorter version

```bash
.venv/bin/python run_hard_replicates.py \
  --experiment or3 \
  --replicates 3 \
  --max-samples 55000 \
  --base-url http://192.168.1.171:8000/v1 \
  --api-key local-token \
  --model Qwen/Qwen3.6-35B-A3B-FP8 \
  --mode chat
```

### Longer version

```bash
.venv/bin/python run_hard_replicates.py \
  --experiment or3 \
  --replicates 3 \
  --max-samples 65000 \
  --base-url http://192.168.1.171:8000/v1 \
  --api-key local-token \
  --model Qwen/Qwen3.6-35B-A3B-FP8 \
  --mode chat
```

## What This Will Produce

The batch runner will automatically:

- run all `3` OR3 replicates
- post-process each run
- write per-run:
  - `report.md`
  - `validation.json`
  - `heuristic_baselines.md`
  - `heuristic_baselines.json`
- write a batch summary:
  - `batch_runs/<timestamp>_or3_3x60000/aggregate_or3_results.json`
  - `batch_runs/<timestamp>_or3_3x60000/aggregate_or3_results.md`

## Summary Command For When You Return

After you get back, inspect the latest batch summary with:

```bash
LATEST_BATCH="$(ls -td batch_runs/*_or3_3x* | head -n 1)" && \
sed -n '1,160p' "$LATEST_BATCH/aggregate_or3_results.md"
```

## Per-Run Inspection Commands

Inspect the best finished OR3 runs with:

```bash
ls -td runs/*_vllm_or3 | head -n 10
```

Then for a specific run:

```bash
RUN_DIR="runs/<run_dir>" && \
sed -n '1,120p' "$RUN_DIR/report.md" && \
sed -n '1,80p' "$RUN_DIR/validation.json" && \
sed -n '1,80p' "$RUN_DIR/heuristic_baselines.md"
```

## What To Look For

The most important batch-level questions are:

1. Does `beats_best_fit_or3_rate` rise above the current `2/3` result?
2. Does any run move materially closer to `-207.45`?
3. Do first-beyond-Best-Fit sample orders become consistently earlier?
4. Do all successful beyond-Best-Fit runs look behaviorally similar, or do they form multiple families?

## Recommendation

If you want the run to fit your vacation window without being too aggressive, use:

```bash
.venv/bin/python run_hard_replicates.py \
  --experiment or3 \
  --replicates 3 \
  --max-samples 60000 \
  --base-url http://192.168.1.171:8000/v1 \
  --api-key local-token \
  --model Qwen/Qwen3.6-35B-A3B-FP8 \
  --mode chat
```

That is the closest simple scaling of the current successful `3 x 2500` batch to a five-day run.
