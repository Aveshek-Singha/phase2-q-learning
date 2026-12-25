"""Update the shared Q-table after all rovers have moved."""
from functools import partial, reduce

from fleet import Event, Events, Move, Rover
from hazards import list_active
from rovers import encode_rover, has_delivered
from settings import Rovers
from tabular import replace, update
from training import Backup, Change, Changes, Experience, Method, Rule
from values import Rates, Table, Target


def forecast_flood(lake: Rovers, is_flooded: bool) -> float:
    """Give the chance that the lake is flooded after it may flip."""
    return 1 - lake.flip if is_flooded else lake.flip


def weigh_flood(rule: Rule, experience: Experience) -> float:
    if rule.method is Method.EXPECTED:
        return forecast_flood(rule.lake, experience.is_flooded)
    return float(experience.turn.world.is_flooded)


def find_best(backup: Backup, rover: Rover, is_flooded: bool) -> float:
    return max(backup.table[encode_rover(backup.lake, rover, is_flooded)])


def estimate_future(backup: Backup, move: Move) -> float:
    """Weigh both lake states. Nothing follows a delivery."""
    if has_delivered(move):
        return 0.0
    dry = find_best(backup, move.end, is_flooded=False)
    flooded = find_best(backup, move.end, is_flooded=True)
    return dry + backup.flood_chance * (flooded - dry)


def calculate_change(backup: Backup, event: Event) -> Change:
    lake, action = backup.lake, event.move.action
    state = encode_rover(lake, event.move.start, backup.is_flooded)
    target = Target(event.reward, estimate_future(backup, event.move))
    rates = Rates(lake.gamma, lake.alpha)
    value = update(backup.table[state][action], target, rates)
    return Change(state, action, value)


def calculate_changes(backup: Backup, events: Events) -> Changes:
    """Compare every move with the same old table."""
    active = list_active(events)
    return tuple(calculate_change(backup, event) for event in active)


def write_change(table: Table, rows: Table, change: Change) -> Table:
    """Collect new rows without touching the old table."""
    state, action, value = change
    row = rows.get(state, table[state])
    return rows | {state: replace(row, action, value)}


def learn_turn(rule: Rule, table: Table, experience: Experience) -> Table:
    """Rovers that share a state and action make one equal update."""
    chance = weigh_flood(rule, experience)
    backup = Backup(rule.lake, table, experience.is_flooded, chance)
    changes = calculate_changes(backup, experience.turn.events)
    rows: Table = {}
    return table | reduce(partial(write_change, table), changes, rows)
