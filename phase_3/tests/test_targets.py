"""Check the target values and the loss against hand calculations."""
from unittest import TestCase

import torch

from brain import Features, Networks
from learner import create_networks
from replay import create_batch
from targets import calculate_loss, calculate_targets
from tests.lessons import (
    AFTER, LEARNING, NEXT_VALUES, OWN_VALUES, SEEN, create_fixed,
    create_transition,
)

GAMMA = LEARNING.gamma
BATCH = create_batch([create_transition(-1)])
# This courier sees the same state again at its next turn.
STAYING = create_transition(9)._replace(following=SEEN)


def find_top(networks: Networks, state: Features) -> float:
    values: list[float] = networks.target(torch.tensor(state)).tolist()
    return max(values)


class Values(TestCase):
    def test_target_uses_the_best_next_value(self) -> None:
        networks = create_fixed(OWN_VALUES, NEXT_VALUES)
        targets = calculate_targets(networks, BATCH, GAMMA)
        self.assertAlmostEqual(targets.item(), 2.2, places=6)

    def test_each_row_uses_its_own_next_state(self) -> None:
        networks = create_networks(LEARNING)
        after, seen = find_top(networks, AFTER), find_top(networks, SEEN)
        batch = create_batch([create_transition(-1), STAYING])
        targets = calculate_targets(networks, batch, GAMMA).tolist()
        self.assertAlmostEqual(targets[0], -1 + GAMMA * after, places=5)
        self.assertAlmostEqual(targets[1], 9 + GAMMA * seen, places=5)

    def test_loss_is_the_mean_square_of_the_gap(self) -> None:
        batch = create_batch([create_transition(-1), create_transition(9)])
        networks = create_fixed(OWN_VALUES, NEXT_VALUES)
        loss = calculate_loss(networks, batch, GAMMA)
        expected = (0.2 ** 2 + 10.2 ** 2) / 2
        self.assertAlmostEqual(loss.item(), expected, places=4)
