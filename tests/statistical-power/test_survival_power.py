"""Tests for the closed-form survival-power helper.

These tests run without numpy/scipy/statsmodels: the module is standard library
only. Numerical anchors come from independent closed-form calculations and a
numerical integral in the test itself rather than from the implementation under
test.
"""

from __future__ import annotations

import io
import json
import math
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from statistics import NormalDist

import skill_contract

sys.dont_write_bytecode = True

SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "statistical-power"
SCRIPTS = SKILL_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import survival_power  # noqa: E402

CliHelpTests = skill_contract.cli.help_test_case(SKILL_ROOT)


def _z(p: float) -> float:
    return NormalDist().inv_cdf(p)


def _numeric_event_probability(
    hazard: float,
    accrual: float,
    followup: float,
    loss_probability: float,
    steps: int = 20_000,
) -> float:
    """Independent Simpson integral over uniform entry times for checking."""
    duration = accrual + followup
    loss_hazard = (
        -math.log1p(-loss_probability) / duration if loss_probability > 0 else 0.0
    )
    total = hazard + loss_hazard
    if accrual == 0:
        return (hazard / total) * (1 - math.exp(-total * followup))

    def integrand(entry: float) -> float:
        available = duration - entry
        return (hazard / total) * (1 - math.exp(-total * available))

    h = accrual / steps
    total_integral = integrand(0.0) + integrand(accrual)
    for index in range(1, steps):
        weight = 4 if index % 2 else 2
        total_integral += weight * integrand(index * h)
    return total_integral * h / 3 / accrual


class EventCountTests(unittest.TestCase):
    def test_schoenfeld_matches_published_hand_calculation(self) -> None:
        # HR 0.5, alpha 0.05 two-sided, 80% power, 1:1 allocation -> 66 events.
        expected = (
            (_z(0.975) + _z(0.80)) ** 2
            / (0.25 * math.log(0.5) ** 2)
        )
        self.assertAlmostEqual(expected, 65.345, places=2)
        self.assertEqual(survival_power.events_schoenfeld(0.5), 66)

    def test_freedman_matches_hand_calculation(self) -> None:
        # Equal allocation cancels the 4*p1*p2 factor: (zsum*(HR+1)/(HR-1))^2.
        expected = ((_z(0.975) + _z(0.80)) * 1.5 / -0.5) ** 2
        self.assertAlmostEqual(expected, 70.639, places=2)
        self.assertEqual(survival_power.events_freedman(0.5), 71)

    def test_freedman_requires_at_least_as_many_events_as_schoenfeld(self) -> None:
        for hr in (0.4, 0.5, 0.7, 0.9, 1.1, 1.4, 2.0, 3.0):
            with self.subTest(hr=hr):
                self.assertGreaterEqual(
                    survival_power.events_freedman(hr),
                    survival_power.events_schoenfeld(hr),
                )

    def test_event_count_functions_round_trip_with_power(self) -> None:
        cases = (
            (0.5, 1.0, 0.05, 0.80, "two-sided"),
            (0.7, 1.0, 0.05, 0.90, "two-sided"),
            (1.5, 2.0, 0.025, 0.80, "two-sided"),
            (0.6, 0.5, 0.05, 0.80, "two-sided"),
            (0.7, 1.0, 0.05, 0.80, "one-sided"),
            (1.4, 1.0, 0.05, 0.85, "one-sided"),
        )
        for hr, allocation, alpha, power, sidedness in cases:
            with self.subTest(fn="events_schoenfeld", hr=hr, sidedness=sidedness):
                events = survival_power.events_schoenfeld(
                    hr, alpha, power, allocation, sidedness
                )
                achieved = survival_power.logrank_power(
                    events, hr, alpha, allocation, sidedness
                )
                previous = survival_power.logrank_power(
                    events - 1, hr, alpha, allocation, sidedness
                )
                self.assertGreaterEqual(achieved + 1e-12, power)
                self.assertLess(previous, power)
            with self.subTest(fn="events_freedman", hr=hr, sidedness=sidedness):
                # Freedman is a conservative approximation with its own event
                # formula, so it is checked against Schoenfeld and target power
                # rather than against an inverse of logrank_power().
                freedman = survival_power.events_freedman(
                    hr, alpha, power, allocation, sidedness
                )
                schoenfeld = survival_power.events_schoenfeld(
                    hr, alpha, power, allocation, sidedness
                )
                self.assertGreaterEqual(freedman, schoenfeld)
                self.assertGreaterEqual(
                    survival_power.logrank_power(
                        freedman, hr, alpha, allocation, sidedness
                    )
                    + 1e-12,
                    power,
                )

    def test_event_count_increases_with_smaller_effects_and_higher_power(self) -> None:
        self.assertLess(
            survival_power.events_schoenfeld(0.5),
            survival_power.events_schoenfeld(0.7),
        )
        self.assertLess(
            survival_power.events_schoenfeld(0.7, power=0.80),
            survival_power.events_schoenfeld(0.7, power=0.95),
        )

    def test_schoenfeld_is_symmetric_under_reciprocal_hazard_ratio(self) -> None:
        self.assertEqual(
            survival_power.events_schoenfeld(0.5),
            survival_power.events_schoenfeld(2.0),
        )

    def test_equal_allocation_minimizes_events(self) -> None:
        equal = survival_power.events_schoenfeld(0.7, allocation=1.0)
        unequal_two = survival_power.events_schoenfeld(0.7, allocation=2.0)
        unequal_half = survival_power.events_schoenfeld(0.7, allocation=0.5)
        self.assertGreater(unequal_two, equal)
        self.assertEqual(unequal_two, unequal_half)

    def test_one_sided_test_needs_fewer_events(self) -> None:
        two = survival_power.events_schoenfeld(0.7, sidedness="two-sided")
        one = survival_power.events_schoenfeld(0.7, sidedness="one-sided")
        self.assertLess(one, two)

    def test_higher_alpha_needs_fewer_events(self) -> None:
        self.assertLess(
            survival_power.events_schoenfeld(0.7, alpha=0.10),
            survival_power.events_schoenfeld(0.7, alpha=0.01),
        )

    def test_invalid_event_inputs_are_rejected(self) -> None:
        for hr in (0, -0.5, 1.0, float("nan"), float("inf"), True):
            with self.subTest(hr=hr), self.assertRaises(ValueError):
                survival_power.events_schoenfeld(hr)
        for kwargs in (
            {"alpha": 0.0},
            {"alpha": 1.0},
            {"power": 0.0},
            {"power": 1.0},
            {"alpha": 0.05, "power": 0.05},
            {"allocation": 0.0},
            {"allocation": -1.0},
            {"sidedness": "both"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                survival_power.events_schoenfeld(0.7, **kwargs)

    def test_power_rejects_bad_events_and_parameters(self) -> None:
        for events in (0, -1, float("nan"), float("inf")):
            with self.subTest(events=events), self.assertRaises(ValueError):
                survival_power.logrank_power(events, 0.7)
        with self.assertRaises(ValueError):
            survival_power.logrank_power(100, 1.0)


class EventProbabilityTests(unittest.TestCase):
    def test_matches_independent_numerical_integration(self) -> None:
        cases = (
            (math.log(2) / 24, 18.0, 12.0, 0.0),
            (math.log(2) / 24, 18.0, 12.0, 0.10),
            (0.02, 6.0, 18.0, 0.25),
            (0.35, 2.0, 1.0, 0.05),
            (0.1, 12.0, 0.0, 0.0),
            (0.1, 0.0, 12.0, 0.15),
        )
        for hazard, accrual, followup, loss in cases:
            with self.subTest(
                hazard=hazard, accrual=accrual, followup=followup, loss=loss
            ):
                actual = survival_power.event_probability(
                    hazard, accrual, followup, loss
                )
                expected = _numeric_event_probability(
                    hazard, accrual, followup, loss
                )
                self.assertAlmostEqual(actual, expected, places=10)

    def test_no_accrual_limit_matches_closed_form(self) -> None:
        hazard, followup = 0.03, 10.0
        expected = 1 - math.exp(-hazard * followup)
        self.assertAlmostEqual(
            survival_power.event_probability(hazard, 0.0, followup), expected
        )

    def test_loss_reduces_and_longer_followup_increases_event_probability(self) -> None:
        base = survival_power.event_probability(0.03, 12.0, 12.0, 0.0)
        with_loss = survival_power.event_probability(0.03, 12.0, 12.0, 0.2)
        longer = survival_power.event_probability(0.03, 12.0, 24.0, 0.0)
        self.assertLess(with_loss, base)
        self.assertGreater(longer, base)
        self.assertGreater(base, 0.0)
        self.assertLess(base, 1.0)

    def test_extreme_limits(self) -> None:
        self.assertAlmostEqual(
            survival_power.event_probability(1e-6, 0.0, 1.0),
            1 - math.exp(-1e-6),
            places=12,
        )
        self.assertAlmostEqual(
            survival_power.event_probability(0.5, 1000.0, 1000.0, 0.0),
            1.0,
            places=6,
        )
        # Tiny accrual must not divide by zero or lose precision.
        tiny = survival_power.event_probability(0.05, 1e-9, 10.0, 0.0)
        self.assertAlmostEqual(tiny, 1 - math.exp(-0.5), places=8)

    def test_invalid_probability_inputs_are_rejected(self) -> None:
        for args in (
            (0.0, 12.0, 12.0, 0.0),
            (-0.1, 12.0, 12.0, 0.0),
            (0.05, -1.0, 12.0, 0.0),
            (0.05, 12.0, -1.0, 0.0),
            (0.05, 0.0, 0.0, 0.0),
            (0.05, 12.0, 12.0, 1.0),
            (0.05, 12.0, 12.0, -0.1),
            (math.nan, 12.0, 12.0, 0.0),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                survival_power.event_probability(*args)


class PlanTests(unittest.TestCase):
    def plan(self, **overrides):
        kwargs = dict(
            hr=0.7,
            median_survival=24.0,
            accrual=18.0,
            followup=12.0,
            loss_probability=0.10,
        )
        kwargs.update(overrides)
        return survival_power.plan_survival_trial(**kwargs)

    def test_plan_returns_consistent_minimal_sample_size(self) -> None:
        plan = self.plan()
        self.assertEqual(plan["n2"], plan["n1"])
        self.assertEqual(plan["total_n"], plan["n1"] + plan["n2"])
        expected_events = (
            plan["n1"] * plan["control_event_probability"]
            + plan["n2"] * plan["treatment_event_probability"]
        )
        self.assertAlmostEqual(plan["expected_events"], expected_events, places=9)
        self.assertGreaterEqual(plan["achieved_power"] + 1e-12, plan["target_power"])
        self.assertLess(plan["achieved_power"], 1.0)
        self.assertEqual(
            plan["required_events"],
            survival_power.events_schoenfeld(0.7, 0.05, 0.80, 1.0, "two-sided"),
        )
        self.assertGreaterEqual(plan["expected_events"] + 1e-9, plan["required_events"])
        self.assertAlmostEqual(
            plan["achieved_power"],
            survival_power.logrank_power(
                expected_events, 0.7, 0.05, plan["n2"] / plan["n1"], "two-sided"
            ),
            places=12,
        )

        # One fewer participant in arm 1 (with the matching arm 2 ratio) must
        # fall short of the required event count, otherwise n1 was not minimal.
        smaller_n1 = plan["n1"] - 1
        smaller_n2 = max(1, math.ceil(plan["allocation_ratio"] * smaller_n1))
        smaller_events = (
            smaller_n1 * plan["control_event_probability"]
            + smaller_n2 * plan["treatment_event_probability"]
        )
        self.assertLess(smaller_events, plan["required_events"])

    def test_plan_event_probabilities_follow_the_hazard_ratio(self) -> None:
        plan = self.plan(hr=0.7, loss_probability=0.0)
        self.assertLess(
            plan["treatment_event_probability"], plan["control_event_probability"]
        )
        self.assertAlmostEqual(
            plan["control_hazard"], math.log(2.0) / 24.0, places=12
        )
        self.assertAlmostEqual(
            plan["treatment_hazard"], 0.7 * plan["control_hazard"], places=12
        )
        harmful = self.plan(hr=1.4, loss_probability=0.0)
        self.assertGreater(
            harmful["treatment_event_probability"],
            harmful["control_event_probability"],
        )

    def test_unequal_allocation_uses_ratio_for_arm_two(self) -> None:
        plan = self.plan(allocation=2.0)
        self.assertEqual(plan["n2"], 2 * plan["n1"])
        self.assertGreater(plan["n2"], plan["n1"])
        expected_events = (
            plan["n1"] * plan["control_event_probability"]
            + plan["n2"] * plan["treatment_event_probability"]
        )
        self.assertAlmostEqual(plan["expected_events"], expected_events, places=9)
        self.assertGreaterEqual(plan["achieved_power"] + 1e-12, 0.80)

    def test_unequal_allocation_fractional_ratio_rounds_arm_two_up(self) -> None:
        plan = self.plan(allocation=0.5)
        self.assertEqual(plan["n2"], math.ceil(0.5 * plan["n1"]))
        self.assertGreater(plan["n1"], plan["n2"])

    def test_freedman_plan_needs_more_events_and_people(self) -> None:
        schoenfeld = self.plan(method="schoenfeld")
        freedman = self.plan(method="freedman")
        self.assertGreater(freedman["required_events"], schoenfeld["required_events"])
        self.assertGreater(freedman["total_n"], schoenfeld["total_n"])

    def test_one_sided_plan_is_smaller(self) -> None:
        two = self.plan(sidedness="two-sided")
        one = self.plan(sidedness="one-sided")
        self.assertLess(one["required_events"], two["required_events"])
        self.assertLess(one["total_n"], two["total_n"])
        self.assertGreaterEqual(one["achieved_power"] + 1e-12, 0.80)

    def test_loss_and_short_followup_increase_sample_size(self) -> None:
        complete = self.plan(loss_probability=0.0)
        with_loss = self.plan(loss_probability=0.20)
        short_followup = self.plan(followup=3.0)
        self.assertGreater(with_loss["total_n"], complete["total_n"])
        self.assertGreater(short_followup["total_n"], complete["total_n"])

    def test_zero_accrual_is_supported(self) -> None:
        plan = self.plan(accrual=0.0)
        self.assertEqual(plan["study_duration"], 12.0)
        self.assertGreater(plan["total_n"], 0)
        self.assertGreaterEqual(plan["achieved_power"] + 1e-12, 0.80)

    def test_invalid_plan_inputs_are_rejected(self) -> None:
        bad = (
            {"method": "kaplan"},
            {"sidedness": "two-tailed"},
            {"median_survival": 0.0},
            {"median_survival": -5.0},
            {"accrual": -1.0},
            {"followup": -1.0},
            {"accrual": 0.0, "followup": 0.0},
            {"loss_probability": 1.0},
            {"loss_probability": -0.1},
            {"allocation": 0.0},
            {"power": 0.95, "alpha": 0.96},
        )
        for overrides in bad:
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                self.plan(**overrides)


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = survival_power.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_text_output_reports_plan_and_assumptions(self) -> None:
        code, out, err = self.run_cli(
            [
                "--hr", "0.7",
                "--median-survival", "24",
                "--accrual", "18",
                "--followup", "12",
                "--loss-probability", "0.1",
            ]
        )
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Survival trial plan (Schoenfeld log-rank, two-sided)", out)
        self.assertIn("HR 0.7", out)
        self.assertIn("Required events:", out)
        self.assertIn("Sample size: n1=", out)
        self.assertIn("Assumptions:", out)

    def test_json_output_matches_library_plan(self) -> None:
        argv = [
            "--hr", "1.4",
            "--median-survival", "36",
            "--accrual", "12",
            "--followup", "24",
            "--allocation", "2",
            "--one-sided",
            "--method", "freedman",
            "--alpha", "0.025",
            "--power", "0.9",
            "--loss-probability", "0.05",
            "--json",
        ]
        code, out, _ = self.run_cli(argv)
        self.assertEqual(code, 0)
        payload = json.loads(out)
        expected = survival_power.plan_survival_trial(
            1.4,
            36.0,
            12.0,
            24.0,
            alpha=0.025,
            power=0.90,
            allocation=2.0,
            method="freedman",
            sidedness="one-sided",
            loss_probability=0.05,
        )
        self.assertEqual(payload, json.loads(json.dumps(expected, allow_nan=False)))
        self.assertEqual(payload["sidedness"], "one-sided")
        self.assertEqual(payload["method"], "freedman")
        self.assertEqual(payload["n2"], 2 * payload["n1"])

    def test_invalid_cli_input_exits_with_usage_code(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                survival_power.main(
                    ["--hr", "1.0", "--median-survival", "24", "--followup", "12"]
                )
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("hazard ratio must differ from 1", err.getvalue())
        self.assertEqual(out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
