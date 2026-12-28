"""Check the shape of the network and the choice of a direction."""
from unittest import TestCase

import torch
from torch import nn

from brain import FEATURES
from directions import Direction
from network import choose_best, create_network, find_best
from tests.lessons import LEARNING, SEEN, set_values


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


def identity_network() -> nn.Sequential:
    layer = nn.Linear(FEATURES, len(Direction), bias=False)
    with torch.no_grad():
        layer.weight.copy_(torch.eye(len(Direction), FEATURES))
    return nn.Sequential(layer)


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
        network = identity_network()
        states = torch.eye(FEATURES)
        best = find_best(network, states).tolist()
        single = [choose_best(network, tuple(row)) for row in states.tolist()]
        self.assertEqual(best, single)
        self.assertGreater(len(set(single)), 1)
