from __future__ import annotations

from typing import Literal

Instance = dict
Dataset = dict[str, Instance]
Experiment = Literal["tiny", "small", "medium", "hard", "or3"]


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


def medium_train() -> Dataset:
    """Medium cases designed to separate first-fit, best-fit, and poor heuristics.

    These are still small enough for fast local iteration, but more varied than
    the small split. Items are ordered online; no sorting is performed.
    """
    return {
        "medium_train_0": make_instance(
            10.0,
            (6.0, 4.0, 5.0, 5.0, 7.0, 3.0, 8.0, 2.0, 9.0, 1.0, 6.0, 4.0),
        ),
        "medium_train_1": make_instance(
            10.0,
            (2.0, 8.0, 2.0, 8.0, 3.0, 7.0, 3.0, 7.0, 4.0, 6.0, 4.0, 6.0),
        ),
        "medium_train_2": make_instance(
            10.0,
            (5.0, 2.0, 5.0, 3.0, 5.0, 4.0, 5.0, 6.0, 1.0, 9.0, 2.0, 8.0),
        ),
        "medium_train_3": make_instance(
            10.0,
            (1.0, 2.0, 3.0, 4.0, 9.0, 8.0, 7.0, 6.0, 5.0, 5.0, 4.0, 6.0),
        ),
        "medium_train_4": make_instance(
            10.0,
            (4.0, 6.0, 4.0, 6.0, 4.0, 6.0, 3.0, 7.0, 3.0, 7.0, 2.0, 8.0),
        ),
        "medium_train_5": make_instance(
            10.0,
            (8.0, 1.0, 1.0, 8.0, 1.0, 1.0, 7.0, 2.0, 1.0, 7.0, 2.0, 1.0),
        ),
        "medium_train_6": make_instance(
            10.0,
            (6.0, 2.0, 2.0, 6.0, 2.0, 2.0, 5.0, 3.0, 2.0, 5.0, 3.0, 2.0),
        ),
        "medium_train_7": make_instance(
            10.0,
            (9.0, 1.0, 1.0, 9.0, 1.0, 1.0, 8.0, 2.0, 2.0, 8.0, 2.0, 2.0),
        ),
    }


def medium_validation() -> Dataset:
    return {
        "medium_validation_0": make_instance(
            10.0,
            (7.0, 3.0, 5.0, 5.0, 6.0, 4.0, 8.0, 2.0, 1.0, 9.0, 4.0, 6.0),
        ),
        "medium_validation_1": make_instance(
            10.0,
            (3.0, 7.0, 2.0, 8.0, 4.0, 6.0, 1.0, 9.0, 5.0, 5.0, 2.0, 8.0),
        ),
        "medium_validation_2": make_instance(
            10.0,
            (5.0, 4.0, 1.0, 5.0, 3.0, 2.0, 6.0, 4.0, 7.0, 3.0, 8.0, 2.0),
        ),
        "medium_validation_3": make_instance(
            10.0,
            (2.0, 3.0, 4.0, 1.0, 8.0, 7.0, 6.0, 9.0, 5.0, 5.0, 6.0, 4.0),
        ),
        "medium_validation_4": make_instance(
            10.0,
            (6.0, 4.0, 3.0, 7.0, 2.0, 8.0, 4.0, 6.0, 3.0, 7.0, 1.0, 9.0),
        ),
        "medium_validation_5": make_instance(
            10.0,
            (8.0, 1.0, 1.0, 7.0, 2.0, 1.0, 8.0, 1.0, 1.0, 7.0, 2.0, 1.0),
        ),
        "medium_validation_6": make_instance(
            10.0,
            (6.0, 2.0, 2.0, 5.0, 3.0, 2.0, 6.0, 2.0, 2.0, 5.0, 3.0, 2.0),
        ),
        "medium_validation_7": make_instance(
            10.0,
            (9.0, 1.0, 1.0, 8.0, 2.0, 2.0, 9.0, 1.0, 1.0, 8.0, 2.0, 2.0),
        ),
    }



def hard_train() -> Dataset:
    """Hard train split designed to separate first-fit from best-fit.

    Each sequence is still small enough for fast iteration, but the online item
    order creates cases where choosing the first valid bin can use more bins
    than choosing the tightest valid bin.
    """
    return {
        # Expected hand-coded behavior: first_fit 5 bins, best_fit 4 bins.
        "hard_train_0": make_instance(
            10.0,
            (2.0, 2.0, 7.0, 2.0, 6.0, 6.0, 5.0, 1.0),
        ),
        # first_fit 6, best_fit 5.
        "hard_train_1": make_instance(
            10.0,
            (8.0, 9.0, 5.0, 9.0, 1.0, 2.0, 9.0, 5.0),
        ),
        # first_fit 5, best_fit 4.
        "hard_train_2": make_instance(
            10.0,
            (6.0, 2.0, 5.0, 7.0, 3.0, 8.0, 1.0, 5.0),
        ),
        # first_fit 7, best_fit 6.
        "hard_train_3": make_instance(
            10.0,
            (5.0, 9.0, 3.0, 4.0, 7.0, 7.0, 3.0, 5.0, 7.0),
        ),
        # first_fit 6, best_fit 5.
        "hard_train_4": make_instance(
            10.0,
            (1.0, 3.0, 5.0, 5.0, 8.0, 2.0, 8.0, 5.0, 7.0),
        ),
        # first_fit 6, best_fit 5.
        "hard_train_5": make_instance(
            10.0,
            (9.0, 7.0, 2.0, 4.0, 2.0, 8.0, 2.0, 3.0, 8.0),
        ),
        # first_fit 8, best_fit 7.
        "hard_train_6": make_instance(
            10.0,
            (7.0, 2.0, 4.0, 7.0, 7.0, 9.0, 2.0, 7.0, 5.0, 6.0),
        ),
        # first_fit 7, best_fit 6.
        "hard_train_7": make_instance(
            10.0,
            (6.0, 5.0, 7.0, 3.0, 2.0, 5.0, 9.0, 7.0, 6.0, 3.0),
        ),
    }


def hard_validation() -> Dataset:
    """Held-out hard split using the same design principle as hard_train."""
    return {
        # first_fit 8, best_fit 7.
        "hard_validation_0": make_instance(
            10.0,
            (1.0, 8.0, 6.0, 7.0, 3.0, 7.0, 4.0, 7.0, 9.0, 8.0),
        ),
        # first_fit 7, best_fit 6.
        "hard_validation_1": make_instance(
            10.0,
            (4.0, 9.0, 3.0, 3.0, 6.0, 9.0, 8.0, 2.0, 4.0, 8.0, 2.0),
        ),
        # first_fit 8, best_fit 7.
        "hard_validation_2": make_instance(
            10.0,
            (5.0, 9.0, 7.0, 7.0, 7.0, 2.0, 9.0, 9.0, 3.0, 5.0, 2.0),
        ),
        # first_fit 6, best_fit 5.
        "hard_validation_3": make_instance(
            10.0,
            (1.0, 4.0, 9.0, 6.0, 1.0, 6.0, 1.0, 7.0, 5.0, 2.0, 4.0),
        ),
        # first_fit 6, best_fit 5.
        "hard_validation_4": make_instance(
            10.0,
            (9.0, 5.0, 7.0, 1.0, 9.0, 2.0, 1.0, 7.0, 3.0, 1.0, 1.0, 4.0),
        ),
        # first_fit 8, best_fit 7.
        "hard_validation_5": make_instance(
            10.0,
            (6.0, 5.0, 4.0, 9.0, 8.0, 9.0, 1.0, 2.0, 6.0, 8.0, 4.0, 4.0),
        ),
        # first_fit 7, best_fit 6.
        "hard_validation_6": make_instance(
            10.0,
            (2.0, 1.0, 2.0, 6.0, 9.0, 2.0, 5.0, 5.0, 2.0, 5.0, 8.0, 7.0),
        ),
        # first_fit 9, best_fit 8.
        "hard_validation_7": make_instance(
            10.0,
            (6.0, 8.0, 2.0, 4.0, 7.0, 7.0, 3.0, 2.0, 1.0, 4.0, 9.0, 9.0, 7.0),
        ),
    }


def or3_dataset() -> Dataset:
    import bin_packing_utils

    return bin_packing_utils.datasets["OR3"]


def get_train_dataset(experiment: Experiment) -> Dataset:
    if experiment == "tiny":
        return tiny_train()
    if experiment == "small":
        return small_train()
    if experiment == "medium":
        return medium_train()
    if experiment == "hard":
        return hard_train()
    if experiment == "or3":
        return or3_dataset()
    raise ValueError(f"Unsupported experiment: {experiment!r}")


def get_validation_dataset(experiment: Experiment) -> Dataset:
    if experiment == "tiny":
        return tiny_validation()
    if experiment == "small":
        return small_validation()
    if experiment == "medium":
        return medium_validation()
    if experiment == "hard":
        return hard_validation()
    if experiment == "or3":
        return or3_dataset()
    raise ValueError(f"Unsupported experiment: {experiment!r}")


def get_funsearch_inputs(experiment: Experiment) -> dict[str, Dataset]:
    if experiment == "or3":
        return {"OR3": or3_dataset()}
    return {
        f"{experiment}_train": get_train_dataset(experiment),
    }
