"""Watch A* play Pac-Man. No key is needed.

Run this file to open a window that shows the whole game and closes by
itself. With --save it writes a GIF into a new folder instead.
"""
import logging
import sys

from rules import LOG_FORMAT, SHARED

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    # The next import needs the JSON reader and error type of Phase 2.
    sys.path.append(str(SHARED))
    from showcase import run_demo

    run_demo(sys.argv[1:])
