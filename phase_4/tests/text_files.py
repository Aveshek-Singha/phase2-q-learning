"""Load a text the way a program loads its input file."""
from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory


def load_text[Result](load: Callable[[Path], Result], text: str) -> Result:
    with TemporaryDirectory() as folder:
        path = Path(folder) / "input.json"
        path.write_text(text, encoding="utf8")
        return load(path)
