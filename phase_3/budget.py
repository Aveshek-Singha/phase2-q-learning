"""Stop the training before it reaches a limit of the assignment."""
from itertools import compress

from training import Clock, Stop, Stops, Tally, Timer, Trainer


def start_timer(clock: Clock) -> Timer:
    return Timer(clock, clock())


def measure_seconds(timer: Timer) -> float:
    return timer.clock() - timer.start


def list_stops(trainer: Trainer, tally: Tally) -> Stops:
    """List the limits that were reached. An empty list means go on."""
    limits = trainer.settings.training
    has_all_steps = tally.steps >= limits.steps
    is_costly = tally.collisions >= limits.collisions
    is_late = measure_seconds(trainer.timer) >= limits.seconds
    return tuple(compress(Stop, (has_all_steps, is_costly, is_late)))
