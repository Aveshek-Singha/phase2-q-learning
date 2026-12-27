"""Check what the memory keeps and how batches are drawn."""
from collections import Counter
from itertools import chain
from random import Random
from unittest import TestCase

import torch

from brain import Choice, Memory, Transition
from directions import Direction
from replay import create_batch, create_memory, draw_batch, is_ready, remember
from tests.lessons import AFTER, LEARNING, SEED, SEEN, create_transition

DRAWS = 3_000


def fill_memory(count: int, capacity: int) -> Memory:
    """Store transitions whose rewards number them from zero."""
    settings = LEARNING._replace(capacity=capacity)
    memory = create_memory(settings, Random(SEED))
    for number in range(count):
        remember(memory, create_transition(number))
    return memory


def draw_rewards(count: int) -> list[list[float]]:
    """Draw many batches from a full memory of this size."""
    memory = fill_memory(count, count)
    batches = (draw_batch(memory, LEARNING) for _ in range(DRAWS))
    return [batch.rewards.tolist() for batch in batches]


class Storage(TestCase):
    def test_full_memory_drops_the_oldest(self) -> None:
        kept = [item.reward for item in fill_memory(5, 3).transitions]
        self.assertEqual(kept, [2, 3, 4])

    def test_ready_after_the_warm_up(self) -> None:
        self.assertFalse(is_ready(fill_memory(2, 5), LEARNING))
        self.assertTrue(is_ready(fill_memory(3, 5), LEARNING))


class Batches(TestCase):
    def test_columns_keep_their_rows(self) -> None:
        south = Transition(Choice(AFTER, Direction.SOUTH), 9, SEEN)
        batch = create_batch([create_transition(-11), south])
        self.assertEqual(batch.states.tolist(), [list(SEEN), list(AFTER)])
        self.assertEqual(batch.actions.tolist(), [[2], [1]])
        self.assertEqual(batch.rewards.tolist(), [-11, 9])
        self.assertEqual(batch.following.tolist(), [list(AFTER), list(SEEN)])

    def test_number_types_fit_the_network(self) -> None:
        batch = create_batch([create_transition(1)])
        kinds = [column.dtype for column in batch]
        numbers = torch.float32
        self.assertEqual(kinds, [numbers, torch.int64, numbers, numbers])

    def test_same_seed_draws_the_same_batch(self) -> None:
        first, second = draw_rewards(9), draw_rewards(9)
        self.assertEqual(first, second)

    def test_a_batch_never_repeats_a_transition(self) -> None:
        self.assertEqual({len(set(pair)) for pair in draw_rewards(6)}, {2})

    def test_every_transition_is_equally_likely(self) -> None:
        counts = Counter(chain.from_iterable(draw_rewards(6)))
        self.assertEqual(sorted(counts), [0, 1, 2, 3, 4, 5])
        self.assertGreater(min(counts.values()), 850)
        self.assertLess(max(counts.values()), 1_150)
