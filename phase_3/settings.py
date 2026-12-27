"""Immutable settings that config.json supplies."""
from typing import NamedTuple, TypeVar


class Rewards(NamedTuple):
    move: int
    pickup: int
    delivery: int
    collision: int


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


class Settings(NamedTuple):
    rewards: Rewards
    learning: Learning


class ConfigurationError(ValueError):
    """A setting or a request to the environment is invalid."""


REWARDS_KEY, LEARNING_KEY = Settings._fields
Model = TypeVar("Model", Rewards, Learning)
type Number = int | float
type Json = Number | str | None | list[Json] | dict[str, Json]
type Section = dict[str, Json]
type Pairs = list[tuple[str, Json]]
# A field for a float also accepts a whole number.
KINDS: dict[type[Number], tuple[type[Number], ...]] = {
    int: (int,), float: (int, float),
}
