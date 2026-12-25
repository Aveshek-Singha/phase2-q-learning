"""Let every rover act and learn from one shared Q-table."""
from functools import partial, reduce

from fleet import Actions, Slot, Stream
from learning import learn_turn
from mission import advance, create_mission, create_stream
from rovers import encode_rover
from settings import Rovers
from tabular import calculate_epsilon, choose
from tallies import add_counts, count_events
from training import (
    FULL_EXPLORATION, Coach, Experience, Learner, Method, Rule,
)


def create_coach(lake: Rovers, method: Method) -> Coach:
    explore = create_stream(lake.seed, Stream.EXPLORE)
    return Coach(create_mission(lake), method, explore, FULL_EXPLORATION)


def pick_action(coach: Coach, learner: Learner, slot: Slot) -> int:
    """Use only what this rover sees and the shared table."""
    lake, is_flooded = coach.mission.lake, learner.world.is_flooded
    row = learner.table[encode_rover(lake, slot.rover, is_flooded)]
    draws = coach.explore.random(), coach.explore.random()
    return choose(row, draws, coach.chance)


def pick_actions(coach: Coach, learner: Learner) -> Actions:
    """Choose for every rover before any of them moves."""
    slots = learner.world.slots
    return tuple(pick_action(coach, learner, slot) for slot in slots)


def run_step(coach: Coach, learner: Learner, _: int) -> Learner:
    table, world, counts = learner
    turn = advance(coach.mission, world, pick_actions(coach, learner))
    rule = Rule(coach.mission.lake, coach.method)
    learned = learn_turn(rule, table, Experience(world.is_flooded, turn))
    total = add_counts(counts, count_events(turn.events))
    return Learner(learned, turn.world, total)


def set_exploration(coach: Coach, window: int) -> Coach:
    lake = coach.mission.lake
    horizon = lake.decay * lake.windows
    chance = calculate_epsilon(window, horizon, lake.floor)
    return coach._replace(chance=chance)


def run_window(coach: Coach, learner: Learner, window: int) -> Learner:
    """Rovers keep their places when the next window starts."""
    current = set_exploration(coach, window)
    steps = range(coach.mission.lake.window)
    return reduce(partial(run_step, current), steps, learner)
