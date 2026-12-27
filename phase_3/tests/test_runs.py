"""Check the length of a run and its last results."""
from unittest import TestCase

from coach import describe
from rules import COURIER_IDS
from runs import finish_run, list_movers, play_run
from starts import draw_world
from tests.practice import (
    PUNISHED, SHORT, begin, create_clock, create_short,
)
from tests.scenes import OUTBOUND, place_couriers
from trainer import create_stream
from training import Stream, Tally


class Rounds(TestCase):
    def test_every_round_has_one_turn_for_each_courier(self) -> None:
        movers = tuple(list_movers(create_short()))
        rounds = [sorted(movers[start:start + 4]) for start in (0, 4, 8)]
        self.assertEqual(len(movers), 12)
        self.assertEqual(rounds, [[0, 1, 2, 3]] * 3)


class Runs(TestCase):
    def test_run_starts_in_a_new_random_world(self) -> None:
        trainer = create_short(SHORT._replace(rounds=1))
        world = draw_world(create_stream(17, Stream.WORLD))
        play_run(trainer, Tally())
        seen = [item.choice.state for item in trainer.memory.transitions]
        views = [describe(world, mover) for mover in COURIER_IDS]
        self.assertEqual(seen, views)

    def test_every_last_result_is_counted(self) -> None:
        progress = begin(place_couriers(OUTBOUND))
        punished = progress._replace(pendings=(PUNISHED,) * 4)
        tally = finish_run(create_short(), punished)
        self.assertEqual(tally, Tally(cut_offs=4))

    def test_every_choice_is_stored(self) -> None:
        trainer = create_short()
        tally = play_run(trainer, Tally())
        self.assertEqual(tally.steps, 12)
        self.assertEqual(len(trainer.memory.transitions), 12)

    def test_totals_continue(self) -> None:
        tally = play_run(create_short(), Tally(steps=5, deliveries=50))
        self.assertEqual(tally.steps, 17)
        self.assertGreaterEqual(tally.deliveries, 50)

    def test_run_ends_in_the_middle_at_a_limit(self) -> None:
        trainer = create_short(SHORT._replace(steps=7))
        self.assertEqual(play_run(trainer, Tally()).steps, 7)
        self.assertEqual(len(trainer.memory.transitions), 7)

    def test_run_ends_when_time_is_up(self) -> None:
        trainer = create_short(clock=create_clock(0, 1, 59, 60))
        self.assertEqual(play_run(trainer, Tally()).steps, 2)
