import logging
import unittest

from log_level_threshold_filter_utils import (
    LEVELS,
    LevelThresholdFilter,
    level_value,
    normalize_level,
    parse_level,
    within_bounds,
)


class TestLevelValue(unittest.TestCase):
    def test_int_passthrough(self):
        self.assertEqual(level_value(logging.WARNING), logging.WARNING)

    def test_name_lookup(self):
        self.assertEqual(level_value("warning"), logging.WARNING)
        self.assertEqual(level_value("WARNING"), logging.WARNING)

    def test_unknown_name(self):
        with self.assertRaises(ValueError):
            level_value("NOT_A_LEVEL")

    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            level_value(True)

    def test_non_int_str_rejected(self):
        with self.assertRaises(TypeError):
            level_value(1.5)


class TestParseLevel(unittest.TestCase):
    def test_known_levels(self):
        for name in LEVELS:
            self.assertEqual(parse_level(name), logging.getLevelName(name))

    def test_case_insensitive(self):
        self.assertEqual(parse_level("critical"), logging.CRITICAL)

    def test_unknown(self):
        with self.assertRaises(ValueError):
            parse_level("verbose")


class TestNormalizeLevel(unittest.TestCase):
    def test_matches_level_value(self):
        self.assertEqual(normalize_level("ERROR"), level_value("ERROR"))


class TestWithinBounds(unittest.TestCase):
    def test_half_open_interval(self):
        self.assertTrue(within_bounds("WARNING", "WARNING", "CRITICAL"))
        self.assertTrue(within_bounds("ERROR", "WARNING", "CRITICAL"))
        self.assertFalse(within_bounds("DEBUG", "WARNING", "CRITICAL"))
        self.assertFalse(within_bounds("CRITICAL", "WARNING", "CRITICAL"))

    def test_numeric_levels(self):
        self.assertTrue(within_bounds(logging.INFO, logging.DEBUG, logging.WARNING))
        self.assertFalse(within_bounds(logging.WARNING, logging.DEBUG, logging.WARNING))


class TestLevelThresholdFilter(unittest.TestCase):
    def _record(self, level: int) -> logging.LogRecord:
        return logging.LogRecord(
            name="test",
            level=level,
            pathname=__file__,
            lineno=0,
            msg="message",
            args=(),
            exc_info=None,
        )

    def test_default_accepts_all_standard_levels(self):
        filt = LevelThresholdFilter()
        for name in LEVELS:
            if name == "CRITICAL":
                self.assertFalse(filt(self._record(level_value(name))), name)
            else:
                self.assertTrue(filt(self._record(level_value(name))), name)

    def test_warning_to_error_interval(self):
        filt = LevelThresholdFilter("WARNING", "CRITICAL")
        self.assertFalse(filt(self._record(logging.DEBUG)))
        self.assertFalse(filt(self._record(logging.INFO)))
        self.assertTrue(filt(self._record(logging.WARNING)))
        self.assertTrue(filt(self._record(logging.ERROR)))
        self.assertFalse(filt(self._record(logging.CRITICAL)))

    def test_filter_method_matches_call(self):
        filt = LevelThresholdFilter("WARNING", "CRITICAL")
        rec = self._record(logging.ERROR)
        self.assertEqual(filt(rec), filt.filter(rec))

    def test_invalid_bounds(self):
        with self.assertRaises(ValueError):
            LevelThresholdFilter("ERROR", "WARNING")

    def test_equal_bounds_rejected(self):
        with self.assertRaises(ValueError):
            LevelThresholdFilter("WARNING", "WARNING")

    def test_repr(self):
        filt = LevelThresholdFilter("WARNING", "CRITICAL")
        self.assertEqual(
            repr(filt),
            "LevelThresholdFilter(min_level=30, max_level=50)",
        )


if __name__ == "__main__":
    unittest.main()
