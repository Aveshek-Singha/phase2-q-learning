"""Describe what the couriers remember and the networks they share."""
from collections import deque
from random import Random
from typing import NamedTuple

from torch import Tensor, nn, optim

from directions import Direction
from rules import COURIERS

# Three offsets, each with a number for the rows and the columns.
FEATURES = 6
type Features = tuple[float, ...]


class Choice(NamedTuple):
    """What one courier saw and the direction it chose."""

    state: Features
    direction: Direction


class Pending(NamedTuple):
    """A choice whose result is known only at the next own turn."""

    choice: Choice
    reward: int


# A courier without a turn so far has nothing pending.
type Pendings = tuple[Pending | None, ...]
NOTHING: Pendings = (None,) * COURIERS


class Transition(NamedTuple):
    """One finished experience for the replay memory."""

    choice: Choice
    reward: int
    following: Features


class Memory(NamedTuple):
    """The newest transitions and the generator that picks from them."""

    transitions: deque[Transition]
    random: Random


class Batch(NamedTuple):
    """Transitions as columns, one row for each."""

    states: Tensor
    actions: Tensor
    rewards: Tensor
    following: Tensor


class Networks(NamedTuple):
    """The online network learns. The target is a frozen copy."""

    online: nn.Sequential
    target: nn.Sequential
    optimizer: optim.Adam
