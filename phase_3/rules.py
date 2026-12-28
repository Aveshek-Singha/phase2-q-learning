"""Fixed facts of the shuttle task. The assignment allows no change."""
from pathlib import Path

SIZE = 5
CELLS = SIZE ** 2
LAYOUTS = CELLS * (CELLS - 1)
OBSERVATIONS = LAYOUTS * CELLS * len((True, False))
# The longest way along one side and the middle cell of the grid.
EDGE = SIZE - 1
CENTER = CELLS // 2
POSITION_SCALE = 0.5
LOAD_SCALE = 0.05
COURIERS = 4
# The number of a courier is its place in the world.
COURIER_IDS = range(COURIERS)
# The assignment advises keeping each reward within this distance of 0.
REWARD_LIMIT = 50
# Training must end before it reaches any of these three limits.
MAX_STEPS = 1_500_000
MAX_COLLISIONS = 4_000
MAX_SECONDS = 600
# At least this share of the starts must pass within this many moves.
MIN_SHARE = 0.75
MAX_MOVES = 25
# Passing each level earns one performance point.
SHARE_LEVELS = 0.85, 0.95
COLLISION_LEVELS = 1_000, 500

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config.json"
