"""Build single learning steps for the rover update tests."""
from directions import MOVES
from fleet import Move, Rover, Turn, World
from hazards import score_moves
from learning import learn_turn
from rovers import encode_rover, move_rover
from tabular import replace
from tests.constants import DOWN, FLEET, LEFT
from train_rovers import create_table
from training import Experience, Method, Rule
from values import Row, Table

LAKE = FLEET._replace(flip=0.25, alpha=0.2, gamma=0.5)
ZEROS = (0.0,) * len(MOVES)
EXPECTED = Rule(LAKE, Method.EXPECTED)
SAMPLED = Rule(LAKE, Method.SAMPLED)


def make_move(rover: Rover, action: int) -> Move:
    return move_rover(LAKE, rover, action)


def find_dry(table: Table, rover: Rover) -> Row:
    return table[encode_rover(LAKE, rover, is_flooded=False)]


def find_flooded(table: Table, rover: Rover) -> Row:
    return table[encode_rover(LAKE, rover, is_flooded=True)]


def fill_futures(rover: Rover, dry: float, flooded: float) -> Table:
    """Prefer down in a dry lake and left in a flooded one."""
    dry_state = encode_rover(LAKE, rover, is_flooded=False)
    wet_state = encode_rover(LAKE, rover, is_flooded=True)
    dry_row = replace(ZEROS, DOWN, dry)
    wet_row = replace(ZEROS, LEFT, flooded)
    return create_table(LAKE) | {dry_state: dry_row, wet_state: wet_row}


def observe(moves: tuple[Move, ...], *, has_flipped: bool) -> Experience:
    """Score the moves in a dry lake that may flood afterwards."""
    events = score_moves(LAKE, moves, is_flooded=False)
    after = World(is_flooded=has_flipped, slots=())
    return Experience(is_flooded=False, turn=Turn(events, after))


def learn_moves(rule: Rule, table: Table, moves: tuple[Move, ...]) -> Table:
    return learn_turn(rule, table, observe(moves, has_flipped=True))
