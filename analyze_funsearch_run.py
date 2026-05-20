from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open(encoding='utf-8') as file:
        return json.load(file)


def _load_samples(path: Path) -> list[dict]:
    samples = []
    if not path.exists():
        return samples
    with path.open(encoding='utf-8') as file:
        for line in file:
            line = line.strip()
            if line:
                samples.append(json.loads(line))
    return samples


def _score(sample: dict):
    score = sample.get('score')
    return score if isinstance(score, (int, float)) else None


def _sample_order(sample: dict):
    order = sample.get('sample_order')
    return order if isinstance(order, int) else 0


def _first_seed_score(samples: list[dict]):
    seed = next((sample for sample in samples if _sample_order(sample) == 0), None)
    return _score(seed) if seed else None


def _best_sample(samples: list[dict]):
    scored = [sample for sample in samples if _score(sample) is not None]
    if not scored:
        return None
    return max(scored, key=lambda sample: (_score(sample), -_sample_order(sample)))


def _table_row(values: list) -> str:
    return '| ' + ' | '.join('' if value is None else str(value) for value in values) + ' |'


def _write_report(run_dir: Path, config: dict, samples: list[dict]) -> Path:
    report_path = run_dir / 'report.md'
    best = _best_sample(samples)
    seed_score = _first_seed_score(samples)
    best_score = _score(best) if best else None
    successful = [sample for sample in samples if _score(sample) is not None]
    failed = [sample for sample in samples if _score(sample) is None]
    generated_successes = [sample for sample in successful if _sample_order(sample) != 0]
    generated_best = _best_sample(generated_successes)
    generated_beat_seed = (
        seed_score is not None
        and generated_best is not None
        and _score(generated_best) is not None
        and _score(generated_best) > seed_score
    )
    errors = Counter((sample.get('error') or 'unknown') for sample in failed)

    lines = [
        '# FunSearch Run Report',
        '',
        f'- Run directory: `{run_dir}`',
        f'- Backend: `{config.get("backend", "unknown")}`',
        f'- Model: `{config.get("llm_model", "unknown")}`',
        f'- Mode: `{config.get("llm_mode", "unknown")}`',
        f'- Total samples: {len(samples)}',
        f'- Successful candidates: {len(successful)}',
        f'- Failed candidates: {len(failed)}',
        f'- Seed/baseline score: {seed_score}',
        f'- Best score: {best_score}',
        f'- Best program: `{run_dir / "best_program.py"}`',
        '',
        '## Score Progression',
        '',
        _table_row(['sample_order', 'score', 'success', 'is_best_so_far']),
        _table_row(['---', '---', '---', '---']),
    ]

    for sample in sorted(samples, key=_sample_order):
        lines.append(_table_row([
            sample.get('sample_order'),
            sample.get('score'),
            sample.get('success'),
            sample.get('is_best_so_far'),
        ]))

    lines.extend([
        '',
        '## Top Candidates',
        '',
        _table_row(['rank', 'sample_order', 'score', 'preview']),
        _table_row(['---', '---', '---', '---']),
    ])
    top = sorted(successful, key=lambda sample: (_score(sample), -_sample_order(sample)), reverse=True)[:5]
    for rank, sample in enumerate(top, start=1):
        function = (sample.get('final_function') or '').strip().replace('\n', ' ')
        lines.append(_table_row([rank, sample.get('sample_order'), sample.get('score'), function[:120]]))

    if errors:
        lines.extend(['', '## Error Categories', ''])
        for error, count in errors.most_common():
            lines.append(f'- `{error}`: {count}')

    lines.extend([
        '',
        '## Interpretation',
        '',
        f'- Any generated candidate beat the seed/baseline: {generated_beat_seed}',
        f'- Produced valid generated programs: {bool(generated_successes)}',
        f'- More samples needed: {not generated_beat_seed}',
    ])

    report_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return report_path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit('Usage: .venv/bin/python analyze_funsearch_run.py <run_dir>')
    run_dir = Path(sys.argv[1])
    config = _load_json(run_dir / 'config.json')
    samples = _load_samples(run_dir / 'samples.jsonl')
    report = _write_report(run_dir, config, samples)
    print(f'Wrote {report}')


if __name__ == '__main__':
    main()
