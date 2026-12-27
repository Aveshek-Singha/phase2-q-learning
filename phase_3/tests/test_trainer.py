"""Check the start of a training."""
from itertools import product
from random import Random
from unittest import TestCase

from tests.practice import create_clock, create_short
from trainer import create_stream
from training import Stream


def draw_numbers(random: Random) -> tuple[float, ...]:
    return tuple(random.random() for _ in range(3))


class Start(TestCase):
    def test_streams_differ_by_name_and_seed(self) -> None:
        pairs = product((17, 18), Stream)
        streams = (create_stream(*pair) for pair in pairs)
        self.assertEqual(len(set(map(draw_numbers, streams))), 6)

    def test_every_part_has_its_own_stream(self) -> None:
        trainer = create_short()
        used = trainer.worlds, trainer.explore, trainer.memory.random
        expected = [draw_numbers(create_stream(17, name)) for name in Stream]
        self.assertEqual(list(map(draw_numbers, used)), expected)

    def test_training_starts_empty(self) -> None:
        trainer = create_short(clock=create_clock(3))
        self.assertEqual(len(trainer.memory.transitions), 0)
        self.assertEqual(trainer.timer.start, 3)
