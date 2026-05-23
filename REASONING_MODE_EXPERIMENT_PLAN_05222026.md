# Reasoning Mode Experiment Plan

Date: 2026-05-22

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Goal

Test whether enabling explicit reasoning before code generation improves LLM-guided program search.

The concrete question is:

> Does enabling model reasoning increase beyond-Best-Fit discovery rate, sample efficiency, or candidate diversity on OR3 compared with the same search loop run without reasoning?

This experiment should be treated as a controlled A/B comparison, not as an informal prompt tweak.

## Why This Is Interesting

The current local baseline has already shown three stages:

- reliable Best-Fit rediscovery on the synthetic hard benchmark
- OR3 parity with the DeepMind evaluation
- first evidence that larger OR3 runs can beat Best Fit

That creates a good setup for a reasoning experiment, because we now have:

- a nontrivial benchmark
- a meaningful baseline
- a measurable beyond-Best-Fit threshold

The reasoning question is not:

> Can the model think?

It is:

> Does explicit reasoning change search outcomes in a way that improves scientific discovery behavior?

## Main Hypotheses

### H1. Reasoning improves proposal quality

If the model reasons before writing code, it may be better able to:

- identify that simple monotonic transformations of residual capacity keep reproducing Best Fit
- propose qualitatively different heuristic families
- focus mutations on meaningful structural changes

### H2. Reasoning improves sample efficiency

If reasoning helps, the model may reach:

- Best Fit sooner
- beyond-Best-Fit sooner
- stronger final OR3 scores at fixed sample budget

### H3. Reasoning increases diversity

The first benefit may not be score. It may be:

- more behavioral clusters
- more non-Best-Fit candidate families
- more candidates closer to the DeepMind OR3 threshold heuristic

## Clean Comparison Conditions

### Condition A: reasoning disabled

- current code path
- standard prompt
- no explicit reasoning enabled

### Condition B: reasoning enabled

- same model
- same prompt and seed
- same evaluator
- same sample budget
- reasoning enabled through the backend

The only intended experimental change should be the reasoning setting.

## Required Code Changes

Keep these changes minimal and isolated.

### 1. Add a reasoning mode flag

Likely file:

- [implementation/llm_backend.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/llm_backend.py)

Add env var:

- `FUNSEARCH_REASONING_MODE=off|on`

Responsibilities:

- read the env var
- pass the relevant request option to the OpenAI-compatible backend if supported by the deployed vLLM endpoint
- preserve current behavior when unset

### 2. Make candidate cleanup robust

Likely file:

- [implementation/llm_backend.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/llm_backend.py)

Responsibilities:

- strip `<think>...</think>` blocks if present
- strip reasoning preambles and non-code explanations
- keep only the candidate function body that will be evaluated

This is critical. Otherwise the experiment measures parser contamination rather than search quality.

### 3. Log reasoning mode in runs

Likely files:

- [funsearch_bin_packing_local_llm.py](/Users/mendeza/Documents/2026_research_projects/funsearch/funsearch_bin_packing_local_llm.py)
- [implementation/profile.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/profile.py)

Persist:

- `reasoning_mode`
- raw output
- cleaned output
- optionally extracted reasoning text if it can be separated safely

### 4. Add a backend probe

Likely file:

- [probe_llm_backend.py](/Users/mendeza/Documents/2026_research_projects/funsearch/probe_llm_backend.py)

New behavior:

- probe with reasoning off
- probe with reasoning on
- print raw response and cleaned candidate preview

Purpose:

- verify the backend behavior before running long searches

### 5. Make the batch runner reasoning-aware

Likely file:

- [run_hard_replicates.py](/Users/mendeza/Documents/2026_research_projects/funsearch/run_hard_replicates.py)

Add:

- `--reasoning-mode off|on`

Purpose:

- make A/B batches reproducible

## What To Test First

### Step 1: formatting sanity check

Run the backend probe twice:

- reasoning off
- reasoning on

Success criteria:

- raw output changes as expected
- cleaned candidate remains valid Python
- no reasoning text leaks into evaluated code

### Step 2: smoke search

Run OR3 with:

- `FUNSEARCH_MAX_SAMPLES=10`
- reasoning off
- reasoning on

Success criteria:

- both modes complete
- candidate parsing remains stable
- invalid-candidate rate does not explode in reasoning mode

### Step 3: first real A/B

Run:

- `3 x 500` OR3 with reasoning off
- `3 x 500` OR3 with reasoning on

Purpose:

- detect the direction of the effect cheaply

### Step 4: stronger A/B

If formatting is stable and there is any positive signal:

- `3 x 2500` OR3 with reasoning off
- `3 x 2500` OR3 with reasoning on

Purpose:

- test whether reasoning changes beyond-Best-Fit reliability at meaningful budget

## Metrics

### Primary metrics

- `beats_best_fit_or3_rate`
- `best_or3_mean`
- `best_or3_stdev`
- `first_beyond_best_fit_or3_sample_order_mean`

### Secondary metrics

- valid-candidate rate
- failed-candidate rate
- behavioral diversity
- distance to Best Fit
- distance to DeepMind OR3 threshold heuristic

### Process metrics

- average raw completion length
- average cleaned candidate length
- reasoning extraction success rate

## Interpretation Rules

### If reasoning improves beyond-Best-Fit rate

Interpretation:

- explicit deliberation is helping search, not just formatting

### If reasoning improves diversity but not score

Interpretation:

- reasoning helps exploration
- evaluator or selection may still limit retention

### If reasoning hurts candidate validity

Interpretation:

- reasoning leakage is contaminating the code path
- cleanup needs to improve before any scientific claim

### If reasoning does nothing

Interpretation:

- explicit reasoning may not be the main lever for this search setup
- or the backend’s reasoning mode may not actually change generation meaningfully

## Recommended Initial Experiment

The first meaningful comparison should be:

- `3 x 500` OR3, reasoning off
- `3 x 500` OR3, reasoning on

Reason:

- small enough to run quickly
- enough to detect obvious differences in validity and diversity
- avoids spending hours before the formatting path is trusted

Then, if the signal is promising:

- `3 x 2500` OR3, reasoning off
- `3 x 2500` OR3, reasoning on

## Desired Output

The final comparison markdown should include:

| condition | runs | best_or3_mean | beats_best_fit_rate | first_beyond_best_fit_sample_mean | valid_candidate_rate | notes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |

And a diversity section:

| condition | unique behaviors | best-fit-like fraction | closest-to-deepmind candidate | comments |
| --- | ---: | ---: | --- | --- |

## Recommended Next Codex Prompt

```text
We are continuing the local FunSearch OR3 research baseline.

Use only:
  .venv/bin/python
  .venv/bin/pip

Do not install heavy dependencies.

Goal:
Add a controlled reasoning-vs-no-reasoning experiment to test whether enabling reasoning in the OpenAI-compatible backend improves beyond-Best-Fit discovery, sample efficiency, or diversity on OR3.

Tasks:

1. Add `FUNSEARCH_REASONING_MODE=off|on`.
   - default off
   - thread it through the OpenAI-compatible backend
   - preserve current behavior when unset

2. Strengthen candidate cleanup.
   - strip reasoning tags and non-code preambles
   - ensure the evaluator only sees the cleaned candidate body

3. Log reasoning mode in run metadata and sample records.

4. Update `probe_llm_backend.py`.
   - allow probing with reasoning on/off
   - print raw output and cleaned candidate preview

5. Update `run_hard_replicates.py`.
   - add `--reasoning-mode`
   - pass it into batch runs

6. Document and run:
   - a formatting probe
   - a `3 x 500` OR3 A/B batch

Acceptance criteria:
- default baseline behavior remains unchanged
- reasoning-mode runs complete without parser regressions
- the batch runner can compare reasoning on/off cleanly
- no broad refactor of the FunSearch core
```

## Short Recommendation

Yes, this is worth doing.

It is especially valuable now because the project already has a real beyond-Best-Fit signal. That means the experiment can ask a sharper question:

> Does reasoning make the rare beyond-Best-Fit event happen earlier, more often, or with greater diversity?

That is a strong first-year research question.
