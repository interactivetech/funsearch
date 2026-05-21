# Hard Replicate Batch Results

- Created: `2026-05-21T13:04:42`
- Experiment: `hard`
- Replicates requested: `10`
- Max samples per run: `50`
- Model: `Qwen/Qwen3.6-35B-A3B-FP8`

## Aggregate

| metric | value |
| --- | ---: |
| num_replicates | 10 |
| num_successful_runs | 10 |
| run_success_rate | 1 |
| best_train_mean | -5.25 |
| best_train_stdev | 0 |
| best_validation_mean | -6.375 |
| best_validation_stdev | 0 |
| matches_best_fit_train_rate | 0.8 |
| matches_best_fit_validation_rate | 0.8 |
| beats_first_fit_validation_rate | 0.8 |
| first_best_fit_sample_order_mean | 4.5 |
| first_best_fit_sample_order_stdev | 1.65 |

## Runs

| idx | run_dir | best train | best validation | matches best_fit val | beats first_fit val | first best-fit sample | successful/total | seconds |
| ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 0 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_124620_vllm_hard` | -5.25 | -6.375 | True | True | 5 | 50/50 | 113.9 |
| 1 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_124814_vllm_hard` |  |  |  |  | 8 | 50/50 | 110.5 |
| 2 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_125005_vllm_hard` | -5.25 | -6.375 | True | True | 5 | 50/50 | 95.46 |
| 3 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_125141_vllm_hard` | -5.25 | -6.375 | True | True | 3 | 49/50 | 101.8 |
| 4 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_125323_vllm_hard` | -5.25 | -6.375 | True | True | 5 | 50/50 | 110.1 |
| 5 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_125514_vllm_hard` | -5.25 | -6.375 | True | True | 3 | 50/50 | 94.87 |
| 6 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_125650_vllm_hard` |  |  |  |  | 5 | 48/50 | 119.3 |
| 7 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_125849_vllm_hard` | -5.25 | -6.375 | True | True | 2 | 48/50 | 119.9 |
| 8 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_130050_vllm_hard` | -5.25 | -6.375 | True | True | 5 | 50/50 | 117.3 |
| 9 | `/Users/mendeza/Documents/2026_research_projects/funsearch/runs/20260521_130247_vllm_hard` | -5.25 | -6.375 | True | True | 4 | 50/50 | 114 |
