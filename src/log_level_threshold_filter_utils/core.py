"""Core filtering primitives for log-level-threshold-filter-utils.

Design decision: levels are represented by the standard library ``logging``
constants and ordered by their numeric value.  The filter accepts records whose
level is greater than or equal to a minimum and strictly less than a maximum.
This half-open interval matches the common handler configuration
``WARNING <= level < CRITICAL`` and makes ``max_level=CRITICAL`` exclude CRITICAL
records, which is what the brief asks for ("between WARNING and ERROR, excluding
DEBUG and CRITICAL").
"""

from __future__ import annotations

import logging
from typing import Final

#: Ordered tuple of the standard logging level names, from least to most severe.
LEVELS: Final[tuple[str, ...]] = (
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
)

_LEVEL_VALUES: Final[dict[str, int]] = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def level_value(level: int | str) -> int:
    """Return the numeric value of *level*.

    Accepts either an ``int`` (returned unchanged) or a case-insensitive level
    name from :data:`LEVELS`.

    Raises:
        ValueError: if *level* is a string that is not a known level name.
        TypeError: if *level* is neither ``int`` nor ``str``.
    """
    if isinstance(level, bool):
        # bool is a subclass of int, but treating True as a level is a bug.
        raise TypeError(f"level must be int or str, not bool: {level!r}")
    if isinstance(level, int):
        return level
    if isinstance(level, str):
        return parse_level(level)
    raise TypeError(f"level must be int or str, not {type(level).__name__}: {level!r}")


def parse_level(name: str) -> int:
    """Convert a level name to its numeric value.

    The lookup is case-insensitive so callers can pass ``"warning"`` or
    ``"WARNING"`` interchangeably.
    """
    try:
        return _LEVEL_VALUES[name.upper()]
    except KeyError as exc:
        raise ValueError(f"unknown log level: {name!r}") from exc


def normalize_level(level: int | str) -> int:
    """Alias for :func:`level_value` kept for readability in call sites."""
    return level_value(level)


def within_bounds(level: int | str, min_level: int | str, max_level: int | str) -> bool:
    """Return ``True`` if *level* is within ``[min_level, max_level)``.

    The lower bound is inclusive and the upper bound is exclusive.  This is a
    deliberate choice: the common use case is to keep ``WARNING`` and ``ERROR``
    while dropping ``CRITICAL``, which is expressed as
    ``min_level="WARNING"`` and ``max_level="CRITICAL"``.
    """
    value = level_value(level)
    low = level_value(min_level)
    high = level_value(max_level)
    return low <= value < high


class LevelThresholdFilter:
    """A filter that accepts records between *min_level* and *max_level*.

    The interval is half-open: ``min_level <= level < max_level``.  Records at
    or above *max_level* are rejected, so ``max_level="CRITICAL"`` excludes
    CRITICAL records.

    The filter is callable and exposes a ``filter`` method compatible with
    :mod:`logging`'s ``Filter`` protocol (a callable returning ``bool``).
    """

    def __init__(
        self,
        min_level: int | str = "DEBUG",
        max_level: int | str = "CRITICAL",
    ) -> None:
        self.min_level = level_value(min_level)
        self.max_level = level_value(max_level)
        if self.min_level >= self.max_level:
            raise ValueError(
                f"min_level ({self.min_level}) must be strictly less than "
                f"max_level ({self.max_level})"
            )

    def __repr__(self) -> str:
        return (
            f"LevelThresholdFilter(min_level={self.min_level!r}, "
            f"max_level={self.max_level!r})"
        )

    def __call__(self, record: logging.LogRecord) -> bool:
        """Return ``True`` if *record* is within the configured bounds."""
        return self.min_level <= record.levelno < self.max_level

    def filter(self, record: logging.LogRecord) -> bool:
        """Compatibility method mirroring :meth:`logging.Filter.filter`."""
        return self(record)
