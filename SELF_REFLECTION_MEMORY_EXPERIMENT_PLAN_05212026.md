# Self-Reflection and Memory-Augmented FunSearch Experiment Plan

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Goal

Design a controlled experiment to test:

> If the model reflects on proposed programs and accumulates distilled "reasoning-bank" strategy hints over time, does memory augmentation increase candidate diversity and improve the chance of discovering better-than-Best-Fit OR3 heuristics?

This should be treated as a research experiment, not a product feature.

## Motivation

Current evidence in this repo shows:

- the local pipeline reliably rediscovers Best Fit
- the current OR3 setup plateaued at `best_fit`
- repeated OR3 runs did not exceed `-212.0`

That suggests the current search loop may be missing one or both of:

- strategic exploration pressure
- durable memory of useful failed and partial directions

The proposed intervention is to let the model:

1. reflect on what a candidate was trying to do
2. compress useful ideas into a short reusable memory
3. feed that memory back into future prompts

The main hypothesis is that this will increase behavioral diversity and improve the odds of finding beyond-Best-Fit solutions.

## Core Hypotheses

### H1. Reflection improves search direction

If the model sees a candidate and its outcome, it may be able to identify:

- what heuristic family it belongs to
- whether it is basically Best Fit again
- whether it attempted a useful new idea
- what mutation direction should be explored next

### H2. Distilled memory improves exploration efficiency

If those reflections are compressed into short, persistent "strategy notes", later prompts may avoid rediscovering the same trivial Best-Fit family and instead try structurally different ideas.

### H3. Memory should improve diversity before it improves top score

The first measurable gain may not be immediate score improvement.

Instead, the earliest signal may be:

- more unique behavioral clusters
- more candidates farther from Best Fit on OR3 probe states
- more candidates closer to the DeepMind OR3 threshold family

## Research Question

The experiment should answer three nested questions:

1. Does reflection increase diversity?
2. Does memory increase diversity beyond reflection alone?
3. Does the extra diversity translate into better-than-Best-Fit OR3 discovery?

## Experimental Conditions

Use a ladder of conditions from weakest to strongest.

### C0. Baseline

Current working OR3 setup:

- no reflection
- no memory
- current prompt and seed

Purpose:

- establish baseline rates for Best-Fit rediscovery and OR3 plateauing

### C1. Reflection only

After each generated candidate is evaluated:

- ask the model for a short reflection
- do not store or reuse the reflection

Purpose:

- test whether self-critique alone changes immediate local search behavior

### C2. Reflection + ephemeral memory

After each evaluation:

- generate a short reflection
- compress it into 1-3 strategy bullets
- include only the most recent few strategy bullets in future prompts

Purpose:

- test whether short-horizon memory improves exploration

### C3. Reflection + persistent reasoning bank

Maintain a memory bank across the run containing:

- promising heuristic families
- anti-patterns to avoid
- threshold ideas
- nonlinear scoring ideas
- observations about exact-fit behavior

Future prompts receive:

- a short selected subset of these memory entries

Purpose:

- test whether persistent reusable search memory improves discovery

### C4. Reflection + memory + diversity-aware memory selection

Same as C3, but memory entries are selected to maximize novelty, not just recency.

Purpose:

- test whether memory should be curated for diversity rather than only usefulness

## Minimal Memory Representation

Do not add chain-of-thought logging or long freeform essays.

Use a compact structured memory entry instead:

```json
{
  "sample_order": 123,
  "score": -212.4,
  "family_guess": "best_fit_like",
  "novelty_guess": "low",
  "insight": "This candidate is still minimizing residual capacity directly.",
  "next_strategy": "Try piecewise residual thresholds rather than a smooth monotonic transform.",
  "keep": true
}
```

Keep entries short and operational.

## Memory Content Types

Allow only a few categories of memory:

- `anti_pattern`
  Example: "Monotonic transforms of residual capacity keep reproducing Best Fit."
- `promising_direction`
  Example: "Piecewise thresholds around small residuals may separate from Best Fit."
- `evaluation_observation`
  Example: "Exact-fit incentives help but do not by themselves beat Best Fit on OR3."
- `structural_hint`
  Example: "Try non-monotonic bucket scores over `remaining = bins - item`."

This keeps the memory bank interpretable and analyzable.

## Proposed Prompt Structure

For memory-augmented conditions, add a short section to the prompt:

```text
Recent useful search memory:
- Smooth transforms of remaining capacity keep reproducing Best Fit-like behavior.
- Explore piecewise threshold rules over remaining = bins - item.
- Consider non-monotonic scores for small residual buckets.

Write an improved version that explores a meaningfully different strategy.
```

The memory should be short enough that it does not drown the code context.

## Metrics

### Primary outcome

- fraction of runs that beat `best_fit` on OR3

### Secondary outcomes

- best OR3 score found
- first sample order that matches Best Fit
- first sample order that beats Best Fit
- fraction of candidates behaviorally identical to Best Fit
- number of unique behavioral clusters
- average distance to DeepMind OR3 threshold heuristic
- number of candidates in non-Best-Fit-like families

### Memory-specific process metrics

- number of memory entries generated
- number of memory entries reused in later prompts
- fraction of reused entries associated with better-than-baseline candidates
- category distribution of retained memory

## Expected Failure Modes

### Failure mode 1: reflection collapses into generic advice

Examples:

- "be more efficient"
- "optimize the heuristic"

Mitigation:

- require concrete next-step language
- keep memory schema structured

### Failure mode 2: memory amplifies local basin collapse

If early memory says "Best Fit works well", later prompts may over-commit to Best-Fit-like variants.

Mitigation:

- include novelty-aware selection
- explicitly retain anti-pattern memory

### Failure mode 3: prompt bloat

Too much memory may reduce code quality and make parsing worse.

Mitigation:

- hard cap memory tokens
- keep only top `k` entries

### Failure mode 4: reflection cost dominates runtime

Memory/reflect calls may add substantial latency.

Mitigation:

- start with small sample budgets
- optionally reflect only on:
  - new best candidates
  - behaviorally novel candidates
  - failed but novel candidates

## Recommended Experimental Matrix

Start small and diagnostic.

### Phase 1: Feasibility

Task:

- OR3 only
- `3` runs per condition
- `500` samples per run

Conditions:

- C0 baseline
- C1 reflection only
- C2 reflection + ephemeral memory
- C3 reflection + reasoning bank

Purpose:

- detect whether memory changes diversity at all

### Phase 2: Stronger test

If Phase 1 shows any increase in diversity:

- `3` runs per selected condition
- `2500` samples per run

Purpose:

- test whether diversity gains convert into beyond-Best-Fit discovery

## Interpretation Rules

### If diversity rises but best score does not

Interpretation:

- memory helps exploration
- selection/evaluator may still block improvement

### If diversity and best score both rise

Interpretation:

- memory augmentation is a real lever for discovery

### If neither changes

Interpretation:

- the current model may not benefit from reflection memory in this task
- or the memory format is too weak

### If score improves without diversity increase

Interpretation:

- memory may be helping local hill-climbing more than novelty
- useful, but weaker scientific story

## Minimal Code Changes Needed

The plan should be implemented with small additions.

### 1. Add optional reflection pass

Likely file:

- [funsearch_bin_packing_local_llm.py](/Users/mendeza/Documents/2026_research_projects/funsearch/funsearch_bin_packing_local_llm.py)

Add env var:

- `FUNSEARCH_REFLECTION_MODE=off|reflect`

Behavior:

- after candidate evaluation, optionally call the LLM with:
  - candidate body
  - score
  - a short instruction to explain strategy and suggest next direction

### 2. Add memory bank module

New file:

- `implementation/reasoning_bank.py`

Responsibilities:

- store compact memory entries
- rank entries
- select entries for next prompts
- serialize to run dir

### 3. Add prompt augmentation hook

Likely file:

- [implementation/programs_database.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/programs_database.py)

Behavior:

- if memory augmentation is enabled, insert a short memory section before the next function header

### 4. Add run-time logging for reflections and memory

Likely file:

- [implementation/profile.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/profile.py)

Persist:

- reflection text
- selected memory entries
- memory category
- whether entry was reused

### 5. Add analysis script

New file:

- `analyze_reflection_memory_run.py`

Outputs:

- `reflection_memory_report.md`

Should summarize:

- diversity metrics
- score outcomes
- memory usage patterns

## New Artifacts To Save

Per run, write:

- `reasoning_bank.jsonl`
- `reflection_log.jsonl`
- `reflection_memory_report.md`

This keeps the experiment inspectable.

## Concrete Experiment Deliverable

The first target markdown report should include:

| condition | runs | mean best score | beats best_fit rate | unique behavioral clusters | best-fit-like candidate fraction | closest distance to deepmind | notes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |

And a memory summary:

| condition | memory entries kept | entries reused | most common category | novel-family candidates linked to memory |
| --- | ---: | ---: | --- | ---: |

## Recommended Next Codex Prompt

```text
We are continuing the local FunSearch OR3 research baseline.

Use only:
  .venv/bin/python
  .venv/bin/pip

Do not install heavy dependencies.

Goal:
Add a minimal self-reflection and memory-augmented experiment to test whether reflection plus a compact reasoning bank increases candidate diversity and improves the chance of discovering better-than-Best-Fit OR3 heuristics.

Tasks:

1. Add an optional reflection path after candidate evaluation.
   - controlled by env vars
   - default off
   - reflection should produce a short structured entry:
     family_guess, novelty_guess, insight, next_strategy, keep

2. Add a small reasoning bank module.
   - save compact memory entries
   - select a short subset for later prompts
   - persist to run dir

3. Add optional prompt augmentation using selected reasoning-bank entries.
   - keep the inserted memory short
   - default behavior unchanged unless enabled

4. Add logging for reflections and reused memory entries.

5. Add a small report script to compare:
   - baseline
   - reflection only
   - reflection + ephemeral memory
   - reflection + reasoning bank

Acceptance criteria:
- Baseline behavior is unchanged when reflection/memory are disabled.
- A memory-augmented run writes reflection and memory artifacts.
- The report compares diversity and score outcomes across conditions.
- No broad refactor of the FunSearch core.
```

## Short Recommendation

Yes, this is a worthwhile experiment.

The strongest scientific value is not just whether memory improves score. It is whether memory increases behavioral diversity in a measurable way before score gains appear.

That would give you a much better story for AI-assisted scientific discovery:

> Reflection and compact reusable search memory can change the exploration dynamics of program search, not just its raw sample count.
