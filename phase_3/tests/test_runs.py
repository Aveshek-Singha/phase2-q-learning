"""Check the length of a run and its last results."""
from unittest import TestCase

from coach import describe
from rules import COURIER_IDS
from runs import finish_run, play_run
from starts import draw_movers, draw_world
from tests.practice import (
    PUNISHED, SHORT, begin, create_clock, create_short,
)
from tests.scenes import OUTBOUND, place_couriers
from trainer import create_stream
from training import Stream, Tally


class Runs(TestCase):
    def test_run_starts_in_a_new_random_world(self) -> None:
        trainer = create_short(SHORT._replace(rounds=1))
        world = draw_world(create_stream(17, Stream.WORLD))
        play_run(trainer, Tally())
        seen = [item.choice.state for item in trainer.memory.transitions]
        views = [describe(world, mover) for mover in COURIER_IDS]
        self.assertEqual(seen, views)

    def test_worlds_and_turn_orders_share_a_stream(self) -> None:
        trainer, stream = create_short(), create_stream(17, Stream.WORLD)
        draw_world(stream)
        self.assertEqual(len(tuple(draw_movers(stream, rounds=3))), 12)
        play_run(trainer, Tally())
        self.assertEqual(trainer.worlds.random(), stream.random())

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
