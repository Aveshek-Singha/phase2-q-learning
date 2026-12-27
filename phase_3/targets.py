"""Calculate what the network should learn from a batch."""
from torch import Tensor, nn

from brain import Batch, Networks


def calculate_targets(
    networks: Networks, batch: Batch, gamma: float
) -> Tensor:
    """The task never ends, so every transition has a next value."""
    following: Tensor = networks.target(batch.following)
    return batch.rewards + gamma * following.amax(dim=1)


def calculate_loss(networks: Networks, batch: Batch, gamma: float) -> Tensor:
    """Square the gap between the target and the chosen action."""
    values: Tensor = networks.online(batch.states)
    chosen = values.gather(1, batch.actions).flatten()
    targets = calculate_targets(networks, batch, gamma)
    return nn.functional.mse_loss(chosen, targets)
