"""Keep the newest transitions and draw random batches from them.

The memory changes in place. Copying 20,000 entries in every step would
be too slow.
"""
from collections import deque
from random import Random

import torch

from brain import Batch, Memory, Transition
from settings import Learning


def create_memory(learning: Learning, random: Random) -> Memory:
    return Memory(deque(maxlen=learning.capacity), random)


def remember(memory: Memory, transition: Transition) -> None:
    """A full memory drops its oldest entry."""
    memory.transitions.append(transition)


def is_ready(memory: Memory, learning: Learning) -> bool:
    return len(memory.transitions) >= learning.warm_up


def create_batch(items: list[Transition]) -> Batch:
    choices, rewards, following = zip(*items, strict=True)
    states, directions = zip(*choices, strict=True)
    return Batch(
        torch.tensor(states), torch.tensor(directions).unsqueeze(1),
        torch.tensor(rewards, dtype=torch.float32), torch.tensor(following),
    )


def draw_batch(memory: Memory, learning: Learning) -> Batch:
    """Every stored transition is equally likely."""
    items = memory.random.sample(memory.transitions, learning.batch)
    return create_batch(items)
