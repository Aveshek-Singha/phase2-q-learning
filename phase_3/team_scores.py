"""Joint scores on the original layouts and turn orders."""
from functools import partial
from random import Random
from typing import NamedTuple

from exam import SEEDS, Cases, Policy
from rules import COURIERS, MAX_MOVES
from shuttle import Place
from team_trials import Team, finished, run_team

type Teams = tuple[Team, ...]


class TeamRow(NamedTuple):
    seed: int
    start: str
    cases: int
    passed: int
    quick: int
    collided: int
    late: int
    maximum: int


def slowest(team: Team) -> int:
    return max(trip.moves for trip in team.trips)


def passed(team: Team) -> bool:
    return all((team.collided is False, finished(team),
                slowest(team) <= MAX_MOVES))


def summarize(seed: int, start: str, teams: Teams) -> TeamRow:
    times = tuple(map(slowest, filter(passed, teams)))
    quick = sum(time < MAX_MOVES for time in times)
    hits = sum(team.collided for team in teams)
    late = len(teams) - hits - len(times)
    return TeamRow(seed, start, len(teams), len(times), quick, hits,
                   late, max(times, default=0))


def uniform(cases: Cases, teams: Teams, place: Place) -> Teams:
    pairs = zip(cases, teams, strict=True)
    return tuple(t for c, t in pairs if c.places == (place,) * COURIERS)


def by_seed(policy: Policy, cases: Cases, seed: int) -> tuple[TeamRow, ...]:
    run = partial(run_team, policy, Random(seed))
    teams = tuple(map(run, cases))
    rows = [summarize(seed, "all", teams)]
    for place in Place:
        rows.append(summarize(seed, place.value, uniform(cases, teams, place)))
    return tuple(rows)


def evaluate_team(policy: Policy, cases: Cases) -> tuple[TeamRow, ...]:
    groups = (by_seed(policy, cases, seed) for seed in SEEDS)
    return tuple(row for group in groups for row in group)


def format_table(rows: tuple[TeamRow, ...]) -> str:
    header = ",".join(TeamRow._fields)
    lines = (",".join(map(str, row)) for row in rows)
    return "\n".join((header, *lines))
