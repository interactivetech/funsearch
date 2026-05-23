# Privileged OR3 Capability Experiment Plan

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Goal

Use the privileged knowledge that the DeepMind OR3 heuristic is known to answer a narrower question:

> Does the current local Qwen/vLLM model have the capability to produce a better-than-Best-Fit OR3 heuristic at all, if we make the search space easier and more structured?

This is a better next question than:

> Can the current open-ended FunSearch loop discover the OR3 heuristic from scratch?

The current evidence already says the open-ended setup reliably rediscovers Best Fit and then stalls there.

## Why This Experiment Matters

The current negative result is ambiguous.

`5/5` OR3 runs matched Best Fit and `0/5` beat it. That could mean any of these:

- the model cannot represent the OR3 threshold-style heuristic well
- the model can represent it, but the seed is too weak
- the prompt is too open-ended
- the search distribution stays trapped in the Best Fit basin
- the evaluator/search budget is too small for this hypothesis class

Privileged-information experiments can separate those.

## Core Idea

Build a ladder of experiments from easiest to hardest.

If the model fails even on the easy, privileged tasks, then model capability is the bottleneck.

If it succeeds on the easy tasks but fails in open-ended FunSearch, then search design is the bottleneck.

## Proposed Capability Ladder

### Level 0: Exact implementation reproduction

Question:

Can the model produce the known DeepMind OR3 threshold heuristic when explicitly asked for that style of rule?

Prompt shape:

- tell the model it is optimizing OR3
- ask for a piecewise function of `remaining = bins - item`
- require only Python function body output

Success criterion:

- generated candidate evaluates to about `-207.45` on OR3

Interpretation:

- if this fails repeatedly, the model may not reliably express the known solution family even with strong guidance

### Level 1: Structure-only hint

Question:

Can the model find a beyond-Best-Fit OR3 heuristic if we reveal the right functional form but not the exact constants?

Prompt shape:

- say that good heuristics may use piecewise thresholds on residual capacity
- do not provide the exact threshold values or exact return values

Success criterion:

- candidate beats `-212.0` on OR3

Interpretation:

- if this works, the model has the right inductive bias once the search space is narrowed
- if this fails, the constants or the exact shape may be hard

### Level 2: Fill-in-the-blanks parameter recovery

Question:

Can the model recover constants when the program structure is already given?

Prompt shape:

- provide a skeleton like:

```python
def priority(item, bins):
    remaining = bins - item
    def s(r):
        if r <= A: return P0
        elif r <= B: return P1
        ...
        else: return Pn
    return np.array([s(r) for r in remaining])
```

- ask the model to fill the constants only

Success criterion:

- generated candidate beats Best Fit
- stronger criterion: reaches or approximates `-207.45`

Interpretation:

- if this works, the model can tune a known-good hypothesis class
- if this fails, even parameter recovery is unstable

### Level 3: Best-Fit-local mutation search

Question:

Starting from explicit Best Fit, can the model discover an improvement if mutations are constrained to "small deviations from residual-capacity scoring"?

Prompt shape:

- seed with Best Fit instead of the current log-ratio heuristic
- prompt for a small modification to `remaining = bins - item`
- suggest thresholding, bucketization, or nonlinear remapping

Success criterion:

- any candidate beats `-212.0`

Interpretation:

- if this works, the current failure is mostly due to weak seed + weak prompt

### Level 4: Current open-ended FunSearch baseline

Question:

Can the existing open-ended setup discover the improvement without privileged structure?

Current answer:

- not yet

## Recommended First Capability Experiment

The highest-value first privileged experiment is:

### OR3 structure-only prompt with Best Fit seed

Reason:

- exact reproduction is too easy and mostly tests output formatting
- fill-in-the-blanks is useful later, but it presupposes the right template
- structure-only prompting directly tests whether the model can move beyond Best Fit once given the right hypothesis class

Target claim:

> The model can or cannot discover a beyond-Best-Fit OR3 heuristic when restricted to residual-capacity threshold-style mutations around Best Fit.

That is a meaningful first-year result even if fully open-ended search still fails.

## Minimal Code Changes Needed

The goal is to make this possible with small, testable changes, not a redesign.

### 1. Configurable seed heuristic

Current issue:

- the `specification` in [funsearch_bin_packing_local_llm.py](/Users/mendeza/Documents/2026_research_projects/funsearch/funsearch_bin_packing_local_llm.py:270) hardcodes the weak log-ratio seed

Change:

- add an env var such as `FUNSEARCH_SEED_HEURISTIC`
- supported values:
  - `log_ratio`
  - `best_fit`
  - `deepmind_or3_threshold`

Minimal implementation:

- replace the fixed inline `priority(...)` body with a generated body selected at startup

Why:

- this lets us test whether starting from Best Fit changes the search basin

### 2. Configurable prompt mode

Current issue:

- prompt generation in [implementation/programs_database.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/programs_database.py:267) only says "Improved version of `priority_vN`"

Change:

- add an optional prompt suffix or docstring mode controlled by env var, for example `FUNSEARCH_PROMPT_MODE`
- suggested modes:
  - `default`
  - `or3_threshold_hint`
  - `or3_fill_constants`
  - `or3_exact_reproduce`

Minimal implementation:

- in `_generate_prompt`, alter the docstring of the to-be-generated function or append a short extra instruction into the prompt text

Example hint text:

- `Improve residual-capacity scoring. Consider piecewise threshold rules over remaining = bins - item.`

Why:

- this is the smallest place to inject privileged structure without rewriting the search engine

### 3. Capability-run script

Add:

- `run_or3_capability_experiment.py`

Purpose:

- run a small matrix of privileged conditions
- keep commands reproducible
- save outputs in separate run dirs

Suggested conditions:

- seed `best_fit`, prompt `default`
- seed `best_fit`, prompt `or3_threshold_hint`
- seed `best_fit`, prompt `or3_fill_constants`
- seed `deepmind_or3_threshold`, prompt `default` as a sanity check

Why:

- this avoids manual command mistakes
- it keeps the capability study distinct from the main baseline runner

### 4. Optional direct probe script

Add:

- `probe_or3_capability.py`

Purpose:

- single-shot probe of the model outside the full evolutionary loop
- asks for one candidate under each privileged prompt
- evaluates each candidate immediately on OR3

Why:

- this answers the narrowest possible question first:
  - can the model emit a beyond-Best-Fit candidate at all under guidance?

This can reuse:

- existing OpenAI-compatible backend in [implementation/llm_backend.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/llm_backend.py)
- existing candidate cleanup
- existing OR3 evaluator logic from [evaluate_heuristic_baselines.py](/Users/mendeza/Documents/2026_research_projects/funsearch/evaluate_heuristic_baselines.py)

### 5. Report script for capability conditions

Add:

- `summarize_or3_capability_results.py`

Purpose:

- aggregate conditions into a markdown table

Suggested output columns:

| condition | seed | prompt mode | samples | best score | beats best_fit | reaches deepmind | notes |
| --- | --- | --- | ---: | ---: | --- | --- | --- |

Why:

- this makes the privileged experiment publishable as a capability study rather than a pile of logs

## Files To Change

Likely small edits:

- [funsearch_bin_packing_local_llm.py](/Users/mendeza/Documents/2026_research_projects/funsearch/funsearch_bin_packing_local_llm.py)
- [implementation/programs_database.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/programs_database.py)
- [README_BASELINE.md](/Users/mendeza/Documents/2026_research_projects/funsearch/README_BASELINE.md)

Likely new files:

- `run_or3_capability_experiment.py`
- `probe_or3_capability.py`
- `summarize_or3_capability_results.py`

## Concrete Experimental Matrix

Start with this small matrix:

| condition id | seed heuristic | prompt mode | sample budget | purpose |
| --- | --- | --- | ---: | --- |
| C0 | `best_fit` | `default` | `200` | check whether seed alone changes anything |
| C1 | `best_fit` | `or3_threshold_hint` | `200` | structure-only privileged hint |
| C2 | `best_fit` | `or3_fill_constants` | `200` | parameter recovery in known-good family |
| C3 | `best_fit` | direct probe only | `20` single-shot prompts | can the model emit one beyond-Best-Fit candidate under strong guidance |

Do not start with huge sample counts. The point is to test capability, not brute force.

## Decision Rules

### If C0 fails and C1 succeeds

Interpretation:

- Best Fit seed matters
- prompt structure matters
- current open-ended regime is mostly a search-design problem

### If C1 fails and C2 succeeds

Interpretation:

- the model can tune a known-good hypothesis family
- but it struggles to invent the family from a structural hint alone

### If C2 fails but exact reproduction succeeds

Interpretation:

- the model can copy the idea but not recover the constants robustly
- constant search may need a separate outer loop or low-dimensional tuner

### If all privileged conditions fail

Interpretation:

- the current model/setup may simply not have enough capability for this OR3 heuristic family
- scaling samples in the current setup is unlikely to be the main solution

## What This Would Let You Claim

If the privileged experiment works, you could make a stronger and more nuanced claim:

> The local model can express and improve within the OR3 beyond-Best-Fit heuristic family when the search space is narrowed appropriately, but the current open-ended FunSearch prompt/seed regime is not sufficient to reach that family reliably.

That is a better first-year scientific result than simply saying:

> We tried more samples and still got Best Fit.

## Recommended Next Codex Prompt

Use this next, not a broad refactor:

```text
We are continuing the local FunSearch OR3 research baseline.

Use only:
  .venv/bin/python
  .venv/bin/pip

Do not install heavy dependencies.

Goal:
Add a minimal privileged-information capability experiment to test whether the current local Qwen/vLLM setup can discover or express a better-than-Best-Fit OR3 heuristic when given a stronger seed and a narrower prompt.

Tasks:

1. Add configurable seed heuristic selection to funsearch_bin_packing_local_llm.py.
   - Support FUNSEARCH_SEED_HEURISTIC=log_ratio|best_fit|deepmind_or3_threshold
   - Default remains the current seed unless explicitly changed.

2. Add configurable prompt modes with minimal edits.
   - Support FUNSEARCH_PROMPT_MODE=default|or3_threshold_hint|or3_fill_constants
   - Implement this by changing the generated prompt/docstring text in implementation/programs_database.py.
   - Keep default behavior unchanged unless the env var is set.

3. Add a small direct capability probe script:
   - probe_or3_capability.py
   - It should:
     - call the same OpenAI-compatible backend
     - request one candidate body for OR3 under the selected seed/prompt mode
     - evaluate the candidate on OR3
     - print candidate score, whether it beats Best Fit, and whether it reaches the DeepMind OR3 baseline

4. Add a small experiment runner:
   - run_or3_capability_experiment.py
   - It should run a small matrix of conditions and save a markdown summary.

Required first conditions:
  C0: seed=best_fit, prompt=default
  C1: seed=best_fit, prompt=or3_threshold_hint
  C2: seed=best_fit, prompt=or3_fill_constants

Acceptance criteria:
- Default baseline behavior remains unchanged when new env vars are unset.
- The new probe script can run one OR3 capability test end to end.
- The new runner writes a markdown table comparing conditions.
- No broad refactor of the FunSearch core.
```

## Short Recommendation

Yes, this is a good idea.

Not because it proves the paper can be reproduced, but because it answers a more basic question first:

> Is the current model failing because it lacks the capability to express the right heuristic family, or because the current open-ended search setup is too weak?

That is the right next diagnostic experiment.
