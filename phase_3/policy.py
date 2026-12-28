"""Freeze the trained network into one direction per observation."""
from itertools import product
from types import MappingProxyType

import torch
from torch import nn

from cases import list_layouts
from directions import Direction
from encoding import encode, physical
from exam import Policy
from network import find_best
from rules import CELLS
from shuttle import LOADS, Observation


def list_observations() -> tuple[Observation, ...]:
    """Combine every layout with every cell and load of a courier."""
    situations = product(list_layouts(), range(CELLS), LOADS)
    return tuple(
        Observation(cell, *layout, has_item)
        for layout, cell, has_item in situations
    )


def freeze(network: nn.Sequential) -> Policy:
    """Nobody can change the result, and nothing in it is random."""
    observations = list_observations()
    states = torch.tensor(tuple(map(encode, observations)))
    directions = map(Direction, find_best(network, states).tolist())
    actions = map(physical, observations, directions)
    return MappingProxyType(dict(zip(observations, actions, strict=True)))
