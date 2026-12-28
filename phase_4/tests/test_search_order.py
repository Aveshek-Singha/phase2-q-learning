"""Check the order of A* with steps and estimates written by hand."""
from collections.abc import Iterator
from unittest import TestCase

from search import find_path, start_search
from tests.grids import TableProblem


def list_expanded(problem: TableProblem) -> Iterator[str]:
    """Expand every node, even after the goal."""
    search = start_search(problem)
    for node in search.close_nodes():
        search.expand(node)
        yield node


class Order(TestCase):
    def test_better_way_wins_and_nothing_is_expanded_twice(self) -> None:
        """C finds D after 3 steps before B finds it after 2 steps."""
        steps = dict(S="AB", A="C", C="D", B="D", D="E", E="G", G="")
        estimates = dict(S=0, A=0, C=0, B=2, D=1, E=1, G=0)
        problem = TableProblem(steps, estimates)
        self.assertEqual("".join(find_path(problem).path), "SBDEG")
        self.assertEqual("".join(list_expanded(problem)), "SACBDEG")

    def test_smaller_estimate_wins_a_tie(self) -> None:
        steps = dict(S="AB", A="C", B="G", C="", G="")
        estimates = dict(S=2, A=1, C=0, B=1, G=0)
        problem = TableProblem(steps, estimates)
        self.assertEqual("".join(find_path(problem).explored), "SACBG")

    def test_older_entry_wins_the_last_tie(self) -> None:
        steps = dict(S="BA", A="", B="", G="")
        estimates = dict.fromkeys("SABG", 1)
        problem = TableProblem(steps, estimates)
        self.assertEqual("".join(find_path(problem).explored), "SBA")

    def test_first_of_two_equal_ways_stays(self) -> None:
        steps = dict(S="AB", A="G", B="G", G="")
        problem = TableProblem(steps, dict.fromkeys("SABG", 0))
        self.assertEqual("".join(find_path(problem).path), "SAG")
