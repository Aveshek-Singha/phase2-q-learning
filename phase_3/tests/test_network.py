"""Check the shape of the network and the choice of a direction."""
from unittest import TestCase

import torch
from torch import Tensor, nn

from brain import FEATURES
from directions import Direction
from learner import create_networks
from network import choose_best, create_network, find_best
from tests.lessons import LEARNING, SEED, SEEN, set_values


class Shape(TestCase):
    def test_layers(self) -> None:
        kinds = tuple(map(type, create_network(LEARNING)))
        hidden = nn.Linear, nn.ReLU
        self.assertEqual(kinds, (*hidden, *hidden, nn.Linear))

    def test_sizes_follow_the_settings(self) -> None:
        shapes = [
            tuple(weights.shape)
            for weights in create_network(LEARNING).parameters()
        ]
        inside = (8, FEATURES), (8,), (8, 8), (8,)
        self.assertEqual(shapes, [*inside, (4, 8), (4,)])


def draw_states() -> Tensor:
    torch.manual_seed(SEED)
    return torch.randn(50, FEATURES)


class Decision(TestCase):
    def test_highest_value_wins(self) -> None:
        network = create_network(LEARNING)
        for direction in Direction:
            values = torch.eye(len(Direction))[direction].tolist()
            set_values(network, tuple(values))
            self.assertIs(choose_best(network, SEEN), direction)

    def test_first_direction_wins_a_tie(self) -> None:
        network = create_network(LEARNING)
        set_values(network, (1, 2, 2, 0))
        self.assertIs(choose_best(network, SEEN), Direction.SOUTH)

    def test_rows_are_judged_separately(self) -> None:
        network = create_networks(LEARNING).online
        states = draw_states()
        best = find_best(network, states).tolist()
        single = [choose_best(network, tuple(row)) for row in states.tolist()]
        self.assertEqual(best, single)
        self.assertGreater(len(set(single)), 1)
