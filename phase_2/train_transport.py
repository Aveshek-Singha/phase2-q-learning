"""Train the courier from an empty Q-table until every case passes."""
from functools import partial, reduce
from random import Random

from configuration import BOARD
from directions import EIGHT
from driver import attempt
from journey import Check, Layout, Lesson, Progress, Session, Trip
from settings import Transport
from tabular import calculate_epsilon, freeze
from transport_eval import evaluate, has_passed, summarize
from values import Table


def create_table(board: Transport) -> Table:
    """Start at zero, with one extra item code for carrying."""
    cells = board.size ** 2
    return dict.fromkeys(range(cells * (cells + 1)), (0.0,) * len(EIGHT))


def draw_lesson(session: Session, index: int) -> Lesson:
    board, rng = session
    cells = board.size ** 2
    start, item = rng.randrange(cells), rng.randrange(cells)
    chance = calculate_epsilon(index, board.decay, board.floor)
    return Lesson(Layout(board, item, start), rng, chance)


def run_episode(session: Session, run: Progress, index: int) -> Progress:
    lesson = draw_lesson(session, index)
    student = attempt(lesson, run.table)
    trips = run.trips + (Trip(lesson.layout, student.path),)
    return Progress(student.table, trips, run.checks)


def add_check(board: Transport, run: Progress) -> Progress:
    trips = evaluate(freeze(run.table), board)
    checks = run.checks + (Check(len(run.trips), trips),)
    return Progress(run.table, run.trips, checks)


def get_block(board: Transport, start: int) -> range:
    return range(start, min(start + board.checkpoint, board.episodes))


def train_block(session: Session, run: Progress, start: int) -> Progress:
    if has_passed(run.checks[-1]):
        return run
    episodes = get_block(session.board, start)
    result = reduce(partial(run_episode, session), episodes, run)
    return add_check(session.board, result)


def learn_transport(board: Transport = BOARD) -> Progress:
    session = Session(board, Random(board.seed))
    initial = add_check(board, Progress(create_table(board), (), ()))
    starts = range(0, board.episodes, board.checkpoint)
    return reduce(partial(train_block, session), starts, initial)


if __name__ == "__main__":
    print(summarize(learn_transport().checks[-1]))
