# OR3 Replicate Batch Results

- Created: `2026-05-21T21:50:56`
- Experiment: `or3`
- Replicates requested: `3`
- Max samples per run: `2500`
- Model: `Qwen/Qwen3.6-35B-A3B-FP8`

## Aggregate

| metric | value |
| --- | ---: |
| num_replicates | 3 |
| num_successful_runs | 3 |
| run_success_rate | 1 |
| best_train_mean |  |
| best_train_stdev |  |
| best_validation_mean |  |
| best_validation_stdev |  |
| best_or3_mean | -211 |
| best_or3_stdev | 1.168 |
| matches_best_fit_train_rate | 0 |
| matches_best_fit_validation_rate | 0 |
| beats_first_fit_validation_rate | 0 |
| matches_best_fit_or3_rate | 0.3333 |
| beats_best_fit_or3_rate | 0.6667 |
| beats_deepmind_or3_rate | 0 |
| first_best_fit_sample_order_mean |  |
| first_best_fit_sample_order_stdev |  |

## Runs

| idx | run_dir | best or3 | matches best_fit or3 | beats best_fit or3 | beats deepmind or3 | successful/total | seconds |
| ---: | --- | ---: | --- | --- | --- | ---: | ---: |
| 0 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_165325_vllm_or3` | -211.2 | False | True | False | 2441/2500 | 6269 |
| 1 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_183804_vllm_or3` | -209.7 | False | True | False | 2476/2500 | 5944 |
| 2 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_201716_vllm_or3` | -212 | True | False | False | 2465/2500 | 5612 |
