"""Check that every number belongs to its own saved policy."""
from unittest import TestCase

from chart_data import CurveRow
from chart_numbers import create_row, measure_run
from lake_usage import measure_usage
from rover_curves import list_rates
from tests.short_run import BRIEF, RUN
from tests.studies import SHORT

CURVES = measure_run(BRIEF, SHORT, RUN)


class Numbers(TestCase):
    def test_every_sample_has_its_own_usage(self) -> None:
        for sample, reading in zip(RUN, CURVES.readings, strict=True):
            usages = measure_usage(BRIEF, SHORT, sample.policy)
            self.assertEqual(reading, (sample.window, usages))

    def test_rates_come_from_the_same_samples(self) -> None:
        self.assertEqual(CURVES.rates[1:], list_rates(RUN)[1:])

    def test_row_joins_the_rate_and_the_usage(self) -> None:
        rate, reading = CURVES.rates[2], CURVES.readings[2]
        west, north = reading.usages
        expected = CurveRow(4, 40, 0.5, 0.2, west.dry, 0, 0, north.flooded)
        self.assertEqual(create_row(rate, reading), expected)
