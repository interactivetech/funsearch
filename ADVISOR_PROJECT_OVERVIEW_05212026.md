# Project Overview for Advisor

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## One-Sentence Summary

This project builds a reproducible local baseline for studying whether large language models can discover improved algorithmic behavior through program search, using online bin packing as the first test case.

## Why This Project Exists

There is a growing idea in AI for scientific discovery that language models might be useful not only for writing code, but for proposing new candidate programs that can be tested automatically in a search loop.

The high-level question is:

> Can an LLM propose program variants that, when evaluated and selected automatically, lead to algorithmic improvements rather than only restating known heuristics?

This project is an attempt to build a small, reproducible version of that idea locally, so it can be studied systematically rather than only through large proprietary infrastructure.

## What FunSearch Is, in Plain Terms

FunSearch is a search procedure that combines:

- a language model that proposes candidate program edits
- an evaluator that runs those programs on a task
- a selection mechanism that keeps better-performing candidates
- repeated iterations of "propose, evaluate, keep, mutate"

The important point is that the LLM is not being asked to solve the whole problem in one shot. Instead, it is used inside a loop:

1. start with an initial program
2. ask the model to write an improved version
3. run the proposed program automatically
4. score it on a benchmark
5. keep stronger programs and use them to generate future prompts

This is closer to evolutionary search than to ordinary prompting.

## Problem Setting: Online Bin Packing

The first benchmark in this project is online one-dimensional bin packing.

### Plain-language version

Imagine items arriving one at a time, each with a size. Each bin has a fixed capacity. When an item arrives, the algorithm must immediately decide which currently open bin to place it into. The goal is to use as few bins as possible overall.

### Why this is useful

It is a simple algorithmic setting with:

- a clear numeric objective
- fast evaluation
- known classical heuristics
- a published FunSearch result from Google DeepMind for comparison

### How the learned program is used

The searched program is a scoring function:

```python
def priority(item: float, bins: np.ndarray) -> np.ndarray:
    ...
```

For the current arriving item and the current valid bins, it returns a priority score for each bin. The algorithm then places the item into the bin with highest priority.

### Score

The score is:

```text
negative average number of bins used
```

So higher is better:

- `-5.25` is better than `-6.25`
- fewer bins means a better score

## Classical Heuristics

The main reference heuristic is Best Fit.

### Best Fit

Best Fit places the item into the valid bin that leaves the smallest remaining free space.

This is a strong classical baseline and is important because:

- it is easy for the LLM search to rediscover
- it is strong enough that beating it is nontrivial
- the published DeepMind bin-packing result improved beyond it on some datasets

Other baselines in this repo include:

- First Fit
- Worst Fit
- Random Fit
- the original weak seed heuristic

## What Has Been Built in This Repo

This repo now has a fully working local baseline with:

- a deterministic dummy backend for smoke tests
- a local vLLM/OpenAI-compatible backend
- structured run artifacts
- saved best programs
- post-run analysis scripts
- validation and heuristic-baseline tools
- repeated-run batch tooling
- OR3 evaluation parity with the published DeepMind notebook

Everything runs from the repo-local Python 3.12 virtual environment.

## Current Main Results

### 1. Synthetic hard benchmark: reliable Best-Fit rediscovery

On a custom synthetic benchmark designed so that Best Fit and First Fit differ:

- `10/10` independent runs rediscovered Best-Fit-level behavior
- Best validation score: `-6.375`
- This exactly matched Best Fit on that benchmark
- Mean first Best-Fit-level discovery: sample `4.3`

Interpretation:

The local system reliably rediscovers a strong known heuristic. This is a meaningful baseline result, but it is rediscovery rather than novel discovery.

### 2. OR3 benchmark: parity with the published evaluation

The Google DeepMind bin-packing notebook reports:

- OR3 Best Fit: `212.0` average bins
- DeepMind discovered OR3 heuristic: `207.45` average bins

This repo now reproduces those OR3 baseline numbers locally in script form.

That matters because it means the local evaluator is aligned with the published benchmark.

### 3. OR3 search result: small-budget plateau, larger-budget breakthrough

At smaller OR3 sample budgets, the local search appeared to plateau at Best Fit:

- in an earlier `5`-run OR3 batch, `5/5` runs matched Best Fit
- `0/5` beat Best Fit

At a larger budget of `2500` samples per run, the picture changed.

In the second completed `2500`-sample OR3 replicate:

- seed OR3 score: `-500.0`
- Best Fit OR3 score: `-212.0`
- best discovered OR3 score: `-209.7`
- published DeepMind OR3 heuristic: `-207.45`

Additional details:

- first sample better than Best Fit appeared at sample `378`
- final best score `-209.7` appeared at sample `2400`
- successful candidates: `2476/2500`

Interpretation:

This is the first evidence in this repo that the local system can move beyond Best Fit on OR3, at least at larger search budgets. It still does not match the published DeepMind OR3 heuristic, but the scientific question has changed from "can it beat Best Fit at all?" to "how can we make beyond-Best-Fit discovery more reliable, more sample-efficient, and more interpretable?"

## What This Means Scientifically

The current baseline now supports a stronger claim:

> A local LLM-guided FunSearch-style system can reliably rediscover strong known heuristic behavior for online bin packing, and on OR3 it can exceed Best Fit at larger search budgets, although it has not yet matched the published DeepMind heuristic.

This is already useful because it separates two stages:

- stage 1: can the system rediscover a strong classical heuristic?
- stage 2: can it discover something genuinely better?

Stage 1 has been demonstrated.
Stage 2 now has positive evidence, but it is not yet reliable or understood.

## Why This Is a Good First-Year PhD Baseline

This is a good first-year baseline because:

- the full loop works locally and reproducibly
- the benchmark has clear measurable outcomes
- the current results are strong enough to be meaningful
- the failure mode is scientifically interesting

The interesting part is no longer just failure. The more interesting pattern is:

- at small budgets, the search repeatedly rediscovers the same strong heuristic family
- at larger budgets, it can move past that family
- it is still unclear whether that improvement comes from genuine diversity, better exploitation, or rare favorable search trajectories

That creates a useful opening for research on exploration, diversity, memory, and self-improvement in LLM-guided search.

## Main Research Directions Now Under Consideration

### Direction A: Privileged capability experiments

Question:

If the search space is narrowed using privileged information from the known OR3 discovered heuristic, can the model produce or refine a better-than-Best-Fit solution?

Purpose:

- separate "model cannot express the right family" from
- "current open-ended search setup cannot reach it"

### Direction B: Diversity analysis

Question:

Are the candidate programs collapsing behaviorally into a narrow Best-Fit-like family?

Purpose:

- measure whether the search is truly exploring
- compare candidate behavior to Best Fit and the published OR3 heuristic
- identify whether lack of diversity is the bottleneck

### Direction C: Self-reflection and memory

Question:

If the model reflects on proposed programs and stores short reusable strategy notes, does that increase diversity and improve the chance of discovering beyond-Best-Fit solutions?

Purpose:

- study an explicit self-improvement mechanism inside the search loop
- move from brute-force search toward more strategic search

### Direction D: Prompt and seed redesign

Question:

Would a stronger seed, such as Best Fit, and better mutation prompts help the search escape the current plateau?

Purpose:

- reduce time spent rediscovering Best Fit
- encourage exploration of threshold-style or non-monotonic heuristics

### Direction E: Frontier-model comparison

Question:

If the same search loop is run with frontier-scale API models, does performance move from rediscovery to beyond-Best-Fit discovery?

Purpose:

- test whether the main bottleneck is model quality or search design
- create a reusable benchmark for discovery scaling

### Direction F: Reasoning versus no-reasoning search

Question:

If the same model is run with explicit reasoning enabled before code generation, does that improve sample efficiency, diversity, or beyond-Best-Fit discovery rate?

Purpose:

- test whether deliberate reasoning changes search behavior
- compare reasoning-enabled search against the same pipeline without reasoning
- evaluate whether reasoning is a useful self-improvement mechanism in LLM-guided program search

## My Current Prioritization

If the goal is to make near-term progress on improving beyond the current OR3 result:

1. prompt/seed redesign
2. privileged OR3 capability experiments
3. self-reflection plus memory

If the goal is to develop a stronger first-year idea about LLM self-improvement:

1. diversity analysis
2. self-reflection plus memory
3. reasoning versus no-reasoning search

If the goal is to balance both:

1. diversity analysis
2. prompt/seed redesign
3. self-reflection plus memory
4. reasoning versus no-reasoning search
5. privileged capability experiments
6. frontier-model comparison

## What I Would Like Advice On

I would especially value advice on the following choices.

### 1. Near-term emphasis

Should the project prioritize:

- a stronger algorithm-discovery result on OR3 as soon as possible

or:

- a more original first-year contribution about self-improving LLM-guided search?

### 2. Use of privileged information

Is it worthwhile to explicitly use the known published OR3 heuristic as a capability probe, even though it is not a fully open-ended discovery setting?

My view:

- yes, because it helps separate model capability from search-design failure

### 3. Priority of self-reflection and memory

Does the self-reflection/reasoning-bank direction look like a strong early research contribution, or is it too early before more baseline diagnostics are complete?

### 4. Priority of explicit reasoning

Should we test reasoning-enabled versus non-reasoning search early, as a clean A/B on the same model and benchmark, or only after more prompt/seed work?

### 5. Use of frontier models

There may be an opportunity to access frontier API models through a collaboration setting.

Would it make sense to:

- first sharpen the local diagnostics and mechanisms
- then use frontier models to test scaling cleanly

or would it be better to use frontier access earlier?

## Suggested Discussion Framing

A possible way to frame this project going forward is:

> We have established a local, reproducible rediscovery baseline and now have first evidence that the system can move beyond Best Fit on OR3 at larger search budgets. The next step is to understand how to make that improvement more reliable, more sample-efficient, and more interpretable. That creates an opportunity to study diversity, memory, and self-improvement in LLM-guided program search.

## Reproducibility Note

The repo includes:

- run logging
- saved best programs
- validation scripts
- heuristic baseline scripts
- aggregate run summaries
- OR3 evaluation parity with the DeepMind notebook

So future experiments can be run and compared under a common infrastructure.

## Short Closing Summary

At the moment, the project has crossed the threshold from "toy implementation" to "usable research baseline with first beyond-baseline evidence."

The core open problem is no longer:

> Can the system do anything nontrivial?

It now looks more like:

> Under what conditions does the system move from reliable rediscovery into reliable beyond-baseline discovery, and what interventions help it do so more efficiently and more systematically?

That is the main scientific opportunity I see for the next stage.
