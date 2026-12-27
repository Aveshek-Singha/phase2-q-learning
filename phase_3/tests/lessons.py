"""Share small networks and transitions between the learning tests."""
from torch import nn

from brain import FEATURES, Choice, Networks, Transition
from configuration import SETTINGS
from directions import Direction
from learner import create_networks

SEED = 17
# Small numbers and rates that differ from the saved settings.
LEARNING = SETTINGS.learning._replace(
    hidden=8, warm_up=3, batch=2, gamma=0.8, learning_rate=0.01
)
SEEN = (0.5,) * FEATURES
AFTER = (-0.5,) * FEATURES
EAST_CHOICE = Choice(SEEN, Direction.EAST)
# The best next value is 4. The chosen direction, east, is worth 2.
NEXT_VALUES = (3, 4, 1, 0)
OWN_VALUES = (7, 9, 2, 5)


def create_transition(reward: int) -> Transition:
    return Transition(EAST_CHOICE, reward, AFTER)


def set_values(network: nn.Sequential, values: tuple[float, ...]) -> None:
    """Make the network give these four values for every state."""
    for weights in network.parameters():
        nn.init.zeros_(weights)
    *_, bias = network.parameters()
    bias.data.copy_(bias.new_tensor(values))


def create_fixed(
    online: tuple[float, ...], target: tuple[float, ...]
) -> Networks:
    networks = create_networks(LEARNING)
    set_values(networks.online, online)
    set_values(networks.target, target)
    return networks
