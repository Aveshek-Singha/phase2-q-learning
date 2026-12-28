"""Score first returns while every courier keeps shuttling."""
from random import Random
from typing import NamedTuple

from exam import LEGS, Case, Policy
from rules import COURIERS, MAX_MOVES
from shuttle import Action, Step, World
from starts import create_world, draw_movers
from turns import make_step, observe


class Return(NamedTuple):
    moves: int = 0
    legs: int = 0


class Team(NamedTuple):
    world: World
    trips: tuple[Return, ...] = (Return(),) * COURIERS
    collided: bool = False


def advance(trip: Return, step: Step) -> Return:
    if trip.legs == LEGS:
        return trip
    move = step.move
    changed = move.start.has_item ^ move.end.has_item
    return Return(trip.moves + 1, trip.legs + changed)


def take_action(team: Team, policy: Policy, mover: int) -> Team:
    direction = policy[observe(team.world, mover)]
    step = make_step(team.world, Action(mover, direction))
    trips = list(team.trips)
    trips[mover] = advance(trips[mover], step)
    return Team(step.world, tuple(trips), bool(step.hits))


def finished(team: Team) -> bool:
    return all(trip.legs == LEGS for trip in team.trips)


def run_team(policy: Policy, random: Random, case: Case) -> Team:
    team = Team(create_world(*case))
    for mover in tuple(draw_movers(random, MAX_MOVES)):
        team = take_action(team, policy, mover)
        if any((team.collided, finished(team))):
            break
    return team
