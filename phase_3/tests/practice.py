"""Share a short training and a clock that the tests control."""
from itertools import chain, repeat

from brain import Pending
from configuration import SETTINGS
from pending import NOTHING
from settings import Training
from shuttle import World
from tests.lessons import EAST_CHOICE, LEARNING
from trainer import create_trainer
from training import Clock, Progress, Tally, Trainer

SHORT = Training(
    rounds=3, sync=5, floor=0.1, decay=0.5, steps=40, collisions=100,
    seconds=60,
)

# A courier with more losses than the advised range allows.
PUNISHED = Pending(EAST_CHOICE, reward=-60)


def create_clock(*times: float) -> Clock:
    """Show these times one after another and stay at the last."""
    return chain(times, repeat(times[-1])).__next__


def stand_still() -> float:
    return 0.0


def create_short(
    training: Training = SHORT, clock: Clock = stand_still
) -> Trainer:
    settings = SETTINGS._replace(learning=LEARNING, training=training)
    return create_trainer(settings, clock)


def begin(world: World) -> Progress:
    """Nobody has acted yet."""
    return Progress(world, NOTHING, Tally())
