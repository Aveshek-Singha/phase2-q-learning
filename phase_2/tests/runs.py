"""Train once per board and share the result between tests."""
from functools import lru_cache

from journey import Progress
from settings import Transport
from train_transport import learn_transport


@lru_cache(maxsize=2)
def train_once(board: Transport) -> Progress:
    return learn_transport(board)
