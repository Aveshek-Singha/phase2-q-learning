"""Check the DQN update against values worked out by hand."""
from unittest import TestCase

import torch

from brain import FEATURES
from learner import create_networks, sync_target, update_online
from replay import create_batch
from tests.lessons import (
    LEARNING, NEXT_VALUES, OWN_VALUES, create_fixed, create_transition,
)
from tests.weights import copy_weights, is_same, measure_gradient

BATCH = create_batch([create_transition(-1)])


class Updates(TestCase):
    def test_same_seed_gives_the_same_weights(self) -> None:
        first, second = create_networks(LEARNING), create_networks(LEARNING)
        other = create_networks(LEARNING._replace(seed=18))
        weights = copy_weights(first.online)
        self.assertTrue(is_same(weights, copy_weights(second.online)))
        self.assertFalse(is_same(weights, copy_weights(other.online)))

    def test_target_starts_as_a_copy(self) -> None:
        networks = create_networks(LEARNING)
        online, target = map(copy_weights, networks[:2])
        self.assertTrue(is_same(online, target))

    def test_update_leaves_the_target_alone(self) -> None:
        networks = create_networks(LEARNING)
        before = copy_weights(networks.target)
        update_online(networks, BATCH, LEARNING)
        self.assertTrue(is_same(before, copy_weights(networks.target)))
        self.assertFalse(is_same(before, copy_weights(networks.online)))

    def test_sync_copies_the_online_network(self) -> None:
        networks = create_networks(LEARNING)
        update_online(networks, BATCH, LEARNING)
        updated = copy_weights(networks.online)
        sync_target(networks)
        self.assertTrue(is_same(updated, copy_weights(networks.target)))

    def test_only_the_chosen_direction_moves(self) -> None:
        networks = create_fixed(OWN_VALUES, NEXT_VALUES)
        update_online(networks, BATCH, LEARNING)
        values = networks.online(torch.zeros(FEATURES)).tolist()
        self.assertEqual([values[0], values[1], values[3]], [7, 9, 5])
        self.assertAlmostEqual(values[2], 2.01, places=5)

    def test_repeated_updates_reach_the_target(self) -> None:
        networks = create_fixed(OWN_VALUES, NEXT_VALUES)
        losses = [update_online(networks, BATCH, LEARNING) for _ in range(300)]
        self.assertAlmostEqual(losses[0], 0.04, places=5)
        self.assertLess(losses[-1], 0.001)


class Gradient(TestCase):
    def test_long_gradient_is_shortened(self) -> None:
        networks = create_networks(LEARNING)
        batch = create_batch([create_transition(50)])
        update_online(networks, batch, LEARNING._replace(max_gradient=0.5))
        length = measure_gradient(networks.online)
        self.assertAlmostEqual(length, 0.5, places=4)

    def test_broken_numbers_stop_the_training(self) -> None:
        networks = create_fixed((float("nan"),) * 4, NEXT_VALUES)
        with self.assertRaisesRegex(RuntimeError, "non-finite"):
            update_online(networks, BATCH, LEARNING)
