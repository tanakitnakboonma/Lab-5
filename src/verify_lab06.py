"""Run all Lab 06 reference cases and print engineering evidence.

Usage:
    python -m src.verify_lab06
"""

from __future__ import annotations

from .cases import CASES, case_inputs
from .fet_model import (
    CUTOFF,
    OHMIC,
    SATURATION,
    Bias,
    Device,
    ModelError,
    solve_qpoint,
    sweep,
)

EXPECTED = {
    "EE01": (2.000, -2.000, 11.000),
    "EE02": (2.000, -2.000, 9.000),
    "EE03": (4.127, -1.127, 6.746),
    "EE04": (12.500, 1.000, 8.750),
    "EE05": (2.000, -2.000, 9.000),
    "EE06": (11.266, 0.747, 7.114),
    "EE07": (4.000, 4.000, 7.000),
    "EE08": (2.000, 4.000, 10.000),
    "EE09": (4.000, 4.000, 4.000),
}


def check_equations(device: Device, bias: Bias, q) -> list[str]:
    errors = []
    if device.kind == "emos":
        model_id = device.k_ma_v2 * (q.vgsq_v - device.vt_v) ** 2
    else:
        model_id = device.idss_ma * (1.0 - q.vgsq_v / device.vp_v) ** 2
    if abs(model_id - q.idq_ma) > 5e-4:
        errors.append(f"device equation ID={model_id:.4f} vs {q.idq_ma:.4f}")
    if bias.method == "fixed":
        bias_vgs = bias.vg_v
    elif bias.method == "self":
        bias_vgs = -q.idq_ma * bias.rs_kohm
    elif bias.method == "divider":
        bias_vgs = bias.vg_divider_v - q.idq_ma * bias.rs_kohm
    else:
        bias_vgs = bias.vdd_v - q.idq_ma * bias.rd_kohm
    if abs(bias_vgs - q.vgsq_v) > 5e-4:
        errors.append(f"bias relation VGS={bias_vgs:.4f} vs {q.vgsq_v:.4f}")
    if abs(q.vd_v - (bias.vdd_v - q.idq_ma * bias.rd_kohm)) > 5e-4:
        errors.append("VD node equation")
    if abs(q.vs_v - q.idq_ma * bias.rs_kohm) > 5e-4:
        errors.append("VS node equation")
    if abs(q.vdsq_v - (q.vd_v - q.vs_v)) > 5e-4:
        errors.append("VDS node equation")
    return errors


def main() -> int:
    failures = 0
    print("Lab 06 - EE01-EE09 reference-case verification")
    print("=" * 88)
    print(f"{'Case':5} {'Device':9} {'Bias':10} {'IDQ mA':>9} {'VGSQ V':>9} "
          f"{'VDSQ V':>9} {'Region':10} Result")
    print("-" * 88)
    for case in CASES:
        device, bias = case_inputs(case["id"])
        q = solve_qpoint(device, bias)
        expected = EXPECTED[case["id"]]
        errors = check_equations(device, bias, q)
        close = (
            abs(q.idq_ma - expected[0]) < 2e-3
            and abs(q.vgsq_v - expected[1]) < 2e-3
            and abs(q.vdsq_v - expected[2]) < 2e-3
        )
        region_ok = q.region == SATURATION and q.valid
        if not (close and region_ok and not errors):
            failures += 1
            errors.append("expected Q/region mismatch")
        verdict = "PASS" if close and region_ok and not errors else "FAIL"
        print(
            f"{case['id']:5} {device.kind:9} {bias.method:10} "
            f"{q.idq_ma:9.3f} {q.vgsq_v:9.3f} {q.vdsq_v:9.3f} "
            f"{q.region:10} {verdict}"
        )
        if errors:
            print("      -> " + "; ".join(errors))

    print("\nModel-limit checks")
    print("-" * 88)

    device, bias = case_inputs("EE07")
    cutoff = solve_qpoint(device, Bias("fixed", 15, 2, 0, vg_v=1))
    cutoff_ok = cutoff.region == CUTOFF and abs(cutoff.idq_ma) < 1e-9 and not cutoff.valid
    print(f"EE07 VG=1 V          -> {cutoff.region}, IDQ={cutoff.idq_ma:.6f} mA  "
          f"{'PASS' if cutoff_ok else 'FAIL'}")
    failures += 0 if cutoff_ok else 1

    device, bias = case_inputs("EE02")
    ohmic = solve_qpoint(device, Bias("self", 6, 2, 1))
    ohmic_ok = ohmic.region == OHMIC and not ohmic.valid and bool(ohmic.warnings)
    print(f"EE02 VDD=6 V         -> {ohmic.region}, VDS={ohmic.vdsq_v:.3f} V  "
          f"{'PASS' if ohmic_ok else 'FAIL'}")
    failures += 0 if ohmic_ok else 1

    try:
        solve_qpoint(Device("jfet", idss_ma=8, vp_v=1), Bias("self", 15, 2, 1))
        invalid_ok = False
        detail = "no error raised"
    except ModelError as error:
        invalid_ok = True
        detail = str(error)
    print(f"JFET VP=+1 V         -> rejected: {detail[:58]}  "
          f"{'PASS' if invalid_ok else 'FAIL'}")
    failures += 0 if invalid_ok else 1

    print("\nSensitivity direction checks")
    print("-" * 88)
    device, bias = case_inputs("EE02")
    rows = [point for _, point, _ in sweep(device, bias, "rs", [0.5, 1.0, 2.0])]
    if all(point is not None for point in rows):
        ids = [point.idq_ma for point in rows]
        direction_ok = ids[0] > ids[1] > ids[2]
        print("EE02 RS 0.5 -> 1 -> 2 kOhm : IDQ " +
              " -> ".join(f"{value:.3f}" for value in ids) + " mA  " +
              ("PASS (RS up, IDQ down)" if direction_ok else "FAIL"))
        failures += 0 if direction_ok else 1
    else:
        print("EE02 RS sweep failed to solve")
        failures += 1

    device, bias = case_inputs("EE07")
    rows = [point for _, point, _ in sweep(device, bias, "vg", [3.0, 4.0, 5.0])]
    if all(point is not None for point in rows):
        ids = [point.idq_ma for point in rows]
        direction_ok = ids[0] < ids[1] < ids[2]
        print("EE07 VG 3 -> 4 -> 5 V      : IDQ " +
              " -> ".join(f"{value:.3f}" for value in ids) + " mA  " +
              ("PASS (VG up, IDQ up)" if direction_ok else "FAIL"))
        failures += 0 if direction_ok else 1

    print("\n" + "=" * 88)
    print(f"Summary: {'ALL CHECKS PASS' if failures == 0 else str(failures) + ' FAILURE(S)'}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
