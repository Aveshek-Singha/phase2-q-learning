"""Turn a finished game into pictures, some for every tick."""
from collections.abc import Iterator
from itertools import chain, pairwise, repeat, starmap

from film import Frame, Place, Plan, Step
from game import find_way
from geometry import place_actor
from motion import Motion
from rules import ACTOR
from safety import list_ghost_motions
from scene_style import FRAMES_PER_TICK, LAST_FRAMES
from world import Game, Turn


def describe_turn(game: Game, turn: Turn) -> str:
    total = len(game.world.maze.food)
    eaten = total - len(turn.food)
    return f"Move {turn.visit.tick}: {eaten} of {total} dots eaten"


def create_plan(game: Game, turn: Turn) -> Plan:
    way = tuple(visit.cell for visit in find_way(game, turn))
    return Plan(describe_turn(game, turn), turn.food, way)


def list_motions(game: Game, step: Step) -> tuple[Motion, ...]:
    start, end = (place_actor(turn.visit.cell) for turn in step)
    ghosts = list_ghost_motions(game.world, step.before.visit.tick)
    return Motion(start, end), *ghosts


def find_center(motion: Motion, share: float) -> Place:
    """The center after this share of the tick."""
    pairs = zip(motion.start, motion.end, strict=True)
    middle = ACTOR / 2
    places = (start + share * (end - start) + middle for start, end in pairs)
    return Place(*places)


def split_step(game: Game, step: Step) -> Iterator[Frame]:
    """The pictures of one tick, from its start on."""
    plan, motions = create_plan(game, step.before), list_motions(game, step)
    for part in range(FRAMES_PER_TICK):
        share = part / FRAMES_PER_TICK
        places = (find_center(motion, share) for motion in motions)
        yield Frame(plan, tuple(places))


def create_end(game: Game, turn: Turn) -> Frame:
    """Pac-Man stands still after the last move."""
    return next(split_step(game, Step(turn, turn)))


def create_frames(game: Game, turns: tuple[Turn, ...]) -> Iterator[Frame]:
    """The last picture stays for a moment."""
    steps = starmap(Step, pairwise(turns))
    yield from chain.from_iterable(split_step(game, step) for step in steps)
    yield from repeat(create_end(game, turns[-1]), LAST_FRAMES)
