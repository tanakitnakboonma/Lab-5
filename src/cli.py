"""Command line interface for the JFET analyzer.

Examples
--------
python -m src.cli transfer --idss 8 --vp -4 --out outputs/transfer_curve.png
python -m src.cli point --idss 8 --vp -4 --vgs -2
python -m src.cli bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4 --plot outputs/qpoint.png
python -m src.cli demo
"""

from __future__ import annotations

import argparse
import os
import sys

from .acceptance import run_acceptance
from .jfet_model import plot_transfer_curve, transfer_curve, transfer_point
from .self_bias import solve_self_bias


def _print_transfer(idss_ma: float, vp_v: float, points: int, out: str) -> None:
    samples = transfer_curve(idss_ma, vp_v, points)
    print("N-channel JFET transfer model (Shockley)")
    print(f"Inputs : IDSS = {idss_ma:g} mA, VP = {vp_v:g} V")
    print("Range  : VP <= VGS <= 0 V   (VGS <= VP is cutoff)")
    print()
    print("   VGS (V)    ID (mA)   Status")
    print("   -------    -------   ------")
    stride = max(1, (len(samples) - 1) // 10)
    for index, sample in enumerate(samples):
        if index % stride == 0 or index == len(samples) - 1:
            print(
                f"   {sample.vgs_v:7.3f}    {sample.id_ma:7.4f}   {sample.status}"
            )
    print()
    plot_transfer_curve(idss_ma, vp_v, out, points)
    print(f"Saved plot: {out}")


def _print_point(idss_ma: float, vp_v: float, vgs_v: float) -> None:
    point = transfer_point(idss_ma, vp_v, vgs_v)
    ratio = 1.0 - vgs_v / vp_v if vgs_v > vp_v else 0.0
    print("N-channel JFET transfer point")
    print(f"Input  : IDSS = {idss_ma:g} mA, VP = {vp_v:g} V, VGS = {vgs_v:g} V")
    print(f"Status : {point.status}")
    print(f"ID     : {point.id_ma:.6f} mA")
    if point.status == "ACTIVE":
        print(
            "Check  : IDSS*(1 - VGS/VP)^2 = "
            f"{idss_ma:g}*({ratio:.4f})^2 = {point.id_ma:.6f} mA"
        )
    else:
        print("Check  : VGS <= VP, so the channel is pinched off (ID ~ 0 mA).")


def _print_bias(
    vdd_v: float, rd_kohm: float, rs_kohm: float, idss_ma: float, vp_v: float,
    plot_path: str | None,
) -> None:
    result = solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)
    print("N-channel JFET self-bias Q-point")
    print(
        f"Inputs : VDD = {vdd_v:g} V, RD = {rd_kohm:g} kOhm, "
        f"RS = {rs_kohm:g} kOhm, IDSS = {idss_ma:g} mA, VP = {vp_v:g} V"
    )
    print("Model  : VG = 0 (IG ~ 0), VGS = -ID*RS, ID = IDSS*(1 - VGS/VP)^2")
    print()
    print(f"  VG   = {result.vg_v:8.3f} V")
    print(f"  VS   = {result.vs_v:8.3f} V")
    print(f"  VD   = {result.vd_v:8.3f} V")
    print(f"  IDQ  = {result.idq_ma:8.4f} mA")
    print(f"  VGSQ = {result.vgsq_v:8.3f} V")
    print(f"  VDSQ = {result.vdsq_v:8.3f} V")
    print()
    print(f"Saturation limit : VDS >= VGS - VP = {result.vds_sat_v:.3f} V")
    print(f"Region           : {result.region}")
    if result.ok:
        print("Result           : VALID - the Shockley saturation model applies.")
    else:
        print("Result           : WARNING - model not applicable at this bias.")
    for warning in result.warnings:
        print(f"WARNING: {warning}")
    if plot_path:
        plot_transfer_curve(
            idss_ma, vp_v, plot_path, qpoint=(result.vgsq_v, result.idq_ma)
        )
        print(f"Saved plot: {plot_path}")


def _print_demo() -> int:
    cases = run_acceptance()
    print("Acceptance cases (docs/validation.md)")
    print()
    print("Case  Expected / Observed                                              Result")
    print("----  --------------------------------------------------------------  ------")
    for case in cases:
        print(f"{case.case_id:<4}  {case.description}")
        print(f"      expected: {case.expected}")
        print(f"      observed: {case.observed}")
        print(f"      {'PASS' if case.passed else 'FAIL'}")
        print()
    passed = sum(1 for case in cases if case.passed)
    print(f"Summary: {passed}/{len(cases)} cases PASS")
    return 0 if passed == len(cases) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jfet-analyzer",
        description="N-channel JFET transfer characteristic and self-bias analyzer.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    transfer = sub.add_parser("transfer", help="plot the ID-VGS transfer curve")
    transfer.add_argument("--idss", type=float, required=True, help="IDSS [mA]")
    transfer.add_argument("--vp", type=float, required=True, help="VP [V] (< 0)")
    transfer.add_argument("--points", type=int, default=81, help="samples (>= 2)")
    transfer.add_argument(
        "--out", default="outputs/transfer_curve.png", help="PNG output path"
    )

    point = sub.add_parser("point", help="ID at one VGS")
    point.add_argument("--idss", type=float, required=True, help="IDSS [mA]")
    point.add_argument("--vp", type=float, required=True, help="VP [V] (< 0)")
    point.add_argument("--vgs", type=float, required=True, help="VGS [V]")

    bias = sub.add_parser("bias", help="solve the self-bias Q-point")
    bias.add_argument("--vdd", type=float, required=True, help="VDD [V]")
    bias.add_argument("--rd", type=float, required=True, help="RD [kOhm]")
    bias.add_argument("--rs", type=float, required=True, help="RS [kOhm]")
    bias.add_argument("--idss", type=float, required=True, help="IDSS [mA]")
    bias.add_argument("--vp", type=float, required=True, help="VP [V] (< 0)")
    bias.add_argument("--plot", default=None, help="optional Q-point PNG path")

    sub.add_parser("demo", help="run acceptance cases J1-J6")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "transfer":
            os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
            _print_transfer(args.idss, args.vp, args.points, args.out)
        elif args.command == "point":
            _print_point(args.idss, args.vp, args.vgs)
        elif args.command == "bias":
            if args.plot:
                os.makedirs(os.path.dirname(args.plot) or ".", exist_ok=True)
            _print_bias(args.vdd, args.rd, args.rs, args.idss, args.vp, args.plot)
        elif args.command == "demo":
            return _print_demo()
    except ValueError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
