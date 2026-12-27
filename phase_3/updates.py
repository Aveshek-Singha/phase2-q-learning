"""Learn from stored transitions after every step."""
from learner import sync_target, update_online
from replay import draw_batch, is_ready
from tallies import count_update
from training import Tally, Trainer


def replay_batch(trainer: Trainer) -> float:
    learning = trainer.settings.learning
    batch = draw_batch(trainer.memory, learning)
    return update_online(trainer.networks, batch, learning)


def learn(trainer: Trainer, tally: Tally) -> Tally:
    """Update once per step as soon as the memory is ready."""
    if tally.steps % trainer.settings.training.sync == 0:
        sync_target(trainer.networks)
    if is_ready(trainer.memory, trainer.settings.learning):
        return count_update(tally, replay_batch(trainer))
    return tally
