from enum import StrEnum


class CaptureSource(StrEnum):
    SELECTION = "selection"
    TITLE = "page_title"


class Operation(StrEnum):
    UPSERT = "upsert"
    DELETE = "delete"


class Status(StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    DEAD = "dead"
    CANCELLED = "cancelled"
