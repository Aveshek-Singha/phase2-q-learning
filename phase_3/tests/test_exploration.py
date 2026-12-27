"""Check how often the couriers move at random."""
from collections import Counter
from unittest import TestCase

from directions import Direction
from exploration import calculate_chance, pick_direction
from tests.lessons import SEEN, set_values
from tests.practice import SHORT, create_short

DRAWS = 4_000


def count_picks(steps: int) -> Counter[Direction]:
    """Draw many moves while the network prefers south."""
    trainer = create_short()
    set_values(trainer.networks.online, (0, 1, 0, 0))
    picks = (pick_direction(trainer, SEEN, steps) for _ in range(DRAWS))
    return Counter(picks)


class Chance(TestCase):
    def test_falls_in_a_line_down_to_the_floor(self) -> None:
        chances = [calculate_chance(SHORT, step) for step in (0, 10, 20, 40)]
        for chance, expected in zip(chances, (1, 0.55, 0.1, 0.1)):
            self.assertAlmostEqual(chance, expected)


class Picks(TestCase):
    def test_first_moves_are_random(self) -> None:
        counts = count_picks(0)
        self.assertEqual(set(counts), set(Direction))
        self.assertGreater(min(counts.values()), 900)
        self.assertLess(max(counts.values()), 1_100)

    def test_later_moves_mostly_follow_the_network(self) -> None:
        share = count_picks(SHORT.steps)[Direction.SOUTH] / DRAWS
        self.assertAlmostEqual(share, 0.925, delta=0.015)
