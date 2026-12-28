"""Check that the frozen policy repeats the choices of the network."""
from types import MappingProxyType
from unittest import TestCase

from directions import Direction
from encoding import encode, physical
from learner import create_networks
from network import choose_best
from policy import freeze, list_observations
from rules import OBSERVATIONS
from shuttle import Observation
from tests.lessons import LEARNING, set_values

# A prime step visits different cells, layouts and loads.
STEP = 97


class Observations(TestCase):
    def test_every_situation_occurs_once(self) -> None:
        observations = list_observations()
        self.assertEqual(len(observations), OBSERVATIONS)
        self.assertEqual(len(set(observations)), OBSERVATIONS)
        self.assertIn(Observation(3, 24, 0, True), observations)


class Freezing(TestCase):
    def test_policy_equals_the_network(self) -> None:
        network = create_networks(LEARNING).online
        policy, sample = freeze(network), list_observations()[::STEP]
        best = (choose_best(network, encode(s)) for s in sample)
        choices = list(map(physical, sample, best))
        self.assertEqual([policy[seen] for seen in sample], choices)
        self.assertGreater(len(set(choices)), 1)

    def test_every_observation_has_a_direction(self) -> None:
        policy = freeze(create_networks(LEARNING).online)
        self.assertEqual(tuple(policy), list_observations())

    def test_policy_cannot_change(self) -> None:
        policy = freeze(create_networks(LEARNING).online)
        self.assertIsInstance(policy, MappingProxyType)

    def test_later_changes_do_not_reach_the_policy(self) -> None:
        network = create_networks(LEARNING).online
        set_values(network, (0, 0, 1, 0))
        policy = freeze(network)
        set_values(network, (1, 0, 0, 0))
        for obs, actual in policy.items():
            self.assertEqual(actual, physical(obs, Direction.EAST))
