from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent
PYTHON = REPO_ROOT / ".venv" / "bin" / "python"


def run_command(
    command: list[str],
    env: dict[str, str],
    log_path: Path,
    cwd: Path = REPO_ROOT,
) -> int:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write("\n\n")
        log_file.write("=" * 100 + "\n")
        log_file.write(f"START {datetime.now().isoformat(timespec='seconds')}\n")
        log_file.write("COMMAND: " + " ".join(command) + "\n")
        log_file.write("=" * 100 + "\n")
        log_file.flush()

        process = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            text=True,
        )

        log_file.write("\n")
        log_file.write("=" * 100 + "\n")
        log_file.write(f"END {datetime.now().isoformat(timespec='seconds')}\n")
        log_file.write(f"RETURN CODE: {process.returncode}\n")
        log_file.write("=" * 100 + "\n")

    return process.returncode


def latest_run_dir(pattern: str, before: set[Path]) -> Path | None:
    candidates = sorted(REPO_ROOT.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    for candidate in candidates:
        if candidate not in before:
            return candidate
    return candidates[0] if candidates else None


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_samples(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def score_value(x: Any) -> float | None:
    return float(x) if isinstance(x, (int, float)) else None


def best_sample(samples: list[dict[str, Any]]) -> dict[str, Any] | None:
    scored = [s for s in samples if score_value(s.get("score")) is not None]
    if not scored:
        return None
    return max(scored, key=lambda s: score_value(s.get("score")))


def first_best_fit_sample(samples: list[dict[str, Any]], target_score: float) -> int | None:
    for sample in sorted(samples, key=lambda s: s.get("sample_order") or 0):
        score = score_value(sample.get("score"))
        order = sample.get("sample_order")
        if isinstance(order, int) and score == target_score and order != 0:
            return order
    return None


def first_score_above(samples: list[dict[str, Any]], threshold_score: float) -> int | None:
    for sample in sorted(samples, key=lambda s: s.get("sample_order") or 0):
        score = score_value(sample.get("score"))
        order = sample.get("sample_order")
        if isinstance(order, int) and order != 0 and score is not None and score > threshold_score:
            return order
    return None


def summarize_run(run_dir: Path, replicate_index: int, return_code: int, seconds: float) -> dict[str, Any]:
    config = load_json(run_dir / "config.json")
    validation = load_json(run_dir / "validation.json")
    baselines = load_json(run_dir / "heuristic_baselines.json")
    samples = load_samples(run_dir / "samples.jsonl")
    best = best_sample(samples)

    methods = baselines.get("methods", {})
    funsearch_baseline = methods.get("funsearch_best", {})
    best_fit = methods.get("best_fit", {})
    first_fit = methods.get("first_fit", {})

    best_search_score = score_value(best.get("score")) if best else None
    best_fit_train = score_value(best_fit.get("train", {}).get("score"))
    best_fit_validation = score_value(best_fit.get("validation", {}).get("score"))
    best_fit_or3 = score_value(best_fit.get("or3", {}).get("score"))
    deepmind_or3 = score_value(methods.get("deepmind_or3_threshold", {}).get("or3", {}).get("score"))

    summary = {
        "replicate_index": replicate_index,
        "run_dir": str(run_dir),
        "return_code": return_code,
        "seconds": seconds,
        "backend": config.get("backend"),
        "model": config.get("llm_model"),
        "mode": config.get("llm_mode"),
        "experiment": config.get("experiment"),
        "total_samples": len(samples),
        "successful_samples": sum(1 for s in samples if s.get("success") is True),
        "failed_samples": sum(1 for s in samples if s.get("success") is False),
        "seed_search_score": score_value(next((s.get("score") for s in samples if s.get("sample_order") == 0), None)),
        "best_search_score": best_search_score,
        "first_best_fit_sample_order": (
            first_best_fit_sample(samples, best_fit_train)
            if best_fit_train is not None
            else None
        ),
        "first_beyond_best_fit_or3_sample_order": (
            first_score_above(samples, best_fit_or3)
            if best_fit_or3 is not None
            else None
        ),
        "seed_train_score": score_value(validation.get("seed_train_score")),
        "seed_validation_score": score_value(validation.get("seed_validation_score")),
        "seed_or3_score": score_value(validation.get("seed_or3_score")),
        "best_train_score": score_value(validation.get("best_train_score")),
        "best_validation_score": score_value(validation.get("best_validation_score")),
        "best_or3_score": score_value(validation.get("best_or3_score")),
        "beats_seed_on_train": validation.get("beats_seed_on_train"),
        "beats_seed_on_validation": validation.get("beats_seed_on_validation"),
        "beats_seed_on_or3": validation.get("beats_seed_on_or3"),
        "best_fit_train_score": best_fit_train,
        "best_fit_validation_score": best_fit_validation,
        "best_fit_or3_score": best_fit_or3,
        "deepmind_or3_score": deepmind_or3,
        "first_fit_train_score": score_value(first_fit.get("train", {}).get("score")),
        "first_fit_validation_score": score_value(first_fit.get("validation", {}).get("score")),
        "first_fit_or3_score": score_value(first_fit.get("or3", {}).get("score")),
        "funsearch_baseline_train_score": score_value(funsearch_baseline.get("train", {}).get("score")),
        "funsearch_baseline_validation_score": score_value(funsearch_baseline.get("validation", {}).get("score")),
        "funsearch_baseline_or3_score": score_value(funsearch_baseline.get("or3", {}).get("score")),
    }

    summary["matches_best_fit_train"] = (
        summary["best_train_score"] == summary["best_fit_train_score"]
        if summary["best_train_score"] is not None and summary["best_fit_train_score"] is not None
        else None
    )
    summary["matches_best_fit_validation"] = (
        summary["best_validation_score"] == summary["best_fit_validation_score"]
        if summary["best_validation_score"] is not None and summary["best_fit_validation_score"] is not None
        else None
    )
    summary["beats_first_fit_validation"] = (
        summary["best_validation_score"] > summary["first_fit_validation_score"]
        if summary["best_validation_score"] is not None and summary["first_fit_validation_score"] is not None
        else None
    )
    summary["matches_best_fit_or3"] = (
        summary["best_or3_score"] == summary["best_fit_or3_score"]
        if summary["best_or3_score"] is not None and summary["best_fit_or3_score"] is not None
        else None
    )
    summary["beats_best_fit_or3"] = (
        summary["best_or3_score"] > summary["best_fit_or3_score"]
        if summary["best_or3_score"] is not None and summary["best_fit_or3_score"] is not None
        else None
    )
    summary["beats_deepmind_or3"] = (
        summary["best_or3_score"] > summary["deepmind_or3_score"]
        if summary["best_or3_score"] is not None and summary["deepmind_or3_score"] is not None
        else None
    )

    return summary


def mean(values: list[float]) -> float | None:
    return statistics.mean(values) if values else None


def stdev(values: list[float]) -> float | None:
    return statistics.stdev(values) if len(values) >= 2 else None


def aggregate(summaries: list[dict[str, Any]]) -> dict[str, Any]:
    successful_runs = [s for s in summaries if s.get("return_code") == 0]
    validation_scores = [
        s["best_validation_score"]
        for s in successful_runs
        if isinstance(s.get("best_validation_score"), (int, float))
    ]
    or3_scores = [
        s["best_or3_score"]
        for s in successful_runs
        if isinstance(s.get("best_or3_score"), (int, float))
    ]
    train_scores = [
        s["best_train_score"]
        for s in successful_runs
        if isinstance(s.get("best_train_score"), (int, float))
    ]
    first_hit_orders = [
        s["first_best_fit_sample_order"]
        for s in successful_runs
        if isinstance(s.get("first_best_fit_sample_order"), int)
    ]
    first_beyond_best_fit_or3_orders = [
        s["first_beyond_best_fit_or3_sample_order"]
        for s in successful_runs
        if isinstance(s.get("first_beyond_best_fit_or3_sample_order"), int)
    ]

    return {
        "num_replicates": len(summaries),
        "num_successful_runs": len(successful_runs),
        "run_success_rate": len(successful_runs) / len(summaries) if summaries else None,
        "best_train_mean": mean(train_scores),
        "best_train_stdev": stdev(train_scores),
        "best_validation_mean": mean(validation_scores),
        "best_validation_stdev": stdev(validation_scores),
        "best_or3_mean": mean(or3_scores),
        "best_or3_stdev": stdev(or3_scores),
        "matches_best_fit_train_rate": (
            sum(1 for s in successful_runs if s.get("matches_best_fit_train") is True) / len(successful_runs)
            if successful_runs else None
        ),
        "matches_best_fit_validation_rate": (
            sum(1 for s in successful_runs if s.get("matches_best_fit_validation") is True) / len(successful_runs)
            if successful_runs else None
        ),
        "beats_first_fit_validation_rate": (
            sum(1 for s in successful_runs if s.get("beats_first_fit_validation") is True) / len(successful_runs)
            if successful_runs else None
        ),
        "matches_best_fit_or3_rate": (
            sum(1 for s in successful_runs if s.get("matches_best_fit_or3") is True) / len(successful_runs)
            if successful_runs else None
        ),
        "beats_best_fit_or3_rate": (
            sum(1 for s in successful_runs if s.get("beats_best_fit_or3") is True) / len(successful_runs)
            if successful_runs else None
        ),
        "beats_deepmind_or3_rate": (
            sum(1 for s in successful_runs if s.get("beats_deepmind_or3") is True) / len(successful_runs)
            if successful_runs else None
        ),
        "first_beyond_best_fit_or3_sample_order_mean": mean([float(x) for x in first_beyond_best_fit_or3_orders]),
        "first_beyond_best_fit_or3_sample_order_stdev": stdev([float(x) for x in first_beyond_best_fit_or3_orders]),
        "first_best_fit_sample_order_mean": mean([float(x) for x in first_hit_orders]),
        "first_best_fit_sample_order_stdev": stdev([float(x) for x in first_hit_orders]),
    }


def fmt(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, float):
        return f"{x:.4g}"
    return str(x)


def write_markdown(output_path: Path, payload: dict[str, Any]) -> None:
    summaries = payload["runs"]
    agg = payload["aggregate"]
    experiment = payload["experiment"]

    lines = [
        f"# {experiment.upper()} Replicate Batch Results",
        "",
        f"- Created: `{payload['created_at']}`",
        f"- Experiment: `{payload['experiment']}`",
        f"- Replicates requested: `{payload['num_replicates']}`",
        f"- Max samples per run: `{payload['max_samples']}`",
        f"- Model: `{payload['model']}`",
        "",
        "## Aggregate",
        "",
        "| metric | value |",
        "| --- | ---: |",
    ]

    for key, value in agg.items():
        lines.append(f"| {key} | {fmt(value)} |")

    lines.extend([
        "",
        "## Runs",
        "",
    ])

    if experiment == "or3":
        lines.extend([
            "| idx | run_dir | best or3 | matches best_fit or3 | beats best_fit or3 | first beyond best_fit sample | beats deepmind or3 | successful/total | seconds |",
            "| ---: | --- | ---: | --- | --- | ---: | --- | ---: | ---: |",
        ])
        for s in summaries:
            lines.append(
                "| "
                + " | ".join(
                    [
                        fmt(s.get("replicate_index")),
                        f"`{s.get('run_dir')}`",
                        fmt(s.get("best_or3_score")),
                        fmt(s.get("matches_best_fit_or3")),
                        fmt(s.get("beats_best_fit_or3")),
                        fmt(s.get("first_beyond_best_fit_or3_sample_order")),
                        fmt(s.get("beats_deepmind_or3")),
                        f"{s.get('successful_samples')}/{s.get('total_samples')}",
                        fmt(s.get("seconds")),
                    ]
                )
                + " |"
            )
        output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return

    lines.extend([
        "| idx | run_dir | best train | best validation | matches best_fit val | beats first_fit val | first best-fit sample | successful/total | seconds |",
        "| ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |",
    ])

    for s in summaries:
        lines.append(
            "| "
            + " | ".join(
                [
                    fmt(s.get("replicate_index")),
                    f"`{s.get('run_dir')}`",
                    fmt(s.get("best_train_score")),
                    fmt(s.get("best_validation_score")),
                    fmt(s.get("matches_best_fit_validation")),
                    fmt(s.get("beats_first_fit_validation")),
                    fmt(s.get("first_best_fit_sample_order")),
                    f"{s.get('successful_samples')}/{s.get('total_samples')}",
                    fmt(s.get("seconds")),
                ]
            )
            + " |"
        )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=5)
    parser.add_argument("--max-samples", type=int, default=50)
    parser.add_argument("--experiment", default="hard", choices=("hard", "medium", "small", "tiny", "or3"))
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "batch_runs")
    parser.add_argument("--base-url", default="http://192.168.1.171:8000/v1")
    parser.add_argument("--api-key", default="local-token")
    parser.add_argument("--model", default="Qwen/Qwen3.6-35B-A3B-FP8")
    parser.add_argument("--mode", default="chat")
    parser.add_argument("--sleep-seconds", type=float, default=0.0)
    args = parser.parse_args()

    if not PYTHON.exists():
        raise SystemExit(f"Missing venv python: {PYTHON}")

    batch_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_dir = args.output_dir / f"{batch_id}_{args.experiment}_{args.replicates}x{args.max_samples}"
    batch_dir.mkdir(parents=True, exist_ok=True)

    summaries = []

    for i in range(args.replicates):
        print(f"\n=== Replicate {i + 1}/{args.replicates} ===", flush=True)

        before = set(REPO_ROOT.glob(f"runs/*_vllm_{args.experiment}"))

        env = os.environ.copy()
        env.update(
            {
                "FUNSEARCH_LLM_BACKEND": "vllm",
                "FUNSEARCH_LLM_BASE_URL": args.base_url,
                "FUNSEARCH_LLM_API_KEY": args.api_key,
                "FUNSEARCH_LLM_MODEL": args.model,
                "FUNSEARCH_LLM_MODE": args.mode,
                "FUNSEARCH_EXPERIMENT": args.experiment,
                "FUNSEARCH_MAX_SAMPLES": str(args.max_samples),
            }
        )

        run_log = batch_dir / f"replicate_{i:03d}_run.log"
        start = time.time()
        rc = run_command([str(PYTHON), "funsearch_bin_packing_local_llm.py"], env, run_log)
        seconds = time.time() - start

        run_dir = latest_run_dir(f"runs/*_vllm_{args.experiment}", before)
        if run_dir is None:
            summaries.append(
                {
                    "replicate_index": i,
                    "run_dir": None,
                    "return_code": rc,
                    "seconds": seconds,
                    "error": "No run directory found",
                }
            )
            continue

        print(f"Run dir: {run_dir}", flush=True)

        post_log = batch_dir / f"replicate_{i:03d}_postprocess.log"
        run_command([str(PYTHON), "analyze_funsearch_run.py", str(run_dir)], os.environ.copy(), post_log)
        run_command([str(PYTHON), "validate_binpacking_run.py", str(run_dir), "--experiment", args.experiment], os.environ.copy(), post_log)
        run_command([str(PYTHON), "analyze_funsearch_run.py", str(run_dir)], os.environ.copy(), post_log)
        run_command([str(PYTHON), "evaluate_heuristic_baselines.py", str(run_dir), "--experiment", args.experiment], os.environ.copy(), post_log)

        summary = summarize_run(run_dir, i, rc, seconds)
        summaries.append(summary)

        if args.experiment == "or3":
            print(
                f"best_or3={summary.get('best_or3_score')} "
                f"matches_best_fit_or3={summary.get('matches_best_fit_or3')} "
                f"beats_best_fit_or3={summary.get('beats_best_fit_or3')} "
                f"first_beyond_best_fit_or3_sample={summary.get('first_beyond_best_fit_or3_sample_order')} "
                f"beats_deepmind_or3={summary.get('beats_deepmind_or3')}",
                flush=True,
            )
        else:
            print(
                f"best_validation={summary.get('best_validation_score')} "
                f"matches_best_fit={summary.get('matches_best_fit_validation')} "
                f"first_best_fit_sample={summary.get('first_best_fit_sample_order')}",
                flush=True,
            )

        if args.sleep_seconds:
            time.sleep(args.sleep_seconds)

    payload = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "experiment": args.experiment,
        "num_replicates": args.replicates,
        "max_samples": args.max_samples,
        "model": args.model,
        "runs": summaries,
        "aggregate": aggregate(summaries),
    }

    output_json = batch_dir / f"aggregate_{args.experiment}_results.json"
    output_md = batch_dir / f"aggregate_{args.experiment}_results.md"

    output_json.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(output_md, payload)

    print("\n=== Batch complete ===")
    print(f"Wrote {output_json}")
    print(f"Wrote {output_md}")
    print(output_md.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
