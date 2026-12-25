"""Drive one rover by hand along short routes."""
from functools import partial, reduce

from fleet import Kind, Rover
from rovers import create_rover, move_rover
from survey import Scene, Track
from tests.constants import DOWN, FLEET, LEFT, RIGHT, UP
from tracks import create_track, update_track

type State = tuple[Rover, Track]

DRY = Scene(FLEET, is_flooded=False)
FLOODED = Scene(FLEET, is_flooded=True)
OUT, BACK = (RIGHT,) * 4, (LEFT,) * 4
AROUND_BACK = (UP, *BACK, DOWN)
BACKWARDS = (RIGHT, RIGHT, LEFT, UP, RIGHT, RIGHT, RIGHT, DOWN)
SIDEWAYS = (RIGHT, RIGHT, UP, RIGHT, RIGHT, DOWN)
TURNING = (RIGHT, RIGHT, RIGHT, LEFT, LEFT, UP, RIGHT, RIGHT, RIGHT, DOWN)


def take_step(scene: Scene, state: State, action: int) -> State:
    rover, track = state
    move = move_rover(FLEET, rover, action)
    return move.end, update_track(scene, track, move)


def follow(actions: tuple[int, ...]) -> Track:
    """Drive one Type A rover from its pad beside a dry lake."""
    rover = create_rover(FLEET, Kind.TYPE_A)
    start = (rover, create_track(rover))
    _, track = reduce(partial(take_step, DRY), actions, start)
    return track
