from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path
from typing import Callable

import numpy as np

import bin_packing_datasets


PriorityFn = Callable[[float, np.ndarray], np.ndarray]
Dataset = dict[str, dict]
OR3_LOWER_BOUND = 201.2


def seed_priority(item: float, bins: np.ndarray) -> np.ndarray:
    ratios = item / bins
    log_ratios = np.log(ratios)
    priorities = -log_ratios
    return priorities


def first_fit_priority(item: float, bins: np.ndarray) -> np.ndarray:
    del item
    # online_binpack uses argmax. Highest priority goes to the lowest index.
    return -np.arange(len(bins), dtype=float)


def best_fit_priority(item: float, bins: np.ndarray) -> np.ndarray:
    remaining = bins - item
    priorities = np.full_like(bins, -np.inf, dtype=float)
    valid = remaining >= 0
    priorities[valid] = -remaining[valid]
    return priorities


def best_fit_inverse_priority(item: float, bins: np.ndarray) -> np.ndarray:
    remaining = bins - item
    priorities = np.full_like(bins, -np.inf, dtype=float)
    valid = remaining >= 0
    priorities[valid] = 1.0 / (remaining[valid] + 1e-10)
    return priorities


def deepmind_or3_threshold_priority(item: float, bins: np.ndarray) -> np.ndarray:
    def score(bin_capacity: float, current_item: float) -> float:
        remaining = bin_capacity - current_item
        if remaining <= 2:
            return 4.0
        if remaining <= 3:
            return 3.0
        if remaining <= 5:
            return 2.0
        if remaining <= 7:
            return 1.0
        if remaining <= 9:
            return 0.9
        if remaining <= 12:
            return 0.95
        if remaining <= 15:
            return 0.97
        if remaining <= 18:
            return 0.98
        if remaining <= 20:
            return 0.98
        if remaining <= 21:
            return 0.98
        return 0.99

    return np.array([score(bin_capacity, item) for bin_capacity in bins], dtype=float)


def worst_fit_priority(item: float, bins: np.ndarray) -> np.ndarray:
    remaining = bins - item
    priorities = np.full_like(bins, -np.inf, dtype=float)
    valid = remaining >= 0
    priorities[valid] = remaining[valid]
    return priorities


def make_random_fit_priority(seed: int) -> PriorityFn:
    rng = random.Random(seed)

    def random_fit_priority(item: float, bins: np.ndarray) -> np.ndarray:
        del item
        return np.array([rng.random() for _ in range(len(bins))], dtype=float)

    return random_fit_priority


def get_valid_bin_indices(item: float, bins: np.ndarray) -> np.ndarray:
    return np.nonzero((bins - item) >= 0)[0]


def online_binpack(
    items: tuple[float, ...],
    bins: np.ndarray,
    priority_fn: PriorityFn,
) -> tuple[list[list[float]], np.ndarray]:
    packing = [[] for _ in bins]

    for item in items:
        valid_bin_indices = get_valid_bin_indices(item, bins)
        if len(valid_bin_indices) == 0:
            raise ValueError(f"No valid bin found for item={item}")

        valid_bins = bins[valid_bin_indices]
        priorities = priority_fn(item, valid_bins)
        priorities = np.asarray(priorities, dtype=float)

        if priorities.shape != valid_bins.shape:
            raise ValueError(
                f"Priority shape mismatch: got {priorities.shape}, expected {valid_bins.shape}"
            )

        if np.all(~np.isfinite(priorities)):
            raise ValueError("All priorities are non-finite")

        best_local_index = int(np.nanargmax(priorities))
        best_bin = int(valid_bin_indices[best_local_index])

        bins[best_bin] -= item
        packing[best_bin].append(item)

    packing = [bin_items for bin_items in packing if bin_items]
    return packing, bins


def evaluate_dataset(dataset: Dataset, priority_fn: PriorityFn) -> dict:
    case_results = {}
    used_bins = []

    for case_name, instance in dataset.items():
        capacity = float(instance["capacity"])
        items = tuple(float(x) for x in instance["items"])
        bins = np.array([capacity for _ in range(instance["num_items"])], dtype=float)

        _, bins_packed = online_binpack(items, bins, priority_fn)
        case_used_bins = int((bins_packed != capacity).sum())
        used_bins.append(case_used_bins)

        case_results[case_name] = {
            "used_bins": case_used_bins,
            "score": -float(case_used_bins),
            "num_items": int(instance["num_items"]),
            "capacity": capacity,
        }

    mean_used_bins = float(np.mean(used_bins))
    result = {
        "score": -mean_used_bins,
        "mean_used_bins": mean_used_bins,
        "case_results": case_results,
    }
    if set(dataset.keys()) == set(bin_packing_datasets.or3_dataset().keys()):
        result["lower_bound"] = OR3_LOWER_BOUND
        result["excess_percent"] = 100.0 * (mean_used_bins - OR3_LOWER_BOUND) / OR3_LOWER_BOUND
    return result


def load_best_priority(run_dir: Path) -> PriorityFn | None:
    if run_dir is None:
        return None

    best_program_path = run_dir / "best_program.py"
    if not best_program_path.exists():
        return None

    source = best_program_path.read_text(encoding="utf-8")
    namespace = {
        "np": np,
        "numpy": np,
        "__builtins__": __builtins__,
    }

    exec(source, namespace)

    priority_fn = namespace.get("priority")
    if callable(priority_fn):
        return priority_fn

    for name, value in namespace.items():
        if re.match(r"priority_v\d+", name) and callable(value):
            return value

    return None


def get_datasets(experiment: str) -> dict[str, Dataset]:
    if experiment == "or3":
        return {"or3": bin_packing_datasets.or3_dataset()}
    return {
        "train": bin_packing_datasets.get_train_dataset(experiment),
        "validation": bin_packing_datasets.get_validation_dataset(experiment),
    }


def evaluate_methods(
    experiment: str,
    run_dir: Path | None,
    random_seed: int,
) -> dict:
    datasets = get_datasets(experiment)

    methods: dict[str, PriorityFn] = {
        "seed_log_ratio": seed_priority,
        "first_fit": first_fit_priority,
        "best_fit": best_fit_priority,
        "best_fit_inverse": best_fit_inverse_priority,
        "worst_fit": worst_fit_priority,
        "random_fit": make_random_fit_priority(random_seed),
    }
    if experiment == "or3":
        methods["deepmind_or3_threshold"] = deepmind_or3_threshold_priority

    best_priority = load_best_priority(run_dir) if run_dir else None
    if best_priority is not None:
        methods["funsearch_best"] = best_priority

    results = {
        "experiment": experiment,
        "run_dir": str(run_dir) if run_dir else None,
        "random_seed": random_seed,
        "methods": {},
    }

    for method_name, priority_fn in methods.items():
        results["methods"][method_name] = {}
        for split_name, dataset in datasets.items():
            try:
                results["methods"][method_name][split_name] = evaluate_dataset(dataset, priority_fn)
                results["methods"][method_name][split_name]["success"] = True
                results["methods"][method_name][split_name]["error"] = None
            except Exception as exc:
                results["methods"][method_name][split_name] = {
                    "success": False,
                    "score": None,
                    "mean_used_bins": None,
                    "case_results": {},
                    "error": f"{type(exc).__name__}: {exc}",
                }

    return results


def _fmt(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def write_markdown_report(results: dict, output_path: Path) -> None:
    methods = results["methods"]
    split_names = list(next(iter(methods.values())).keys()) if methods else []

    rows = []
    for method_name, method_result in methods.items():
        primary_split = split_names[0] if split_names else "train"
        secondary_split = split_names[1] if len(split_names) > 1 else None
        primary_score = method_result.get(primary_split, {}).get("score")
        secondary_score = method_result.get(secondary_split, {}).get("score") if secondary_split else None
        primary_bins = method_result.get(primary_split, {}).get("mean_used_bins")
        secondary_bins = method_result.get(secondary_split, {}).get("mean_used_bins") if secondary_split else None
        rows.append((method_name, primary_score, secondary_score, primary_bins, secondary_bins))

    rows.sort(
        key=lambda row: (
            row[2] if isinstance(row[2], (int, float)) else float("-inf"),
            row[1] if isinstance(row[1], (int, float)) else float("-inf"),
        ),
        reverse=True,
    )

    primary_split = split_names[0] if split_names else "train"
    comparison_split = "validation" if "validation" in split_names else primary_split
    seed_val = methods.get("seed_log_ratio", {}).get(comparison_split, {}).get("score")
    best_fit_val = methods.get("best_fit", {}).get(comparison_split, {}).get("score")
    funsearch_val = methods.get("funsearch_best", {}).get(comparison_split, {}).get("score")

    if len(split_names) > 1:
        summary_header = (
            f"| method | {split_names[0]} score | {split_names[1]} score | "
            f"{split_names[0]} mean bins | {split_names[1]} mean bins |"
        )
        summary_rule = "| --- | ---: | ---: | ---: | ---: |"
    else:
        summary_header = f"| method | {primary_split} score | {primary_split} mean bins | lower bound | excess % |"
        summary_rule = "| --- | ---: | ---: | ---: | ---: |"

    lines = [
        "# Heuristic Baseline Evaluation",
        "",
        f"- Experiment: `{results['experiment']}`",
        f"- Run directory: `{results.get('run_dir')}`",
        f"- Random seed: `{results['random_seed']}`",
        "",
        "## Summary",
        "",
        summary_header,
        summary_rule,
    ]

    for method_name, primary_score, secondary_score, primary_bins, secondary_bins in rows:
        if len(split_names) > 1:
            lines.append(
                f"| {method_name} | {_fmt(primary_score)} | {_fmt(secondary_score)} | "
                f"{_fmt(primary_bins)} | {_fmt(secondary_bins)} |"
            )
        else:
            split = methods[method_name].get(primary_split, {})
            lines.append(
                f"| {method_name} | {_fmt(primary_score)} | {_fmt(primary_bins)} | "
                f"{_fmt(split.get('lower_bound'))} | {_fmt(split.get('excess_percent'))} |"
            )

    lines.extend([
        "",
        "## Interpretation",
        "",
    ])

    if isinstance(funsearch_val, (int, float)) and isinstance(seed_val, (int, float)):
        lines.append(
            f"- FunSearch best beats seed on {comparison_split}: `{funsearch_val > seed_val}` "
            f"({funsearch_val:.6g} vs {seed_val:.6g})"
        )

    if isinstance(funsearch_val, (int, float)) and isinstance(best_fit_val, (int, float)):
        lines.append(
            f"- FunSearch best matches or beats hand-coded best_fit on {comparison_split}: "
            f"`{funsearch_val >= best_fit_val}` ({funsearch_val:.6g} vs {best_fit_val:.6g})"
        )

    if "deepmind_or3_threshold" in methods:
        deepmind_score = methods["deepmind_or3_threshold"].get(primary_split, {}).get("score")
        if isinstance(deepmind_score, (int, float)) and isinstance(best_fit_val, (int, float)):
            lines.append(
                f"- DeepMind OR3 threshold beats best_fit on {primary_split}: "
                f"`{deepmind_score > best_fit_val}` ({deepmind_score:.6g} vs {best_fit_val:.6g})"
            )

    lines.extend([
        "",
        "## Per-case Results",
        "",
    ])

    for method_name, method_result in methods.items():
        lines.extend([
            f"### {method_name}",
            "",
        ])
        for split_name in split_names:
            split = method_result.get(split_name, {})
            lines.extend([
                f"#### {split_name}",
                "",
                f"- Score: {_fmt(split.get('score'))}",
                f"- Mean used bins: {_fmt(split.get('mean_used_bins'))}",
                f"- Success: `{split.get('success')}`",
            ])
            if split.get("lower_bound") is not None:
                lines.append(f"- Lower bound: {_fmt(split.get('lower_bound'))}")
            if split.get("excess_percent") is not None:
                lines.append(f"- Excess: {_fmt(split.get('excess_percent'))}%")
            if split.get("error"):
                lines.append(f"- Error: `{split.get('error')}`")
            lines.extend([
                "",
                "| case | used bins | score |",
                "| --- | ---: | ---: |",
            ])
            for case_name, case_result in split.get("case_results", {}).items():
                lines.append(
                    f"| {case_name} | {case_result.get('used_bins')} | "
                    f"{_fmt(case_result.get('score'))} |"
                )
            lines.append("")

    output_path.write_text("\n".join(lines), encoding="utf-8")


def append_to_run_report(run_dir: Path, baseline_report_path: Path) -> None:
    report_path = run_dir / "report.md"
    if not report_path.exists():
        return

    base_report = report_path.read_text(encoding="utf-8").rstrip()
    baseline_report = baseline_report_path.read_text(encoding="utf-8").rstrip()

    marker = "\n# Heuristic Baseline Evaluation"
    if marker in base_report:
        base_report = base_report.split(marker)[0].rstrip()

    report_path.write_text(base_report + "\n\n" + baseline_report + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_dir", type=Path, nargs="?", default=None)
    parser.add_argument("--experiment", choices=("tiny", "small", "medium", "hard", "or3"), default="small")
    parser.add_argument("--random-seed", type=int, default=0)
    args = parser.parse_args()

    results = evaluate_methods(
        experiment=args.experiment,
        run_dir=args.run_dir,
        random_seed=args.random_seed,
    )

    if args.run_dir:
        output_json = args.run_dir / "heuristic_baselines.json"
        output_md = args.run_dir / "heuristic_baselines.md"
    else:
        output_json = Path("heuristic_baselines.json")
        output_md = Path("heuristic_baselines.md")

    output_json.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown_report(results, output_md)

    if args.run_dir:
        append_to_run_report(args.run_dir, output_md)

    print(f"Wrote {output_json}")
    print(f"Wrote {output_md}")
    if args.run_dir:
        print(f"Updated {args.run_dir / 'report.md'}")


if __name__ == "__main__":
    main()
