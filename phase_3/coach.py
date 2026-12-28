"""Let one courier act and store what its last choice earned."""
from brain import Choice, Features
from encoding import encode, physical
from exploration import pick_direction
from pending import finish_pending, start_pending
from replay import remember
from shuttle import Action, World
from tallies import count_result, count_turn
from training import Progress, Tally, Trainer
from turns import observe, take_turn
from updates import learn


def describe(world: World, mover: int) -> Features:
    """Only what this courier sees reaches the network."""
    return encode(observe(world, mover))


def store_result(trainer: Trainer, progress: Progress, mover: int) -> Tally:
    pending = progress.pendings[mover]
    if pending is None:
        return progress.tally
    following = describe(progress.world, mover)
    remember(trainer.memory, finish_pending(pending, following))
    return count_result(progress.tally, pending)


def make_choice(trainer: Trainer, progress: Progress, mover: int) -> Choice:
    state = describe(progress.world, mover)
    direction = pick_direction(trainer, state, progress.tally.steps)
    return Choice(state, direction)


def world_action(world: World, mover: int, choice: Choice) -> Action:
    return Action(mover, physical(observe(world, mover), choice.direction))


def act(trainer: Trainer, progress: Progress, mover: int) -> Progress:
    choice = make_choice(trainer, progress, mover)
    action = world_action(progress.world, mover, choice)
    turn = take_turn(trainer.settings.rewards, progress.world, action)
    pendings = start_pending(progress.pendings, choice, turn)
    return Progress(turn.world, pendings, count_turn(progress.tally, turn))


def play_turn(trainer: Trainer, progress: Progress, mover: int) -> Progress:
    """Finish the last choice of the courier and make the next one."""
    tally = store_result(trainer, progress, mover)
    acted = act(trainer, progress._replace(tally=tally), mover)
    return acted._replace(tally=learn(trainer, acted.tally))
