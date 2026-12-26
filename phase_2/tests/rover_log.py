"""Read the recorded log of the full rover training and its test."""
import re

from artifacts import RESULTS
from configuration import LAKE
from exam import Score

TEST_LOG = RESULTS / "rover_test.txt"
# The last window of every training block that the log describes.
WINDOWS = range(LAKE.interval, LAKE.windows + 1, LAKE.interval)
NUMBER = re.compile(r"=(\d+)")


def list_messages() -> tuple[str, ...]:
    """Leave out the time, the level and the module of every line."""
    lines = TEST_LOG.read_text(encoding="utf8").splitlines()
    return tuple(line.split(": ", 1)[-1] for line in lines)


def read_score(message: str) -> Score:
    _, numbers = message.split("Score")
    return Score(*map(int, NUMBER.findall(numbers)))
