"""Immutable settings that config.json supplies."""
from typing import NamedTuple, TypeVar


class Rewards(NamedTuple):
    move: int
    pickup: int
    delivery: int
    collision: int
    blocked: int = -3


class Learning(NamedTuple):
    """Settings of the network, the replay memory and the updates."""

    seed: int
    hidden: int
    gamma: float
    learning_rate: float
    max_gradient: float
    capacity: int
    warm_up: int
    batch: int


class Training(NamedTuple):
    """The run plan, the random moves and the points to stop at.

    A run gives every courier this many rounds from a new start. The
    chance of a random move falls to the floor within the decay share
    of all steps.
    """

    rounds: int
    sync: int
    floor: float
    decay: float
    steps: int
    collisions: int
    seconds: float


class Settings(NamedTuple):
    rewards: Rewards
    learning: Learning
    training: Training


class ConfigurationError(ValueError):
    """A setting or a request to the environment is invalid."""


REWARDS_KEY, LEARNING_KEY, TRAINING_KEY = Settings._fields
Model = TypeVar("Model", Rewards, Learning, Training)
type Number = int | float
type Json = Number | str | None | list[Json] | dict[str, Json]
type Section = dict[str, Json]
type Pairs = list[tuple[str, Json]]
# A field for a float also accepts a whole number.
KINDS: dict[type[Number], tuple[type[Number], ...]] = {
    int: (int,), float: (int, float),
}
