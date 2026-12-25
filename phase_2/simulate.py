"""Run a frozen policy without exploration or learning."""
from functools import partial, reduce

from fleet import Actions, Event, Events, Kind, World
from mission import advance, create_mission, create_world
from rovers import count_states, encode_rover
from settings import Rovers
from survey import Activity, Case, Scene, Survey, Track, Trial
from tallies import add_counts, count_events
from tracks import create_track, update_track
from training import Counts
from validation import require
from values import Policy


def create_trial(lake: Rovers, policy: Policy, case: Case) -> Trial:
    """Use the seed and flip chance of the case, not of training."""
    require(len(policy) == count_states(lake), "policy size")
    settings = lake._replace(seed=case.seed, flip=case.flip)
    return Trial(create_mission(settings), policy)


def create_survey(trial: Trial, is_flooded: bool) -> Survey:
    world = create_world(trial.mission)._replace(is_flooded=is_flooded)
    tracks = tuple(create_track(slot.rover) for slot in world.slots)
    return Survey(world, tracks, Counts())


def choose_actions(trial: Trial, world: World) -> Actions:
    """Look up the learned action of every rover."""
    lake, policy = trial.mission.lake, trial.policy
    rovers = tuple(slot.rover for slot in world.slots)
    states = (encode_rover(lake, rover, world.is_flooded) for rover in rovers)
    return tuple(policy[state] for state in states)


def follow_event(scene: Scene, track: Track, event: Event | None) -> Track:
    if event:
        return update_track(scene, track, event.move)
    return track


def update_tracks(scene: Scene, survey: Survey, events: Events) -> Survey:
    pairs = zip(survey.tracks, events, strict=True)
    tracks = tuple(follow_event(scene, *pair) for pair in pairs)
    counts = add_counts(survey.counts, count_events(events))
    return survey._replace(tracks=tracks, counts=counts)


def run_tick(trial: Trial, survey: Survey, _: int) -> Survey:
    world = survey.world
    turn = advance(trial.mission, world, choose_actions(trial, world))
    scene = Scene(trial.mission.lake, world.is_flooded)
    updated = update_tracks(scene, survey, turn.events)
    return updated._replace(world=turn.world)


def simulate(lake: Rovers, policy: Policy, case: Case) -> Survey:
    trial = create_trial(lake, policy, case)
    start = create_survey(trial, case.is_flooded)
    return reduce(partial(run_tick, trial), range(case.ticks), start)


def sum_activity(survey: Survey, kind: Kind) -> Activity:
    """Add up what all rovers of one type did."""
    tracks = (track for track in survey.tracks if track.kind is kind)
    return reduce(add_counts, (track.activity for track in tracks))
