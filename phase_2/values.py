from typing import NamedTuple

type Row = tuple[float, ...]
type Table = dict[int, Row]
type Policy = tuple[int, ...]


class Rates(NamedTuple):
    gamma: float
    alpha: float


class Target(NamedTuple):
    reward: int
    future: float


type Pair = tuple[int, float]
