"""Show the code of this project inside the notebook."""
from collections.abc import Callable
from inspect import getsource


def show_code(*parts: Callable[..., object]) -> None:
    """Print each part with a blank line between them."""
    print("\n".join(getsource(part) for part in parts), end="")
