"""Count the steps, the rewards and the updates of a training."""
from brain import Pending
from movement import has_delivered
from pending import is_cut_off
from shuttle import Turn
from training import Tally


def count_turn(tally: Tally, turn: Turn) -> Tally:
    """Every opponent in the cell is one collision."""
    return tally._replace(
        steps=tally.steps + 1, rewards=tally.rewards + sum(turn.rewards),
        collisions=tally.collisions + len(turn.hits),
        deliveries=tally.deliveries + has_delivered(turn.move),
    )


def count_result(tally: Tally, pending: Pending) -> Tally:
    return tally._replace(cut_offs=tally.cut_offs + is_cut_off(pending))


def count_update(tally: Tally, loss: float) -> Tally:
    return tally._replace(
        updates=tally.updates + 1, loss=tally.loss + loss
    )
