"""Check that the exact check finds every kind of bad policy."""
from functools import reduce
from unittest import TestCase

from directions import WAIT
from fleet import Kind, Rover
from proof import LAKE_STATES, Proof, View
from rovers import encode_rover
from settings import ConfigurationError
from tests.constants import DOWN, EMPTY, FLEET, LEFT, LOADED, UP
from tests.policies import AROUND, CAREFUL, CARELESS, IDLE, LINGERING
from values import Policy
from verify_policy import is_proven, verify_policy

# The straight trip has eight cells, each seen dry and flooded.
STRAIGHT = Proof(reached=16, wrong=(), stuck=())
WEST_PAD = Rover(Kind.TYPE_A, 10, EMPTY)
NORTH_PAD = Rover(Kind.TYPE_B, 2, EMPTY)
WEST_SHORES = (Rover(Kind.TYPE_A, 11, EMPTY), Rover(Kind.TYPE_A, 13, LOADED))
NORTH_SHORES = (Rover(Kind.TYPE_B, 7, EMPTY), Rover(Kind.TYPE_B, 17, LOADED))


def see_both(rover: Rover) -> tuple[View, ...]:
    """Show the same rover in a dry world, then in a flooded one."""
    return tuple(View(rover, state) for state in LAKE_STATES)


def change_action(policy: Policy, view: View, action: int) -> Policy:
    state = encode_rover(FLEET, *view)
    return policy[:state] + (action,) + policy[state + 1:]


def stop_rover(policy: Policy, view: View) -> Policy:
    return change_action(policy, view, WAIT)


class Safe(TestCase):
    def test_careful_policy_is_proven(self) -> None:
        proofs = verify_policy(FLEET, CAREFUL)
        self.assertEqual(proofs, (STRAIGHT, STRAIGHT))
        self.assertTrue(is_proven(proofs))

    def test_going_around_is_proven_without_any_crossing(self) -> None:
        proofs = verify_policy(FLEET, AROUND)
        route = STRAIGHT._replace(reached=24)
        self.assertEqual(proofs, (route, route))

    def test_fault_that_no_rover_reaches_is_ignored(self) -> None:
        _, flooded = see_both(Rover(Kind.TYPE_A, 7, EMPTY))
        policy = change_action(CAREFUL, flooded, DOWN)
        self.assertEqual(verify_policy(FLEET, policy), (STRAIGHT, STRAIGHT))

    def test_policy_must_cover_every_state(self) -> None:
        for policy in (IDLE[1:], (*IDLE, WAIT)):
            with self.assertRaisesRegex(ConfigurationError, "policy size"):
                verify_policy(FLEET, policy)


class Wrong(TestCase):
    def test_careless_policy_enters_from_both_shores(self) -> None:
        proofs = verify_policy(FLEET, CARELESS)
        west = tuple(see_both(rover)[1] for rover in WEST_SHORES)
        north = tuple(see_both(rover)[0] for rover in NORTH_SHORES)
        self.assertEqual(tuple(row.wrong for row in proofs), (west, north))
        self.assertEqual(tuple(row.stuck for row in proofs), ((), ()))
        self.assertFalse(is_proven(proofs))

    def test_one_wrong_action_is_enough(self) -> None:
        _, flooded = see_both(WEST_SHORES[1])
        policy = change_action(CAREFUL, flooded, LEFT)
        west, north = verify_policy(FLEET, policy)
        self.assertEqual((west.wrong, north), ((flooded,), STRAIGHT))
        self.assertFalse(is_proven((west, north)))
        self.assertFalse(is_proven((north, west)))

    def test_staying_in_the_lake_is_wrong_after_it_dries(self) -> None:
        _, north = verify_policy(FLEET, LINGERING)
        dry, _ = see_both(Rover(Kind.TYPE_B, 12, EMPTY))
        self.assertEqual(north.wrong, (dry,))


class Stuck(TestCase):
    def test_idle_policy_never_leaves_the_pad(self) -> None:
        west, north = verify_policy(FLEET, IDLE)
        self.assertEqual(west, Proof(2, (), see_both(WEST_PAD)))
        self.assertEqual(north, Proof(2, (), see_both(NORTH_PAD)))
        self.assertFalse(is_proven((west, north)))

    def test_collecting_without_a_delivery_is_stuck(self) -> None:
        site = see_both(Rover(Kind.TYPE_A, 14, LOADED))
        west, _ = verify_policy(FLEET, reduce(stop_rover, site, CAREFUL))
        self.assertEqual((west.reached, len(west.stuck)), (10, 10))

    def test_rare_dead_end_is_found_beside_a_good_route(self) -> None:
        aside = see_both(Rover(Kind.TYPE_A, 6, EMPTY))
        _, flooded = see_both(WEST_SHORES[0])
        blocked = reduce(stop_rover, aside, CAREFUL)
        policy = change_action(blocked, flooded, UP)
        expected = Proof(18, (), (*aside, flooded))
        self.assertEqual(verify_policy(FLEET, policy), (expected, STRAIGHT))
