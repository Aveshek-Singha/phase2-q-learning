"""Follow a policy until the measured courier is back."""
from functools import partial, reduce
from random import Random

from exam import LEGS, MEASURED, Case, Journey, Policy, Trip
from movement import has_collected, has_delivered
from rules import MAX_MOVES
from shuttle import Action, Move, Step
from starts import create_world, draw_movers
from turns import make_step, observe


def has_ended(trip: Trip) -> bool:
    return any((trip.legs == LEGS, trip.collisions > 0))


def is_measured(move: Move) -> bool:
    return move.mover == MEASURED


def has_finished_leg(move: Move) -> bool:
    """A pickup or a delivery ends the way to A or to B."""
    has_arrived = any((has_collected(move), has_delivered(move)))
    return all((is_measured(move), has_arrived))


def count_step(trip: Trip, step: Step) -> Trip:
    moves = trip.moves + is_measured(step.move)
    legs = trip.legs + has_finished_leg(step.move)
    collisions = trip.collisions + len(step.hits)
    return Trip(moves, trip.steps + 1, legs, collisions)


def follow_policy(policy: Policy, journey: Journey, mover: int) -> Journey:
    if has_ended(journey.trip):
        return journey
    direction = policy[observe(journey.world, mover)]
    step = make_step(journey.world, Action(mover, direction))
    return Journey(step.world, count_step(journey.trip, step))


def run_case(policy: Policy, random: Random, case: Case) -> Trip:
    """Draw all turns, so every policy meets the same turn orders."""
    start = Journey(create_world(*case), Trip())
    movers = draw_movers(random, MAX_MOVES)
    return reduce(partial(follow_policy, policy), movers, start).trip
