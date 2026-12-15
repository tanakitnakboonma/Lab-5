"""Acceptance cases J1-J6 from docs/validation.md.

These cases are the executable form of the acceptance criteria in
docs/design.md.  They are run by ``python -m src.cli demo`` so the
evidence can be reproduced on any machine.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from .jfet_model import CUTOFF, drain_current, transfer_point, validate_device
from .self_bias import SATURATION, solve_self_bias


@dataclass(frozen=True)
class CaseResult:
    case_id: str
    description: str
    expected: str
    observed: str
    passed: bool


def _transfer_case(
    case_id: str,
    description: str,
    vgs_v: float,
    expected_id_ma: float,
    expected_status: str,
) -> CaseResult:
    point = transfer_point(8.0, -4.0, vgs_v)
    passed = (
        math.isclose(point.id_ma, expected_id_ma, abs_tol=1e-9)
        and point.status == expected_status
    )
    return CaseResult(
        case_id=case_id,
        description=description,
        expected=f"ID = {expected_id_ma:g} mA, {expected_status}",
        observed=f"ID = {point.id_ma:.4f} mA, {point.status}",
        passed=passed,
    )


def _bias_case(
    case_id: str,
    description: str,
    vdd_v: float,
    expected_id_ma: float,
    expected_vgs_v: float,
    expected_vds_v: float,
    must_be_saturation: bool,
) -> CaseResult:
    result = solve_self_bias(vdd_v, 2.0, 1.0, 8.0, -4.0)
    numbers_ok = (
        math.isclose(result.idq_ma, expected_id_ma, abs_tol=1e-6)
        and math.isclose(result.vgsq_v, expected_vgs_v, abs_tol=1e-6)
        and math.isclose(result.vdsq_v, expected_vds_v, abs_tol=1e-6)
    )
    if must_be_saturation:
        passed = numbers_ok and result.region == SATURATION
        expected = (
            f"IDQ = {expected_id_ma:g} mA, VGSQ = {expected_vgs_v:g} V, "
            f"VDSQ = {expected_vds_v:g} V, {SATURATION}"
        )
    else:
        passed = numbers_ok and result.region != SATURATION and bool(result.warnings)
        expected = (
            f"IDQ = {expected_id_ma:g} mA, VGSQ = {expected_vgs_v:g} V, "
            f"VDSQ = {expected_vds_v:g} V, warning (not saturation)"
        )
    return CaseResult(
        case_id=case_id,
        description=description,
        expected=expected,
        observed=(
            f"IDQ = {result.idq_ma:.4f} mA, VGSQ = {result.vgsq_v:.4f} V, "
            f"VDSQ = {result.vdsq_v:.4f} V, {result.region}"
        ),
        passed=passed,
    )


def _validation_case() -> CaseResult:
    messages: list[str] = []
    for call, label in (
        (lambda: validate_device(8.0, 4.0), "VP = +4 V"),
        (lambda: drain_current(8.0, -4.0, 1.0), "VGS = +1 V"),
    ):
        try:
            call()
            messages.append(f"{label}: NO ERROR (bad)")
        except ValueError as error:
            messages.append(f"{label}: ValueError")
    passed = all("ValueError" in message for message in messages)
    return CaseResult(
        case_id="J6",
        description="VP >= 0 and VGS > 0 must be rejected",
        expected="ValueError for both inputs",
        observed="; ".join(messages),
        passed=passed,
    )


def run_acceptance() -> list[CaseResult]:
    """Run every acceptance case and return the evidence rows."""
    return [
        _transfer_case("J1", "VGS = 0 V -> ID = IDSS", 0.0, 8.0, "ACTIVE"),
        _transfer_case("J2", "VGS = VP -> cutoff", -4.0, 0.0, CUTOFF),
        _transfer_case("J3", "VGS = -2 V -> Shockley", -2.0, 2.0, "ACTIVE"),
        _bias_case(
            "J4",
            "self-bias Q-point at VDD = 15 V",
            15.0,
            2.0,
            -2.0,
            9.0,
            must_be_saturation=True,
        ),
        _bias_case(
            "J5",
            "VDD = 6 V -> model warning",
            6.0,
            2.0,
            -2.0,
            0.0,
            must_be_saturation=False,
        ),
        _validation_case(),
    ]
