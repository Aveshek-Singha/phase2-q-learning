from unittest import TestCase

from configuration import CONFIG, LAKE, parse
from settings import MAX_EPISODES, ConfigurationError
from validation import check_lake, validate


class Layout(TestCase):
    def test_minimum_board_size(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(size=2, goal=0)
        result = validate(data._replace(transport=board))
        self.assertEqual(result.transport, board)

    def test_invalid_grid(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(size=1, goal=0)
        with self.assertRaisesRegex(ConfigurationError, "board size"):
            validate(data._replace(transport=board))

    def test_zero_rover_learning_rate(self) -> None:
        data = parse(CONFIG)
        lake = data.rovers._replace(alpha=0.0)
        with self.assertRaisesRegex(ConfigurationError, "rover alpha"):
            validate(data._replace(rovers=lake))

    def test_disabled_learning_rejected(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(alpha=0.0)
        with self.assertRaisesRegex(ConfigurationError, "alpha"):
            validate(data._replace(transport=board))

    def test_unit_discount_rejected(self) -> None:
        data = parse(CONFIG)
        study = data.experiment._replace(gammas=(1.0,))
        with self.assertRaisesRegex(ConfigurationError, "gamma"):
            validate(data._replace(experiment=study))

    def test_transport_discount_limit(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(gamma=1.0)
        with self.assertRaisesRegex(ConfigurationError, "gamma"):
            validate(data._replace(transport=board))

    def test_episode_limit_is_exclusive(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(episodes=MAX_EPISODES)
        with self.assertRaisesRegex(ConfigurationError, "episodes"):
            validate(data._replace(transport=board))

    def test_goal_outside_board(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(goal=data.transport.size ** 2)
        with self.assertRaisesRegex(ConfigurationError, "board goal"):
            validate(data._replace(transport=board))

    def test_relaxed_test_limit(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(test_limit=11)
        with self.assertRaisesRegex(ConfigurationError, "steps"):
            validate(data._replace(transport=board))

    def test_zero_checkpoint_interval(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(checkpoint=0)
        with self.assertRaisesRegex(ConfigurationError, "positive counts"):
            validate(data._replace(transport=board))

    def test_short_training_needs_a_window(self) -> None:
        data = parse(CONFIG)
        study = data.experiment._replace(screen_windows=0)
        with self.assertRaisesRegex(ConfigurationError, "positive counts"):
            validate(data._replace(experiment=study))

    def test_zero_delay_choices_rejected(self) -> None:
        data = parse(CONFIG)
        lake = data.rovers._replace(delay_choices=0)
        with self.assertRaisesRegex(ConfigurationError, "delays"):
            validate(data._replace(rovers=lake))

    def test_invalid_geometry(self) -> None:
        with self.assertRaises(ConfigurationError):
            check_lake(LAKE._replace(size=4))

    def test_invalid_rate(self) -> None:
        data = parse(CONFIG)
        with self.assertRaises(ConfigurationError):
            validate(data._replace(rovers=data.rovers._replace(flip=0.0)))

    def test_configured_limits(self) -> None:
        board = validate(parse(CONFIG)).transport
        self.assertEqual(board.test_limit, 10)
        self.assertLess(board.episodes, 20_000)
