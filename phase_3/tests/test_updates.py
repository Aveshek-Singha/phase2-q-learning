"""Check when the networks learn and when the target follows."""
from unittest import TestCase

from replay import remember
from tests.lessons import create_transition, set_values
from tests.practice import create_short
from tests.weights import copy_weights, is_same
from training import Tally, Trainer
from updates import learn


def fill_memory(count: int) -> Trainer:
    trainer = create_short()
    for reward in range(count):
        remember(trainer.memory, create_transition(reward))
    return trainer


def has_learned(trainer: Trainer) -> bool:
    """Tell whether one step changes the online weights."""
    before = copy_weights(trainer.networks.online)
    learn(trainer, Tally(steps=1))
    return not is_same(before, copy_weights(trainer.networks.online))


def is_synced(steps: int) -> bool:
    """Tell whether this step copies the online network."""
    trainer = create_short()
    set_values(trainer.networks.online, (1, 2, 3, 4))
    learn(trainer, Tally(steps=steps))
    return is_same(*map(copy_weights, trainer.networks[:2]))


class Updates(TestCase):
    def test_updates_start_when_the_memory_is_ready(self) -> None:
        self.assertFalse(has_learned(fill_memory(2)))
        self.assertTrue(has_learned(fill_memory(3)))

    def test_every_update_is_counted_with_its_loss(self) -> None:
        self.assertEqual(learn(fill_memory(2), Tally(1)), Tally(1))
        tally = learn(fill_memory(3), Tally(1))
        self.assertEqual(tally.updates, 1)
        self.assertGreater(tally.loss, 0)

    def test_target_follows_every_fifth_step(self) -> None:
        synced = [steps for steps in range(1, 13) if is_synced(steps)]
        self.assertEqual(synced, [5, 10])
