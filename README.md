# log-level-threshold-filter-utils

A tiny, dependency-free helper that filters log records to a half-open level
interval: `min_level <= level < max_level`.  It is designed for handlers that
should accept, for example, only WARNING and ERROR records while dropping DEBUG
and CRITICAL.

```python
import logging
from log_level_threshold_filter_utils import LevelThresholdFilter

handler = logging.StreamHandler()
handler.addFilter(LevelThresholdFilter("WARNING", "CRITICAL"))

logger = logging.getLogger("example")
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)

logger.debug("dropped")
logger.warning("kept")
logger.error("kept")
logger.critical("dropped")
```

The module also exports the building blocks used by the filter:

```python
from log_level_threshold_filter_utils import (
    LEVELS,
    level_value,
    normalize_level,
    parse_level,
    within_bounds,
)

assert level_value("warning") == 30
assert parse_level("CRITICAL") == 50
assert normalize_level(10) == 10
assert within_bounds("ERROR", "WARNING", "CRITICAL") is True
assert within_bounds("CRITICAL", "WARNING", "CRITICAL") is False
assert LEVELS == ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
```

## Why this exists

Python's `logging` module offers filters but no built-in way to express a
bounded level range.  A handler can be set to a single level, and a filter can
reject records below a threshold, but combining a lower and an upper bound
usually means writing a custom callable.  This library provides that callable
and the small utilities around it.

The main trade-off is the half-open interval.  The upper bound is exclusive so
that `max_level="CRITICAL"` excludes CRITICAL records, which is the common
intent when someone asks for "WARNING and ERROR only".  If you need CRITICAL
records to be accepted as well, use a level above CRITICAL as the upper bound
(for example, `logging.CRITICAL + 1`).

## Awkward edge

The filter validates that `min_level < max_level` at construction time.  Passing
equal bounds raises `ValueError`, because an empty interval would silently drop
every record and is almost always a configuration mistake.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

