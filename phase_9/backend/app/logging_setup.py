import logging


def configure_logging(level: str) -> None:
    logging.basicConfig(level=level, format="%(asctime)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
