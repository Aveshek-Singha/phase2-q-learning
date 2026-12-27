"""Collect what a courier earns until its next own turn.

Other couriers can hit it while it waits, so the reward of a choice is
complete only when the courier acts again.
"""
from brain import Choice, Features, Pending, Pendings, Transition
from rules import COURIERS, REWARD_LIMIT
from shuttle import Scores, Turn

NOTHING: Pendings = (None,) * COURIERS


def add_rewards(pendings: Pendings, rewards: Scores) -> Pendings:
    return tuple(
        pending._replace(reward=pending.reward + reward) if pending else None
        for pending, reward in zip(pendings, rewards, strict=True)
    )


def start_pending(pendings: Pendings, choice: Choice, turn: Turn) -> Pendings:
    """Replace the entry of the mover and charge the others."""
    mover = turn.move.mover
    entry = Pending(choice, turn.rewards[mover])
    charged = add_rewards(pendings, turn.rewards)
    return *charged[:mover], entry, *charged[mover + 1:]


def is_cut_off(pending: Pending) -> bool:
    return pending.reward < -REWARD_LIMIT


def finish_pending(pending: Pending, following: Features) -> Transition:
    """Repeated hits can exceed the advised range, so cut them off."""
    reward = max(pending.reward, -REWARD_LIMIT)
    return Transition(pending.choice, reward, following)
