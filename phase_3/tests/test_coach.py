"""Check the choice of one courier and the reward it gets."""
from unittest import TestCase

from brain import Choice, Features, Transition
from coach import describe, make_choice, play_turn, store_result
from directions import Direction
from encoding import encode
from shuttle import Observation
from tests.lessons import EAST_CHOICE, set_values
from tests.practice import PUNISHED, SHORT, begin, create_short
from tests.scenes import EMPTY, OUTBOUND, RETURNING, place_couriers
from training import Tally, Trainer

WORLD = place_couriers(OUTBOUND, RETURNING)
FIRST, SECOND = 0, 1


class Results(TestCase):
    def test_courier_describes_only_its_own_view(self) -> None:
        view = Observation(12, pickup=10, dropoff=14, has_item=EMPTY)
        self.assertEqual(describe(WORLD, SECOND), encode(view))

    def test_first_turn_has_no_result(self) -> None:
        trainer = create_short()
        tally = store_result(trainer, begin(WORLD), FIRST)
        self.assertEqual(tally, Tally())
        self.assertEqual(len(trainer.memory.transitions), 0)

    def test_result_is_stored_with_the_new_view(self) -> None:
        trainer = create_short()
        progress = begin(WORLD)._replace(pendings=(None, PUNISHED, None, None))
        tally = store_result(trainer, progress, SECOND)
        self.assertEqual(tally, Tally(cut_offs=1))
        expected = Transition(EAST_CHOICE, -50, describe(WORLD, SECOND))
        self.assertEqual(list(trainer.memory.transitions), [expected])


def list_views(trainer: Trainer) -> list[tuple[Features, Features]]:
    """List what the couriers saw before and after every choice."""
    stored = trainer.memory.transitions
    return [(item.choice.state, item.following) for item in stored]


class Turns(TestCase):
    def test_random_moves_end_with_the_steps(self) -> None:
        trainer = create_short(SHORT._replace(floor=0))
        set_values(trainer.networks.online, (0, 1, 0, 0))
        late = begin(WORLD)._replace(tally=Tally(steps=SHORT.steps))
        choices = {make_choice(trainer, late, FIRST) for _ in range(20)}
        south = Choice(describe(WORLD, FIRST), Direction.SOUTH)
        self.assertEqual(choices, {south})

    def test_turn_keeps_the_count_of_the_result(self) -> None:
        progress = begin(WORLD)._replace(pendings=(PUNISHED,) * 4)
        result = play_turn(create_short(), progress, FIRST)
        self.assertEqual(result.tally.cut_offs, 1)

    def test_choice_is_stored_at_the_next_own_turn(self) -> None:
        trainer = create_short()
        first = play_turn(trainer, begin(WORLD), FIRST)
        other = play_turn(trainer, first, SECOND)
        play_turn(trainer, other, FIRST)
        views = describe(WORLD, FIRST), describe(other.world, FIRST)
        self.assertEqual(list_views(trainer), [views])
