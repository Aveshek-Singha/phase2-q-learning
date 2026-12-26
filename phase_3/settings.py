"""Immutable settings that config.json supplies."""
from typing import NamedTuple


class Rewards(NamedTuple):
    move: int
    pickup: int
    delivery: int
    collision: int


class Settings(NamedTuple):
    rewards: Rewards


[REWARDS_KEY] = Settings._fields


class ConfigurationError(ValueError):
    """A setting or a request to the environment is invalid."""


type Json = int | float | str | None | list[Json] | dict[str, Json]
type Section = dict[str, Json]
type Pairs = list[tuple[str, Json]]
