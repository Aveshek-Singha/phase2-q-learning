"""Reject settings that the shuttle task cannot use."""
from rules import COURIERS, REWARD_LIMIT
from settings import ConfigurationError, Rewards, Settings


def require(is_valid: bool, message: str) -> None:
    if is_valid:
        return
    raise ConfigurationError(message)


def validate(settings: Settings) -> Settings:
    check_rewards(settings.rewards)
    return settings


# Later turns of other couriers can add more.
# The learner must limit that sum.
def check_rewards(rewards: Rewards) -> None:
    """Keep one turn in range, even if it hits every other courier."""
    worst = rewards.move + rewards.collision * (COURIERS - 1)
    best = max(rewards.pickup, rewards.delivery)
    require(max(rewards.move, rewards.collision) < 0, "costs")
    require(min(rewards.pickup, rewards.delivery) > 0, "bonuses")
    require(max(-worst, best) <= REWARD_LIMIT, "reward limit")
