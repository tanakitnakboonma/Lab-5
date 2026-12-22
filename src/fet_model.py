"""FET DC bias and Q-point model for Lab 06.

Covers N-channel JFET, depletion MOSFET and enhancement MOSFET with the
four bias families taught in Engineering Electronics:

    fixed     VGS = VG (source grounded)
    self      VG = 0, VGS = -ID*RS
    divider   VG = VDD*R2/(R1+R2), VGS = VG - ID*RS
    feedback  gate tied to drain through RG, VGS = VD = VDD - ID*RD

Device models (units: V, mA, kOhm, K in mA/V^2):

    JFET / d-MOSFET   ID = IDSS (1 - VGS/VP)^2
    e-MOSFET          ID = K (VGS - VT)^2

Every solution is checked against the saturation condition
VDS >= VGS - VP (or VGS - VT for e-MOSFET) before it is reported as a
valid operating point.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

JFET = "jfet"
DMOS = "dmos"
EMOS = "emos"

DEVICE_LABEL = {JFET: "JFET", DMOS: "d-MOSFET", EMOS: "e-MOSFET"}
DEVICE_FULL = {
    JFET: "N-channel JFET",
    DMOS: "N-channel depletion MOSFET",
    EMOS: "N-channel enhancement MOSFET",
}

FIXED = "fixed"
SELF = "self"
DIVIDER = "divider"
FEEDBACK = "feedback"

BIAS_LABEL = {
    FIXED: "Fixed Bias",
    SELF: "Self-Bias",
    DIVIDER: "Voltage-Divider Bias",
    FEEDBACK: "Drain-to-Gate Feedback",
}

#: Device / bias combinations required by EE01-EE09.
SUPPORTED = {
    JFET: (FIXED, SELF, DIVIDER),
    DMOS: (FIXED, SELF, DIVIDER),
    EMOS: (FIXED, DIVIDER, FEEDBACK),
}

SATURATION = "SATURATION"
OHMIC = "OHMIC (triode)"
CUTOFF = "CUTOFF"
INVALID = "INVALID"


class ModelError(ValueError):
    """Inputs or circuit conditions the model cannot describe."""


@dataclass(frozen=True)
class Device:
    kind: str
    idss_ma: float = 0.0
    vp_v: float = 0.0
    vt_v: float = 0.0
    k_ma_v2: float = 0.0

    def validate(self) -> None:
        if self.kind in (JFET, DMOS):
            if self.idss_ma <= 0:
                raise ModelError(f"IDSS must be > 0 mA (got {self.idss_ma:g}).")
            if self.vp_v >= 0:
                raise ModelError(
                    f"VP must be < 0 V for an N-channel device (got {self.vp_v:g})."
                )
        elif self.kind == EMOS:
            if self.vt_v <= 0:
                raise ModelError(f"VT must be > 0 V (got {self.vt_v:g}).")
            if self.k_ma_v2 <= 0:
                raise ModelError(f"K must be > 0 mA/V^2 (got {self.k_ma_v2:g}).")
        else:
            raise ModelError(f"Unknown device type: {self.kind}")

    @property
    def threshold_v(self) -> float:
        return self.vp_v if self.kind in (JFET, DMOS) else self.vt_v

    @property
    def threshold_symbol(self) -> str:
        return "VP" if self.kind in (JFET, DMOS) else "VT"


@dataclass(frozen=True)
class Bias:
    method: str
    vdd_v: float
    rd_kohm: float
    rs_kohm: float = 0.0
    r1_kohm: float = 0.0
    r2_kohm: float = 0.0
    vg_v: float = 0.0
    rg_kohm: float = 1000.0

    def validate(self) -> None:
        if self.method not in BIAS_LABEL:
            raise ModelError(f"Unknown bias method: {self.method}")
        if self.vdd_v <= 0:
            raise ModelError(f"VDD must be > 0 V (got {self.vdd_v:g}).")
        if self.rd_kohm <= 0:
            raise ModelError(f"RD must be > 0 kOhm (got {self.rd_kohm:g}).")
        if self.rs_kohm < 0:
            raise ModelError(f"RS must be >= 0 kOhm (got {self.rs_kohm:g}).")
        if self.rg_kohm <= 0:
            raise ModelError(f"RG must be > 0 kOhm (got {self.rg_kohm:g}).")
        if self.method == FIXED:
            if self.rs_kohm != 0:
                raise ModelError("Fixed bias is defined with the source grounded (RS = 0).")
        if self.method == SELF and self.rs_kohm <= 0:
            raise ModelError("Self-bias needs RS > 0 kOhm.")
        if self.method == DIVIDER:
            if self.r1_kohm <= 0 or self.r2_kohm <= 0:
                raise ModelError("Voltage divider needs R1 > 0 and R2 > 0 kOhm.")
        if self.method == FEEDBACK and self.rs_kohm > 0:
            raise ModelError("Feedback bias in this project uses a grounded source (RS = 0).")

    @property
    def vg_divider_v(self) -> float:
        return self.vdd_v * self.r2_kohm / (self.r1_kohm + self.r2_kohm)

    @property
    def rg_note(self) -> str:
        return "IG ~ 0 in the ideal DC model, so RG does not change the Q-point."


@dataclass(frozen=True)
class QPoint:
    device: Device
    bias: Bias
    idq_ma: float
    vgsq_v: float
    vdsq_v: float
    vg_v: float
    vs_v: float
    vd_v: float
    region: str
    valid: bool
    warnings: tuple[str, ...]
    notes: tuple[str, ...]
    vds_min_v: float
    equations: tuple[str, ...]


def supports(device_kind: str, method: str) -> bool:
    return method in SUPPORTED.get(device_kind, ())


def transfer_current(device: Device, vgs_v: float) -> tuple[float, str]:
    """Return (ID in mA, status) for one VGS value."""
    device.validate()
    if device.kind == JFET:
        if vgs_v > 1e-9:
            raise ModelError(
                f"JFET gate is forward-biased (VGS = {vgs_v:g} V). "
                "Only VP <= VGS <= 0 is covered."
            )
        if vgs_v <= device.vp_v:
            return 0.0, CUTOFF
        return device.idss_ma * (1.0 - vgs_v / device.vp_v) ** 2, "ACTIVE"
    if device.kind == DMOS:
        if vgs_v <= device.vp_v:
            return 0.0, CUTOFF
        return device.idss_ma * (1.0 - vgs_v / device.vp_v) ** 2, "ACTIVE"
    if vgs_v <= device.vt_v:
        return 0.0, CUTOFF
    return device.k_ma_v2 * (vgs_v - device.vt_v) ** 2, "ACTIVE"


def vgs_at(device: Device, bias: Bias, id_ma: float) -> float:
    """Gate-source voltage imposed by the bias network at a given ID."""
    if bias.method == FIXED:
        return bias.vg_v
    if bias.method == SELF:
        return -id_ma * bias.rs_kohm
    if bias.method == DIVIDER:
        return bias.vg_divider_v - id_ma * bias.rs_kohm
    if bias.method == FEEDBACK:
        return bias.vdd_v - id_ma * bias.rd_kohm
    raise ModelError(f"Unknown bias method: {bias.method}")


def _bisect(f, low: float, high: float, iterations: int = 200) -> float:
    f_low = f(low)
    f_high = f(high)
    if abs(f_low) < 1e-12:
        return low
    if abs(f_high) < 1e-12:
        return high
    if f_low * f_high > 0:
        raise ModelError("No sign change in the search interval: no physical root.")
    for _ in range(iterations):
        mid = 0.5 * (low + high)
        f_mid = f(mid)
        if abs(f_mid) < 1e-12 or (high - low) < 1e-13:
            return mid
        if f_low * f_mid < 0:
            high = mid
            f_high = f_mid
        else:
            low = mid
            f_low = f_mid
    return 0.5 * (low + high)


def solve_qpoint(device: Device, bias: Bias) -> QPoint:
    """Solve the DC operating point and validate the operating region."""
    device.validate()
    bias.validate()
    if not supports(device.kind, bias.method):
        raise ModelError(
            f"{DEVICE_LABEL[device.kind]} with {BIAS_LABEL[bias.method]} is not a "
            "required EE01-EE09 combination."
        )

    method = bias.method
    vgsq = 0.0
    idq = 0.0

    if method == FIXED:
        vgsq = bias.vg_v
        idq, _ = transfer_current(device, vgsq)

    elif method == SELF:
        high = min(device.idss_ma, -device.vp_v / bias.rs_kohm)
        if high <= 0:
            raise ModelError("Self-bias line never reaches the transfer curve.")

        def residual(id_ma: float) -> float:
            vgs = -id_ma * bias.rs_kohm
            current, _ = transfer_current(device, vgs)
            return current - id_ma

        idq = _bisect(residual, 0.0, high)

    elif method == DIVIDER:
        vg = bias.vg_divider_v
        if device.kind == JFET:
            if vg <= device.vp_v:
                idq = 0.0
            elif bias.rs_kohm == 0:
                idq, _ = transfer_current(device, vg)
            else:
                low = max(0.0, vg / bias.rs_kohm)  # VGS = 0 boundary
                high = (vg - device.vp_v) / bias.rs_kohm  # VGS = VP boundary
                if device.idss_ma - low <= 0:
                    raise ModelError(
                        "The divider bias line passes above the JFET transfer "
                        "curve for VP <= VGS <= 0: no physical Q-point."
                    )

                def residual(id_ma: float) -> float:
                    vgs = vg - id_ma * bias.rs_kohm
                    current, _ = transfer_current(device, vgs)
                    return current - id_ma

                idq = _bisect(residual, low, high)
        elif device.kind == DMOS:
            if vg <= device.vp_v:
                idq = 0.0
            elif bias.rs_kohm == 0:
                idq, _ = transfer_current(device, vg)
            else:
                high = (vg - device.vp_v) / bias.rs_kohm

                def residual(id_ma: float) -> float:
                    vgs = vg - id_ma * bias.rs_kohm
                    current, _ = transfer_current(device, vgs)
                    return current - id_ma

                idq = _bisect(residual, 0.0, high)
        else:  # e-MOSFET
            if vg <= device.vt_v:
                idq = 0.0
            elif bias.rs_kohm == 0:
                idq = device.k_ma_v2 * (vg - device.vt_v) ** 2
            else:
                high = (vg - device.vt_v) / bias.rs_kohm

                def residual(id_ma: float) -> float:
                    vgs = vg - id_ma * bias.rs_kohm
                    current, _ = transfer_current(device, vgs)
                    return current - id_ma

                idq = _bisect(residual, 0.0, high)

    else:  # FEEDBACK (e-MOSFET)
        if bias.vdd_v <= device.vt_v:
            idq = 0.0
        else:
            high = (bias.vdd_v - device.vt_v) / bias.rd_kohm

            def residual(id_ma: float) -> float:
                vgs = bias.vdd_v - id_ma * bias.rd_kohm
                current, _ = transfer_current(device, vgs)
                return current - id_ma

            idq = _bisect(residual, 0.0, high)

    # Node voltages.  VG is fixed by the gate network, then VGS = VG - VS.
    if method == FIXED:
        vg = bias.vg_v
    elif method == SELF:
        vg = 0.0
    elif method == DIVIDER:
        vg = bias.vg_divider_v
    else:  # feedback: gate is tied to the drain through RG (IG ~ 0)
        vg = bias.vdd_v - idq * bias.rd_kohm
    vs = idq * bias.rs_kohm
    vd = bias.vdd_v - idq * bias.rd_kohm
    vgsq = vg - vs
    vdsq = vd - vs
    vds_min = vgsq - device.threshold_v

    warnings: list[str] = []
    notes: list[str] = []

    if idq <= 1e-9:
        region = CUTOFF
        valid = False
        warnings.append(
            f"Device is cut off: VGS = {vgsq:.3f} V is at or below "
            f"{device.threshold_symbol} = {device.threshold_v:.3f} V, so ID ~ 0 mA "
            "and there is no active Q-point."
        )
    elif vdsq < 0:
        region = INVALID
        valid = False
        warnings.append(
            f"VDS = {vdsq:.3f} V is negative: this bias point is not physical. "
            "Check VDD, RD and the selected circuit."
        )
    elif vdsq + 1e-9 < vds_min:
        region = OHMIC
        valid = False
        warnings.append(
            f"VDS = {vdsq:.3f} V < VGS - {device.threshold_symbol} = "
            f"{vds_min:.3f} V: the device is in the ohmic (triode) region, so the "
            "saturation model is NOT valid for this Q-point."
        )
    else:
        region = SATURATION
        valid = True

    if region == SATURATION and device.kind == JFET:
        if idq > 0.99 * device.idss_ma:
            notes.append(
                "IDQ is within 1 % of IDSS: VGS is close to 0 V and the JFET "
                "is near its maximum IDSS current."
            )
    if region == SATURATION and device.kind == DMOS and vgsq > 0:
        notes.append(
            "d-MOSFET is operating with positive VGS (enhancement mode); this is "
            "allowed by the Shockley model within its stated limits."
        )
    if method == DIVIDER:
        notes.append(
            f"VG = {bias.vg_divider_v:.3f} V from the R1/R2 divider; VGS is lower "
            f"than VG by the RS drop (VS = {vs:.3f} V)."
        )
    if method in (DIVIDER, FEEDBACK):
        notes.append(bias.rg_note)

    equations = _equations(device, bias, idq, vgsq, vg, vs, vd, vdsq, vds_min, region)

    return QPoint(
        device=device,
        bias=bias,
        idq_ma=idq,
        vgsq_v=vgsq,
        vdsq_v=vdsq,
        vg_v=vg,
        vs_v=vs,
        vd_v=vd,
        region=region,
        valid=valid,
        warnings=tuple(warnings),
        notes=tuple(notes),
        vds_min_v=vds_min,
        equations=equations,
    )


def _equations(device, bias, idq, vgsq, vg, vs, vd, vdsq, vds_min, region):
    """Human-readable substitution steps for the UI (ER-03)."""
    out: list[str] = []
    if region == CUTOFF:
        if device.kind == EMOS:
            out.append(
                f"VGS = {vgsq:.3f} V <= VT = {device.vt_v:.3f} V  ->  cutoff: "
                "ID = 0 mA (device is off; square law is not applied)."
            )
        else:
            out.append(
                f"VGS = {vgsq:.3f} V <= VP = {device.vp_v:.3f} V  ->  cutoff: "
                "ID = 0 mA (Shockley equation is not applied)."
            )
    elif device.kind == EMOS:
        out.append(
            f"ID = K(VGS - VT)^2 = {device.k_ma_v2:.3f} x "
            f"({vgsq:.3f} - {device.vt_v:.3f})^2 = {idq:.3f} mA"
        )
    else:
        out.append(
            f"ID = IDSS(1 - VGS/VP)^2 = {device.idss_ma:.3f} x "
            f"(1 - ({vgsq:.3f})/({device.vp_v:.3f}))^2 = {idq:.3f} mA"
        )

    if bias.method == FIXED:
        out.append(f"VGS = VG = {bias.vg_v:.3f} V  (source grounded, VS = 0 V)")
    elif bias.method == SELF:
        out.append(
            f"VGS = -ID x RS = -({idq:.3f})({bias.rs_kohm:.3f}) = {vgsq:.3f} V"
        )
    elif bias.method == DIVIDER:
        out.append(
            f"VG = VDD x R2/(R1+R2) = {bias.vdd_v:.3f} x {bias.r2_kohm:.3f}/"
            f"({bias.r1_kohm:.3f}+{bias.r2_kohm:.3f}) = {bias.vg_divider_v:.3f} V"
        )
        out.append(
            f"VGS = VG - ID x RS = {bias.vg_divider_v:.3f} - "
            f"({idq:.3f})({bias.rs_kohm:.3f}) = {vgsq:.3f} V"
        )
    else:
        out.append(
            f"VGS = VD = VDD - ID x RD = {bias.vdd_v:.3f} - "
            f"({idq:.3f})({bias.rd_kohm:.3f}) = {vgsq:.3f} V"
        )

    out.append(f"VS = ID x RS = ({idq:.3f})({bias.rs_kohm:.3f}) = {vs:.3f} V")
    out.append(
        f"VD = VDD - ID x RD = {bias.vdd_v:.3f} - ({idq:.3f})({bias.rd_kohm:.3f}) "
        f"= {vd:.3f} V"
    )
    out.append(f"VDS = VD - VS = {vd:.3f} - {vs:.3f} = {vdsq:.3f} V")

    condition = f"VDS >= VGS - {device.threshold_symbol} = {vds_min:.3f} V"
    if region == SATURATION:
        out.append(f"{condition}  ->  {vdsq:.3f} V >= {vds_min:.3f} V  (SATURATION)")
    elif region == OHMIC:
        out.append(f"{condition}  ->  {vdsq:.3f} V < {vds_min:.3f} V  (OHMIC - warning)")
    elif region == CUTOFF:
        out.append("Device is cut off, so the saturation Q-point does not exist.")
    else:
        out.append("VDS < 0 V: the bias point is not physical.")
    return tuple(out)


def sweep(device: Device, bias: Bias, parameter: str, values: list[float]):
    """Re-solve the Q-point for a list of parameter values.

    Returns a list of (value, QPoint | None, error message | None).
    """
    device_keys = {
        "idss": "idss_ma",
        "vp": "vp_v",
        "vt": "vt_v",
        "k": "k_ma_v2",
    }
    bias_keys = {
        "vdd": "vdd_v",
        "rd": "rd_kohm",
        "rs": "rs_kohm",
        "r1": "r1_kohm",
        "r2": "r2_kohm",
        "vg": "vg_v",
        "rg": "rg_kohm",
    }
    results = []
    for value in values:
        dev, cir = device, bias
        if parameter in device_keys:
            dev = replace(device, **{device_keys[parameter]: value})
        elif parameter in bias_keys:
            cir = replace(bias, **{bias_keys[parameter]: value})
        else:
            raise ModelError(f"Unknown sweep parameter: {parameter}")
        try:
            results.append((value, solve_qpoint(dev, cir), None))
        except ModelError as error:
            results.append((value, None, str(error)))
    return results
