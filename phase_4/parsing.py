"""Turn JSON values into rows of whole numbers."""
from layout import Row
from settings import ConfigurationError, Json
from validation import require


def parse_integer(value: Json) -> int:
    """JSON true and false are not numbers here."""
    if type(value) is int:
        return value
    raise ConfigurationError(f"Expected a whole number, got {value!r}")


def parse_text(value: Json) -> str:
    if isinstance(value, str):
        return value
    raise ConfigurationError(f"Expected a text, got {value!r}")


def parse_list(value: Json) -> list[Json]:
    if isinstance(value, list):
        return value
    raise ConfigurationError(f"Expected a list, got {value!r}")


def parse_row(model: type[Row], value: Json) -> Row:
    numbers = tuple(map(parse_integer, parse_list(value)))
    is_complete = len(numbers) == len(model._fields)
    require(is_complete, f"Expected {model._fields}, got {numbers}")
    return model._make(numbers)


def parse_rows(model: type[Row], value: Json) -> tuple[Row, ...]:
    return tuple(parse_row(model, item) for item in parse_list(value))


def get_section(value: Json, fields: tuple[str, ...]) -> dict[str, Json]:
    """Every field must be present, and no other field may be."""
    if isinstance(value, dict):
        require(set(value) == set(fields), f"Expected fields {fields}")
        return value
    raise ConfigurationError(f"Expected an object with {fields}")
