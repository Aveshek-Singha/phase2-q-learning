from settings import (
    ENDPOINTS, LAKE_LAYOUT, LIMIT, MAX_EPISODES, MIN_BOARD_SIZE,
    ConfigurationError, Rovers, Settings, Transport,
)


def require(is_valid: bool, message: str) -> None:
    if is_valid:
        return
    raise ConfigurationError(message)


def validate(settings: Settings) -> Settings:
    check_board(settings.transport)
    check_learning(settings)
    check_limits(settings)
    return settings


def check_learning(settings: Settings) -> None:
    board, lake, _, study = settings
    require(0 < board.alpha <= 1, "transport alpha")
    require(0 < lake.alpha <= 1, "rover alpha")
    require(0 <= board.gamma < 1, "transport gamma")
    require(all(0 < rate < 1 for rate in study.gammas), "experiment gamma")


def check_board(board: Transport) -> None:
    require(board.size >= MIN_BOARD_SIZE, "board size")
    require(board.goal in range(board.size ** 2), "board goal")
    require(0 < board.decay, "decay")
    require(board.test_limit == LIMIT, "steps")


def check_lake(lake: Rovers) -> None:
    require(0 < lake.decay <= 1, "lake decay")
    require((lake.size, lake.lake) == LAKE_LAYOUT, "lake")
    require((lake.pads, lake.sites) == ENDPOINTS, "endpoints")
    require(0 < lake.flip < 1, "stochastic training")
    require(0 < lake.gamma < 1, "gamma")
    require(lake.delay_choices >= 1, "delays")


def check_limits(settings: Settings) -> None:
    board, lake, test, study = settings
    check_lake(lake)
    require(0 < board.episodes < MAX_EPISODES, "episodes")
    require(all(0 <= rate <= 1 for rate in list_rates(settings)), "rates")
    require(min(list_counts(settings)) > 0, "positive counts")
    require(all((test.seeds, study.seeds, study.gammas)), "trials")


def list_counts(settings: Settings) -> tuple[int, ...]:
    grid, lake, test, study = settings
    return (
        grid.checkpoint, grid.cap_factor, lake.per_type,
        lake.window, lake.windows, lake.interval, test.ticks, test.min_trips,
        test.progress_ticks, study.screen_windows, study.benchmark_windows,
    )


def list_rates(settings: Settings) -> tuple[float, ...]:
    board, lake, test, _ = settings
    return board.floor, lake.floor, *test.diagnostics
