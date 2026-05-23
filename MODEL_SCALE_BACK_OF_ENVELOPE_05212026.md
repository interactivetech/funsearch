# Model Scale Back-of-the-Envelope Note

Date: 2026-05-21

Repository: `/Users/mendeza/Documents/2026_research_projects/funsearch`

## Bottom Line

Your back-of-the-envelope argument is directionally reasonable, but I would not present the probability table as if it were even weakly calibrated.

The strongest defensible parts are:

- the paper does not disclose a per-bin-packing sample count
- the paper appears to have operated at much larger overall search scale than the local baseline
- sample budget probably matters a lot
- the current local setup is far from the paper's likely total search budget

The weakest parts are:

- treating rumored model size as a stable input to a probability calculation
- mapping parameter count directly to discovery probability
- treating search success as if it were independent Bernoulli sampling
- giving fairly precise percentages without empirical calibration

If you want a first-year-PhD-safe version, I would rewrite the conclusion as:

> The current local Qwen/vLLM baseline is clearly strong enough to rediscover Best Fit-level behavior, but there is not yet evidence that it can reliably exceed Best Fit on OR3 at low sample counts. Scaling the sample budget should improve the odds, but the dominant uncertainty is not only model size; it is the interaction between prompt, seed program, evaluator, and search dynamics.

## What the Paper Actually Supports

From the current project notes and the DeepMind comparison already in this repo:

- the FunSearch paper does not report a specific sample count for the bin-packing discovery
- the paper reports overall search effort on the order of `10^6` samples across experiments
- the paper demonstrates beyond-Best-Fit bin-packing heuristics on OR3 and Weibull
- the supplement reports robustness outcomes for repeated runs, but not "samples until discovery"

That means the following statement is defensible:

> The local baseline is operating at a much smaller search budget than the regime reported in the paper.

This statement is not defensible from the paper alone:

> A 35B or 340B model has probability X of finding the bin-packing heuristic in N samples.

The paper simply does not give enough information to calibrate that.

## What the Current Repo Evidence Supports

Current evidence from this repo is more informative than generic model-size speculation.

### Synthetic hard benchmark

- `10/10` runs at `50` samples rediscovered Best Fit-level behavior
- mean first Best-Fit-level discovery was sample `4.3`

This supports:

- the pipeline is working
- the local model is strong enough to rediscover a classical heuristic very quickly when the benchmark is shaped for that

### OR3 benchmark

Current OR3 parity and first run show:

- DeepMind OR3 baseline reproduced locally:
  - `best_fit = -212.0`
  - `deepmind_or3_threshold = -207.45`
- first local OR3 run at `50` samples:
  - seed: `-500.0`
  - best discovered: `-212.0`

This supports:

- the local setup transfers to OR3 well enough to recover Best Fit
- the current setup has not yet shown beyond-Best-Fit discovery on OR3

That is a much sharper and more useful conclusion than any generic parameter-count probability table.

## Why the Simple Probability Formula Is Too Optimistic

You wrote:

```text
P(success) = 1 - (1-r)^N
```

That is a useful intuition pump, but it hides several important mismatches.

### 1. Samples are not independent

FunSearch is not iid sampling from a fixed proposal distribution.

- prompts depend on previously scored programs
- islands bias future generations
- candidates are correlated mutations of earlier candidates
- the search distribution changes over time

So `r` is not constant and the formula is not a literal model of the process.

### 2. "Success" is benchmark-dependent

There are at least three different targets:

- rediscover Best Fit
- beat Best Fit on OR3
- approach the DeepMind OR3 threshold heuristic

Those are very different events. A model can have high probability for the first and low probability for the third.

### 3. Parameters are a weak proxy here

For this task, what matters is not raw parameter count alone.

The main levers are:

- code prior quality
- whether the model naturally emits executable local heuristic mutations
- prompt discipline
- search topology
- evaluator sharpness
- seed heuristic
- sample budget

A weaker model with a better prompt and search setup can outperform a larger model with a worse search loop.

### 4. The current local search is not yet in the paper's regime

At the moment, the more important mismatch is probably not `35B` versus `340B`.

It is:

- `50` to `2500` local samples versus an overall paper regime on the order of `10^6`
- current prompt/seed/evolution choices versus the paper's exact implementation details
- external benchmark difficulty versus synthetic rediscovery benchmarks

## What I Would Change in the Estimate

I would keep the qualitative message and weaken the numerical confidence.

### What I would keep

- sample count matters a lot
- million-scale search likely changes the odds materially
- a local Qwen/vLLM loop is not obviously hopeless
- beyond-Best-Fit discovery is much harder than Best-Fit rediscovery

### What I would remove

- precise run-level percentages by model-size class
- uncited rumor-driven `340B` assumptions as if they were known facts
- the implication that parameter count is the dominant explanatory variable

## A Safer Version of the Table

I would present something like this instead:

| setting | confidence level | safer interpretation |
| --- | --- | --- |
| `50` OR3 samples, current local setup | high | enough to test whether the pipeline can recover Best Fit-level behavior |
| `500` OR3 samples, current local setup | medium | meaningful first stress test for whether scaling alone moves beyond Best Fit |
| `2500` OR3 samples, current local setup | medium | plausible chance to see a first beyond-Best-Fit signal, but still very uncertain |
| `10000+` OR3 samples, current local setup | low-medium | now testing whether the current prompt/search regime has real headroom |
| `100000+` samples | low | this is closer to the paper's broad scale, but local wall-clock cost becomes the main obstacle |

This says something useful without pretending to know the true probabilities.

## My Actual Recommendation

For a first-year PhD baseline, I would not frame the next step as:

> What is the probability that a 35B or 340B model succeeds?

I would frame it as:

> At what search budget does the current local setup stop merely rediscovering Best Fit and start producing beyond-Best-Fit OR3 candidates, if at all?

That is experimentally answerable in this repo.

The most sensible current experiment is still:

- `3` independent OR3 runs
- `2500` samples each

Why:

- this tests scaling without jumping into multi-day jobs
- it gives you run-to-run variability, not just one long anecdote
- it is large enough to make a negative result meaningful

Interpretation rule:

- if none of the `3 x 2500` runs beat `-212.0`, the current prompt/search regime is probably plateauing at Best Fit
- if one or more runs beat `-212.0`, inspect those programs before scaling further
- if all runs only match Best Fit, the next lever should be prompt/search design, not brute-force scaling

## Short Answer

What I think of your estimate:

- good as intuition
- too numerically confident
- too focused on rumored model size
- not grounded enough in the actual local evidence you already have

What I would say instead:

> The current local model is clearly capable of rediscovering Best Fit-level behavior. Whether it can exceed Best Fit on OR3 is still an open empirical question. The right next test is not a parameter-count argument but a moderate scaling experiment with replication, such as `3 x 2500` OR3 runs, followed by prompt/search changes if the system still plateaus at `-212.0`.
