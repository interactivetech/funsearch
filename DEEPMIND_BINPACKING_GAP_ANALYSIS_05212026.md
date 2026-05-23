# DeepMind Bin-Packing Gap Analysis and Revised Research Plan

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Executive Summary

The current local baseline is working and research-useful, but it is one step behind the Google DeepMind bin-packing result.

Our strongest current result:

- On the synthetic `hard` online bin-packing benchmark, Qwen through vLLM rediscovered Best Fit-level behavior in 10/10 independent runs.
- Best validation score was `-6.375`, exactly matching Best Fit.
- It beat the poor seed, Worst Fit, Random Fit, and First Fit.
- Mean first Best-Fit-level discovery happened at sample `4.3` out of 50.

DeepMind's cloned `funsearch/bin_packing/bin_packing.ipynb` shows a stronger target:

- The notebook starts from Best Fit.
- It reports Best Fit on OR3 at `212.0` average bins.
- It reports a discovered OR3 heuristic at `207.45` average bins.
- It reports Best Fit on Weibull 5k at `2067.0` average bins.
- It reports a discovered Weibull heuristic at `2001.4` average bins.

So the local system has demonstrated reliable rediscovery of a strong classical heuristic. It has not yet demonstrated the DeepMind-level result: improving beyond Best Fit on an external benchmark.

The highest-leverage next milestone is therefore OR3 reproduction and comparison, not more synthetic dataset design yet.

## Current Local Result

Source artifacts:

- `RESEARCH_BASELINE_05212026.md`
- `RESEARCH_RESULT_hard_10x50_corrected_summary.md`
- `batch_runs/20260521_132037_hard_10x50/aggregate_hard_results.md`

### Hard 10x50 Replication

| metric | value |
| --- | ---: |
| experiment | `hard` |
| independent runs | 10 |
| samples per run | 50 |
| successful runs | 10 |
| best train mean | `-5.25` |
| best validation mean | `-6.375` |
| best train stdev | `0` |
| best validation stdev | `0` |
| matches Best Fit on train | `10/10` |
| matches Best Fit on validation | `10/10` |
| beats First Fit on validation | `10/10` |
| mean first Best-Fit-level sample | `4.3` |

### Local Hard Baselines

| method | train score | validation score | validation mean bins |
| --- | ---: | ---: | ---: |
| Best Fit | `-5.25` | `-6.375` | `6.375` |
| Best Fit Inverse | `-5.25` | `-6.375` | `6.375` |
| FunSearch Best | `-5.25` | `-6.375` | `6.375` |
| First Fit | `-6.25` | `-7.375` | `7.375` |
| Random Fit | `-7.125` | `-9.125` | `9.125` |
| Seed Log-Ratio | `-8.875` | `-11.5` | `11.5` |
| Worst Fit | `-8.875` | `-11.5` | `11.5` |

Interpretation:

The local system is not just producing valid programs. It is consistently finding the strongest available classical baseline on a benchmark where First Fit and Best Fit separate. That is a meaningful rediscovery result.

But the local benchmark's ceiling is currently Best Fit. The search cannot show beyond-Best-Fit discovery unless the benchmark and baseline suite include a known stronger target.

## DeepMind Bin-Packing Results in the Cloned Repo

Source artifact:

- `funsearch/bin_packing/bin_packing.ipynb`

The notebook describes two datasets:

| dataset | description |
| --- | --- |
| OR3 | 20 OR-Library bin-packing instances, 500 items each |
| Weibull 5k | 5 generated Weibull instances, 5,000 items each |

The evaluation score is the negative average number of bins used. Lower average bins is better; higher score is better.

### DeepMind Best Fit Baseline

The notebook's initial skeleton is Best Fit:

```python
def priority(item: float, bins: np.ndarray) -> np.ndarray:
  return -(bins - item)
```

Reported performance:

| dataset | Best Fit average bins | lower bound | excess |
| --- | ---: | ---: | ---: |
| OR3 | `212.0` | `201.2` | `5.37%` |
| Weibull 5k | `2067.0` | `1987.8` | `3.98%` |

### DeepMind OR3 Discovered Program

The OR3 discovered heuristic is a piecewise residual-capacity rule. It assigns score buckets based on `bin - item`.

```python
def priority(item: float, bins: np.ndarray) -> np.ndarray:
  """Heursitic discovered for the OR datasets."""
  def s(bin, item):
    if bin - item <= 2:
      return 4
    elif (bin - item) <= 3:
      return 3
    elif (bin - item) <= 5:
      return 2
    elif (bin - item) <= 7:
      return 1
    elif (bin - item) <= 9:
      return 0.9
    elif (bin - item) <= 12:
      return 0.95
    elif (bin - item) <= 15:
      return 0.97
    elif (bin - item) <= 18:
      return 0.98
    elif (bin - item) <= 20:
      return 0.98
    elif (bin - item) <= 21:
      return 0.98
    else:
      return 0.99

  return np.array([s(b, item) for b in bins])
```

Reported OR3 performance:

| method | average bins | lower bound | excess | improvement vs Best Fit |
| --- | ---: | ---: | ---: | ---: |
| Best Fit | `212.0` | `201.2` | `5.37%` | baseline |
| DeepMind discovered OR3 | `207.45` | `201.2` | `3.11%` | `4.55` fewer bins, about `2.15%` fewer |

This is the most relevant immediate target for the local baseline.

### DeepMind Weibull 5k Discovered Program

The Weibull heuristic is qualitatively different from Best Fit. It uses global information from the current valid bins, including `max(bins)`, nonlinear terms, sign changes, and adjacent differences.

```python
def priority(item: float, bins: np.ndarray) -> np.ndarray:
  """Heuristic discovered for the Weibull datasets."""
  max_bin_cap = max(bins)
  score = (bins - max_bin_cap)**2 / item + bins**2 / (item**2)
  score += bins**2 / item**3
  score[bins > item] = -score[bins > item]
  score[1:] -= score[:-1]
  return score
```

Reported Weibull 5k performance:

| method | average bins | lower bound | excess | improvement vs Best Fit |
| --- | ---: | ---: | ---: | ---: |
| Best Fit | `2067.0` | `1987.8` | `3.98%` | baseline |
| DeepMind discovered Weibull | `2001.4` | `1987.8` | `0.68%` | `65.6` fewer bins, about `3.17%` fewer |

This is a stronger and harder target than OR3 because the dataset is much larger and the discovered heuristic is less like classical Best Fit.

## Direct Comparison

| dimension | local baseline now | DeepMind cloned result |
| --- | --- | --- |
| strongest demonstrated claim | reliably rediscovers Best Fit-level behavior | discovers programs better than Best Fit |
| main benchmark | synthetic `hard` split | OR3 and Weibull 5k |
| strongest local score | matches Best Fit validation at `-6.375` | OR3 improves `212.0 -> 207.45`; Weibull improves `2067.0 -> 2001.4` |
| result type | rediscovery | beyond-baseline improvement |
| repeated runs | yes, 10 independent hard runs | notebook reports discovered programs and evaluation, not our replicated local run |
| external benchmark credibility | limited | higher |
| current gap | benchmark and target ceiling | already past Best Fit |

## How Far We Are from the DeepMind Best Programs

We are close in engineering infrastructure, but not yet close in benchmark achievement.

### Engineering Distance

The local system already has:

- vLLM/OpenAI-compatible sampling
- deterministic dummy backend
- structured run artifacts
- saved best programs
- post-run analysis
- validation tooling
- heuristic baseline tooling
- repeated-run batch tooling

The missing engineering pieces are modest:

- OR3 support in validation and heuristic-baseline comparison tools
- DeepMind OR3 and Weibull heuristics as named baselines
- report output that compares FunSearch best to DeepMind target programs
- possibly a clean OR3 train/eval mode if we want held-out evaluation

### Scientific Distance

The scientific gap is larger:

- We have shown recovery of Best Fit.
- DeepMind showed improvement beyond Best Fit.
- We have not yet shown that Qwen can invent the OR3 piecewise residual rule.
- We have not yet shown improvement on OR3, Weibull, or another external benchmark.
- We have not yet run model, prompt, temperature, or seed ablations.

The immediate question should become:

> Can the local Qwen/vLLM FunSearch loop reproduce or approach the DeepMind OR3 discovered heuristic when evaluated against the same OR3 benchmark?

That is a sharper and more valuable question than further proving it can rediscover Best Fit.

## Research Interpretation

### What We Can Claim Now

We can claim:

- The local stack runs end to end.
- It produces valid candidate programs at high rate.
- It can improve substantially over a weak seed heuristic.
- On a discriminative synthetic benchmark, it reliably rediscovers Best Fit-level online bin-packing behavior.
- The repeated-run result is stable: 10/10 runs reached the same Best Fit-level validation score.

### What We Cannot Claim Yet

We cannot yet claim:

- Novel algorithm discovery.
- Improvement beyond Best Fit.
- Reproduction of the DeepMind bin-packing result.
- Strong benchmark generalization.
- Robustness across models, prompts, temperatures, or larger sample budgets.
- That the local system can discover threshold-style OR3 heuristics or nonlinear Weibull-style heuristics.

### Is the Current Result Meaningful?

Yes, as a first-year PhD baseline. It is a clean rediscovery result with repeated-run evidence. It validates the experimental loop and gives a reliable platform for harder studies.

But it is not enough as the central research result. The next paper-worthy step must move from rediscovery on synthetic data to external benchmark comparison.

### Does Matching Best Fit Count as Discovery?

It counts as meaningful rediscovery.

Rediscovery is useful because it shows that the LLM-guided search can recover known algorithmic behavior from scoring pressure. In a research program, this is the right first checkpoint.

It does not count as novel discovery because Best Fit is already a classical heuristic and is easy to express in the function body language.

The DeepMind programs matter because they move beyond Best Fit with dataset-specific structure:

- OR3: bucketed residual-capacity thresholds.
- Weibull: nonlinear global-bin-state scoring.

Those are better next targets for discovery.

## Candidate Next Steps

| option | research value | difficulty | prompt cost | meaningful result | risk |
| --- | --- | --- | --- | --- | --- |
| A. Add OR3/full support to baseline tools and compare against DeepMind OR3 heuristic | highest now | medium | 1-2 prompts | reproduce Best Fit `212.0`, DeepMind OR3 `207.45`, then measure local FunSearch against both | evaluation semantics must match the notebook |
| B. Design a more discriminative/adversarial synthetic dataset | medium-high | medium | 1 prompt | show beyond-Best-Fit behavior on a controlled benchmark | may look hand-designed or cherry-picked |
| C. Add larger repeated-run batch experiments | medium | low-medium | 1 prompt | estimate success rate and variance on OR3 or hard | premature if target benchmark is still synthetic |
| D. Add model/prompt/temperature ablations | medium | medium | 1-2 prompts | determine whether discovery depends on Qwen/prompt/temperature | less valuable before OR3 target is integrated |
| E. Add stronger safety/error analysis | low-medium | low | 1 prompt | cleaner failure taxonomy and more robust long runs | engineering value more than research value |
| F. Improve prompts to seek beyond Best Fit | medium-high | low-medium | 1 prompt | increase chance of threshold/nonlinear discoveries | hard to interpret without OR3 comparison |

## Recommended Next Milestone

Prioritize OR3 reproduction and DeepMind comparison.

Reason:

- The current hard benchmark already answered the rediscovery question.
- The key missing claim is beyond-Best-Fit improvement on an external benchmark.
- OR3 is already present in the cloned DeepMind notebook and partially supported by the local runner.
- DeepMind gives exact target numbers for OR3:
  - Best Fit: `212.0` average bins
  - DeepMind discovered OR3: `207.45` average bins
  - L1 lower bound: `201.2`
- This turns the next experiment into a crisp reproduction question.

The synthetic adversarial dataset idea remains useful, but it should come after OR3 reproduction unless OR3 integration proves unexpectedly expensive. Synthetic datasets are better for diagnosing behavior after we know how the local system performs on the published benchmark.

## Revised Research Plan

### Milestone 1: OR3 Evaluation Parity

Goal:

Reproduce the DeepMind notebook's OR3 evaluation numbers in local scripts.

Expected result:

| method | target average bins | target score |
| --- | ---: | ---: |
| Best Fit | `212.0` | `-212.0` |
| DeepMind OR3 heuristic | `207.45` | `-207.45` |

Files likely to edit:

- `evaluate_heuristic_baselines.py`
- `validate_binpacking_run.py`
- `bin_packing_datasets.py`
- possibly `README_BASELINE.md`

Acceptance criteria:

- OR3 baselines can be evaluated without notebooks.
- Best Fit reproduces `212.0` average bins within a small tolerance.
- DeepMind OR3 heuristic reproduces `207.45` average bins within a small tolerance.
- Output includes lower-bound excess if easy to compute.
- No heavy dependencies are added.

### Milestone 2: One Local OR3 FunSearch Run

Goal:

Run local Qwen/vLLM FunSearch on OR3 and compare the best discovered program against Best Fit and the DeepMind OR3 heuristic.

Expected command shape:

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

Meaningful outcomes:

- Weak outcome: valid candidates run, but best remains worse than Best Fit.
- Good outcome: best reaches Best Fit-level OR3 score near `-212.0`.
- Strong outcome: best beats Best Fit on OR3.
- DeepMind-level outcome: best approaches or beats `-207.45`.

### Milestone 3: OR3 Replicates and Prompt Variants

Only after one OR3 run works:

- Run 5-10 independent OR3 replicates.
- Compare weak seed vs Best Fit seed.
- Try prompt variants that explicitly allow piecewise residual rules.
- Track success rate for:
  - valid candidates
  - Best Fit-level candidates
  - beyond-Best-Fit candidates
  - DeepMind-level candidates

### Milestone 4: Weibull 5k

Only after OR3 is reproducible:

- Extract or load the Weibull 5k data from the notebook.
- Add DeepMind Weibull heuristic as a named baseline.
- Reproduce:
  - Best Fit `2067.0`
  - DeepMind Weibull `2001.4`
- Then test whether local Qwen can discover nonlinear/global-state heuristics.

## Exact Next Codex Implementation Prompt

Use this as the next implementation prompt:

```text
We are continuing the local FunSearch bin-packing research baseline.

Use only:
  .venv/bin/python
  .venv/bin/pip

Do not install heavy dependencies:
  no torch, transformers, bitsandbytes, tensorboard, tensorboardX, numba, or vLLM.

Goal:
Add OR3 evaluation parity with the cloned Google DeepMind FunSearch bin-packing notebook, without redesigning the search algorithm.

Context:
The cloned DeepMind notebook is at:
  funsearch/bin_packing/bin_packing.ipynb

It reports:
  Best Fit on OR3: average bins 212.0, lower bound 201.2, excess 5.37%
  DeepMind OR3 heuristic: average bins 207.45, lower bound 201.2, excess 3.11%

Tasks:

1. Add OR3 support to the local baseline/evaluation tools.
   - Confirm whether the search runner already supports FUNSEARCH_EXPERIMENT=or3.
   - Add OR3 support to validate_binpacking_run.py if missing.
   - Add OR3 support to evaluate_heuristic_baselines.py if missing.
   - Use the existing OR3 data from bin_packing_utils.py or the shared dataset module.
   - Keep evaluation semantics aligned with the DeepMind notebook:
       priority(item, bins[valid_bin_indices])
       choose np.argmax priority
       score = -mean number of bins used

2. Add DeepMind OR3 heuristic as a named baseline.
   - Name it deepmind_or3_threshold.
   - Implement the exact piecewise residual-capacity heuristic from funsearch/bin_packing/bin_packing.ipynb.
   - Also include Best Fit and current local baselines in the same output.

3. Add OR3 lower-bound/excess reporting if straightforward.
   - Target lower bound: 201.2.
   - Report excess percentage for each heuristic on OR3.
   - Do not over-refactor if this is awkward; average bins and score are required.

4. Update README_BASELINE.md with the OR3 comparison commands.

Required commands:

.venv/bin/python --version

.venv/bin/python evaluate_heuristic_baselines.py --experiment or3

Acceptance criteria:

- The OR3 baseline command runs without notebooks.
- Best Fit reports average bins approximately 212.0, score approximately -212.0.
- deepmind_or3_threshold reports average bins approximately 207.45, score approximately -207.45.
- The output clearly says whether each heuristic beats Best Fit.
- Existing hard baseline behavior is not broken:

  .venv/bin/python evaluate_heuristic_baselines.py --experiment hard

- No heavy dependencies are installed or imported.

At the end, print:
  changed files
  exact commands run
  OR3 Best Fit score/average bins
  OR3 DeepMind threshold score/average bins
  whether OR3 parity with the notebook was achieved
```

## Commands After That Prompt

After OR3 baseline parity is implemented:

```bash
.venv/bin/python evaluate_heuristic_baselines.py --experiment or3
```

Then run one OR3 search:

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

Analyze:

```bash
.venv/bin/python analyze_funsearch_run.py runs/<or3_run_dir>
.venv/bin/python validate_binpacking_run.py runs/<or3_run_dir> --experiment or3
.venv/bin/python evaluate_heuristic_baselines.py runs/<or3_run_dir> --experiment or3
```

## Expected Output Format for the Next Result

The next result should be summarized as:

| method | OR3 average bins | OR3 score | excess vs L1 lower bound | relation to Best Fit | relation to DeepMind OR3 |
| --- | ---: | ---: | ---: | --- | --- |
| Seed | TBD | TBD | TBD | worse/equal/better | worse/equal/better |
| Best Fit | `212.0` | `-212.0` | `5.37%` | baseline | worse |
| DeepMind OR3 threshold | `207.45` | `-207.45` | `3.11%` | better | baseline target |
| Local FunSearch best | TBD | TBD | TBD | TBD | TBD |

The key research question is:

> Does local Qwen/vLLM FunSearch merely rediscover Best Fit on OR3, or can it discover a threshold-style heuristic that improves beyond Best Fit?

## Bottom Line

The local baseline is ready for the next phase. The next phase should not be more proof that Best Fit can be rediscovered. It should be a direct OR3 comparison against the DeepMind notebook's Best Fit and discovered threshold heuristic.

That will convert the project from a local rediscovery demo into a credible reproduction-and-extension baseline.
