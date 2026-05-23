# Diversity Mapping Experiment Plan

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Goal

Build a small, concrete experiment plan to answer:

> Is the current OR3 search failing because candidate programs collapse too quickly into a narrow Best-Fit-like family?

And then:

> Can we measure that collapse, compare candidates to the known DeepMind OR3 heuristic, and identify interventions that should increase diversity and improve the chance of novel discovery?

## Why This Matters

The current result is clear:

- `5/5` OR3 runs matched `best_fit`
- `0/5` beat `best_fit`
- `0/5` reached the DeepMind OR3 heuristic

That does not yet tell us whether:

- the model keeps proposing nearly identical Best-Fit variants
- the evaluator aggressively selects only one local family
- the island/population mechanism is not preserving enough behavioral diversity
- the model occasionally proposes useful alternative families, but they die early

This plan is meant to measure that directly.

## Main Questions

### Q1. Syntactic diversity

How different are the candidate programs as code?

### Q2. Behavioral diversity

How different are the candidates in what they actually do on OR3-style states?

### Q3. Distance to known targets

How far is each candidate from:

- the weak seed
- Best Fit
- DeepMind OR3 threshold heuristic

### Q4. Search dynamics

Does the population quickly collapse into one family, or does it continue exploring multiple families?

### Q5. Diversity interventions

Which small changes are most likely to increase behavioral diversity without breaking the working baseline?

## Key Insight

For this problem, behavioral diversity matters more than surface code diversity.

Two programs can look different as Python code but behave identically:

- `-remaining`
- `1 / (remaining + eps)`
- exact-fit `+inf` variants

All of these are effectively Best Fit-like.

So the analysis should focus on:

- score signatures
- priority ordering on probe states
- fit decisions across sampled OR3 states

not just string edit distance.

## Proposed Measurements

### 1. Code-level diversity

For each sampled candidate:

- raw code length
- normalized body text
- exact duplicate rate
- near-duplicate rate
- simple n-gram or token overlap

Purpose:

- identify whether the model is literally repeating similar text

### 2. Score-level diversity

Use existing `scores_per_test` when available.

Measure:

- number of unique score signatures
- cluster size distribution over score signatures
- how often top candidates share identical OR3 score

Purpose:

- detect outcome collapse

### 3. Behavioral probe diversity

Construct a fixed probe set of OR3-style states:

- tuples of `(item, bins)`
- especially states where:
  - Best Fit and First Fit differ
  - DeepMind OR3 threshold behavior differs from Best Fit
  - exact-fit and near-fit cases appear
  - residuals fall near the DeepMind thresholds: `2, 3, 5, 7, 9, 12, 15, 18, 20, 21`

For each candidate, compute:

- priority vector on each probe state
- chosen bin index on each probe state
- residual bucket preferences

Then compare candidates by:

- decision agreement rate
- rank-correlation of priorities
- number of probes where chosen bin differs

Purpose:

- measure true search-space diversity

### 4. Distance to reference heuristics

Define reference heuristics:

- `seed_log_ratio`
- `best_fit`
- `best_fit_inverse`
- `deepmind_or3_threshold`

For each candidate, compute distances to each reference:

- code distance
- probe-decision distance
- probe-priority distance
- score distance on OR3

Purpose:

- map where the search is actually living

### 5. Temporal diversity

Track diversity over `sample_order`:

- unique behavioral clusters discovered by time
- fraction of candidates in Best-Fit-like cluster over time
- first appearance of non-Best-Fit-like candidates
- whether diverse families survive or vanish

Purpose:

- distinguish early exploration from premature collapse

## Candidate Representation for Clustering

Use three representations.

### A. Text representation

- normalized function body
- remove comments and redundant whitespace

Good for:

- duplicate counting

Weak for:

- behavioral equivalence

### B. Probe-behavior representation

For each candidate:

- concatenate chosen-bin decisions across probe states
- optionally concatenate normalized priority vectors

Good for:

- behavioral clustering

### C. OR3 score signature

- overall OR3 score
- per-instance OR3 scores if available

Good for:

- coarse clustering

Weak for:

- distinguishing different heuristics with same average score

## Minimal New Code To Add

The goal is a small analysis layer on top of existing artifacts, not a redesign.

### 1. `analyze_candidate_diversity.py`

New script.

Inputs:

- one run dir or multiple run dirs
- optional `--experiment or3`

Outputs:

- `diversity_analysis.json`
- `diversity_analysis.md`

Should compute:

- duplicate counts
- unique normalized bodies
- unique score signatures
- behavioral clusters from probe states
- distance to seed / Best Fit / DeepMind OR3

### 2. `or3_probe_states.py`

New small helper module.

Contains:

- curated probe states for OR3-style residual-capacity decisions

Should include:

- exact-fit cases
- near-fit cases
- residual values around the known DeepMind thresholds
- multi-bin states where Best Fit and threshold heuristics differ

### 3. `heuristic_reference_library.py`

New helper module.

Contains callable reference heuristics:

- `seed_log_ratio`
- `best_fit`
- `best_fit_inverse`
- `deepmind_or3_threshold`

Purpose:

- reuse in diversity analysis and future capability studies

### 4. Optional report integration

Minimal optional change:

- append a short diversity section to run `report.md`

Not required for first pass.

## Files Likely To Be Read Or Reused

- [analyze_funsearch_run.py](/Users/mendeza/Documents/2026_research_projects/funsearch/analyze_funsearch_run.py)
- [evaluate_heuristic_baselines.py](/Users/mendeza/Documents/2026_research_projects/funsearch/evaluate_heuristic_baselines.py)
- [funsearch_bin_packing_local_llm.py](/Users/mendeza/Documents/2026_research_projects/funsearch/funsearch_bin_packing_local_llm.py)
- [implementation/profile.py](/Users/mendeza/Documents/2026_research_projects/funsearch/implementation/profile.py)
- `runs/*/samples.jsonl`

## First Experiment

Start with existing OR3 run artifacts. Do not modify the search loop yet.

### Phase 1: Retrospective diversity analysis

Analyze:

- the `5` OR3 runs that all plateaued at Best Fit

Questions:

- how many distinct behavioral families existed?
- were there non-Best-Fit-like candidates at all?
- did any candidates move toward the DeepMind threshold family but not far enough?

Success criterion:

- produce a markdown report that shows whether the search is genuinely collapsing

### Phase 2: Correlate diversity with score

Questions:

- are better scores associated with lower or higher diversity?
- do all top candidates fall into one behavioral cluster?
- do failed candidates contain useful diversity that never survives selection?

Success criterion:

- identify whether the bottleneck is generation diversity or selection pressure

## Distance Metrics To Use

Use simple metrics first.

### Candidate to Best Fit

- fraction of probe states where chosen bin matches Best Fit
- mean absolute difference in priority ranks

### Candidate to DeepMind OR3

- fraction of probe states where chosen bin matches DeepMind OR3
- threshold-bucket agreement on residual probes

### Candidate to Seed

- fraction of probe states where chosen bin matches seed

### Candidate to novelty frontier

Define novelty score as:

- behavioral distance from nearest already-seen top candidate

Purpose:

- estimate whether the search keeps proposing new behavior

## Expected Findings

There are three plausible outcomes.

### Outcome A: Severe collapse into Best-Fit family

Signs:

- most successful candidates are behaviorally equivalent to Best Fit
- few or no candidates are closer to DeepMind OR3 than to Best Fit

Interpretation:

- increase diversity pressure
- improve prompt variety
- change seed or prompt structure

### Outcome B: Diverse proposals exist, but selection kills them

Signs:

- several candidates are behaviorally distinct
- some are closer to DeepMind OR3 on probes
- but they do not survive because short-term score is slightly worse

Interpretation:

- population management may need novelty preservation
- island resets may be too aggressive
- selection could be over-exploiting

### Outcome C: Model already proposes near-threshold ideas

Signs:

- candidates cluster along a path from Best Fit toward threshold rules
- some candidates partially match DeepMind OR3 thresholds

Interpretation:

- prompt and search can likely be nudged to reach beyond-Best-Fit solutions

## Diversity Interventions To Test Later

Only after measuring current diversity.

### 1. Prompt diversification

- randomize short mutation instructions
- alternate between:
  - residual-threshold hints
  - nonlinear transform hints
  - exact-fit-sensitive hints

### 2. Seed diversification

- run separate islands with different seeds:
  - `best_fit`
  - `best_fit_inverse`
  - weak seed

### 3. Novelty-aware retention

- preserve some candidates by behavioral novelty, not score only

### 4. Multi-family prompting

- include two distinct parent solutions in the prompt rather than one linear chain

### 5. Probe-guided auxiliary score

- reward deviation from Best Fit on selected probe states while maintaining OR3 score

This should be treated carefully because it changes the search objective.

## Recommended Next Implementation Step

Do this first:

> Add a retrospective diversity-analysis script over existing OR3 runs.

Reason:

- no search refactor required
- uses artifacts already on disk
- answers whether diversity collapse is real
- gives concrete guidance before changing the algorithm

## Exact Next Codex Prompt

```text
We are continuing the local FunSearch OR3 research baseline.

Use only:
  .venv/bin/python
  .venv/bin/pip

Do not install heavy dependencies.

Goal:
Add a retrospective diversity analysis for OR3 runs to measure whether the current search collapses into a narrow Best-Fit-like family and to compare candidate behavior against the known DeepMind OR3 heuristic.

Tasks:

1. Add a small helper module:
   - `heuristic_reference_library.py`
   - expose callables for:
     - seed_log_ratio
     - best_fit
     - best_fit_inverse
     - deepmind_or3_threshold

2. Add a small probe-state module:
   - `or3_probe_states.py`
   - include a fixed set of OR3-style `(item, bins)` probe states
   - include threshold-boundary residuals around:
     2, 3, 5, 7, 9, 12, 15, 18, 20, 21

3. Add:
   - `analyze_candidate_diversity.py`
   - input: one or more run dirs
   - read `samples.jsonl`
   - load candidate functions
   - compute:
     - normalized-body duplicate counts
     - unique score counts
     - probe-decision behavior vectors
     - distance to best_fit and deepmind_or3_threshold
     - simple behavioral clusters
   - write:
     - `diversity_analysis.json`
     - `diversity_analysis.md`

4. Keep the implementation simple and dependency-light.
   - standard library + numpy only
   - no sklearn
   - simple clustering is fine, e.g. exact behavior-signature grouping

5. Test on the recent OR3 runs that plateaued at Best Fit.

Acceptance criteria:
- The script runs on existing OR3 run directories.
- It produces a markdown report showing:
  - number of unique normalized candidate bodies
  - number of unique behavioral signatures
  - fraction of candidates behaviorally identical to Best Fit
  - closest candidates to DeepMind OR3
  - whether top candidates are all in one behavioral family
- No broad refactor of the FunSearch core.
```

## Desired Output Table

The diversity markdown should include something like:

| run | total candidates | unique bodies | unique behaviors | best-fit-like candidates | closest-to-deepmind candidate | note |
| --- | ---: | ---: | ---: | ---: | --- | --- |

And a cluster summary like:

| cluster id | size | mean score | matches best_fit | matches deepmind | representative sample_order |
| --- | ---: | ---: | --- | --- | ---: |

## Short Recommendation

Yes, this is worth doing.

Not because diversity analysis alone solves the search problem, but because it tells you whether the current failure mode is:

- not enough exploratory diversity
- enough diversity but poor retention
- or a deeper model-capability limit

That is the right diagnostic before changing the search algorithm.
