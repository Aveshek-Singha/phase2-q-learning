"""Let the courier act and update its Q-table after every move."""
from functools import partial, reduce

from journey import Layout, Lesson, PathState, Student
from tabular import choose, replace, update
from transport import encode, is_delivered, move, reset
from values import Rates, Table, Target


def attempt(lesson: Lesson, table: Table) -> Student:
    """Practice one episode until delivery or the training cap."""
    board = lesson.layout.board
    student = Student(table, reset(lesson.layout))
    steps = range(board.cap_factor * board.size ** 2)
    return reduce(partial(step, lesson), steps, student)


def step(lesson: Lesson, student: Student, _: int) -> Student:
    if is_delivered(lesson.layout, student.path):
        return student
    return learn(lesson, student, pick_action(lesson, student))


def pick_action(lesson: Lesson, student: Student) -> int:
    draws = lesson.rng.random(), lesson.rng.random()
    row = student.table[encode(lesson.layout, student.path)]
    return choose(row, draws, lesson.chance)


def learn(lesson: Lesson, student: Student, action: int) -> Student:
    state = encode(lesson.layout, student.path)
    path = move(lesson.layout, student.path, action)
    target = get_target(lesson.layout, student, path)
    row = student.table[state]
    changed = replace(row, action, estimate(lesson, row[action], target))
    return Student(student.table | {state: changed}, path)


def get_target(layout: Layout, student: Student, path: PathState) -> Target:
    """Only delivery has no future. The training cap keeps its value."""
    row = student.table[encode(layout, path)]
    future = 0.0 if is_delivered(layout, path) else max(row)
    return Target(path.reward - student.path.reward, future)


def estimate(lesson: Lesson, current: float, target: Target) -> float:
    board = lesson.layout.board
    return update(current, target, Rates(board.gamma, board.alpha))
