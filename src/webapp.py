"""Flask web interface for the Lab 06 FET Bias & Q-Point Analyzer."""

from __future__ import annotations

import math
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from .cases import CASES, CASE_BY_ID
from .charts import loadline_svg, sensitivity_svg, transfer_svg
from .fet_model import (
    BIAS_LABEL,
    DEVICE_FULL,
    DEVICE_LABEL,
    DIVIDER,
    DMOS,
    EMOS,
    FEEDBACK,
    FIXED,
    JFET,
    SELF,
    SUPPORTED,
    Bias,
    Device,
    ModelError,
    solve_qpoint,
    sweep,
)
from .schematic import schematic_svg

ROOT = Path(__file__).resolve().parent.parent
app = Flask(
    __name__,
    template_folder=str(ROOT / "templates"),
    static_folder=str(ROOT / "static"),
)

DEFAULTS = {
    "vdd": 15.0,
    "rd": 2.0,
    "rs": 1.0,
    "r1": 400.0,
    "r2": 100.0,
    "vg": 0.0,
    "rg": 1000.0,
    "idss": 8.0,
    "vp": -4.0,
    "vt": 2.0,
    "k": 1.0,
}

PARAM_LABEL = {
    "vdd": "VDD (V)",
    "rd": "RD (kΩ)",
    "rs": "RS (kΩ)",
    "r1": "R1 (kΩ)",
    "r2": "R2 (kΩ)",
    "vg": "VG (V)",
    "rg": "RG (kΩ)",
    "idss": "IDSS (mA)",
    "vp": "VP (V)",
    "vt": "VT (V)",
    "k": "K (mA/V²)",
}

REGION_CLASS = {
    "SATURATION": "ok",
    "CUTOFF": "cutoff",
    "OHMIC (triode)": "warn",
    "INVALID": "bad",
}


def _number(args, key: str, default: float) -> float:
    raw = args.get(key)
    if raw is None or str(raw).strip() == "":
        return float(default)
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ModelError(f"{PARAM_LABEL.get(key, key)} must be a number.") from None
    if not math.isfinite(value):
        raise ModelError(f"{PARAM_LABEL.get(key, key)} must be finite.")
    return value


def _fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}"


def _allowed_params(kind: str, method: str) -> list[tuple[str, str]]:
    options = [("vdd", PARAM_LABEL["vdd"]), ("rd", PARAM_LABEL["rd"])]
    if method == FIXED:
        options.append(("vg", PARAM_LABEL["vg"]))
    if method == SELF:
        options.append(("rs", PARAM_LABEL["rs"]))
    if method == DIVIDER:
        options += [
            ("rs", PARAM_LABEL["rs"]),
            ("r1", PARAM_LABEL["r1"]),
            ("r2", PARAM_LABEL["r2"]),
        ]
    if method in (SELF, DIVIDER, FEEDBACK):
        options.append(("rg", PARAM_LABEL["rg"]))
    if kind in (JFET, DMOS):
        options += [("idss", PARAM_LABEL["idss"]), ("vp", PARAM_LABEL["vp"])]
    else:
        options += [("vt", PARAM_LABEL["vt"]), ("k", PARAM_LABEL["k"])]
    seen = set()
    unique = []
    for key, label in options:
        if key not in seen:
            seen.add(key)
            unique.append((key, label))
    return unique


def _default_param(kind: str, method: str) -> str:
    if method == FIXED:
        return "vg"
    if method in (SELF, DIVIDER):
        return "rs"
    return "vt" if kind == EMOS else "rd"


def _sweep_values(param: str, current: float) -> list[float]:
    if param == "vg":
        return [current - 1.0, current - 0.5, current, current + 0.5, current + 1.0]
    if param == "vt":
        return [current - 0.6, current - 0.3, current, current + 0.3, current + 0.6]
    if param == "vp":
        return sorted([current * f for f in (0.75, 0.875, 1.0, 1.125, 1.25)])
    factors = (0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0)
    return [max(0.001, current * f) for f in factors]


def build_state(args) -> dict:
    case_id = (args.get("case") or "EE02").upper()
    case = CASE_BY_ID.get(case_id) or CASE_BY_ID["EE02"]
    case_id = case["id"]

    values = dict(DEFAULTS)
    values.update(case["values"])

    kind = args.get("device") or case["device"]
    method = args.get("bias") or case["bias"]
    if kind not in DEVICE_LABEL:
        kind = case["device"]
    if method not in BIAS_LABEL:
        method = case["bias"]

    state = {
        "ok": False,
        "case_id": case_id,
        "case_title": case["title"],
        "device": kind,
        "bias": method,
        "device_label": DEVICE_LABEL[kind],
        "bias_label": BIAS_LABEL[method],
        "device_full": DEVICE_FULL[kind],
        "values": values,
        "error": None,
        "sweep_options": [],
        "sweep_selected": _default_param(kind, method),
        "modified": False,
    }

    try:
        for key in DEFAULTS:
            values[key] = _number(args, key, values[key])

        # Structural values: fixed and feedback bias use a grounded source.
        if method in (FIXED, FEEDBACK):
            values["rs"] = 0.0

        case_values = case["values"]
        state["modified"] = (
            kind != case["device"]
            or method != case["bias"]
            or any(
                abs(values[key] - value) > 1e-9
                for key, value in case_values.items()
                if key in values
            )
        )

        if not SUPPORTED.get(kind) or method not in SUPPORTED[kind]:
            raise ModelError(
                f"{DEVICE_LABEL[kind]} ไม่รองรับ {BIAS_LABEL[method]} ในขอบเขต EE01–EE09 "
                "ของใบงานนี้ — เลือกวงจรที่ระบุไว้ในตาราง"
            )
        if kind == EMOS:
            device = Device(kind=EMOS, vt_v=values["vt"], k_ma_v2=values["k"])
        else:
            device = Device(kind=kind, idss_ma=values["idss"], vp_v=values["vp"])
        bias = Bias(
            method=method,
            vdd_v=values["vdd"],
            rd_kohm=values["rd"],
            rs_kohm=values["rs"],
            r1_kohm=values["r1"],
            r2_kohm=values["r2"],
            vg_v=values["vg"],
            rg_kohm=values["rg"],
        )
        q = solve_qpoint(device, bias)

        # Parameter study.
        options = _allowed_params(kind, method)
        allowed = {key for key, _ in options}
        param = args.get("sweep") or _default_param(kind, method)
        if param not in allowed:
            param = _default_param(kind, method)
        param_label = dict(options)[param]
        values_to_sweep = _sweep_values(param, values[param])
        rows = []
        for value, point, error in sweep(device, bias, param, values_to_sweep):
            if point is None:
                rows.append(
                    {
                        "value": value,
                        "value_text": _fmt(value, 3),
                        "idq": None,
                        "vgsq": None,
                        "vdsq": None,
                        "region": "NO SOLUTION",
                        "valid": False,
                        "error": error,
                    }
                )
            else:
                rows.append(
                    {
                        "value": value,
                        "value_text": _fmt(value, 3),
                        "idq": point.idq_ma,
                        "vgsq": point.vgsq_v,
                        "vdsq": point.vdsq_v,
                        "region": point.region,
                        "valid": point.valid,
                        "error": None,
                    }
                )

        state.update(
            {
                "ok": True,
                "q": {
                    "idq_ma": q.idq_ma,
                    "vgsq_v": q.vgsq_v,
                    "vdsq_v": q.vdsq_v,
                    "vg_v": q.vg_v,
                    "vs_v": q.vs_v,
                    "vd_v": q.vd_v,
                    "region": q.region,
                    "region_class": REGION_CLASS.get(q.region, "bad"),
                    "valid": q.valid,
                    "warnings": list(q.warnings),
                    "notes": list(q.notes),
                    "equations": list(q.equations),
                    "vds_min_v": q.vds_min_v,
                    "threshold_symbol": device.threshold_symbol,
                    "threshold_v": device.threshold_v,
                },
                "schematic": schematic_svg(q),
                "transfer": transfer_svg(q, prefix="tf"),
                "loadline": loadline_svg(q, prefix="ll"),
                "sensitivity": {
                    "parameter": param,
                    "label": param_label,
                    "options": [{"key": k, "label": v} for k, v in options],
                    "rows": rows,
                    "chart": sensitivity_svg(q, param, param_label, values_to_sweep),
                    "note": (
                        "RG ไม่เปลี่ยน Q-point ในแบบจำลอง DC อุดมคติ เพราะ IG ≈ 0"
                        if param == "rg"
                        else "กราฟและตารางใช้สมการชุดเดียวกับผล Q-point ด้านบน"
                    ),
                },
                "sweep_options": [{"key": k, "label": v} for k, v in options],
                "sweep_selected": param,
            }
        )
    except ModelError as error:
        state["error"] = str(error)

    return state


@app.get("/")
def index():
    state = build_state(request.args)
    result_html = render_template("_result.html", state=state)
    return render_template(
        "index.html",
        state=state,
        cases=CASES,
        supported=SUPPORTED,
        defaults=DEFAULTS,
        initial_result=result_html,
    )


@app.get("/api/solve")
def api_solve():
    try:
        state = build_state(request.args)
    except ModelError as error:
        return jsonify({"ok": False, "error": str(error), "html": ""})
    html = render_template("_result.html", state=state) if state["ok"] else ""
    return jsonify(
        {
            "ok": state["ok"],
            "error": state.get("error"),
            "html": html,
            "sweep_options": state.get("sweep_options", []),
            "sweep_selected": state.get("sweep_selected", "vdd"),
        }
    )


@app.get("/health")
def health():
    return jsonify({"status": "ok", "lab": "06", "cases": len(CASES)})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
