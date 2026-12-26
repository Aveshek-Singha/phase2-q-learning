"""Immutable settings for each stage."""

from pathlib import Path
from typing import NamedTuple, TypeVar


class Transport(NamedTuple):
    size: int
    goal: int
    seed: int
    episodes: int
    checkpoint: int
    test_limit: int
    cap_factor: int
    alpha: float
    gamma: float
    decay: int
    floor: float
    move: int
    pickup: int
    delivery: int


class Rovers(NamedTuple):
    size: int
    pads: tuple[int, int]
    sites: tuple[int, int]
    lake: int
    per_type: int
    delay_choices: int
    window: int
    windows: int
    interval: int
    seed: int
    alpha: float
    gamma: float
    decay: float
    floor: float
    flip: float
    move: int
    wait: int
    damage: int
    pickup: int
    delivery: int


class Evaluation(NamedTuple):
    seeds: tuple[int, ...]
    ticks: int
    progress_seed: int
    progress_ticks: int
    diagnostics: tuple[float, ...]
    min_trips: int


class Experiment(NamedTuple):
    """Short runs compare the settings. New seeds confirm the best."""

    gammas: tuple[float, ...]
    seeds: tuple[int, ...]
    confirm_seeds: tuple[int, ...]
    screen_windows: int


class Settings(NamedTuple):
    transport: Transport
    rovers: Rovers
    evaluation: Evaluation
    experiment: Experiment


class ConfigurationError(ValueError):
    """An experiment setting is invalid."""


ROOT = Path(__file__).resolve().parent
TEST_DIRECTORY = ROOT / "tests"
CONFIG = ROOT / "config.json"
Model = TypeVar("Model", Transport, Rovers, Evaluation, Experiment)
type Number = int | float
type Field = Number | tuple[Number, ...]
type Json = Number | str | None | list[Json] | dict[str, Json]
type RawSection = dict[str, Json]
type Pairs = list[tuple[str, Json]]

BOARD_KEY, LAKE_KEY, TEST_KEY, STUDY_KEY = Settings._fields
MIN_BOARD_SIZE = 2
LAKE_LAYOUT = (5, 12)
ENDPOINTS = ((10, 2), (14, 22))
MAX_EPISODES = 20_000
LIMIT = 10
