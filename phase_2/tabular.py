from values import Policy, Rates, Row, Table, Target


def update(current: float, target: Target, rates: Rates) -> float:
    """The caller supplies the best next value, or zero after delivery."""
    error = target.reward + rates.gamma * target.future - current
    return current + rates.alpha * error


def replace(row: Row, action: int, value: float) -> Row:
    return row[:action] + (value,) + row[action + 1 :]


def epsilon(step: int, horizon: float, floor: float) -> float:
    if step >= horizon:
        return floor
    return 1 - (1 - floor) * step / horizon


def greedy(row: Row) -> int:
    return row.index(max(row))


def freeze(table: Table) -> Policy:
    """Save one deterministic action per state, in state index order."""
    return tuple(greedy(table[index]) for index in range(len(table)))


def choose(row: Row, draws: tuple[float, float], chance: float) -> int:
    draw, tie = draws
    if draw < chance:
        # Within the exploration interval the scaled draw is uniform.
        return int((draw / chance) * len(row))
    return break_tie(row, tie)


def break_tie(row: Row, tie: float) -> int:
    best = max(row)
    if row.count(best) == 1:
        return row.index(best)
    options = tuple(index for index, value in enumerate(row) if value == best)
    return options[int(tie * len(options))]
