"""Mix random moves with the best known ones."""
from brain import Features
from directions import Direction
from network import choose_best
from settings import Training
from training import FULL_EXPLORATION, Trainer


def calculate_chance(training: Training, steps: int) -> float:
    """The chance falls in a straight line down to the floor."""
    share = steps / (training.decay * training.steps)
    chance = FULL_EXPLORATION - share * (FULL_EXPLORATION - training.floor)
    return max(chance, training.floor)


def pick_direction(trainer: Trainer, state: Features, steps: int) -> Direction:
    """A random move can also be the best one."""
    chance = calculate_chance(trainer.settings.training, steps)
    if trainer.explore.random() < chance:
        return trainer.explore.choice(tuple(Direction))
    return choose_best(trainer.networks.online, state)
