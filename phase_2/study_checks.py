"""Check the settings that the comparison and its tests share."""
from settings import Settings
from validation import require


def check_study(settings: Settings) -> Settings:
    """Return the settings once every rule holds."""
    check_lists(settings)
    check_seeds(settings)
    return settings


def check_lists(settings: Settings) -> None:
    _, _, test, study = settings
    seeds = (test.seeds, study.seeds, study.confirm_seeds)
    require(all((*seeds, study.gammas)), "trials")
    require(is_unique(study.gammas), "repeated gamma")


def check_seeds(settings: Settings) -> None:
    """Train, choose and test with different random events."""
    _, lake, test, study = settings
    held_out = (*test.seeds, test.progress_seed)
    seeds = (*held_out, *study.seeds, *study.confirm_seeds)
    require(is_unique(seeds), "repeated seed")
    require(is_unique((*held_out, lake.seed)), "rover seed")


def is_unique(values: tuple[float, ...]) -> bool:
    return len(set(values)) == len(values)
