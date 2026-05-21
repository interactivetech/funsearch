Proceed by creating a clean research summary artifact.

Run this from the repo root:

```bash
cd /Users/mendeza/Documents/2026_research_projects/funsearch
```

Then create `RESEARCH_BASELINE.md`:

````bash
cat > RESEARCH_BASELINE.md <<'MD'
# Research Baseline: Local vLLM FunSearch for Online Bin Packing

Date: 2026-05-21

## 1. Research Question

Can a local LLM-guided FunSearch-style program search system rediscover useful algorithmic behavior for online bin packing?

More specifically:

> Can Qwen served through vLLM discover a priority function that matches or beats classical bin-packing heuristics such as First Fit and Best Fit?

## 2. System Summary

This project builds a local FunSearch-style baseline on top of the RayZhhh/funsearch implementation.

The system supports:

- deterministic dummy LLM backend for smoke tests
- vLLM/OpenAI-compatible backend
- structured run logging
- train/validation dataset splits
- saved best discovered programs
- post-run validation
- classical heuristic baseline comparison
- replicated batch experiments

Current vLLM setup:

```text
Base URL: http://192.168.1.171:8000/v1
Model: Qwen/Qwen3.6-35B-A3B-FP8
Mode: chat
````

## 3. Task

The task is online bin packing.

Each item arrives sequentially. The learned/evolved function receives:

```python
def priority(item: float, bins: np.ndarray) -> np.ndarray:
    ...
```

It returns a priority score for each currently available bin. The algorithm places the item into the bin with highest priority.

The score is:

```text
-score = mean number of bins used
```

So higher is better, because fewer bins means a less negative score.

Example:

```text
-5.25 is better than -6.25
```

## 4. Classical Baselines

The baseline suite compares FunSearch against:

### Seed Log-Ratio Heuristic

The original seed function:

```python
ratios = item / bins
log_ratios = np.log(ratios)
priorities = -log_ratios
return priorities
```

This tends to prefer larger remaining bins and behaves similarly to a poor spreading heuristic.

### First Fit

Places the item in the first bin, by index/order, where it fits.

### Best Fit

Places the item in the valid bin that leaves the least remaining capacity.

Equivalent priority:

```python
remaining = bins - item
priorities[valid] = -remaining[valid]
```

### Best Fit Inverse

Another equivalent Best Fit-style priority:

```python
priorities[valid] = 1.0 / (remaining[valid] + epsilon)
```

### Worst Fit

Places the item in the valid bin that leaves the most remaining capacity.

### Random Fit

Selects a random valid bin.

## 5. Dataset Modes

The current benchmark suite includes:

| mode     | purpose                                                     |
| -------- | ----------------------------------------------------------- |
| `tiny`   | smoke test                                                  |
| `small`  | aligned train/validation test                               |
| `medium` | separates good heuristics from bad heuristics               |
| `hard`   | discriminative benchmark separating First Fit from Best Fit |

The `hard` dataset is the main research benchmark at this stage.

It was designed so that:

```text
Best Fit > First Fit > Random Fit > Seed/Worst Fit
```

## 6. Main Result: Hard 10×50 Replication

Final replicated hard benchmark:

```text
Experiment: hard
Replicates: 10
Samples per run: 50
Model: Qwen/Qwen3.6-35B-A3B-FP8
```

Aggregate result:

| metric                            |  value |
| --------------------------------- | -----: |
| number of replicates              |     10 |
| successful runs                   |     10 |
| run success rate                  |    1.0 |
| best train mean                   |  -5.25 |
| best train stdev                  |      0 |
| best validation mean              | -6.375 |
| best validation stdev             |      0 |
| matches Best Fit on train         |  10/10 |
| matches Best Fit on validation    |  10/10 |
| beats First Fit on validation     |  10/10 |
| mean first Best-Fit-level sample  |    4.3 |
| stdev first Best-Fit-level sample |  3.129 |

## 7. Hard Benchmark Heuristic Comparison

On the hard benchmark:

| method           | train score | validation score | train mean bins | validation mean bins |
| ---------------- | ----------: | ---------------: | --------------: | -------------------: |
| Best Fit         |       -5.25 |           -6.375 |            5.25 |                6.375 |
| Best Fit Inverse |       -5.25 |           -6.375 |            5.25 |                6.375 |
| FunSearch Best   |       -5.25 |           -6.375 |            5.25 |                6.375 |
| First Fit        |       -6.25 |           -7.375 |            6.25 |                7.375 |
| Random Fit       |      -7.125 |           -9.125 |           7.125 |                9.125 |
| Seed Log-Ratio   |      -8.875 |            -11.5 |           8.875 |                 11.5 |
| Worst Fit        |      -8.875 |            -11.5 |           8.875 |                 11.5 |

## 8. Interpretation

The system reliably rediscovered Best Fit-level behavior.

The strongest careful claim is:

> On a discriminative online bin-packing benchmark where First Fit and Best Fit differ, the local vLLM-backed FunSearch system rediscovered Best Fit-level behavior in 10/10 independent runs. It matched the strongest hand-coded baseline on held-out validation and beat First Fit, Random Fit, Worst Fit, and the seed heuristic.

This is meaningful rediscovery, not novel algorithmic discovery.

The result shows that the system can recover a known strong heuristic from search pressure. It does not yet show that the system can discover a heuristic better than classical baselines.

## 9. What the Search Recovered

The search recovered variants of Best Fit.

Typical discovered behavior:

```python
remaining = bins - item
valid = remaining >= 0
priorities = np.full_like(bins, -np.inf, dtype=float)
priorities[valid] = -remaining[valid]
return priorities
```

or equivalent exact-fit-sensitive versions:

```python
priorities[valid] = 1.0 / (remaining[valid] + epsilon)
```

Some successful candidates used `+inf` priority for exact-fit bins, such as:

```python
-log(0) = +inf
1 / 0 = +inf
```

This is behaviorally valid for this task because exact-fit bins should receive the highest priority.

## 10. Validity Notes

### Strengths

* Fully local LLM backend through vLLM
* Replicated results over 10 independent runs
* Held-out validation split
* Classical heuristic baselines
* Discriminative hard benchmark
* Structured run artifacts and saved programs
* High valid-candidate rate

### Limitations

* The main result is rediscovery of Best Fit, not novel discovery.
* The hard dataset is synthetic and hand-designed.
* Only one model has been tested so far.
* No temperature/model/prompt ablation has been run yet.
* OR3/full benchmark support has not yet been integrated into all baseline tools.
* The result does not yet show improvement beyond the strongest hand-coded heuristic.

## 11. Reproduction Commands

### Run hard heuristic baselines

```bash
.venv/bin/python evaluate_heuristic_baselines.py --experiment hard
```

### Run one hard FunSearch experiment

```bash
FUNSEARCH_LLM_BACKEND=vllm \
FUNSEARCH_LLM_BASE_URL=http://192.168.1.171:8000/v1 \
FUNSEARCH_LLM_API_KEY=local-token \
FUNSEARCH_LLM_MODEL=Qwen/Qwen3.6-35B-A3B-FP8 \
FUNSEARCH_LLM_MODE=chat \
FUNSEARCH_EXPERIMENT=hard \
FUNSEARCH_MAX_SAMPLES=50 \
.venv/bin/python funsearch_bin_packing_local_llm.py
```

### Analyze one run

```bash
LATEST_RUN=$(ls -td runs/*_vllm_hard | head -1)

.venv/bin/python analyze_funsearch_run.py "$LATEST_RUN"
.venv/bin/python validate_binpacking_run.py "$LATEST_RUN" --experiment hard
.venv/bin/python analyze_funsearch_run.py "$LATEST_RUN"
.venv/bin/python evaluate_heuristic_baselines.py "$LATEST_RUN" --experiment hard

cat "$LATEST_RUN/report.md"
```

### Run 10 replicated hard experiments

```bash
.venv/bin/python run_hard_replicates.py \
  --replicates 10 \
  --max-samples 50 \
  --experiment hard
```

### Save replicated result

```bash
LATEST_BATCH=$(ls -td batch_runs/*_hard_10x50 | head -1)

cp "$LATEST_BATCH/aggregate_hard_results.md" RESEARCH_RESULT_hard_10x50_final.md
cp "$LATEST_BATCH/aggregate_hard_results.json" RESEARCH_RESULT_hard_10x50_final.json
```

## 12. Next Experiments

Recommended next steps:

1. Add OR3 support to validation and heuristic baseline tools.
2. Run FunSearch on OR3 and compare against First Fit / Best Fit / Random / Worst Fit.
3. Add model and prompt ablations.
4. Run temperature sweeps.
5. Add a `test` split for hard benchmark and reserve it for final evaluation.
6. Investigate whether prompts can encourage heuristics beyond Best Fit.
7. Compare Qwen against smaller local models.
8. Add aggregate plots for best score over sample order.

## 13. Current Research Status

This is a meaningful first-year PhD baseline.

It supports a clear initial research narrative:

> Local LLM-guided program search can reliably rediscover strong classical algorithmic heuristics under discriminative search pressure.

The next research challenge is to move from rediscovery to either:

* robust generalization across external benchmarks, or
* discovery of heuristics that improve over classical baselines under specific distributions.
  MD

````

Then verify and preview it:

```bash
ls -lh RESEARCH_BASELINE.md
sed -n '1,220p' RESEARCH_BASELINE.md
````

Optionally save your current final aggregate result again:

```bash
LATEST_BATCH=$(ls -td batch_runs/*_hard_10x50 | head -1)

cp "$LATEST_BATCH/aggregate_hard_results.md" RESEARCH_RESULT_hard_10x50_final.md
cp "$LATEST_BATCH/aggregate_hard_results.json" RESEARCH_RESULT_hard_10x50_final.json

ls -lh RESEARCH_RESULT_hard_10x50_final.*
```

This gives you a clean artifact to share with an advisor or use as the starting point for the next research phase.
