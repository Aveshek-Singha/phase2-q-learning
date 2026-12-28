"""Describe a training run, its random streams and its record."""
from collections.abc import Callable
from enum import StrEnum
from random import Random
from typing import NamedTuple

from torch import nn

from brain import Memory, Networks, Pendings
from settings import Settings
from shuttle import World

type Clock = Callable[[], float]
FULL_EXPLORATION = 1.0
# One log line covers this many runs.
LOG_RUNS = 100
# One thread is faster than several for a network this small.
THREADS = 1
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


class Stream(StrEnum):
    """Separate random numbers, so one use never shifts another."""

    WORLD = "world"
    EXPLORE = "explore"
    REPLAY = "replay"


class Stop(StrEnum):
    """The configured limits that can end the training."""

    STEPS = "steps"
    COLLISIONS = "collisions"
    TIME = "time"


type Stops = tuple[Stop, ...]


class Timer(NamedTuple):
    clock: Clock
    start: float


class Tally(NamedTuple):
    """Totals since the start of the training.

    Rewards add up what all couriers earned and paid. Cut-offs count
    the reward sums below the advised range. Loss adds up the losses of
    all updates.
    """

    steps: int = 0
    collisions: int = 0
    deliveries: int = 0
    rewards: int = 0
    cut_offs: int = 0
    updates: int = 0
    loss: float = 0.0


class Trainer(NamedTuple):
    """The parts that stay the same objects during the training."""

    settings: Settings
    networks: Networks
    memory: Memory
    worlds: Random
    explore: Random
    timer: Timer


class Progress(NamedTuple):
    """The state between two turns."""

    world: World
    pendings: Pendings
    tally: Tally


# The totals after every run. The first entry is empty.
type History = tuple[Tally, ...]


class Record(NamedTuple):
    """The trained network, its history and the limits it reached."""

    network: nn.Sequential
    history: History
    seconds: float
    stops: Stops
