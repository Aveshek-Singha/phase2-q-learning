"""Prepare the random streams, the memory and the networks."""
from random import Random

from budget import start_timer
from learner import create_networks
from replay import create_memory
from settings import Settings
from training import Clock, Stream, Trainer


def create_stream(seed: int, name: Stream) -> Random:
    return Random(f"{seed} {name}")


# The timer starts first, so it covers the whole training.
def create_trainer(settings: Settings, clock: Clock) -> Trainer:
    timer, learning = start_timer(clock), settings.learning
    streams = (create_stream(learning.seed, name) for name in Stream)
    worlds, explore, replay = streams
    memory = create_memory(learning, replay)
    networks = create_networks(learning)
    return Trainer(settings, networks, memory, worlds, explore, timer)
