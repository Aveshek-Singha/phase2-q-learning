"""Build the network that estimates the value of every direction."""
import torch
from torch import Tensor, nn

from brain import FEATURES, Features
from directions import Direction
from settings import Learning


def create_network(learning: Learning) -> nn.Sequential:
    """Two hidden layers lead to one value for each direction."""
    hidden = learning.hidden
    first, second = nn.Linear(FEATURES, hidden), nn.Linear(hidden, hidden)
    last = nn.Linear(hidden, len(Direction))
    return nn.Sequential(first, nn.ReLU(), second, nn.ReLU(), last)


def find_best(network: nn.Sequential, states: Tensor) -> Tensor:
    """Number the best direction of each row. The first wins a tie."""
    with torch.inference_mode():
        values: Tensor = network(states)
    return values.argmax(dim=1)


def choose_best(network: nn.Sequential, state: Features) -> Direction:
    best = find_best(network, torch.tensor([state]))
    return Direction(int(best.item()))
