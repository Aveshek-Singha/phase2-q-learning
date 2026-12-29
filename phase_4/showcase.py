"""Play the whole game, show it and report how it ended."""
import logging
import sys
from argparse import ArgumentParser
from collections.abc import Sequence
from uuid import uuid4

from blueprint_file import load_blueprint
from config_file import load_limits
from film import Film
from frames import create_frames, describe_turn
from game import create_game, play
from playback import save_film, show_film
from rules import (
    CONFIG_FILE, FILM_NAME, LOG_FORMAT, MAZE_FILE, OUTPUTS, PROJECT,
)
from world import Game, GameError, Turn

LOGGER = logging.getLogger(__name__)


def has_save_option(arguments: Sequence[str]) -> bool:
    parser = ArgumentParser(description=__doc__)
    text = "save the game as a GIF instead of opening a window"
    parser.add_argument("--save", action="store_true", help=text)
    return bool(parser.parse_args(arguments).save)


def save_in_new_folder(film: Film) -> None:
    folder = OUTPUTS / uuid4().hex
    (PROJECT / folder).mkdir(parents=True)
    LOGGER.info("Saving the game takes about a minute")
    save_film(film, PROJECT / folder / FILM_NAME)
    LOGGER.info("Saved %s", folder / FILM_NAME)


def report_end(game: Game, turn: Turn) -> None:
    LOGGER.info("%s", describe_turn(game, turn))
    if turn.food:
        raise GameError(f"{len(turn.food)} dots are left")


def run_demo(arguments: Sequence[str]) -> None:
    present = save_in_new_folder if has_save_option(arguments) else show_film
    blueprint = load_blueprint(MAZE_FILE)
    game = create_game(blueprint, load_limits(CONFIG_FILE))
    turns = tuple(play(game))
    present(Film(blueprint, create_frames(game, turns)))
    report_end(game, turns[-1])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    run_demo(sys.argv[1:])
