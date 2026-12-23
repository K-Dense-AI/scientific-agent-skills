#!/usr/bin/env python3
"""Closed-form survival trial planning for a two-arm log-rank test.

This module fills the gap between the generic closed-form helpers in ``power.py``
and the simulation harness in ``simulate_power.py``: a first-pass sample-size
calculation for a time-to-event endpoint analysed with a two-sided (or directed
one-sided) log-rank test under proportional hazards.

It implements two standard event-count formulas:

* Schoenfeld (1983) -- the usual log-rank event count, based on the log hazard
  ratio. This is the default and the one to report for most trials.
* Freedman (1982) -- a slightly more conservative approximation that replaces
  ``ln(HR)`` with ``2 (HR - 1) / (HR + 1)``. Useful as a sensitivity check.

The event count is then converted into a participant count under an explicit
follow-up model: exponential survival in each arm (specified by the control
arm's median survival and the hazard ratio), uniform accrual over ``accrual``
time units, additional follow-up ``followup`` time units after accrual ends,
and optional exponential loss to follow-up. Every assumption is printed with
the result and returned in the JSON output.

Assumptions (state them in a protocol):
  * proportional hazards, exponential event times in each arm;
  * uniform accrual, administrative censoring at ``accrual + followup``;
  * loss to follow-up is independent of survival, with the stated probability
    by the end of the study in both arms;
  * the log-rank test is the planned primary analysis and no interim analyses
    spend alpha.

These are planning approximations, not a substitute for a trial statistician,
non-proportional-hazards modelling, or simulations when accrual, dropout,
cross-over, or delayed effects are complex. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import math
from numbers import Real
from statistics import NormalDist

__all__ = [
    "ACTIVE_ASSUMPTIONS",
    "event_probability",
    "events_freedman",
    "events_schoenfeld",
    "logrank_power",
    "plan_survival_trial",
]

_NORMAL = NormalDist()
_EPSILON = 1e-12

ACTIVE_ASSUMPTIONS = (
    "proportional hazards with exponential event times in both arms",
    "uniform accrual with administrative censoring at accrual + follow-up",
    "independent exponential loss to follow-up with equal probability in both arms",
    "single planned log-rank test with no alpha spent on interim analyses",
)


def _finite(value, name: str, *, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number")
    if minimum is not None and number < minimum:
        raise ValueError(f"{name} must be >= {minimum:g}")
    return number


def _positive(value, name: str) -> float:
    number = _finite(value, name, minimum=0)
    if number <= 0:
        raise ValueError(f"{name} must be positive")
    return number


def _alpha_power(alpha, power=None):
    alpha = _finite(alpha, "alpha")
    if not 0 < alpha < 1:
        raise ValueError("alpha must lie strictly between 0 and 1")
    if power is None:
        return alpha
    power = _finite(power, "power")
    if not 0 < power < 1:
        raise ValueError("target power must lie strictly between 0 and 1")
    if power <= alpha:
        raise ValueError("target power must exceed alpha")
    return alpha, power


def _hr(hr) -> float:
    hr = _positive(hr, "hazard ratio")
    if math.isclose(hr, 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("hazard ratio must differ from 1; a null effect needs infinite events")
    return hr


def _allocation(allocation) -> float:
    return _positive(allocation, "allocation")


def _sidedness(sidedness: str) -> str:
    if sidedness not in ("two-sided", "one-sided"):
        raise ValueError("sidedness must be 'two-sided' or 'one-sided'")
    return sidedness


def _zsum(alpha: float, power: float, sidedness: str) -> float:
    alpha_tail = alpha / 2 if sidedness == "two-sided" else alpha
    return _NORMAL.inv_cdf(1 - alpha_tail) + _NORMAL.inv_cdf(power)


def _arm_fractions(allocation: float) -> tuple[float, float]:
    """Return (p1, p2), the proportion of participants in arms 1 and 2.

    ``allocation`` is ratio = n2 / n1 (arm 2 per arm 1 participant).
    """
    return 1.0 / (1.0 + allocation), allocation / (1.0 + allocation)


def events_schoenfeld(
    hr,
    alpha=0.05,
    power=0.80,
    allocation=1.0,
    sidedness="two-sided",
) -> int:
    """Required number of events (ceiling) for a log-rank test (Schoenfeld).

    D = (z_{1-alpha/2} + z_power)^2 / (p1 * p2 * ln(HR)^2).

    Args:
        hr: Hazard ratio (treatment vs control); any positive value != 1.
        alpha: Two-sided (or one-sided) type I error rate.
        power: Target power (1 - beta).
        allocation: Ratio n2 / n1 (default 1.0 for equal allocation).
        sidedness: "two-sided" (default) or "one-sided" in the direction of hr.
    """
    alpha, power = _alpha_power(alpha, power)
    ratio = _allocation(allocation)
    sidedness = _sidedness(sidedness)
    hr = _hr(hr)
    p1, p2 = _arm_fractions(ratio)
    theta = math.log(hr)
    events = _zsum(alpha, power, sidedness) ** 2 / (p1 * p2 * theta * theta)
    if not math.isfinite(events) or events > 1e15:
        raise ValueError("required event count is too large; the hazard ratio is too close to 1")
    return math.ceil(events - _EPSILON)


def events_freedman(
    hr,
    alpha=0.05,
    power=0.80,
    allocation=1.0,
    sidedness="two-sided",
) -> int:
    """Required number of events (ceiling) using the Freedman (1982) formula.

    D = (z + z_power)^2 * (HR + 1)^2 / (4 * p1 * p2 * (HR - 1)^2).

    The factor ``4 * p1 * p2`` is 1 under equal allocation, reducing to the
    familiar ``(z + z_power)^2 * (HR + 1)^2 / (HR - 1)^2``. Freedman's
    approximation typically asks for slightly more events than Schoenfeld's.
    """
    alpha, power = _alpha_power(alpha, power)
    ratio = _allocation(allocation)
    sidedness = _sidedness(sidedness)
    hr = _hr(hr)
    p1, p2 = _arm_fractions(ratio)
    delta = hr - 1.0
    events = _zsum(alpha, power, sidedness) ** 2 * (hr + 1.0) ** 2 / (
        4.0 * p1 * p2 * delta * delta
    )
    if not math.isfinite(events) or events > 1e15:
        raise ValueError("required event count is too large; the hazard ratio is too close to 1")
    return math.ceil(events - _EPSILON)


def logrank_power(
    events,
    hr,
    alpha=0.05,
    allocation=1.0,
    sidedness="two-sided",
) -> float:
    """Power of the log-rank test given an expected number of events.

    Uses the same normal approximation inverted by :func:`events_schoenfeld`.
    For a two-sided test the opposite tail is included, so the result matches
    the Schoenfeld sample-size calculation to numerical precision.
    """
    events = _positive(events, "events")
    alpha = _alpha_power(alpha)
    hr = _hr(hr)
    p1, p2 = _arm_fractions(_allocation(allocation))
    sidedness = _sidedness(sidedness)
    noncentrality = abs(math.log(hr)) * math.sqrt(events * p1 * p2)
    if sidedness == "two-sided":
        cutoff = _NORMAL.inv_cdf(1.0 - alpha / 2.0)
        power = _NORMAL.cdf(noncentrality - cutoff) + _NORMAL.cdf(
            -noncentrality - cutoff
        )
    else:
        cutoff = _NORMAL.inv_cdf(1.0 - alpha)
        power = _NORMAL.cdf(noncentrality - cutoff)
    return min(1.0, max(0.0, power))


def event_probability(
    hazard,
    accrual,
    followup,
    loss_probability=0.0,
) -> float:
    """Probability that a participant is observed to have an event.

    Participants enter uniformly over ``[0, accrual]`` and are followed until
    ``accrual + followup``. Events follow an exponential distribution with rate
    ``hazard``; loss to follow-up is exponential with the rate that gives
    probability ``loss_probability`` of being lost by the end of the study.

    For accrual A, follow-up F, event hazard lambda and loss hazard eta:

        P(event) = lambda/(lambda+eta) *
                   [1 - exp(-(lambda+eta) F) * (1 - exp(-(lambda+eta) A))
                        / ((lambda+eta) A)]

    When A = 0 the expression reduces to lambda/(lambda+eta) *
    (1 - exp(-(lambda+eta) F)).
    """
    hazard = _positive(hazard, "hazard")
    accrual = _finite(accrual, "accrual", minimum=0)
    followup = _finite(followup, "followup", minimum=0)
    if accrual + followup <= 0:
        raise ValueError("accrual + followup must be positive")
    loss_probability = _finite(loss_probability, "loss_probability", minimum=0)
    if loss_probability >= 1:
        raise ValueError("loss_probability must lie in [0, 1)")

    duration = accrual + followup
    loss_hazard = (
        -math.log1p(-loss_probability) / duration if loss_probability > 0 else 0.0
    )
    total_hazard = hazard + loss_hazard
    fraction = hazard / total_hazard

    if accrual == 0.0:
        return fraction * (-math.expm1(-total_hazard * followup))

    exposure = total_hazard * accrual
    mean_survival = math.exp(-total_hazard * followup) * (
        -math.expm1(-exposure) / exposure
    )
    return fraction * (1.0 - mean_survival)


def _integer_sample_size(
    *,
    hr: float,
    alpha: float,
    allocation: float,
    sidedness: str,
    p_control_event: float,
    p_treatment_event: float,
    required_events: int,
    n1_guess: int,
) -> tuple[int, int, float, float]:
    """Find the smallest n1 whose expected events reach the required count.

    Arm 2 is ``n2 = ceil(allocation * n1)``. Returns
    ``(n1, n2, expected_events, achieved_power)``; achieved power is evaluated
    with the realized integer allocation via the log-rank normal approximation.
    """
    def evaluate(n1: int) -> tuple[int, float, float]:
        n2 = max(1, math.ceil(allocation * n1))
        expected_events = n1 * p_control_event + n2 * p_treatment_event
        achieved = logrank_power(
            expected_events, hr, alpha, n2 / n1, sidedness
        )
        return n2, expected_events, achieved

    def sufficient(n1: int) -> bool:
        return evaluate(n1)[1] + 1e-9 >= required_events

    high = max(1, n1_guess)
    while not sufficient(high):
        high *= 2
        if high > 10**12:
            raise ValueError("required sample size is unreasonably large")

    low = 1
    while low < high:
        middle = (low + high) // 2
        if sufficient(middle):
            high = middle
        else:
            low = middle + 1

    n2, expected_events, achieved = evaluate(low)
    return low, n2, expected_events, achieved


def plan_survival_trial(
    hr,
    median_survival,
    accrual,
    followup,
    *,
    alpha=0.05,
    power=0.80,
    allocation=1.0,
    method="schoenfeld",
    sidedness="two-sided",
    loss_probability=0.0,
) -> dict:
    """Plan a two-arm time-to-event trial from events through participant counts.

    Args:
        hr: Hazard ratio (treatment vs control), positive and != 1.
        median_survival: Control-arm median survival in the same time unit as
            ``accrual`` and ``followup`` (e.g. months).
        accrual: Accrual duration; participants enter uniformly over [0, accrual].
        followup: Additional follow-up after accrual ends (must be >= 0 and
            ``accrual + followup > 0``).
        alpha: Type I error rate (two-sided unless ``sidedness="one-sided"``).
        power: Target power.
        allocation: Ratio n2 / n1 (arm 2 per arm 1 participant).
        method: "schoenfeld" (default) or "freedman".
        sidedness: "two-sided" (default) or "one-sided" in the direction of hr.
        loss_probability: Probability of loss to follow-up by the end of the
            study, in [0, 1); assumed independent of survival and equal in arms.

    Returns a dictionary with the required events, arm event probabilities,
    integer arm sizes, expected events, achieved power, and every assumption.
    """
    alpha, power = _alpha_power(alpha, power)
    allocation = _allocation(allocation)
    sidedness = _sidedness(sidedness)
    if method not in ("schoenfeld", "freedman"):
        raise ValueError("method must be 'schoenfeld' or 'freedman'")
    hr = _hr(hr)
    median_survival = _positive(median_survival, "median_survival")
    accrual = _finite(accrual, "accrual", minimum=0)
    followup = _finite(followup, "followup", minimum=0)
    if accrual + followup <= 0:
        raise ValueError("accrual + followup must be positive")
    loss_probability = _finite(loss_probability, "loss_probability", minimum=0)
    if loss_probability >= 1:
        raise ValueError("loss_probability must lie in [0, 1)")

    control_hazard = math.log(2.0) / median_survival
    treatment_hazard = hr * control_hazard
    p_control_event = event_probability(
        control_hazard, accrual, followup, loss_probability
    )
    p_treatment_event = event_probability(
        treatment_hazard, accrual, followup, loss_probability
    )
    p1, p2 = _arm_fractions(allocation)
    overall_event_probability = p1 * p_control_event + p2 * p_treatment_event
    if overall_event_probability <= 0:
        raise ValueError(
            "event probability is zero under the stated accrual, follow-up, and loss"
        )

    if method == "schoenfeld":
        unrounded_events = _events_exact_schoenfeld(
            hr, alpha, power, allocation, sidedness
        )
    else:
        unrounded_events = _events_exact_freedman(
            hr, alpha, power, allocation, sidedness
        )
    if not math.isfinite(unrounded_events) or unrounded_events > 1e15:
        raise ValueError("required event count is too large; the hazard ratio is too close to 1")
    required_events = math.ceil(unrounded_events - _EPSILON)
    n1_guess = max(1, math.ceil(required_events / overall_event_probability * p1))
    n1, n2, expected_events, achieved_power = _integer_sample_size(
        hr=hr,
        alpha=alpha,
        allocation=allocation,
        sidedness=sidedness,
        p_control_event=p_control_event,
        p_treatment_event=p_treatment_event,
        required_events=required_events,
        n1_guess=n1_guess,
    )
    return {
        "method": method,
        "sidedness": sidedness,
        "alpha": alpha,
        "target_power": power,
        "hazard_ratio": hr,
        "allocation_ratio": allocation,
        "median_survival_control": median_survival,
        "control_hazard": control_hazard,
        "treatment_hazard": treatment_hazard,
        "accrual": accrual,
        "followup": followup,
        "study_duration": accrual + followup,
        "loss_probability": loss_probability,
        "control_event_probability": p_control_event,
        "treatment_event_probability": p_treatment_event,
        "overall_event_probability": overall_event_probability,
        "required_events_unrounded": unrounded_events,
        "required_events": required_events,
        "n1": n1,
        "n2": n2,
        "total_n": n1 + n2,
        "expected_events": expected_events,
        "achieved_power": achieved_power,
        "assumptions": list(ACTIVE_ASSUMPTIONS),
    }


def _events_exact_schoenfeld(
    hr: float, alpha: float, power: float, allocation: float, sidedness: str
) -> float:
    p1, p2 = _arm_fractions(allocation)
    theta = math.log(hr)
    return _zsum(alpha, power, sidedness) ** 2 / (p1 * p2 * theta * theta)


def _events_exact_freedman(
    hr: float, alpha: float, power: float, allocation: float, sidedness: str
) -> float:
    p1, p2 = _arm_fractions(allocation)
    delta = hr - 1.0
    return (
        _zsum(alpha, power, sidedness) ** 2
        * (hr + 1.0) ** 2
        / (4.0 * p1 * p2 * delta * delta)
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Plan a two-arm survival trial with a closed-form log-rank "
            "calculation (Schoenfeld or Freedman)."
        ),
        epilog=(
            "Assumes proportional hazards, exponential survival, uniform accrual, "
            "administrative censoring, and equal loss to follow-up in both arms. "
            "Use simulate_power.py when those assumptions are inadequate."
        ),
    )
    parser.add_argument("--hr", type=float, required=True, help="Hazard ratio (treatment vs control), > 0 and != 1")
    parser.add_argument(
        "--median-survival",
        type=float,
        required=True,
        help="Control-arm median survival in the time unit used for accrual and follow-up",
    )
    parser.add_argument(
        "--accrual",
        type=float,
        default=0.0,
        help="Accrual duration; participants enter uniformly over [0, accrual] (default: 0)",
    )
    parser.add_argument(
        "--followup",
        type=float,
        required=True,
        help="Additional follow-up after accrual ends (accrual + followup must be > 0)",
    )
    parser.add_argument("--alpha", type=float, default=0.05, help="Type I error rate (default: 0.05)")
    parser.add_argument("--power", type=float, default=0.80, help="Target power (default: 0.80)")
    parser.add_argument(
        "--allocation",
        type=float,
        default=1.0,
        help="Allocation ratio n2/n1 (default: 1.0 for equal arms)",
    )
    parser.add_argument(
        "--method",
        choices=("schoenfeld", "freedman"),
        default="schoenfeld",
        help="Event-count formula (default: schoenfeld)",
    )
    parser.add_argument(
        "--one-sided",
        action="store_true",
        help="Use a one-sided test in the direction of the stated hazard ratio (default: two-sided)",
    )
    parser.add_argument(
        "--loss-probability",
        type=float,
        default=0.0,
        help="Probability of loss to follow-up by the end of study, in [0, 1) (default: 0)",
    )
    parser.add_argument("--json", action="store_true", help="Emit the full plan as JSON")
    return parser


def _format_text(plan: dict) -> str:
    lines = [
        f"Survival trial plan ({plan['method'].capitalize()} log-rank, {plan['sidedness']})",
        f"  HR {plan['hazard_ratio']:g}; control median survival "
        f"{plan['median_survival_control']:g}, accrual {plan['accrual']:g}, "
        f"follow-up {plan['followup']:g}, loss to follow-up "
        f"{plan['loss_probability'] * 100:g}%",
        f"  alpha {plan['alpha']:g}, target power {plan['target_power']:g}, "
        f"allocation n2:n1 = {plan['allocation_ratio']:g}:1",
        f"  Event probability: control {plan['control_event_probability']:.3f}, "
        f"treatment {plan['treatment_event_probability']:.3f}, "
        f"overall {plan['overall_event_probability']:.3f}",
        f"  Required events: {plan['required_events']} "
        f"(unrounded {plan['required_events_unrounded']:.2f})",
        f"  Sample size: n1={plan['n1']}, n2={plan['n2']}, total={plan['total_n']}",
        f"  At this size: expected events {plan['expected_events']:.1f}, "
        f"achieved power {plan['achieved_power']:.3f}",
        "  Assumptions:",
    ]
    lines.extend(f"    - {assumption}" for assumption in plan["assumptions"])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        plan = plan_survival_trial(
            args.hr,
            args.median_survival,
            args.accrual,
            args.followup,
            alpha=args.alpha,
            power=args.power,
            allocation=args.allocation,
            method=args.method,
            sidedness="one-sided" if args.one_sided else "two-sided",
            loss_probability=args.loss_probability,
        )
    except ValueError as exc:
        parser.exit(2, f"error: {exc}\n")
    if args.json:
        print(json.dumps(plan, indent=2, sort_keys=True, allow_nan=False))
    else:
        print(_format_text(plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
