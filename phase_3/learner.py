"""Teach the shared network with the DQN update."""
from copy import deepcopy

import torch
from torch import Tensor, nn, optim

from brain import Batch, Networks
from network import create_network
from settings import Learning
from targets import calculate_loss


def create_networks(learning: Learning) -> Networks:
    """Start from random weights. Nothing is loaded from a file."""
    torch.manual_seed(learning.seed)
    online = create_network(learning)
    target = deepcopy(online).requires_grad_(False)
    optimizer = optim.Adam(online.parameters(), lr=learning.learning_rate)
    return Networks(online, target, optimizer)


def sync_target(networks: Networks) -> None:
    networks.target.load_state_dict(networks.online.state_dict())


def update_online(
    networks: Networks, batch: Batch, learning: Learning
) -> float:
    """Change the online weights once and return the loss before."""
    loss = calculate_loss(networks, batch, learning.gamma)
    apply_gradient(networks, loss, learning.max_gradient)
    return loss.item()


def apply_gradient(networks: Networks, loss: Tensor, limit: float) -> None:
    """Shorten a long gradient. One that is not finite is an error."""
    networks.optimizer.zero_grad()
    torch.autograd.backward(loss)
    weights = networks.online.parameters()
    nn.utils.clip_grad_norm_(weights, limit, error_if_nonfinite=True)
    networks.optimizer.step()
