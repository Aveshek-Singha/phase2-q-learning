"""Fixed facts of the shuttle task. The assignment allows no change."""
from pathlib import Path

SIZE = 5
CELLS = SIZE ** 2
# The longest way along one side and the middle cell of the grid.
EDGE = SIZE - 1
CENTER = CELLS // 2
COURIERS = 4
# The number of a courier is its place in the world.
COURIER_IDS = range(COURIERS)
# The assignment advises keeping each reward within this distance of 0.
REWARD_LIMIT = 50

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config.json"
