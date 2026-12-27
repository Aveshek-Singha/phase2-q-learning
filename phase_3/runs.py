"""Play one run from a new start until its last round or a limit."""
from collections.abc import Iterator
from functools import partial, reduce

from budget import list_stops
from coach import play_turn, store_result
from pending import NOTHING
from rules import COURIER_IDS
from starts import draw_order, draw_world
from training import Progress, Tally, Trainer


def list_movers(trainer: Trainer) -> Iterator[int]:
    for _ in range(trainer.settings.training.rounds):
        yield from draw_order(trainer.worlds)


def close_choice(trainer: Trainer, progress: Progress, mover: int) -> Progress:
    """Store the last choice, although no later turn follows."""
    return progress._replace(tally=store_result(trainer, progress, mover))


def finish_run(trainer: Trainer, progress: Progress) -> Tally:
    close = partial(close_choice, trainer)
    return reduce(close, COURIER_IDS, progress).tally


def continue_run(trainer: Trainer, progress: Progress, mover: int) -> Progress:
    """Check the limits before every turn, not only between runs."""
    if list_stops(trainer, progress.tally):
        return progress
    return play_turn(trainer, progress, mover)


def play_run(trainer: Trainer, tally: Tally) -> Tally:
    start = Progress(draw_world(trainer.worlds), NOTHING, tally)
    play = partial(continue_run, trainer)
    return finish_run(trainer, reduce(play, list_movers(trainer), start))
