from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Callable

import numpy as np
import bin_packing_datasets


Instance = dict
Dataset = dict[str, Instance]


def seed_priority(item: float, bins: np.ndarray) -> np.ndarray:
    """Original seed heuristic from the FunSearch bin-packing specification."""
    ratios = item / bins
    log_ratios = np.log(ratios)
    priorities = -log_ratios
    return priorities


def get_valid_bin_indices(item: float, bins: np.ndarray) -> np.ndarray:
    return np.nonzero((bins - item) >= 0)[0]


def online_binpack(
    items: tuple[float, ...],
    bins: np.ndarray,
    priority_fn: Callable[[float, np.ndarray], np.ndarray],
) -> tuple[list[list[float]], np.ndarray]:
    packing = [[] for _ in bins]

    for item in items:
        valid_bin_indices = get_valid_bin_indices(item, bins)

        if len(valid_bin_indices) == 0:
            raise ValueError(f"No valid bin for item={item}; this should not happen with num_items bins.")

        priorities = priority_fn(item, bins[valid_bin_indices])
        priorities = np.asarray(priorities)

        if priorities.shape != bins[valid_bin_indices].shape:
            raise ValueError(
                f"priority function returned shape {priorities.shape}, "
                f"expected {bins[valid_bin_indices].shape}"
            )

        if np.any(np.isnan(priorities)):
            raise ValueError("priority function returned NaN priorities")

        if np.all(np.isneginf(priorities)):
            raise ValueError("priority function returned only -inf priorities")

        best_bin = valid_bin_indices[np.nanargmax(priorities)]
        bins[best_bin] -= item
        packing[best_bin].append(item)

    packing = [bin_items for bin_items in packing if bin_items]
    return packing, bins


def evaluate_dataset(
    dataset: Dataset,
    priority_fn: Callable[[float, np.ndarray], np.ndarray],
) -> float:
    num_bins = []

    for name, instance in dataset.items():
        capacity = instance["capacity"]
        items = tuple(instance["items"])
        bins = np.array([capacity for _ in range(instance["num_items"])], dtype=float)
        _, bins_packed = online_binpack(items, bins, priority_fn)
        used_bins = int((bins_packed != capacity).sum())
        num_bins.append(used_bins)

    return -float(np.mean(num_bins))


def get_datasets(experiment: str):
    if experiment == "or3":
        return {"or3": bin_packing_datasets.or3_dataset()}
    if experiment not in {"tiny", "small", "medium", "hard"}:
        raise ValueError(
            f"Unsupported validation experiment: {experiment!r}. "
            "Use 'tiny', 'small', 'medium', 'hard', or 'or3'."
        )
    train = bin_packing_datasets.get_train_dataset(experiment)
    validation = bin_packing_datasets.get_validation_dataset(experiment)
    return {"train": train, "validation": validation}


def load_best_priority(run_dir: Path) -> Callable[[float, np.ndarray], np.ndarray]:
    best_program_path = run_dir / "best_program.py"
    if not best_program_path.exists():
        raise FileNotFoundError(f"Missing {best_program_path}")

    source = best_program_path.read_text(encoding="utf-8")

    # Some saved best_program.py files contain only `def priority...` without imports.
    # Add np to globals and execute in a controlled namespace.
    namespace = {"np": np, "numpy": np, "__builtins__": __builtins__}

    try:
        exec(source, namespace)
    except NameError:
        exec("import numpy as np\n" + source, namespace)

    priority_fn = namespace.get("priority")
    if priority_fn is None:
        # Fallback: find the first function named priority_vN and expose it.
        for name, value in namespace.items():
            if re.match(r"priority_v\d+", name) and callable(value):
                priority_fn = value
                break

    if priority_fn is None or not callable(priority_fn):
        raise ValueError(f"Could not find callable priority function in {best_program_path}")

    return priority_fn


def load_seed_score_from_samples(run_dir: Path) -> float | None:
    samples_path = run_dir / "samples.jsonl"
    if not samples_path.exists():
        return None

    with samples_path.open(encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            sample = json.loads(line)
            if sample.get("sample_order") == 0 and isinstance(sample.get("score"), (int, float)):
                return float(sample["score"])

    return None


def safe_eval(dataset: Dataset, priority_fn: Callable[[float, np.ndarray], np.ndarray]) -> tuple[float | None, str | None]:
    try:
        return evaluate_dataset(dataset, priority_fn), None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def append_validation_section(run_dir: Path, result: dict) -> None:
    report_path = run_dir / "report.md"
    lines = []

    if report_path.exists():
        existing = report_path.read_text(encoding="utf-8").rstrip()
        # Avoid appending duplicate sections when rerun.
        existing = existing.split("\n## Train/Validation Comparison")[0].rstrip()
        lines.append(existing)
        lines.append("")

    split_names = result.get("split_names", [])
    lines.extend([
        "## Train/Validation Comparison",
        "",
        f"- Validation experiment: `{result['experiment']}`",
        f"- Search/run seed score from `samples.jsonl`: {result.get('seed_search_score')}",
    ])

    if split_names == ["or3"]:
        lines.extend([
            f"- Evaluation split: `or3`",
            f"- Seed OR3 score: {result.get('seed_or3_score')}",
            f"- Best generated OR3 score: {result.get('best_or3_score')}",
            f"- Best generated beats seed on OR3: {result.get('beats_seed_on_or3')}",
            f"- OR3 improvement, best minus seed: {result.get('or3_improvement')}",
            "",
            "| split | seed score | best generated score | improvement |",
            "| --- | ---: | ---: | ---: |",
            f"| or3 | {result.get('seed_or3_score')} | {result.get('best_or3_score')} | {result.get('or3_improvement')} |",
            "",
        ])
    else:
        lines.extend([
            f"- Seed train score: {result.get('seed_train_score')}",
            f"- Seed validation score: {result.get('seed_validation_score')}",
            f"- Best generated train score: {result.get('best_train_score')}",
            f"- Best generated validation score: {result.get('best_validation_score')}",
            f"- Best generated beats seed on train: {result.get('beats_seed_on_train')}",
            f"- Best generated beats seed on validation: {result.get('beats_seed_on_validation')}",
            f"- Train generalization gap, best minus seed: {result.get('train_improvement')}",
            f"- Validation generalization gap, best minus seed: {result.get('validation_improvement')}",
            "",
            "| split | seed score | best generated score | improvement |",
            "| --- | ---: | ---: | ---: |",
            f"| train | {result.get('seed_train_score')} | {result.get('best_train_score')} | {result.get('train_improvement')} |",
            f"| validation | {result.get('seed_validation_score')} | {result.get('best_validation_score')} | {result.get('validation_improvement')} |",
            "",
        ])

    if result.get("best_error"):
        lines.extend([
            "### Validation Error",
            "",
            f"`{result['best_error']}`",
            "",
        ])

    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_dir", type=Path)
    parser.add_argument(
        "--experiment",
        choices=("tiny", "small", "medium", "hard", "or3"),
        default=None,
        help="Validation dataset family. Defaults to config.json experiment, or small.",
    )
    args = parser.parse_args()

    run_dir = args.run_dir
    config_path = run_dir / "config.json"

    config = {}
    if config_path.exists():
        config = json.loads(config_path.read_text(encoding="utf-8"))

    experiment = args.experiment or config.get("experiment") or "small"
    if experiment not in {"tiny", "small", "medium", "hard", "or3"}:
        experiment = "small"

    datasets = get_datasets(experiment)

    best_priority = load_best_priority(run_dir)

    def improvement(best: float | None, seed: float | None) -> float | None:
        if best is None or seed is None:
            return None
        return best - seed

    result = {
        "experiment": experiment,
        "run_dir": str(run_dir),
        "seed_search_score": load_seed_score_from_samples(run_dir),
        "split_names": list(datasets.keys()),
    }

    for split_name, dataset in datasets.items():
        seed_score, seed_error = safe_eval(dataset, seed_priority)
        best_score, best_error = safe_eval(dataset, best_priority)
        result[f"seed_{split_name}_score"] = seed_score
        result[f"best_{split_name}_score"] = best_score
        result[f"{split_name}_improvement"] = improvement(best_score, seed_score)
        result[f"beats_seed_on_{split_name}"] = bool(
            result[f"{split_name}_improvement"] is not None and result[f"{split_name}_improvement"] > 0
        )
        result[f"seed_{split_name}_error"] = seed_error
        result[f"best_{split_name}_error"] = best_error
        result[f"{split_name}_cases"] = list(dataset.keys())

    if "train" in datasets:
        result["seed_train_score"] = result.get("seed_train_score")
        result["seed_validation_score"] = result.get("seed_validation_score")
        result["best_train_score"] = result.get("best_train_score")
        result["best_validation_score"] = result.get("best_validation_score")
        result["train_improvement"] = result.get("train_improvement")
        result["validation_improvement"] = result.get("validation_improvement")
        result["beats_seed_on_train"] = result.get("beats_seed_on_train")
        result["beats_seed_on_validation"] = result.get("beats_seed_on_validation")
        result["seed_error"] = result.get("seed_train_error") or result.get("seed_validation_error")
        result["best_error"] = result.get("best_train_error") or result.get("best_validation_error")
    else:
        result["seed_error"] = result.get("seed_or3_error")
        result["best_error"] = result.get("best_or3_error")

    validation_path = run_dir / "validation.json"
    validation_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    append_validation_section(run_dir, result)

    print(f"Wrote {validation_path}")
    print(f"Updated {run_dir / 'report.md'}")
    if "train" in datasets:
        print(f"Best generated beats seed on train: {result['beats_seed_on_train']}")
        print(f"Best generated beats seed on validation: {result['beats_seed_on_validation']}")
        print(f"Seed train/validation: {result['seed_train_score']} / {result['seed_validation_score']}")
        print(f"Best train/validation: {result['best_train_score']} / {result['best_validation_score']}")
    else:
        print(f"Best generated beats seed on or3: {result['beats_seed_on_or3']}")
        print(f"Seed/best OR3 score: {result['seed_or3_score']} / {result['best_or3_score']}")


if __name__ == "__main__":
    main()
