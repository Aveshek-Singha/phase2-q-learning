"""Reject settings that the shuttle task cannot use."""
from rules import (
    COURIERS, MAX_COLLISIONS, MAX_SECONDS, MAX_STEPS, REWARD_LIMIT,
)
from settings import (
    ConfigurationError, Learning, Rewards, Settings, Training,
)


def require(is_valid: bool, message: str) -> None:
    if is_valid:
        return
    raise ConfigurationError(message)


def validate(settings: Settings) -> Settings:
    check_rewards(settings.rewards)
    check_learning(settings.learning)
    check_memory(settings.learning)
    check_schedule(settings.training)
    check_budget(settings.training)
    return settings


# Later turns of other couriers can add more. The pending module cuts
# that sum off.
def worst_cost(rewards: Rewards) -> int:
    cost = rewards.move + rewards.blocked
    return cost + rewards.collision * (COURIERS - 1)


def check_rewards(rewards: Rewards) -> None:
    worst = worst_cost(rewards)
    require(rewards.blocked <= 0, "blocked")
    best = max(rewards.pickup, rewards.delivery)
    require(max(rewards.move, rewards.collision) < 0, "costs")
    require(min(rewards.pickup, rewards.delivery) > 0, "bonuses")
    require(max(-worst, best) <= REWARD_LIMIT, "reward limit")


def check_learning(learning: Learning) -> None:
    require(learning.seed >= 0, "seed")
    require(learning.hidden > 0, "hidden")
    require(0 < learning.gamma < 1, "gamma")
    require(0 < learning.learning_rate < 1, "learning rate")
    require(learning.max_gradient > 0, "gradient limit")


def check_memory(learning: Learning) -> None:
    """The warm-up fills the first batch, and the memory holds it."""
    require(0 < learning.batch <= learning.warm_up, "batch")
    require(learning.warm_up <= learning.capacity, "warm-up")


def check_schedule(training: Training) -> None:
    require(training.rounds > 0, "rounds")
    require(training.sync > 0, "sync")
    require(0 <= training.floor <= 1, "floor")
    require(0 < training.decay <= 1, "decay")


def check_budget(training: Training) -> None:
    """The last turn can still hit every other courier."""
    most = training.collisions + COURIERS - 1
    require(0 < training.steps < MAX_STEPS, "step budget")
    require(training.collisions > 0, "collision budget")
    require(most < MAX_COLLISIONS, "collision budget")
    require(0 < training.seconds < MAX_SECONDS, "time budget")
