# Hard Replicate Batch Results

- Created: `2026-05-21T12:35:48`
- Experiment: `hard`
- Replicates requested: `3`
- Max samples per run: `50`
- Model: `Qwen/Qwen3.6-35B-A3B-FP8`

## Aggregate

| metric | value |
| --- | ---: |
| num_replicates | 3 |
| num_successful_runs | 3 |
| run_success_rate | 1 |
| best_train_mean | -5.25 |
| best_train_stdev | 0 |
| best_validation_mean | -6.375 |
| best_validation_stdev | 0 |
| matches_best_fit_train_rate | 1 |
| matches_best_fit_validation_rate | 1 |
| beats_first_fit_validation_rate | 1 |
| first_best_fit_sample_order_mean | 3.667 |
| first_best_fit_sample_order_stdev | 1.528 |

## Runs

| idx | run_dir | best train | best validation | matches best_fit val | beats first_fit val | first best-fit sample | successful/total | seconds |
| ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 0 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_123120_vllm_hard` | -5.25 | -6.375 | True | True | 4 | 50/50 | 95.12 |
| 1 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_123255_vllm_hard` | -5.25 | -6.375 | True | True | 5 | 50/50 | 94.37 |
| 2 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_123430_vllm_hard` | -5.25 | -6.375 | True | True | 2 | 50/50 | 77.79 |
