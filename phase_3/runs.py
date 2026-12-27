"""Play one run from a new start until its last round or a limit."""
from collections.abc import Iterator

from budget import list_stops
from coach import play_turn, store_result
from pending import NOTHING
from rules import COURIER_IDS
from starts import draw_order, draw_world
from training import Progress, Tally, Trainer


def list_movers(trainer: Trainer) -> Iterator[int]:
    for _ in range(trainer.settings.training.rounds):
        yield from draw_order(trainer.worlds)


def finish_run(trainer: Trainer, progress: Progress) -> Tally:
    """Store the last choices, although no later turn follows."""
    for mover in COURIER_IDS:
        tally = store_result(trainer, progress, mover)
        progress = progress._replace(tally=tally)
    return progress.tally


# The limits are checked before every turn, not only between runs.
def play_run(trainer: Trainer, tally: Tally) -> Tally:
    progress = Progress(draw_world(trainer.worlds), NOTHING, tally)
    for mover in list_movers(trainer):
        if list_stops(trainer, progress.tally):
            break
        progress = play_turn(trainer, progress, mover)
    return finish_run(trainer, progress)
