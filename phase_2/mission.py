"""Run the whole fleet one step at a time."""
from random import Random

from fleet import (
    Actions, Kind, Mission, Move, Moves, Slot, Slots, Stream, Turn, World,
)
from hazards import score_moves
from rovers import create_rover, has_delivered, move_rover
from settings import Rovers


def create_stream(seed: int, name: Stream) -> Random:
    """Separate streams keep the lake independent of the rovers."""
    return Random(f"{seed} {name}")


def create_mission(lake: Rovers) -> Mission:
    water = create_stream(lake.seed, Stream.WATER)
    return Mission(lake, water, create_stream(lake.seed, Stream.LAUNCH))


def draw_delay(mission: Mission) -> int:
    return mission.launch.randrange(mission.lake.delay_choices)


def create_world(mission: Mission) -> World:
    """Start dry or flooded with equal chance and spread launches."""
    lake = mission.lake
    kinds = tuple(Kind) * lake.per_type
    rovers = tuple(create_rover(lake, kind) for kind in kinds)
    slots = tuple(Slot(rover, draw_delay(mission)) for rover in rovers)
    return World(bool(mission.water.getrandbits(1)), slots)


def select_moves(lake: Rovers, slots: Slots, actions: Actions) -> Moves:
    """Move every launched rover from the same shared state."""
    return tuple(
        move_rover(lake, slot.rover, action) if slot.delay == 0 else None
        for slot, action in zip(slots, actions, strict=True)
    )


def update_slot(mission: Mission, slot: Slot, move: Move | None) -> Slot:
    """A delivered rover waits for a new random launch."""
    if move:
        delay = draw_delay(mission) if has_delivered(move) else 0
        return Slot(move.end, delay)
    return Slot(slot.rover, slot.delay - 1)


def update_world(mission: Mission, world: World, moves: Moves) -> World:
    """Let the lake flip only after the moves are complete."""
    pairs = zip(world.slots, moves, strict=True)
    slots = tuple(update_slot(mission, *pair) for pair in pairs)
    has_flipped = mission.water.random() < mission.lake.flip
    return World(world.is_flooded ^ has_flipped, slots)


def advance(mission: Mission, world: World, actions: Actions) -> Turn:
    """Move together, hand out rewards, then update the lake."""
    moves = select_moves(mission.lake, world.slots, actions)
    events = score_moves(mission.lake, moves, world.is_flooded)
    return Turn(events, update_world(mission, world, moves))
