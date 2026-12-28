"""Let one courier move and pay every courier for it."""
from collisions import list_hits
from movement import (
    get_courier, has_collected, has_delivered, move_courier,
)
from rules import COURIER_IDS
from settings import Rewards
from shuttle import (
    Action, Couriers, Ids, Move, Observation, Scores, Step, Turn,
    World,
)


def score_mover(rewards: Rewards, move: Move, hits: Ids) -> int:
    pickup = rewards.pickup * has_collected(move)
    delivery = rewards.delivery * has_delivered(move)
    cost = rewards.move + rewards.blocked * (move.start.cell == move.end.cell)
    return cost + pickup + delivery + rewards.collision * len(hits)


def score_turn(rewards: Rewards, move: Move, hits: Ids) -> Scores:
    """A collision costs both sides, also the courier that was hit."""
    own = score_mover(rewards, move, hits)
    return tuple(
        own if number == move.mover else rewards.collision * (number in hits)
        for number in COURIER_IDS
    )


def replace_courier(world: World, move: Move) -> Couriers:
    before = world.couriers[:move.mover]
    return *before, move.end, *world.couriers[move.mover + 1:]


def make_step(world: World, action: Action) -> Step:
    """Rewards belong to the training, so the test needs only this."""
    move = move_courier(world, action)
    hits = list_hits(world, move)
    result = world._replace(couriers=replace_courier(world, move))
    return Step(move, hits, result)


def take_turn(rewards: Rewards, world: World, action: Action) -> Turn:
    move, hits, result = make_step(world, action)
    return Turn(move, hits, score_turn(rewards, move, hits), result)


def observe(world: World, number: int) -> Observation:
    courier = get_courier(world, number)
    return Observation(courier.cell, *world.layout, courier.has_item)
