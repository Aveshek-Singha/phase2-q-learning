from unittest import TestCase

from configuration import CONFIG, LAKE, parse
from settings import MAX_EPISODES, ConfigurationError
from validation import check_lake, validate


class Layout(TestCase):
    def test_episode_limit_is_exclusive(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(episodes=MAX_EPISODES)
        with self.assertRaisesRegex(ConfigurationError, "episodes"):
            validate(data._replace(transport=board))

    def test_goal_outside_board(self) -> None:
        data = parse(CONFIG)
        board = data.transport._replace(goal=data.transport.size**2)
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

    def test_invalid_geometry(self) -> None:
        with self.assertRaises(ConfigurationError):
            check_lake(LAKE._replace(size=4))
