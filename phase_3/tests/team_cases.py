"""Shared fixtures and expected case counts for joint evaluation."""
from exam import LEGS, SEEDS, Case
from rules import COURIERS, LAYOUTS
from shuttle import Place
from starts import create_world
from team_models import ALL_STARTS, Return
from tests.scenes import LAYOUT

STARTS_PER_LAYOUT = len(Place) ** COURIERS
ALL_CASES = LAYOUTS * STARTS_PER_LAYOUT
FOCAL_CASES = ALL_CASES // len(Place)
GROUPS = (ALL_STARTS, *(place.value for place in Place))
TEAM_ROWS = len(SEEDS) * len(GROUPS)
STARTS = (Place.DROPOFF, Place.PICKUP) * (COURIERS // len(Place))
MIXED = Case(LAYOUT, STARTS)
WORLD = create_world(*MIXED)
DONE = Return(10, LEGS)
FIRST = (DONE,) * (COURIERS - 1)
ORDER_SEED = SEEDS[0]
OLD_STEPS = 100_000
OLD_DISCOUNT = 0.9
