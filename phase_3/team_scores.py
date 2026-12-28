"""Joint scores on the original layouts and turn orders."""
from functools import partial
from random import Random

from exam import SEEDS, Cases, Policy
from rules import COURIERS, MAX_MOVES
from shuttle import Place
from team_models import ALL_STARTS, Team, TeamRow, Teams
from team_trials import has_finished, run_team


def slowest(team: Team) -> int:
    return max(trip.moves for trip in team.trips)


def has_passed(team: Team) -> bool:
    is_in_time = slowest(team) <= MAX_MOVES
    is_safe = team.has_collided is False
    return all((is_safe, has_finished(team), is_in_time))


def summarize(seed: int, start: str, teams: Teams) -> TeamRow:
    times = tuple(map(slowest, filter(has_passed, teams)))
    quick = sum(time < MAX_MOVES for time in times)
    hits = sum(team.has_collided for team in teams)
    late = len(teams) - hits - len(times)
    top = max(times, default=0)
    return TeamRow(seed, start, len(teams), len(times), quick, hits, late, top)


def uniform(cases: Cases, teams: Teams, place: Place) -> Teams:
    pairs = zip(cases, teams, strict=True)
    return tuple(t for c, t in pairs if c.places == (place,) * COURIERS)


def by_seed(policy: Policy, cases: Cases, seed: int) -> tuple[TeamRow, ...]:
    run = partial(run_team, policy, Random(seed))
    teams = tuple(map(run, cases))
    total = summarize(seed, ALL_STARTS, teams)
    subsets = (uniform(cases, teams, place) for place in Place)
    pairs = zip(Place, subsets, strict=True)
    return total, *(summarize(seed, p.value, group) for p, group in pairs)


def evaluate_team(policy: Policy, cases: Cases) -> tuple[TeamRow, ...]:
    groups = (by_seed(policy, cases, seed) for seed in SEEDS)
    return tuple(row for group in groups for row in group)


def format_table(rows: tuple[TeamRow, ...]) -> str:
    header = ",".join(TeamRow._fields)
    lines = (",".join(map(str, row)) for row in rows)
    return "\n".join((header, *lines))
