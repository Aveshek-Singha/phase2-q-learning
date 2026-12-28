"""Hand-calculated network inputs for a horizontal trip."""
from math import sqrt

from shuttle import Observation
from tests.scenes import EMPTY, LAYOUT, LOADED

WITH_ITEM = Observation(8, *LAYOUT, LOADED)
BACK = Observation(WITH_ITEM.cell, LAYOUT.dropoff, LAYOUT.pickup, EMPTY)
CARDINAL_ENDS = (2, 10, 14, 22)
LOADED_CODE = 0.5, 0.5, 0, 1, -0.125, 0.125, 0.05
EMPTY_CODE = -0.5, sqrt(0.75), 0, 1, 0.125, -0.125, 0
