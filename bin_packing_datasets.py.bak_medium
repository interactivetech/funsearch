from __future__ import annotations

from typing import Literal

Instance = dict
Dataset = dict[str, Instance]


def make_instance(capacity: float, items: tuple[float, ...]) -> Instance:
    return {
        "capacity": capacity,
        "num_items": len(items),
        "items": items,
    }


def tiny_train() -> Dataset:
    return {
        "tiny_train_0": make_instance(10.0, (2.0, 5.0, 4.0, 7.0, 1.0)),
        "tiny_train_1": make_instance(10.0, (6.0, 3.0, 3.0, 4.0, 2.0, 2.0)),
    }


def tiny_validation() -> Dataset:
    return {
        "tiny_validation_0": make_instance(10.0, (5.0, 5.0, 4.0, 4.0, 2.0)),
        "tiny_validation_1": make_instance(10.0, (8.0, 2.0, 6.0, 4.0, 3.0, 3.0)),
    }


def small_train() -> Dataset:
    return {
        "small_train_0": make_instance(
            10.0,
            (2.0, 5.0, 4.0, 7.0, 1.0, 3.0, 6.0, 2.0),
        ),
        "small_train_1": make_instance(
            10.0,
            (6.0, 3.0, 3.0, 4.0, 2.0, 2.0, 5.0, 1.0),
        ),
        "small_train_2": make_instance(
            10.0,
            (9.0, 1.0, 8.0, 2.0, 7.0, 3.0, 6.0, 4.0, 5.0, 5.0),
        ),
        "small_train_3": make_instance(
            10.0,
            (4.0, 4.0, 4.0, 4.0, 6.0, 6.0, 2.0, 8.0, 1.0, 9.0),
        ),
        "small_train_4": make_instance(
            10.0,
            (2.0, 2.0, 2.0, 2.0, 8.0, 8.0, 3.0, 7.0, 5.0, 5.0, 4.0, 6.0),
        ),
    }


def small_validation() -> Dataset:
    return {
        "small_validation_0": make_instance(
            10.0,
            (5.0, 5.0, 4.0, 4.0, 2.0, 8.0, 1.0, 9.0),
        ),
        "small_validation_1": make_instance(
            10.0,
            (8.0, 2.0, 6.0, 4.0, 3.0, 3.0, 7.0, 1.0),
        ),
        "small_validation_2": make_instance(
            10.0,
            (3.0, 7.0, 3.0, 7.0, 4.0, 6.0, 4.0, 6.0, 5.0, 5.0),
        ),
        "small_validation_3": make_instance(
            10.0,
            (1.0, 9.0, 2.0, 8.0, 3.0, 7.0, 4.0, 6.0, 5.0, 5.0),
        ),
        "small_validation_4": make_instance(
            10.0,
            (6.0, 4.0, 6.0, 4.0, 7.0, 3.0, 7.0, 3.0, 8.0, 2.0, 8.0, 2.0),
        ),
    }


def get_train_dataset(experiment: Literal["tiny", "small"]) -> Dataset:
    if experiment == "tiny":
        return tiny_train()
    if experiment == "small":
        return small_train()
    raise ValueError(f"Unsupported experiment: {experiment!r}")


def get_validation_dataset(experiment: Literal["tiny", "small"]) -> Dataset:
    if experiment == "tiny":
        return tiny_validation()
    if experiment == "small":
        return small_validation()
    raise ValueError(f"Unsupported experiment: {experiment!r}")


def get_funsearch_inputs(experiment: Literal["tiny", "small"]) -> dict[str, Dataset]:
    return {
        f"{experiment}_train": get_train_dataset(experiment),
    }
