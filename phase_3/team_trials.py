"""Score first returns while every courier keeps shuttling."""
from functools import partial, reduce
from random import Random

from exam import LEGS, Case, Policy
from rules import MAX_MOVES
from shuttle import Action, Step
from starts import create_world, draw_movers
from team_models import Return, Team
from turns import make_step, observe


def advance(trip: Return, step: Step) -> Return:
    if trip.legs == LEGS:
        return trip
    move = step.move
    has_changed = move.start.has_item ^ move.end.has_item
    return Return(trip.moves + 1, trip.legs + has_changed)


def take_action(team: Team, policy: Policy, mover: int) -> Team:
    direction = policy[observe(team.world, mover)]
    step = make_step(team.world, Action(mover, direction))
    first = team.trips[:mover]
    current = advance(team.trips[mover], step)
    trips = (*first, current, *team.trips[mover + 1:])
    return Team(step.world, trips, bool(step.hits))


def has_finished(team: Team) -> bool:
    return all(trip.legs == LEGS for trip in team.trips)


def has_ended(team: Team) -> bool:
    return any((team.has_collided, has_finished(team)))


def follow_team(policy: Policy, team: Team, mover: int) -> Team:
    if has_ended(team):
        return team
    return take_action(team, policy, mover)


def run_team(policy: Policy, random: Random, case: Case) -> Team:
    # Consume every draw to preserve the next case's order.
    team = Team(create_world(*case))
    movers = draw_movers(random, MAX_MOVES)
    return reduce(partial(follow_team, policy), movers, team)
