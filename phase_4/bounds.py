"""Fixed values of the search and the game."""
from fractions import Fraction

from motion import Span

# A tick goes from 0 to 1. Fractions keep every moment exact.
TICK_START, TICK_END = Fraction(0), Fraction(1)
WHOLE_TICK = Span(TICK_START, TICK_END)
NEVER = Span(TICK_START, TICK_START)
# Few different gaps and speeds occur, so most spans are used again.
CACHED_SPANS = 10_000
# Some functions call themselves once per tick. Python stops after
# about 1,000 nested calls, so the limits in config.json stay below.
MOST_TICKS = 200
# A game stops after this many ticks, even if food is left.
GAME_TICKS = 1_000
