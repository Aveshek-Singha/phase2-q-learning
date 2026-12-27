"""Copy, compare and measure the weights of a network."""
import torch
from torch import Tensor, nn


def copy_weights(network: nn.Sequential) -> list[Tensor]:
    return [weights.detach().clone() for weights in network.parameters()]


def is_same(first: list[Tensor], second: list[Tensor]) -> bool:
    return all(map(torch.equal, first, second))


def measure_gradient(network: nn.Sequential) -> float:
    """Return the length of the gradient of all weights together."""
    grads = (weights.grad for weights in network.parameters())
    parts = [grad.flatten() for grad in grads if isinstance(grad, Tensor)]
    length: Tensor = torch.linalg.vector_norm(torch.cat(parts))
    return length.item()
