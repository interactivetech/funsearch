# Next Research Step

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## OR3 Parity Update

Status:

- Local OR3 evaluation parity has now been reproduced in script form.
- `best_fit` on OR3 evaluates to `212.0` average bins, matching the DeepMind notebook baseline.
- `deepmind_or3_threshold` on OR3 evaluates to `207.45` average bins, matching the DeepMind notebook discovered heuristic.
- The evaluator now reports the OR3 lower bound `201.2` and excess percentages.

Current recommendation:

- The next milestone is no longer OR3 parity.
- The next milestone is the first local OR3 FunSearch run and comparison against:
  - `seed_log_ratio`
  - `best_fit`
  - `deepmind_or3_threshold`

## Current State Summary

The current MVP is a working local FunSearch-style bin-packing baseline built on top of the RayZhhh fork. It now has:

- Search runner with `dummy`, `vllm`, and legacy `local` backends:
  - [funsearch_bin_packing_local_llm.py](/Users/mendeza/Documents/2026_research_projects/funsearch/funsearch_bin_packing_local_llm.py)
  - [implementation/llm_backend.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/llm_backend.py)
- Shared train/validation dataset module:
  - [bin_packing_datasets.py](/Users/mendeza/Documents/2026_research_projects/funsearch/bin_packing_datasets.py)
- Validation and heuristic baseline tooling:
  - [validate_binpacking_run.py](/Users/mendeza/Documents/2026_research_projects/funsearch/validate_binpacking_run.py)
  - [evaluate_heuristic_baselines.py](/Users/mendeza/Documents/2026_research_projects/funsearch/evaluate_heuristic_baselines.py)
  - [analyze_funsearch_run.py](/Users/mendeza/Documents/2026_research_projects/funsearch/analyze_funsearch_run.py)
- Structured run artifacts and best-program persistence:
  - [implementation/profile.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/profile.py)
  - [implementation/sampler.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/sampler.py)
  - [implementation/evaluator.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/evaluator.py)
  - [implementation/programs_database.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/programs_database.py)

### Current supported dataset modes

Search runner:

- `tiny`
- `small`
- `medium`
- `or3`

Validation tool:

- `tiny`
- `small`
- `medium`

Heuristic baseline tool:

- `tiny`
- `small`
- `medium`

Current important limitation:

- `or3` is supported by the search runner, but not yet by the validation or heuristic baseline tools.

### Backend wiring status

- `FUNSEARCH_LLM_BACKEND=dummy` still provides the deterministic smoke/regression path.
- `FUNSEARCH_LLM_BACKEND=vllm` and `FUNSEARCH_LLM_BACKEND=openai` still route through the OpenAI-compatible HTTP client.
- vLLM defaults still point to:
  - base URL: `http://192.168.1.171:8000/v1`
  - model: `Qwen/Qwen3.6-35B-A3B-FP8`
  - mode: `chat`

### Run artifact format

Core runner artifacts currently present in successful runs:

- `config.json`
- `samples.jsonl`
- `best_program.py`
- `best_sample.json`
- `report.md`

Post-run analysis artifacts currently present when the tools are executed:

- `validation.json`
- `heuristic_baselines.json`
- `heuristic_baselines.md`

## Latest Benchmark Table

### Latest aligned small run

Run directory:

- `runs/20260520_152403_vllm_small`

Summary:

| metric | value |
| --- | --- |
| total samples | 50 |
| successful | 50 |
| failed | 0 |
| seed search score | `-9.6` |
| best search score | `-4.6` |
| seed train score | `-9.6` |
| best train score | `-4.6` |
| seed validation score | `-9.6` |
| best validation score | `-4.8` |
| best baseline match | `best_fit` / `best_fit_inverse` |
| compared with `first_fit` | better on train, tied-ish on validation |

Interpretation:

- Search score and train score are aligned after the shared-dataset patch.
- Best generated program beats the seed strongly.
- Best generated program matches the best classical heuristic on validation, not surpasses it.

Note:

- There is an earlier pre-alignment run at `runs/20260520_150937_vllm_small` with broken search-scale numbers (`-500`, `-212`, etc.). That run should not be used for research interpretation.

### Latest medium baseline-only evaluation

Source:

- [heuristic_baselines.md](/Users/mendeza/Documents/2026_research_projects/funsearch/heuristic_baselines.md)
- [heuristic_baselines.json](/Users/mendeza/Documents/2026_research_projects/funsearch/heuristic_baselines.json)

Summary:

| method | train | validation |
| --- | ---: | ---: |
| `first_fit` | `-5.5` | `-5.375` |
| `best_fit` | `-5.5` | `-5.375` |
| `best_fit_inverse` | `-5.5` | `-5.375` |
| `random_fit` | `-9.0` | `-9.0` |
| `seed_log_ratio` | `-12.0` | `-12.0` |
| `worst_fit` | `-12.0` | `-12.0` |

Interpretation:

- The medium dataset separates strong heuristics from bad heuristics.
- It does not separate `first_fit` from `best_fit` or `best_fit_inverse`.

### Latest medium vLLM run

Run directory:

- `runs/20260521_120037_vllm_medium`

Summary:

| metric | value |
| --- | --- |
| total samples | 50 |
| successful | 50 |
| failed | 0 |
| seed search score | `-12.0` |
| best search score | `-5.5` |
| seed train score | `-12.0` |
| best train score | `-5.5` |
| seed validation score | `-12.0` |
| best validation score | `-5.375` |
| best baseline match | `first_fit` / `best_fit` / `best_fit_inverse` |
| versus classical strong heuristics | tied |

Interpretation:

- Search score and train score are aligned.
- Best generated program beats seed, random, and worst-fit very strongly.
- Best generated program matches the strong classical heuristics but does not beat them.

## Research Interpretation

### What can be claimed now

- A local vLLM-guided FunSearch-style loop can reliably rediscover strong classical online bin-packing behavior from a poor seed heuristic.
- On the current `small` and `medium` synthetic datasets, the search consistently finds programs that strongly outperform the seed and match the best hand-coded heuristics.
- The current engineering baseline is good enough to study rediscovery behavior, prompt/model effects, and benchmark sensitivity.

### What cannot be claimed yet

- That the system discovers a genuinely novel heuristic.
- That it beats strong classical baselines on a meaningful benchmark.
- That the result is robust across repeated runs, models, temperatures, or datasets.
- That it generalizes to realistic benchmark distributions such as OR3.
- That it can distinguish among strong but subtly different strategies.

### Is this enough for a meaningful first-year PhD baseline?

Yes, as a first-year baseline.

Why:

- It proves the full local stack works end-to-end.
- It demonstrates nontrivial search improvement over a bad seed.
- It already supports a coherent “rediscovery” story.

Why it is not enough by itself:

- The current tasks are too easy to support stronger claims about discovery.
- The evidence is still single-model, small-scale, and mostly synthetic.

### Biggest validity threats

- The `small` and `medium` datasets are hand-designed and may encode the answer too directly.
- The prompt strongly biases the model toward gap-filling heuristics that look like classical best-fit behavior.
- There are no repeated-run statistics yet.
- The medium dataset collapses the top heuristics into a tie, so it cannot test nuance.
- OR3 is not yet integrated into the evaluation/validation toolchain, so there is no stronger external benchmark check.

### Does matching Best Fit count as meaningful discovery?

It counts as meaningful rediscovery, not novel discovery.

That is still scientifically useful:

- It demonstrates that the system can recover a strong known algorithmic pattern from search pressure.
- It validates the baseline as a platform for harder experiments.

It is not enough for a stronger discovery claim unless the benchmark can separate qualitatively different strong heuristics or the search beats them.

## Candidate Next Steps

| step | research value | implementation difficulty | prompt cost | meaningful result | main risk |
| --- | --- | --- | --- | --- | --- |
| A. OR3/full dataset support in baseline tools | medium-high | low-medium | 1 prompt | FunSearch also beats seed and approaches strong heuristics on OR3 | OR3 may still not separate top heuristics; mostly engineering credibility |
| B. More discriminative/adversarial dataset | highest | medium | 1-2 prompts | `first_fit`, `best_fit`, and `best_fit_inverse` separate; FunSearch tracks the strongest one or finds a hybrid | can become hand-crafted/cherry-picked if done carelessly |
| C. Repeated-run batches and aggregate stats | medium | medium | 1-2 prompts | stable win-rate and variance estimates over multiple seeds | low value if benchmark still too easy |
| D. Model/prompt/temperature ablations | medium | medium | 1-2 prompts | show robustness or sensitivity of rediscovery | premature before harder benchmark |
| E. Stronger safety/error analysis | low-medium | low-medium | 1 prompt | clearer failure taxonomy and evaluator confidence | helps engineering more than research |
| F. Prompt redesign beyond Best Fit | medium | low-medium | 1 prompt | prompt changes alter discovered heuristic family | hard to interpret if task itself is nondiscriminative |

## Recommended Next Milestone

### Recommendation

Choose **B. create a more discriminative/adversarial dataset where strong heuristics separate**.

### Why this is higher leverage than OR3 right now

The current limiting factor is not benchmark realism, it is benchmark discriminability.

Right now the strongest result is:

- “the system rediscovers a strong classical heuristic and matches the best hand-coded methods.”

That is already established on `small` and `medium`.

What is missing is the next question:

- can the search recover the *right* strong heuristic when strong heuristics differ?

OR3 support is worthwhile, but it is more of an external benchmark sanity check. If OR3 also fails to separate `first_fit` and `best_fit`, it will add credibility but not much scientific resolution. A discriminative dataset, if designed carefully and evaluated against several fixed heuristics, directly tests whether the search can move beyond generic “pack tightly” rediscovery.

### Follow-up after this milestone

After a discriminative dataset exists and is validated:

1. add OR3 support to the validation and heuristic baseline tools
2. run the same analysis on OR3 for external-benchmark credibility
3. then add repeated-run statistics

## Exact Next Codex Implementation Prompt

Use this prompt next:

> Add one new bin-packing dataset mode, `hard`, designed specifically to separate `first_fit`, `best_fit`, and `best_fit_inverse` on both train and validation. Keep the change small and local. Use the shared dataset module so the search runner, validation tool, and heuristic baseline tool all use the same `hard` split. After adding the dataset, run heuristic baseline evaluation first and adjust the cases until at least two strong heuristics have measurably different validation scores. Then run a small vLLM FunSearch experiment on `hard`, generate validation and heuristic baseline artifacts, and update `README_BASELINE.md` with the new mode and commands. Do not refactor the FunSearch core.

## Expected Files To Edit

- [bin_packing_datasets.py](/Users/mendeza/Documents/2026_research_projects/funsearch/bin_packing_datasets.py)
- [funsearch_bin_packing_local_llm.py](/Users/mendeza/Documents/2026_research_projects/funsearch/funsearch_bin_packing_local_llm.py)
- [validate_binpacking_run.py](/Users/mendeza/Documents/2026_research_projects/funsearch/validate_binpacking_run.py)
- [evaluate_heuristic_baselines.py](/Users/mendeza/Documents/2026_research_projects/funsearch/evaluate_heuristic_baselines.py)
- [README_BASELINE.md](/Users/mendeza/Documents/2026_research_projects/funsearch/README_BASELINE.md)

## Exact Commands To Run After The Edit

First confirm heuristic separation before running search:

```bash
.venv/bin/python evaluate_heuristic_baselines.py --experiment hard
```

Then run search:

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

Then validate and compare:

```bash
.venv/bin/python analyze_funsearch_run.py runs/<hard_run_dir>
.venv/bin/python validate_binpacking_run.py runs/<hard_run_dir> --experiment hard
.venv/bin/python evaluate_heuristic_baselines.py runs/<hard_run_dir> --experiment hard
```

## Acceptance Criteria

- `hard` is supported by the search runner.
- `hard` is supported by the validation tool.
- `hard` is supported by the heuristic baseline tool.
- Heuristic baseline evaluation on `hard` shows a real validation gap between at least two of:
  - `first_fit`
  - `best_fit`
  - `best_fit_inverse`
- A `vllm_hard` run completes and writes the standard artifacts:
  - `config.json`
  - `samples.jsonl`
  - `best_program.py`
  - `best_sample.json`
  - `report.md`
  - `validation.json`
  - `heuristic_baselines.json`
  - `heuristic_baselines.md`
- The final report makes it possible to tell whether FunSearch matched the strongest classical heuristic on `hard`, beat only the weak ones, or discovered an intermediate behavior.

## Expected Output Format

The next implementation turn should provide:

- the new run directory path
- the `hard` heuristic baseline table
- the `hard` FunSearch train/validation summary
- whether FunSearch matched the strongest baseline, lagged it, or exceeded it
- any obvious failure modes or dataset-design caveats
