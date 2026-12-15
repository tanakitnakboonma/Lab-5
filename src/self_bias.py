"""DC self-bias solution for an N-channel JFET.

Circuit: gate grounded through RG (IG ~ 0), source resistor RS, drain
resistor RD, supply VDD.

    VG  = 0
    VS  = ID * RS
    VGS = -ID * RS
    VD  = VDD - ID * RD
    VDS = VDD - ID * (RD + RS)

The Q-point is the intersection of the Shockley equation and the
self-bias line.  Bisection is used on ID in [0, min(IDSS, -VP/RS)]
because that interval is guaranteed to contain the physical root:
ID = 0 gives a positive residual and the upper end gives a negative one.

Units: ID [mA], V [V], R [kOhm]  ->  mA * kOhm = V.
"""

from __future__ import annotations

from dataclasses import dataclass

from .jfet_model import validate_device


SATURATION = "SATURATION"
OHMIC = "OHMIC (triode)"
CUTOFF = "CUTOFF"
INVALID = "INVALID (VDS < 0)"

BISECTION_ITERATIONS = 200


@dataclass(frozen=True)
class BiasResult:
    """Everything the program knows about one self-bias operating point."""

    vdd_v: float
    rd_kohm: float
    rs_kohm: float
    idss_ma: float
    vp_v: float
    vg_v: float
    vs_v: float
    vd_v: float
    idq_ma: float
    vgsq_v: float
    vdsq_v: float
    vds_sat_v: float
    region: str
    warnings: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        """True only when the saturation model really applies."""
        return self.region == SATURATION


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> BiasResult:
    """Solve the self-bias Q-point and check the operating region.

    Input : VDD [V], RD [kOhm], RS [kOhm], IDSS [mA], VP [V] (< 0)
    Output: BiasResult with IDQ [mA], VGSQ [V], VDSQ [V], region, warnings
    Raises: ValueError for invalid inputs or when no solution exists
    """
    validate_device(idss_ma, vp_v)
    if vdd_v <= 0:
        raise ValueError(f"VDD must be > 0 V (got {vdd_v:g} V).")
    if rd_kohm <= 0:
        raise ValueError(f"RD must be > 0 kOhm (got {rd_kohm:g} kOhm).")
    if rs_kohm <= 0:
        raise ValueError(f"RS must be > 0 kOhm (got {rs_kohm:g} kOhm).")

    def residual(id_ma: float) -> float:
        """ID_shockley(ID) - ID, with the cutoff branch included."""
        vgs_v = -id_ma * rs_kohm
        if vgs_v <= vp_v:
            return -id_ma
        return idss_ma * (1.0 - vgs_v / vp_v) ** 2 - id_ma

    low = 0.0
    high = min(idss_ma, -vp_v / rs_kohm)
    if high <= 0:
        raise ValueError("RS is too large: the self-bias line never meets the curve.")
    if residual(high) > 1e-12:
        raise ValueError(
            "No self-bias Q-point exists in VP <= VGS <= 0 for these values."
        )

    for _ in range(BISECTION_ITERATIONS):
        mid = 0.5 * (low + high)
        if residual(mid) > 0.0:
            low = mid
        else:
            high = mid
        if high - low < 1e-13:
            break

    idq_ma = 0.5 * (low + high)
    vgsq_v = -idq_ma * rs_kohm
    vs_v = idq_ma * rs_kohm
    vd_v = vdd_v - idq_ma * rd_kohm
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)
    vds_sat_v = vgsq_v - vp_v  # minimum VDS to stay in saturation

    warnings: list[str] = []
    if idq_ma <= 1e-9:
        region = CUTOFF
        warnings.append(
            "IDQ is ~0 mA: the device is cut off, so no self-bias Q-point exists."
        )
    elif vdsq_v < 0.0:
        region = INVALID
        warnings.append(
            f"VDS = {vdsq_v:.3f} V is negative: this bias point is not physical "
            "and the model is not applicable."
        )
    elif vdsq_v < vds_sat_v - 1e-9:
        region = OHMIC
        warnings.append(
            f"VDS = {vdsq_v:.3f} V < VGS - VP = {vds_sat_v:.3f} V: the JFET is in "
            "the ohmic region, so the Shockley/self-bias Q-point is NOT valid "
            "(model not applicable)."
        )
    else:
        region = SATURATION

    if idq_ma > 0.99 * idss_ma and region == SATURATION:
        warnings.append(
            "IDQ is within 1 % of IDSS: RS is very small, so the bias point is "
            "close to the maximum current."
        )
    if vgsq_v > 0.02 * vp_v and region == SATURATION:
        warnings.append(
            "VGSQ is very close to 0 V: the operating point is near IDSS."
        )

    return BiasResult(
        vdd_v=vdd_v,
        rd_kohm=rd_kohm,
        rs_kohm=rs_kohm,
        idss_ma=idss_ma,
        vp_v=vp_v,
        vg_v=0.0,
        vs_v=vs_v,
        vd_v=vd_v,
        idq_ma=idq_ma,
        vgsq_v=vgsq_v,
        vdsq_v=vdsq_v,
        vds_sat_v=vds_sat_v,
        region=region,
        warnings=tuple(warnings),
    )
