"""Share small rover worlds between the mission tests."""
from functools import partial
from itertools import accumulate, repeat

from fleet import Actions, Events, Kind, Mission, Rover, Slot, World
from mission import advance, create_mission, create_world
from tests.constants import EMPTY, FLEET, LOADED

WEST_SHORE = Slot(Rover(Kind.TYPE_A, 11, EMPTY), delay=0)
NORTH_SHORE = Slot(Rover(Kind.TYPE_B, 7, EMPTY), delay=0)
RETURNING = Slot(Rover(Kind.TYPE_A, 11, LOADED), delay=0)
DRY_WEST = World(is_flooded=False, slots=(WEST_SHORE,))
DRY_MEETING = World(is_flooded=False, slots=(WEST_SHORE, NORTH_SHORE))
STEPS = 60
SEEDS = range(20)


def delay_launch(delay: int) -> World:
    return DRY_WEST._replace(slots=(WEST_SHORE._replace(delay=delay),))


def list_starts(per_type: int) -> tuple[bool, ...]:
    """Show how the lake starts under several seeds."""
    fleet = FLEET._replace(per_type=per_type)
    missions = (create_mission(fleet._replace(seed=seed)) for seed in SEEDS)
    return tuple(create_world(mission).is_flooded for mission in missions)


def list_rewards(events: Events) -> tuple[int | None, ...]:
    return tuple(event.reward if event else None for event in events)


def get_next(mission: Mission, world: World, actions: Actions) -> World:
    return advance(mission, world, actions).world


def list_floods(mission: Mission, action: int) -> tuple[bool, ...]:
    """Follow the lake while a loaded rover repeats one action."""
    start = World(is_flooded=False, slots=(RETURNING,))
    plan = repeat((action,), STEPS)
    worlds = accumulate(plan, partial(get_next, mission), initial=start)
    return tuple(world.is_flooded for world in worlds)
