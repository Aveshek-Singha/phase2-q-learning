type Offset = tuple[int, int]
CARDINAL = ((-1, 0), (1, 0), (0, -1), (0, 1))
EIGHT = CARDINAL + ((-1, 1), (-1, -1), (1, 1), (1, -1))
MOVES = CARDINAL + ((0, 0),)
WAIT = len(CARDINAL)
