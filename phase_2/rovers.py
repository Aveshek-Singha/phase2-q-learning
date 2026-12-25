"""Move one rover and apply automatic pickup and delivery."""
from directions import MOVES
from fleet import DELIVERY, FLAG_VALUES, PICKUP, Kind, Move, Rover
from grid import shift
from settings import Rovers
from validation import require
from values import Policy


def create_rover(lake: Rovers, kind: Kind) -> Rover:
    return Rover(kind, lake.pads[kind], has_sample=False)


def move_rover(lake: Rovers, rover: Rover, action: int) -> Move:
    require(action in range(len(MOVES)), "rover action")
    cell = shift(rover.cell, MOVES[action], lake.size)
    has_sample = has_sample_at(lake, rover, cell)
    return Move(rover, action, Rover(rover.kind, cell, has_sample))


def has_sample_at(lake: Rovers, rover: Rover, cell: int) -> bool:
    """Only the site and pad of its own type change the load."""
    if cell == lake.sites[rover.kind]:
        return True
    if cell == lake.pads[rover.kind]:
        return False
    return rover.has_sample


def get_loads(move: Move) -> tuple[bool, bool]:
    return move.start.has_sample, move.end.has_sample


def has_collected(move: Move) -> bool:
    return get_loads(move) == PICKUP


def has_delivered(move: Move) -> bool:
    return get_loads(move) == DELIVERY


def count_cells(lake: Rovers) -> int:
    return lake.size ** 2


def count_states(lake: Rovers) -> int:
    return len(Kind) * FLAG_VALUES * FLAG_VALUES * count_cells(lake)


def encode_rover(lake: Rovers, rover: Rover, is_flooded: bool) -> int:
    """Number what the rover sees. Other rovers are not part of it."""
    load = rover.kind * FLAG_VALUES + rover.has_sample
    group = load * FLAG_VALUES + is_flooded
    return group * count_cells(lake) + rover.cell


def check_policy(lake: Rovers, policy: Policy) -> None:
    """A policy needs one action for every state."""
    require(len(policy) == count_states(lake), "policy size")
