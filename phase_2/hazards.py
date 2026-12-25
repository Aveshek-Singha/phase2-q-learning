"""Find harm inside the lake and score every move of one step."""
from directions import WAIT
from fleet import Conditions, Event, Events, Harm, Kind, Move, Moves
from rovers import has_collected, has_delivered
from settings import Rovers


def list_active[Item: (Move, Event)](
    items: tuple[Item | None, ...]
) -> tuple[Item, ...]:
    """Leave out the rovers that wait for their launch."""
    return tuple(item for item in items if item)


def has_collision(lake: Rovers, moves: Moves) -> bool:
    """Only rovers of different types collide, and only in the lake."""
    ends = tuple(move.end for move in list_active(moves))
    kinds = {rover.kind for rover in ends if rover.cell == lake.lake}
    return len(kinds) == len(Kind)


def find_harm(lake: Rovers, move: Move, conditions: Conditions) -> Harm:
    """Check where the rover ends, so leaving the lake is safe."""
    if move.end.cell == lake.lake:
        is_exposed = move.end.kind is Kind.TYPE_A
        has_water = all((is_exposed, conditions.is_flooded))
        return Harm(conditions.has_collision, has_water)
    return Harm(has_collision=False, has_water=False)


def calculate_payment(lake: Rovers, move: Move, harm: Harm) -> int:
    """Add the step cost, any damage and any bonus."""
    cost = lake.wait if move.action == WAIT else lake.move
    pickup = lake.pickup * has_collected(move)
    delivery = lake.delivery * has_delivered(move)
    return cost + lake.damage * sum(harm) + pickup + delivery


def score_move(lake: Rovers, move: Move, conditions: Conditions) -> Event:
    harm = find_harm(lake, move, conditions)
    return Event(move, harm, calculate_payment(lake, move, harm))


def score_moves(lake: Rovers, moves: Moves, is_flooded: bool) -> Events:
    """Judge all moves together, under the lake state they met."""
    conditions = Conditions(is_flooded, has_collision(lake, moves))
    return tuple(
        score_move(lake, move, conditions) if move else None
        for move in moves
    )
