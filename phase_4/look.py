"""How a line or a group of dots looks."""
from typing import NamedTuple


class Look(NamedTuple):
    """Marks with a higher layer cover the others."""

    shape: str
    color: str
    size: int
    layer: int
