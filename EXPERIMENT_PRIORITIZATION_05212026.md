# Experiment Prioritization for Year 1

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Goal

Prioritize the current experiment directions using two axes:

1. likelihood of helping the system discover a better-than-Best-Fit OR3 solution
2. likelihood of generating interesting first-year PhD ideas about self-improvement in LLM-guided search

The aim is not to pick one forever. It is to decide what should come first, what should come second, and what is mostly useful later.

## Current Context

The current state of the repo now supports a more nuanced diagnosis:

- local Qwen/vLLM FunSearch reliably rediscovers Best Fit
- OR3 evaluation parity with DeepMind has been reproduced
- smaller-budget OR3 runs plateaued at `best_fit = -212.0`
- at `2500` samples, at least one OR3 run has now beaten Best Fit with score `-209.7`
- the current setup still has not matched the DeepMind OR3 heuristic `-207.45`

That means the next work should be judged by two separate questions:

- does it increase the chance of beyond-Best-Fit discovery soon?
- does it create a strong and original research story about how LLM-guided search can improve itself?

These are related, but they are not the same.

## Experiments Considered

The main candidate directions already proposed in this repo are:

- A. OR3 sample scaling and replication
- B. Privileged OR3 capability experiments
- C. Diversity mapping and behavioral-cluster analysis
- D. Self-reflection plus reasoning-bank memory augmentation
- E. Prompt/seed redesign around Best Fit and threshold-style mutations
- F. Frontier-model benchmark with Scale-style API access
- G. Budget-aware efficiency benchmarking
- H. Reasoning-enabled versus non-reasoning search

## Two-Axis Summary

Use the following shorthand:

- OR3 discovery value:
  - `High`: likely to move the system toward better-than-Best-Fit discovery
  - `Medium`: useful but indirect
  - `Low`: unlikely to beat Best Fit on its own
- Self-improvement research value:
  - `High`: strong first-year PhD idea about LLM self-improvement or autonomous search
  - `Medium`: useful supporting analysis or benchmark work
  - `Low`: mainly engineering or scale work

| direction | OR3 discovery value | self-improvement research value | priority |
| --- | --- | --- | --- |
| A. OR3 sample scaling | Medium-High | Low | medium |
| B. Privileged OR3 capability experiments | High | Medium | high |
| C. Diversity mapping | Medium | High | high |
| D. Self-reflection + reasoning bank | Medium-High | Very High | very high |
| E. Prompt/seed redesign | Very High | Medium | very high |
| F. Frontier-model benchmark | High | High | high, but later than local diagnostics |
| G. Budget-aware efficiency benchmarking | High | Medium-High | high |
| H. Reasoning-enabled vs non-reasoning search | Medium-High | High | high |

## Recommendation in Plain Terms

If your immediate goal is:

> beat Best Fit on OR3 as soon as possible

then prioritize:

1. `E` Prompt/seed redesign
2. `B` Privileged OR3 capability experiments
3. `G` Budget-aware efficiency benchmarking

If your immediate goal is:

> develop a first-year research story about how LLM search systems improve themselves

then prioritize:

1. `D` Self-reflection + reasoning bank
2. `C` Diversity mapping
3. `H` Reasoning-enabled vs non-reasoning search

If your goal is to balance both, the best sequence is:

1. `C` Diversity mapping
2. `E` Prompt/seed redesign
3. `D` Self-reflection + reasoning bank
4. `H` Reasoning-enabled vs non-reasoning search
5. `B` Privileged OR3 capability experiments
6. `G` Budget-aware efficiency benchmarking
7. `F` Frontier-model benchmark

## Per-Direction Advice

### A. OR3 sample scaling

What it answers:

- whether brute-force scaling alone moves the current setup beyond Best Fit

Strengths:

- simple
- reproducible
- low implementation risk

Weaknesses:

- poor first-year research novelty if done alone
- expensive in time

Advice:

- do some scaling because it has now produced a real beyond-Best-Fit signal
- do not make raw scaling the main contribution
- use scaling to map the transition from rediscovery to beyond-baseline discovery

Priority:

- medium

### B. Privileged OR3 capability experiments

What it answers:

- can the model express or refine the beyond-Best-Fit OR3 heuristic family when the search space is narrowed?

Strengths:

- directly addresses the key ambiguity:
  - model capability vs search-design failure
- most likely short path to beyond-Best-Fit movement
- scientifically clean and interpretable

Weaknesses:

- less elegant than fully open-ended discovery
- uses privileged information, so it is not the final story

Advice:

- still worth doing early
- but it is now less urgent as a first move because the model has already shown it can beat Best Fit at larger budget
- its main value is now diagnosis and acceleration, not proving basic capability

Priority:

- high

### C. Diversity mapping

What it answers:

- whether the search collapses behaviorally into a narrow Best-Fit family

Strengths:

- strong explanatory value
- supports multiple later interventions
- directly relevant to ideas about exploration and self-improvement

Weaknesses:

- does not by itself beat Best Fit
- mostly analysis rather than intervention

Advice:

- do this early because it tells you which intervention is worth trying next
- this is the best analysis-first direction

Priority:

- high

### D. Self-reflection plus reasoning-bank memory

What it answers:

- can the model accumulate reusable search insights and improve its own exploration process?

Strengths:

- strongest self-improvement research story
- could increase diversity and discovery together
- much more original than "try a bigger model"

Weaknesses:

- more moving parts
- risk of prompt bloat or generic reflections
- harder to interpret if you do it before measuring baseline diversity

Advice:

- this is the most interesting first-year PhD direction
- it is now more compelling because there is already a real beyond-Best-Fit event to analyze and potentially make reproducible

Priority:

- very high, but second wave rather than first move

### E. Prompt/seed redesign

What it answers:

- can a better inductive bias move the search out of the Best-Fit basin?

Strengths:

- likely useful for OR3
- small implementation cost
- easy to combine with privileged capability tests

Weaknesses:

- can become ad hoc if not grounded in analysis
- less novel as a research contribution by itself

Advice:

- move this up
- a stronger seed and better mutation prompt now look like the highest-leverage way to convert rare improvement into a more reliable regime

Priority:

- very high

### F. Frontier-model benchmark

What it answers:

- does scale change the regime from rediscovery to beyond-baseline discovery?

Strengths:

- potentially high-impact result
- very useful collaboration opportunity
- can reveal whether the main bottleneck is model quality

Weaknesses:

- expensive
- easier to turn into a "bigger model wins" story than a self-improvement story
- if run too early, it can obscure what the local system taught you

Advice:

- absolutely worth doing
- but after the local diagnostics are good enough that frontier runs will be interpretable

Priority:

- high, but not first

### G. Budget-aware efficiency benchmarking

What it answers:

- how much search budget is required to transition from Best-Fit rediscovery to beyond-Best-Fit discovery

Strengths:

- now scientifically meaningful because a larger-budget run has already crossed the threshold
- lets you study sample efficiency directly
- bridges algorithm-discovery and self-improvement questions

Weaknesses:

- can drift into brute-force benchmarking if not tied to mechanism

Advice:

- treat this as a new explicit experiment rather than an incidental side effect of longer runs
- compare fixed conditions at `50`, `500`, `2500`, and later larger budgets

Priority:

- high

### H. Reasoning-enabled versus non-reasoning search

What it answers:

- whether explicit model reasoning improves search quality, diversity, or sample efficiency under the same benchmark and model

Strengths:

- clean A/B experiment
- directly relevant to self-improvement in LLM-guided search
- can be studied without changing the task or evaluator

Weaknesses:

- vulnerable to parser contamination if reasoning leaks into the generated code
- can produce null results if the backend does not meaningfully alter generation behavior

Advice:

- run this after candidate cleanup and logging are robust
- start with `3 x 500` OR3 per condition
- then move to `3 x 2500` if formatting is stable

Priority:

- high

## New Ideas Enabled by the OR3 Breakthrough

The `-209.7` OR3 result opens a few new directions that were less compelling when the system was still fully stuck at Best Fit.

### H. Transition-point analysis

Question:

- at what sample budget does the system reliably transition from Best-Fit rediscovery to beyond-Best-Fit discovery?

Why it is new:

- this question only became meaningful once a larger-budget run actually crossed the threshold

Research value:

- turns scaling from a brute-force tactic into an object of study

### I. Trajectory distillation

Question:

- can we extract the useful search trajectory from successful long runs and distill it into a shorter prompt, memory, or curriculum that reproduces the same improvement faster?

Why it is new:

- now there is at least one successful OR3 trajectory to distill

Research value:

- directly tied to self-improvement and sample efficiency

### J. Cross-run memory transfer

Question:

- can strategy memories discovered in one OR3 run improve the next run from the beginning?

Why it is new:

- once rare breakthroughs exist, they can become training signal for future search

Research value:

- stronger self-improvement story than within-run memory alone

### K. Rare-event modeling

Question:

- are beyond-Best-Fit discoveries rare isolated events, or the visible tail of a learnable search process?

Why it is new:

- the current result suggests beyond-Best-Fit discovery may be sparse but real

Research value:

- important for framing the project as discovery science rather than one-off optimization

### L. Reasoning-efficiency curves

Question:

- does explicit reasoning shift the sample-efficiency curve, or only the final achievable score?

Why it is new:

- now the project has a meaningful beyond-Best-Fit threshold and enough infrastructure to compare search curves directly

Research value:

- connects reasoning, search efficiency, and scientific discovery in one experiment

## Best Priority Order

For a first-year PhD student, the best priority order is:

### Tier 1: Immediate

1. Diversity mapping
2. Prompt/seed redesign

Why:

- these tell you why the current setup fails
- they are cheap enough to iterate on
- they create the right foundation for later interventions

### Tier 2: Main research direction

3. Self-reflection + reasoning-bank memory
4. Reasoning-enabled versus non-reasoning search
5. Privileged OR3 capability experiments

Why:

- this is where you can make a novel contribution about self-improving LLM-guided search
- it is much stronger if it is motivated by measured failure modes

### Tier 3: Scaling/comparison

6. Budget-aware efficiency benchmarking
7. Frontier-model benchmark
8. Larger brute-force sample scaling

Why:

- this is valuable once you know what mechanism you are testing
- it is more compelling to compare models after the benchmark and diagnostics are already sharp

## Strongest First-Year Research Story

If you want the best combined story across both axes, the most promising narrative is:

> LLM-guided search for algorithm discovery tends to collapse into strong known heuristic families. Measuring behavioral diversity reveals that this collapse is a major bottleneck. Reflection and compact memory can be used to preserve and amplify more diverse search directions, increasing the chance of discovering novel, beyond-baseline heuristics.

That story is better than:

- "we sampled more"
- "we tried a bigger model"
- "we changed the prompt a bit"

because it says something principled about self-improving search systems.

## Practical Recommendation

If you need one concrete next move:

### Do next

Implement the retrospective diversity-analysis script first.

Why:

- it is the cheapest high-value step
- it directly informs whether self-reflection/memory should target:
  - generation diversity
  - retention diversity
  - search-basin escape

### Do after that

Implement prompt/seed redesign and privileged OR3 capability experiments next.

Why:

- this tells you whether the model can reach the right heuristic family at all

### Then do

Implement self-reflection plus a compact reasoning bank and the reasoning-mode A/B after that.

Why:

- that is the strongest self-improvement direction once you know what failure mode you are trying to fix

## Final Advice

If your top priority is axis 1 alone, meaning:

> beat Best Fit as fast as possible

then start with:

- prompt/seed redesign
- privileged capability experiments
- budget-aware efficiency benchmarking

If your top priority is axis 2 alone, meaning:

> develop new ideas about self-improvement in LLMs

then start with:

- diversity mapping
- reflection plus memory
- reasoning-enabled versus non-reasoning search

If you want the best overall first-year plan, do this:

1. measure diversity collapse
2. improve the seed/prompt regime
3. test reasoning-enabled versus non-reasoning search
4. test privileged capability
5. add reflection and memory to target the diagnosed bottleneck
6. use budget-aware scaling and then frontier models to see whether scale amplifies the same mechanism

That sequence is the best balance between near-term OR3 progress and a publishable first-year research idea.
