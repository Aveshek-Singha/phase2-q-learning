"""Pin one board so hand-worked values survive configuration changes."""
from configuration import BOARD, LAKE
from directions import EIGHT

SIZE, GOAL = 5, 24
GRID = BOARD._replace(
    size=SIZE, goal=GOAL, move=-1, pickup=5, delivery=20,
    alpha=0.25, gamma=0.95, cap_factor=2, test_limit=10,
)
SMALL = GRID._replace(size=3, goal=8, episodes=60, checkpoint=25)
CELLS = SIZE ** 2
CASES = CELLS ** 2
STATES = CASES + CELLS
TRAINING_CAP = 50
UP, DOWN = EIGHT.index((-1, 0)), EIGHT.index((1, 0))
LEFT, RIGHT = EIGHT.index((0, -1)), EIGHT.index((0, 1))
DOWN_RIGHT = EIGHT.index((1, 1))
EMPTY, LOADED = False, True
FLEET = LAKE._replace(
    size=SIZE, pads=(10, 2), sites=(14, 22), lake=12, per_type=2,
    delay_choices=8, seed=17, flip=0.5, move=-5, wait=-3, damage=-20,
    pickup=10, delivery=50,
)
